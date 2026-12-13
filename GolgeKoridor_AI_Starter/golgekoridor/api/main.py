"""Single-origin demo API. Model is loaded once, and only catalogued local data is read."""

import json
import hashlib
import os
import threading
import time
import uuid
from functools import lru_cache
from pathlib import Path

import numpy as np
import rasterio
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pydantic import BaseModel, Field
from rasterio.transform import array_bounds
from rasterio.warp import transform_bounds

from golgekoridor.analysis.application.analyze import segment_image
from golgekoridor.analysis.application.aoi import matching_bbox, parse_polygon, selection_mask
from golgekoridor.analysis.application.geo_crop import crop_bbox
from golgekoridor.analysis.application.worldcover import (
    COLORS as WORLDCOVER_COLORS, NAMES as WORLDCOVER_NAMES,
    RegionalDataError, colorize, fetch_worldcover,
)
from golgekoridor.analysis.application.geotiff import valid_histogram
from golgekoridor.analysis.application.greening import greening_priority
from golgekoridor.analysis.data.segformer import DEFAULT_MODEL, SegFormerAdapter, verify_files
from golgekoridor.analysis.domain.labels import LABELS, PALETTE
from golgekoridor.analysis.domain.model_spec import MODEL_ID, REVISION
from golgekoridor.roads.priority import analyze_roads
from golgekoridor.planning.scenario import create_plans

ROOT = Path(__file__).resolve().parents[2]
BACKEND_SHA256_AT_STARTUP = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
FRONTEND = ROOT / 'frontend'
CATALOG = json.loads((ROOT/'data'/'karabuk_oam_stac_search.json').read_text(encoding='utf-8-sig'))
SOURCES = {item['id']: item for item in CATALOG['features']}
PILOT_ID = '635a64355f1fd800066121f3'
OUTPUT = ROOT / 'outputs' / 'web'
MODEL_LOCK = threading.Lock()
app = FastAPI(title='GölgeKoridor pilot API', version='0.2.0')
app.mount('/assets', StaticFiles(directory=FRONTEND), name='assets')


class BBox(BaseModel):
    west: float = Field(ge=-180, le=180)
    south: float = Field(ge=-85, le=85)
    east: float = Field(ge=-180, le=180)
    north: float = Field(ge=-85, le=85)


class AnalysisRequest(BaseModel):
    bbox: BBox
    source_id: str = PILOT_ID
    geometry: dict | None = None


class RegionalRequest(BaseModel):
    bbox: BBox
    geometry: dict | None = None


class PlanningRequest(BaseModel):
    rainfall_mm: float = Field(default=20, ge=0, le=200)
    runoff_coefficient: float = Field(default=.8, ge=0, le=1)
    intervention_count: int = Field(default=3, ge=1, le=10)


@lru_cache(maxsize=1)
def model():
    return SegFormerAdapter(device='auto')


def source_file(source_id):
    if source_id not in SOURCES:
        raise HTTPException(404, 'Unknown licensed imagery source')
    path = ROOT/'data'/'imagery'/f'{source_id}.tif'
    if not path.is_file():
        raise HTTPException(503, 'Licensed pilot GeoTIFF is unavailable locally')
    return path


@app.get('/')
def home():
    return FileResponse(FRONTEND/'index.html')


@app.get('/api/provinces')
def provinces():
    return FileResponse(ROOT/'data'/'tur_provinces.geojson',media_type='application/geo+json')


@app.get('/api/google-map-config')
def google_map_config():
    # Browser API keys are visible in browser requests. Restrict the key to the
    # Maps JavaScript API and the application's HTTP referrers in Google Cloud.
    key = os.environ.get('GOOGLE_MAPS_API_KEY', '').strip()
    return {'enabled': bool(key), 'api_key': key}


@app.get('/api/runtime')
def runtime_identity():
    """Identify the running code so the launcher cannot reuse a stale backend."""
    return {'root': str(ROOT.resolve()),
            'backend_sha256': BACKEND_SHA256_AT_STARTUP,
            'runtime_generation': 'startup-hash-v2',
            'regional_analyses': True}


