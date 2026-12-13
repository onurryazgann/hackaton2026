"""Segment real OSM lines and measure SegFormer Tree pixels within metric buffers."""

from pathlib import Path

import numpy as np
from pyproj import Transformer
from rasterio.features import geometry_mask
from shapely import transform as shapely_transform
from shapely.geometry import LineString, MultiLineString, box, mapping
from shapely.ops import substring

from .data import read_osm


METRIC_CRS = 'EPSG:32636'
BUFFER_M = 10
SEGMENT_M = 75
MIN_COVERAGE = .60


def _transformer(source, target):
    return Transformer.from_crs(source, target, always_xy=True).transform


def _project(geometry, transformer):
    return shapely_transform(geometry, transformer, interleaved=False)


def _lines(geometry):
    if isinstance(geometry, LineString):
        return [geometry] if geometry.length else []
    if isinstance(geometry, MultiLineString):
        return [line for line in geometry.geoms if line.length]
    return [line for g in getattr(geometry, 'geoms', ()) for line in _lines(g)]


def analyze_roads(mask, affine, bounds_lonlat, osm_path: Path,
                  buffer_m=BUFFER_M, segment_m=SEGMENT_M, min_coverage=MIN_COVERAGE,
                  aoi_geometry=None):
    if mask.ndim != 2 or mask.dtype != np.uint8:
        raise ValueError('An 8-bit class mask is required')
    if not (0 < buffer_m <= 50 and 10 <= segment_m <= 250 and 0 <= min_coverage <= 1):
        raise ValueError('Invalid metric road parameters')
    to_metric = _transformer('EPSG:4326', METRIC_CRS)
    to_web = _transformer(METRIC_CRS, 'EPSG:3857')
    to_lonlat = _transformer(METRIC_CRS, 'EPSG:4326')
    west, south, east, north = bounds_lonlat
    aoi = _project(aoi_geometry if aoi_geometry is not None else box(west, south, east, north), to_metric)
    raw = []
    for way in read_osm(osm_path):
        clipped = _project(way.line, to_metric).intersection(aoi)
        for part_index, line in enumerate(_lines(clipped)):
            for index in range(int(np.ceil(line.length / segment_m))):
                start, end = index * segment_m, min((index+1) * segment_m, line.length)
                section = substring(line, start, end)
                if section.length < 2:
                    continue
                area = section.buffer(buffer_m).intersection(aoi)
                inside = geometry_mask([mapping(_project(area, to_web))],
                                       out_shape=mask.shape, transform=affine, invert=True)
                cells = int(inside.sum())
                valid = inside & (mask != 255) & (mask != 0)
                valid_count = int(valid.sum())
                tree_count = int((valid & (mask == 5)).sum())
                nodata_count = int((inside & (mask == 255)).sum())
                background_count = int((inside & (mask == 0)).sum())
                coverage = valid_count / cells if cells else 0
                tree = tree_count / valid_count if valid_count else None
                raw.append({'id':f'{way.osm_id}:{part_index}:{index}', 'way':way,
                            'line':section, 'length_m':round(section.length,2),
                            'buffer_area_m2':round(area.area,2), 'cells':cells,
                            'valid':valid_count, 'nodata':nodata_count,
                            'background':background_count, 'coverage':coverage,
                            'tree':tree})

    # Adjacent low-tree segments are a corridor gap proxy; endpoints within 2 m connect.
    eligible = {i for i, item in enumerate(raw)
                if item['coverage'] >= min_coverage and item['tree'] is not None and item['tree'] < .25}
    neighbors = {i:set() for i in eligible}
    for i in eligible:
        for j in eligible:
            if j <= i:
                continue
            endpoints_i = (raw[i]['line'].boundary.geoms if raw[i]['line'].boundary.geom_type == 'MultiPoint' else [])
            endpoints_j = (raw[j]['line'].boundary.geoms if raw[j]['line'].boundary.geom_type == 'MultiPoint' else [])
            if any(a.distance(b) <= 2 for a in endpoints_i for b in endpoints_j):
                neighbors[i].add(j)
                neighbors[j].add(i)
    component_length = {}
    unseen = set(eligible)
    while unseen:
        start = min(unseen)
        pending = [start]
        members = set()
        while pending:
            i = pending.pop()
            if i in members:
                continue
            members.add(i)
            pending.extend(neighbors[i] - members)
        unseen -= members
        length = sum(raw[i]['length_m'] for i in members)
        for i in members:
            component_length[i] = length

    features = []
    for i, item in enumerate(raw):
        coverage = item['coverage']
        tree = item['tree']
        assessable = item['cells'] > 0 and coverage >= min_coverage and tree is not None
        shade_need = round(100*(1-tree),1) if assessable else None
        gap_m = round(component_length.get(i, 0),2) if assessable else None
        corridor_gain = round(100*min(gap_m/300,1),1) if assessable else None
        score = round(.75*shade_need+.25*corridor_gain,1) if assessable else None
        category = ('unknown' if score is None else 'high' if score >= 75 else
                    'medium' if score >= 50 else 'low')
        tags = item['way'].tags
        evidence = 'mapped foot route' if tags.get('highway') in {'footway','pedestrian','path'} else 'road centerline; sidewalk unverified'
        features.append({'type':'Feature','id':item['id'],
                         'geometry':mapping(_project(item['line'],to_lonlat)),
                         'properties':{'segment_id':item['id'],'osm_way_id':item['way'].osm_id,
                                       'highway':tags['highway'],'foot':tags.get('foot','unknown'),
                                       'sidewalk':tags.get('sidewalk','unknown'),
                                       'geometry_evidence':evidence,'length_m':item['length_m'],
                                       'buffer_m':buffer_m,'buffer_area_m2':item['buffer_area_m2'],
                                       'buffer_pixels':item['cells'],'valid_pixels':item['valid'],
                                       'nodata_pixels':item['nodata'],'background_pixels':item['background'],
                                       'coverage_percent':round(100*coverage,1),
                                       'tree_percent_valid':round(100*tree,1) if tree is not None else None,
                                       'shade_need_proxy':shade_need,'connected_gap_m':gap_m,
                                       'corridor_gain_proxy':corridor_gain,'priority_score':score,
                                       'priority_band':category,
                                       'reason':('Yeterli geçerli görüntü yok' if not assessable else
                                                 f'Ağaç sınıfı %{100*tree:.1f}; bağlı açık kesim {gap_m:.0f} m'),
                                       'field_review_required':True}})
    counts = {k:sum(f['properties']['priority_band']==k for f in features)
              for k in ('high','medium','low','unknown')}
    return {'type':'FeatureCollection','features':features,
            'metadata':{'source':'OpenStreetMap contributors','license':'ODbL 1.0',
                        'data_quality':'Road centerlines; pedestrian access and sidewalks unverified on untagged ways',
                        'metric_crs':METRIC_CRS,'buffer_m':buffer_m,'segment_max_m':segment_m,
                        'minimum_valid_coverage':min_coverage,
                        'formula':'0.75 × shade_need_proxy + 0.25 × corridor_gain_proxy; prototype weights',
                        'score_not_calibrated':True,'counts':counts}}
