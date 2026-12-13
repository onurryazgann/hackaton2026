import io

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image
from rasterio.transform import from_bounds
from rasterio.warp import transform_bounds
from shapely.geometry import Point, box

from golgekoridor.analysis.application.aoi import parse_polygon, selection_mask
from golgekoridor.api import main
from golgekoridor.roads.priority import analyze_roads


BBOX = {'west': 32.778, 'south': 41.231, 'east': 32.782, 'north': 41.235}


def polygon(vertices):
    return {'type': 'Polygon', 'coordinates': [[*vertices, vertices[0]]]}


RECTANGLE = polygon([[BBOX['west'], BBOX['south']], [BBOX['east'], BBOX['south']],
                     [BBOX['east'], BBOX['north']], [BBOX['west'], BBOX['north']]])
TRIANGLE = polygon([[32.778, 41.231], [32.782, 41.231], [32.780, 41.235]])
CONCAVE = polygon([[32.778, 41.231], [32.782, 41.231], [32.782, 41.232],
                   [32.779, 41.232], [32.779, 41.235], [32.778, 41.235]])


def grid():
    transform = from_bounds(*transform_bounds('EPSG:4326', 'EPSG:3857', *BBOX.values()), 80, 80)
    return transform


def test_geometry_validation_and_masks():
    transform = grid()
    assert selection_mask(parse_polygon(RECTANGLE), transform, (80, 80)).all()
    tri = selection_mask(parse_polygon(TRIANGLE), transform, (80, 80))
    concave = selection_mask(parse_polygon(CONCAVE), transform, (80, 80))
    assert 0 < tri.sum() < 6400
    assert 0 < concave.sum() < 6400
    assert not concave[10, 50] and concave[10, 10]
    for bad in [polygon([[0, 0], [1, 1], [0, 1], [1, 0]]),
                polygon([[0, 0], [1, 0], [2, 0]]),
                polygon([[0, 0], [30, 0], [30, 30], [0, 30]])]:
        with pytest.raises(ValueError):
            parse_polygon(bad)
    tiny = polygon([[32.780, 41.233], [32.78000001, 41.233],
                    [32.78000001, 41.23300001]])
    with pytest.raises(ValueError):
        selection_mask(parse_polygon(tiny), transform, (80, 80))


def test_regional_polygon_counts_and_transparency(monkeypatch, tmp_path):
    monkeypatch.setattr(main, 'OUTPUT', tmp_path)
    classes = np.full((80, 80), 10, dtype=np.uint8)
    classes[:, 40:] = 50
    classes[0:3, 0:3] = 0
    monkeypatch.setattr(main, 'fetch_worldcover', lambda _: (classes, grid()))
    client = TestClient(main.app)
    old = client.post('/api/regional-analyses', json=BBOX)
    rect = client.post('/api/regional-analyses', json={'bbox': BBOX, 'geometry': RECTANGLE})
    assert old.status_code == rect.status_code == 200
    for field in ['valid_pixels', 'nodata_pixels', 'coverage_percent', 'classes', 'land_cover']:
        assert old.json()[field] == rect.json()[field]
    selected = client.post('/api/regional-analyses', json={'bbox': BBOX, 'geometry': CONCAVE})
    assert selected.status_code == 200, selected.text
    data = selected.json()
    assert data['valid_pixels'] < rect.json()['valid_pixels']
    assert data['classes']['Tree']['percent_of_valid'] > rect.json()['classes']['Tree']['percent_of_valid']
    with Image.open(io.BytesIO(client.get(data['overlay_url']).content)) as image:
        rgba = np.array(image)
        assert rgba[10, 50, 3] == 0 and rgba[10, 10, 3] == 255
    assert data['valid_pixels'] + data['nodata_pixels'] == selection_mask(parse_polygon(CONCAVE), grid(), (80, 80)).sum()
    for invalid in [polygon([[32.778, 41.231], [32.782, 41.235],
                              [32.778, 41.235], [32.782, 41.231]]),
                    polygon([[32.778, 41.231], [32.778, 41.235], [32.778, 41.233]])]:
        assert client.post('/api/regional-analyses', json={'bbox': BBOX, 'geometry': invalid}).status_code == 422
    assert client.post('/api/regional-analyses', json={'bbox': BBOX, 'geometry': TRIANGLE}).status_code == 200
    mismatch = {**BBOX, 'east': BBOX['east'] + .01}
    assert client.post('/api/regional-analyses', json={'bbox': mismatch, 'geometry': TRIANGLE}).status_code == 422
    classes[:] = 0
    assert client.post('/api/regional-analyses', json={'bbox': BBOX, 'geometry': TRIANGLE}).status_code == 422


