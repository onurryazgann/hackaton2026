"""CP2: real local imagery, API boundaries, and browser-aligned output grid."""

import json
from pathlib import Path

import numpy as np
import pytest
import rasterio
from fastapi.testclient import TestClient
from rasterio.transform import array_bounds
from rasterio.warp import transform_bounds

from golgekoridor.analysis.application.geo_crop import crop_bbox
from golgekoridor.api import main


ROOT = Path(__file__).resolve().parents[1]


def test_crop_preserves_exact_display_bounds_and_rejects_invalid_extent():
    report = json.loads((ROOT / 'outputs/cp1/upper_west/report.json').read_text(encoding='utf-8'))
    path = ROOT / 'data/imagery' / (report['source_id'] + '.tif')
    if not path.exists():
        pytest.skip('Licensed private pilot raster is absent')
    bbox = report['bounds_epsg4326_lonlat']
    with rasterio.open(path) as src:
        rgb, valid, transform = crop_bbox(src, bbox)
        with pytest.raises(ValueError, match='outside'):
            crop_bbox(src, (0, 0, 1, 1))
        with pytest.raises(ValueError, match='pixel limit'):
            crop_bbox(src, bbox, max_pixels=100)
    assert rgb.shape[:2] == valid.shape
    assert 0 < valid.sum() <= valid.size
    output_bounds = transform_bounds('EPSG:3857', 'EPSG:4326',
                                     *array_bounds(*valid.shape, transform))
    assert output_bounds == pytest.approx(bbox, abs=1e-8)


def test_api_real_inference_and_nodata_accounting(tmp_path, monkeypatch):
    if not (ROOT / 'data/imagery' / (main.PILOT_ID + '.tif')).exists():
        pytest.skip('Licensed private pilot raster is absent')
    monkeypatch.setattr(main, 'OUTPUT', tmp_path)
    client = TestClient(main.app)
    assert client.get('/').status_code == 200
    assert client.get('/api/health').json()['model_ready']
    assert len(client.get('/api/provinces').json()['features']) == 81
    assert client.get('/api/pilot').json()['source_id'] == main.PILOT_ID
    assert client.post('/api/analyses', json={'bbox':{'west':33,'south':42,'east':32,'north':41}}).status_code == 422
    assert client.post('/api/analyses', json={'bbox':{'west':0,'south':0,'east':1,'north':1}}).status_code == 422
    assert client.post('/api/analyses', json={'source_id':'../secret','bbox':{'west':0,'south':0,'east':1,'north':1}}).status_code == 404

    report = json.loads((ROOT / 'outputs/cp1/upper_west/report.json').read_text(encoding='utf-8'))
    west, south, east, north = report['bounds_epsg4326_lonlat']
    # Smaller interior area keeps the integration test fast and fully covered.
    b = {'west':west+.0003,'south':south+.0003,'east':west+.0008,'north':south+.0008}
    response = client.post('/api/analyses', json={'bbox':b,'source_id':main.PILOT_ID})
    assert response.status_code == 200, response.text
    result = response.json()
    import torch
    assert result['device'] == ('cuda' if torch.cuda.is_available() else 'cpu')
    assert result['crs'] == 'EPSG:3857'
    assert result['valid_pixels'] + result['nodata_pixels'] == result['width'] * result['height']
    assert sum(c['pixels'] for c in result['classes'].values()) == result['valid_pixels']
    assert result['bounds'] == pytest.approx(list(b.values()), abs=1e-8)
    assert client.get(result['overlay_url']).status_code == 200
    assert client.get('/api/analyses/' + result['id'] + '/../../secret').status_code == 404
    with rasterio.open(tmp_path/result['id']/'mask_ids.tif') as src:
        assert str(src.crs) == 'EPSG:3857'
        mask = src.read(1)
        assert src.nodata == 255
        assert np.count_nonzero(mask != 255) == result['valid_pixels']
        assert transform_bounds(src.crs,'EPSG:4326',*src.bounds) == pytest.approx(list(b.values()),abs=1e-8)
