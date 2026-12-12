import json
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient
from shapely.geometry import Point
from rasterio.transform import from_bounds
from rasterio.warp import transform_bounds

from golgekoridor.api import main
from golgekoridor.planning.scenario import _choose, scenario_litres, build_candidates


def test_rainfall_volume_and_shared_areas_count_once():
    assert scenario_litres(20, 200, .8) == 3200
    paved = np.array([[True, True], [False, False]])
    species = [{'scientific_name':'Carpinus betulus'}]
    candidates = []
    for index, x in enumerate((0, 12)):
        crown = Point(x, 0).buffer(8)
        candidates.append({'id':str(index), 'point':Point(x, 0), 'crown':crown,
                           'paved_pixels':paved, 'pixel_m2':10., 'corridor':crown,
                           'segment_id':'s', 'priority':80., 'gap':50., 'lonlat':(32+x/1000,41),
                           'paved_area_m2':20.})
    plan = _choose(candidates,2,20,.8,True,species)
    assert plan['selected_count'] == 2
    assert plan['unique_paved_proxy_catchment_m2'] == 20
    assert plan['potential_runoff_litres'] == 320
    assert abs(plan['unique_crown_area_m2'] - round(candidates[0]['crown'].union(candidates[1]['crown']).area,1)) < .01
    assert plan['unique_crown_area_m2'] < round(2*candidates[0]['crown'].area,1)


def test_only_open_predicted_classes_can_be_candidates():
    bounds=(32.778,41.232,32.780,41.234)
    affine=from_bounds(*transform_bounds('EPSG:4326','EPSG:3857',*bounds),300,300)
    roads={'features':[{'geometry':{'type':'LineString','coordinates':[[32.7783,41.233],[32.7797,41.233]]},
                        'properties':{'segment_id':'s','priority_score':75,'corridor_gain_proxy':50}}]}
    for excluded in (0,3,4,5,6,7,8,255):
        mask=np.full((300,300),excluded,dtype=np.uint8)
        assert build_candidates(mask,affine,roads,bounds)==[]


def test_cp3_saved_mask_drives_both_plans_and_api(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    outputs = list((root/'outputs/web').glob('*/roads.geojson'))
    if not outputs:
        import pytest
        pytest.skip('No saved CP3 analysis in this installation')
    # Select a real pilot analysis with candidate imagery rather than assuming latest UUID.
    from rasterio.warp import transform_bounds
    from golgekoridor.planning.scenario import create_plans
    import rasterio
    species = json.loads((root/'data/species.json').read_text(encoding='utf8'))
    found = None
    for file in outputs:
        with rasterio.open(file.parent/'mask_ids.tif') as raster:
            roads=json.loads(file.read_text(encoding='utf8'))
            data=create_plans(raster.read(1),raster.transform,
                              transform_bounds(raster.crs,'EPSG:4326',*raster.bounds),roads,species)
        if data['candidate_count'] >= 3:
            found=file.parent
            break
    assert found is not None
    monkeypatch.setattr(main,'OUTPUT',found.parent)
    client=TestClient(main.app)
    url=f'/api/analyses/{found.name}/plans'
    response=client.post(url,json={'rainfall_mm':20,'runoff_coefficient':.8,'intervention_count':3})
    assert response.status_code == 200,response.text
    result=response.json()
    assert result['candidate_count'] >= 3
    for plan in result['plans'].values():
        assert plan['selected_count'] == 3
        assert len(set(plan['candidate_ids'])) == 3
        assert plan['potential_runoff_litres'] == round(plan['unique_paved_proxy_catchment_m2']*20*.8,1) or abs(plan['potential_runoff_litres']-plan['unique_paved_proxy_catchment_m2']*20*.8)<2
    zero=client.post(url,json={'rainfall_mm':0,'runoff_coefficient':.8,'intervention_count':3}).json()
    assert all(p['potential_runoff_litres']==0 for p in zero['plans'].values())
    assert client.post(url,json={'rainfall_mm':201}).status_code==422
    assert client.post('/api/analyses/../plans',json={}).status_code in (404,405)