def test_road_segments_stay_inside_polygon(tmp_path):
    xml = '''<osm><node id="1" lon="32.778" lat="41.232"/>
      <node id="2" lon="32.782" lat="41.232"/>
      <way id="100"><nd ref="1"/><nd ref="2"/><tag k="highway" v="footway"/></way></osm>'''
    path = tmp_path / 'roads.osm'
    path.write_text(xml, encoding='utf-8')
    mask = np.full((80, 80), 5, dtype=np.uint8)
    aoi = box(32.778, 41.231, 32.780, 41.235)
    mask[:, 40:] = 255
    result = analyze_roads(mask, grid(), tuple(BBOX.values()), path, aoi_geometry=aoi)
    assert result['features']
    assert all(max(p[0] for p in f['geometry']['coordinates']) <= 32.78000001
               for f in result['features'])
    assert all(f['properties']['nodata_pixels'] == 0 for f in result['features'])


def test_pilot_polygon_and_plan_geometry(monkeypatch, tmp_path):
    if not (main.ROOT / 'data' / 'imagery' / f'{main.PILOT_ID}.tif').exists():
        pytest.skip('Licensed pilot image is not installed')
    monkeypatch.setattr(main, 'OUTPUT', tmp_path)
    monkeypatch.setattr(main, 'segment_image', lambda image, _: np.full((image.height, image.width), 5, dtype=np.uint8))
    monkeypatch.setattr(main, 'model', lambda: type('FakeModel', (), {'device': 'cpu'})())
    client = TestClient(main.app)
    bounds = {'west': 32.77827, 'south': 41.23265, 'east': 32.77951, 'north': 41.23357}
    points = [[bounds['west'], bounds['south']], [bounds['east'], bounds['south']],
              [bounds['east'], bounds['north']], [bounds['west'], bounds['north']]]
    basic = client.post('/api/analyses', json={'bbox': bounds, 'source_id': main.PILOT_ID})
    rectangle = client.post('/api/analyses', json={'bbox': bounds, 'geometry': polygon(points)})
    assert basic.status_code == rectangle.status_code == 200, (basic.text, rectangle.text)
    for field in ['valid_pixels', 'coverage_percent', 'classes', 'greening_priority']:
        assert basic.json()[field] == rectangle.json()[field]
    triangle = client.post('/api/analyses', json={'bbox': bounds, 'geometry': polygon(points[:3])})
    assert triangle.status_code == 200, triangle.text
    data = triangle.json()
    assert data['valid_pixels'] < basic.json()['valid_pixels']
    with Image.open(io.BytesIO(client.get(data['overlay_url']).content)) as image:
        alpha = np.array(image)[:, :, 3]
        assert (alpha == 0).any() and (alpha == 255).any()
    assert data['valid_pixels'] + data['nodata_pixels'] < data['width'] * data['height']
    if data['roads_url']:
        plans = client.post(f"/api/analyses/{data['id']}/plans", json={})
        assert plans.status_code == 200, plans.text
        selected = [p for plan in plans.json()['plans'].values() for p in plan['points']]
        assert all(parse_polygon(polygon(points[:3])).covers(Point(p['coordinates'])) for p in selected)
    outside = {**bounds, 'east': bounds['east'] + .2}
    assert client.post('/api/analyses', json={'bbox': outside,
                        'geometry': polygon([[outside['west'], outside['south']],
                                             [outside['east'], outside['south']],
                                             [outside['east'], outside['north']],
                                             [outside['west'], outside['north']]])}).status_code == 422
