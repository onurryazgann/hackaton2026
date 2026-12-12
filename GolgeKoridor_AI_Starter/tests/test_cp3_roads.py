import json
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from rasterio.transform import from_bounds
from rasterio.warp import transform_bounds

from golgekoridor.api import main
from golgekoridor.roads.data import is_walkable, read_osm
from golgekoridor.roads.priority import analyze_roads


ROOT = Path(__file__).resolve().parents[1]


def test_walk_access_filters_restricted_ways():
    assert is_walkable({'highway':'residential'})
    assert is_walkable({'highway':'footway'})
    assert not is_walkable({'highway':'motorway'})
    assert not is_walkable({'highway':'residential','foot':'no'})
    assert not is_walkable({'highway':'residential','access':'private'})
    assert not is_walkable({'highway':'residential','sidewalk':'no'})
    assert not is_walkable({'highway':'pedestrian','area':'yes'})


def test_metric_segments_valid_tree_and_unknown(tmp_path):
    xml = '''<osm><node id="1" lon="32.778" lat="41.232"/>
      <node id="2" lon="32.781" lat="41.232"/>
      <way id="100"><nd ref="1"/><nd ref="2"/><tag k="highway" v="residential"/></way>
      <way id="101"><nd ref="1"/><nd ref="2"/><tag k="highway" v="motorway"/></way></osm>'''
    file = tmp_path/'roads.osm'
    file.write_text(xml, encoding='utf-8')
    assert len(read_osm(file)) == 1
    bbox = (32.7785, 41.2315, 32.7805, 41.2325)
    merc = transform_bounds('EPSG:4326','EPSG:3857',*bbox)
    affine = from_bounds(*merc,120,120)
    mask = np.full((120,120),5,dtype=np.uint8)
    mask[:,60:] = 3
    result = analyze_roads(mask,affine,bbox,file,segment_m=50)
    assert len(result['features']) >= 3
    assert all(f['properties']['length_m'] <= 50.01 for f in result['features'])
    assert all(f['properties']['priority_score'] is not None for f in result['features'])
    assert sum(f['properties']['buffer_pixels'] for f in result['features']) > 0
    assert all(f['properties']['geometry_evidence'].startswith('road centerline') for f in result['features'])
    mask[:,:] = 255
    unknown = analyze_roads(mask,affine,bbox,file,segment_m=50)
    assert all(f['properties']['priority_score'] is None for f in unknown['features'])
    assert unknown['metadata']['counts']['unknown'] == len(unknown['features'])


def test_real_osm_snapshot_and_road_analysis(tmp_path,monkeypatch):
    path=ROOT/'data/roads/konari_osm.xml'
    if not path.exists() or not (ROOT/'data/imagery'/f'{main.PILOT_ID}.tif').exists():
        pytest.skip('Private OSM/imagery pilot unavailable')
    assert len(read_osm(path)) == 19
    monkeypatch.setattr(main,'OUTPUT',tmp_path)
    b={'west':32.77827,'south':41.23265,'east':32.77951,'north':41.23357}
    response=TestClient(main.app).post('/api/analyses',json={'bbox':b,'source_id':main.PILOT_ID})
    assert response.status_code == 200,response.text
    report=response.json()
    import torch
    assert report['device'] == ('cuda' if torch.cuda.is_available() else 'cpu')
    assert report['roads_url']
    road_response=TestClient(main.app).get(report['roads_url'])
    assert road_response.status_code == 200
    roads=road_response.json()
    assert roads['metadata']['metric_crs']=='EPSG:32636'
    assert len(roads['features']) > 0
    assert all(f['properties']['length_m'] <= 75.01 for f in roads['features'])
    assert sum(roads['metadata']['counts'].values()) == len(roads['features'])
    assert all(f['properties']['valid_pixels'] + f['properties']['nodata_pixels']
               + f['properties']['background_pixels'] == f['properties']['buffer_pixels']
               for f in roads['features'])
    assert json.loads((tmp_path/report['id']/'roads.geojson').read_text(encoding='utf-8'))['features']
