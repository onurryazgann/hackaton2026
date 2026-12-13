import numpy as np
from fastapi.testclient import TestClient
from rasterio.transform import from_bounds

from golgekoridor.analysis.application.worldcover import RegionalDataError, colorize, fetch_worldcover
from golgekoridor.api import main


def test_runtime_identity_is_fixed_at_process_start():
    identity = main.runtime_identity()
    assert identity['runtime_generation'] == 'startup-hash-v2'
    assert identity['backend_sha256'] == main.BACKEND_SHA256_AT_STARTUP


def test_regional_response_separates_coarse_classification_from_pilot(tmp_path, monkeypatch):
    values = np.array([[10, 50, 0], [10, 40, 50]], dtype=np.uint8)
    transform = from_bounds(3630000, 5040000, 3630030, 5040020, 3, 2)
    monkeypatch.setattr(main, 'OUTPUT', tmp_path)
    monkeypatch.setattr(main, 'fetch_worldcover', lambda bbox: (values, transform))

    response = TestClient(main.app).post('/api/regional-analyses', json={
        'west': 32.62, 'south': 41.19, 'east': 32.63, 'north': 41.20,
    })
    assert response.status_code == 200
    data = response.json()
    assert data['mode'] == 'regional_10m'
    assert data['coverage_percent'] == 83.33
    assert data['classes']['Tree']['pixels'] == 2
    assert data['classes']['BuiltUp']['pixels'] == 2
    assert 'Road' not in data['classes']
    assert data['rgb_url'] is None and data['roads_url'] is None
    assert data['greening_priority']['tree_percent'] == 40.0
    assert data['greening_priority']['built_percent'] == 40.0
    assert data['greening_priority']['score'] == 0.0
    assert 'SegFormer çalıştırılmadı' in data['warnings'][0]
    assert (tmp_path / data['id'] / 'mask.png').is_file()


def test_regional_rejects_bad_or_excessive_aoi_before_network():
    for bounds in [(32, 41, 32, 42), (32, -70, 33, -69),
                   (30, 40, 35, 45)]:
        try:
            fetch_worldcover(bounds)
        except RegionalDataError:
            pass
        else:
            raise AssertionError(f'Expected AOI rejection: {bounds}')


def test_unknown_class_is_transparent():
    rgba = colorize(np.array([[10, 0, 50]], dtype=np.uint8))
    assert rgba[0, 0].tolist() == [0, 100, 0, 255]
    assert rgba[0, 1].tolist() == [0, 0, 0, 0]
    assert rgba[0, 2].tolist() == [250, 0, 0, 255]
