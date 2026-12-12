"""Google map display must remain optional and separate from the analysis input."""

from fastapi.testclient import TestClient

from golgekoridor.api.main import app


def test_google_map_config_without_key(monkeypatch):
    monkeypatch.delenv('GOOGLE_MAPS_API_KEY', raising=False)
    client = TestClient(app)
    assert client.get('/api/google-map-config').json() == {'enabled': False, 'api_key': ''}
    assert client.get('/assets/google_map.js').status_code == 200
    assert 'googleSatellite' in client.get('/').text


def test_google_map_config_with_key(monkeypatch):
    monkeypatch.setenv('GOOGLE_MAPS_API_KEY', 'example-browser-key')
    response = TestClient(app).get('/api/google-map-config')
    assert response.json() == {'enabled': True, 'api_key': 'example-browser-key'}
    assert response.headers['content-type'].startswith('application/json')