@app.get('/api/health')
def health():
    import torch
    try:
        verify_files(DEFAULT_MODEL)
        model_ready = True
    except (OSError, ValueError):
        model_ready = False
    return {'server':'ok', 'model_ready':model_ready, 'cuda_available':torch.cuda.is_available(),
            'device':'cuda' if torch.cuda.is_available() else 'cpu', 'model_id':MODEL_ID,
            'model_revision':REVISION, 'pilot_available':(ROOT/'data'/'imagery'/f'{PILOT_ID}.tif').is_file()}


@app.get('/api/pilot')
def pilot():
    with rasterio.open(source_file(PILOT_ID)) as src:
        bounds = transform_bounds(src.crs,'EPSG:4326',*src.bounds)
        return {'source_id':PILOT_ID, 'title':SOURCES[PILOT_ID]['properties']['title'],
                'date':SOURCES[PILOT_ID]['properties']['start_datetime'],
                'license':SOURCES[PILOT_ID]['properties']['license'],
                'gsd_m':SOURCES[PILOT_ID]['properties']['gsd'], 'bounds':bounds,
                'preview_url':'/api/pilot/preview.png', 'coverage':'Konarı Köyü pilot (Karabük kırsalı)'}


@app.get('/api/pilot/preview.png')
def pilot_preview():
    dest = ROOT/'outputs'/'pilot_preview.png'
    if not dest.is_file():
        with rasterio.open(source_file(PILOT_ID)) as src:
            b=transform_bounds(src.crs,'EPSG:4326',*src.bounds)
            # Keep the envelope just inside the source bounds to avoid rounding rejection.
            inset=1e-8
            rgb,valid,_=crop_bbox(src,(b[0]+inset,b[1]+inset,b[2]-inset,b[3]-inset),target_ground_gsd_m=.38)
        rgba=np.dstack((rgb,np.where(valid,255,0).astype(np.uint8)))
        dest.parent.mkdir(parents=True,exist_ok=True)
        Image.fromarray(rgba).save(dest)
    return FileResponse(dest,media_type='image/png')


@app.post('/api/analyses')
def analyze(request: AnalysisRequest):
    b=request.bbox
    if b.west>=b.east or b.south>=b.north:
        raise HTTPException(422,'Invalid bbox order')
    try:
        polygon=parse_polygon(request.geometry)
        matching_bbox(polygon,(b.west,b.south,b.east,b.north))
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc
    started=time.perf_counter()
    with rasterio.open(source_file(request.source_id)) as src:
        try:
            rgb,valid,transform=crop_bbox(src,(b.west,b.south,b.east,b.north))
            inside=selection_mask(polygon,transform,valid.shape)
        except ValueError as exc:
            raise HTTPException(422,str(exc)) from exc
        valid &= inside
        if valid.sum()/inside.sum()<.25:
            raise HTTPException(422,'Less than 25% of selected area has valid imagery')
        with MODEL_LOCK:
            try:
                predicted=segment_image(Image.fromarray(rgb),model())
            except (OSError,ValueError,RuntimeError) as exc:
                raise HTTPException(503,f'Model inference failed: {exc}') from exc
        counts=valid_histogram(predicted,valid)
        mask=predicted.copy()
        mask[~valid]=255
        output_id=uuid.uuid4().hex
        directory=OUTPUT/output_id
        directory.mkdir(parents=True,exist_ok=False)
        Image.fromarray(np.dstack((rgb,np.where(valid,255,0).astype(np.uint8)))).save(directory/'rgb.png')
        colors=PALETTE[predicted]
        Image.fromarray(np.dstack((colors,np.where(valid,255,0).astype(np.uint8)))).save(directory/'mask.png')
        overlay=np.round(.55*rgb+.45*colors).astype(np.uint8)
        Image.fromarray(np.dstack((overlay,np.where(valid,255,0).astype(np.uint8)))).save(directory/'overlay.png')
        profile=dict(driver='GTiff',width=rgb.shape[1],height=rgb.shape[0],count=1,dtype='uint8',
                     crs='EPSG:3857',transform=transform,nodata=255,compress='deflate')
        with rasterio.open(directory/'mask_ids.tif','w',**profile) as dst:
            dst.write(mask,1)
        bounds=transform_bounds('EPSG:3857','EPSG:4326',*array_bounds(rgb.shape[0],rgb.shape[1],transform))
        road_data = None
        roads_file = ROOT/'data'/'roads'/'konari_osm.xml'
        if request.source_id == PILOT_ID and roads_file.is_file():
            try:
                road_data = analyze_roads(mask, transform, bounds, roads_file, aoi_geometry=polygon)
                road_source = json.loads((roads_file.parent/'konari_metadata.json').read_text(encoding='utf-8'))
                road_data['metadata']['retrieved_at_utc'] = road_source['retrieved_at_utc']
                road_data['metadata']['source_url'] = road_source['url']
                (directory/'roads.geojson').write_text(json.dumps(road_data,ensure_ascii=False),encoding='utf-8')
            except (OSError, ValueError) as exc:
                road_error = str(exc)
        else:
            road_error = 'No local OSM road snapshot for this imagery source'
    total=int(valid.sum())
    result={'id':output_id,'status':'success','source_id':request.source_id,
            'source_date':SOURCES[request.source_id]['properties']['start_datetime'],
            'source_license':SOURCES[request.source_id]['properties']['license'],
            'model_id':MODEL_ID,'model_revision':REVISION,'device':str(model().device),
            'crs':'EPSG:3857','bounds':bounds,'width':rgb.shape[1],'height':rgb.shape[0],
            'valid_pixels':total,'nodata_pixels':int(inside.sum()-total),
            'coverage_percent':round(100*total/inside.sum(),2),
            'ground_gsd_m_approx':.30,
            'classes':{LABELS[i]:{'pixels':int(c),'percent_of_valid':round(100*int(c)/total,2)} for i,c in enumerate(counts)},
            'rgb_url':f'/api/analyses/{output_id}/rgb.png',
            'mask_url':f'/api/analyses/{output_id}/mask.png',
            'overlay_url':f'/api/analyses/{output_id}/overlay.png',
            'roads_url':f'/api/analyses/{output_id}/roads.geojson' if road_data else None,
            'roads_summary':road_data['metadata']['counts'] if road_data else None,
            'seconds_total':round(time.perf_counter()-started,3),
            'warnings':['Karabük kırsal pilot; şehir merkezinin gölgesi veya sıcaklığı ölçülmedi.',
                        'Ağaç sınıfı gerçek gölge değil; hata ve saha doğrulaması gerektirir.']}
    if not road_data:
        result['warnings'].append('Yol analizi kullanılamıyor: '+road_error)
    built_percent = sum(result['classes'][label]['percent_of_valid'] for label in
                        ('Developed space', 'Road', 'Building'))
    result['greening_priority'] = greening_priority(
        result['classes']['Tree']['percent_of_valid'], built_percent,
        result['coverage_percent'])
    if polygon is not None:
        result['geometry'] = request.geometry
    (directory/'report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return result


@app.post('/api/regional-analyses')
def regional_analyze(request: BBox | RegionalRequest):
    """Coarse, published 2021 classification for locations outside the pilot.

    This endpoint never claims to run SegFormer or to measure street-level shade.
    """
    started = time.perf_counter()
    bbox = request.bbox if isinstance(request, RegionalRequest) else request
    try:
        polygon = parse_polygon(request.geometry) if isinstance(request, RegionalRequest) else None
        matching_bbox(polygon,(bbox.west,bbox.south,bbox.east,bbox.north))
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc
    try:
        classes, transform = fetch_worldcover((bbox.west, bbox.south, bbox.east, bbox.north))
        inside = selection_mask(polygon, transform, classes.shape)
    except (RegionalDataError, ValueError) as exc:
        raise HTTPException(422, str(exc)) from exc
    valid = inside & np.isin(classes, list(WORLDCOVER_COLORS))
    total = int(valid.sum())
    if not total:
        raise HTTPException(422,'No valid classification pixels inside AOI')
    output_id = uuid.uuid4().hex
    directory = OUTPUT / output_id
    directory.mkdir(parents=True, exist_ok=False)
    rgba = colorize(classes)
    rgba[~valid,3] = 0
    Image.fromarray(rgba).save(directory / 'mask.png')
    Image.fromarray(rgba).save(directory / 'overlay.png')
    bounds = transform_bounds('EPSG:3857', 'EPSG:4326',
                              *array_bounds(*classes.shape, transform))
    amounts = {str(code): {'name': name, 'pixels': int(np.count_nonzero(valid & (classes == code))),
                           'percent_of_valid': round(100 * np.count_nonzero(valid & (classes == code)) / total, 2)}
               for code, name in WORLDCOVER_NAMES.items()}
    result = {
        'id': output_id, 'status': 'success', 'mode': 'regional_10m',
        'source_id': 'esa-worldcover-2021-v200', 'source_date': '2021-01-01',
        'source_license': 'CC BY 4.0', 'model_id': 'ESA WorldCover 2021 v200 (yayımlanmış sınıflama)',
        'model_revision': 'v200', 'device': 'remote-data',
        'crs': 'EPSG:3857', 'bounds': bounds, 'width': classes.shape[1],
        'height': classes.shape[0], 'valid_pixels': total,
        'nodata_pixels': int(inside.sum() - total),
        'coverage_percent': round(100 * total / inside.sum(), 2),
        'ground_gsd_m_approx': 10,
        'land_cover': amounts,
        'classes': {
            'Tree': {'pixels': amounts['10']['pixels'], 'percent_of_valid': amounts['10']['percent_of_valid']},
            'BuiltUp': {'pixels': amounts['50']['pixels'], 'percent_of_valid': amounts['50']['percent_of_valid']},
        },
        'rgb_url': None, 'mask_url': f'/api/analyses/{output_id}/mask.png',
        'overlay_url': f'/api/analyses/{output_id}/overlay.png',
        'roads_url': None, 'roads_summary': None,
        'seconds_total': round(time.perf_counter() - started, 3),
        'warnings': ['2021 tarihli 10 m bölgesel sınıflama; bu istekte yerel SegFormer çalıştırılmadı.',
                     'Yapılaşmış alan yol, kaldırım veya geçirimsiz yüzey ölçümü değildir.',
                     'Bu çözünürlükte yol önceliği ve dikim noktası hesaplanmaz.'],
    }
    result['greening_priority'] = greening_priority(
        result['classes']['Tree']['percent_of_valid'],
        result['classes']['BuiltUp']['percent_of_valid'],
        result['coverage_percent'])
    if polygon is not None:
        result['geometry'] = request.geometry
    (directory / 'report.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    return result


@app.get('/api/analyses/{analysis_id}/{name}')
def analysis_asset(analysis_id: str, name: str):
    if len(analysis_id)!=32 or any(c not in '0123456789abcdef' for c in analysis_id):
        raise HTTPException(404,'Unknown analysis')
    if name not in {'rgb.png','mask.png','overlay.png','mask_ids.tif','roads.geojson','report.json','plans.json'}:
        raise HTTPException(404,'Unknown asset')
    path=OUTPUT/analysis_id/name
    if not path.is_file():
        raise HTTPException(404,'Unknown analysis asset')
    return FileResponse(path)


@app.post('/api/analyses/{analysis_id}/plans')
def plan_analysis(analysis_id: str, request: PlanningRequest):
    if len(analysis_id)!=32 or any(c not in '0123456789abcdef' for c in analysis_id):
        raise HTTPException(404,'Unknown analysis')
    directory=OUTPUT/analysis_id
    if not (directory/'mask_ids.tif').is_file() or not (directory/'roads.geojson').is_file():
        raise HTTPException(404,'Analysis mask or OSM road data unavailable')
    roads=json.loads((directory/'roads.geojson').read_text(encoding='utf-8'))
    species=json.loads((ROOT/'data'/'species.json').read_text(encoding='utf-8'))
    with rasterio.open(directory/'mask_ids.tif') as src:
        mask=src.read(1)
        bounds=transform_bounds(src.crs,'EPSG:4326',*src.bounds)
        report=json.loads((directory/'report.json').read_text(encoding='utf-8'))
        polygon=parse_polygon(report.get('geometry'))
        response=create_plans(mask,src.transform,bounds,roads,species,
                              request.rainfall_mm,request.runoff_coefficient,request.intervention_count,
                              aoi_geometry=polygon)
    response['analysis_id']=analysis_id
    (directory/'plans.json').write_text(json.dumps(response,ensure_ascii=False,indent=2),encoding='utf-8')
    return response
