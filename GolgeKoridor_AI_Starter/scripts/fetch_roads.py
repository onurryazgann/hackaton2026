"""Fetch one small, fixed OSM API map extract for the licensed Konarı pilot."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import httpx


ROOT = Path(__file__).resolve().parents[1]
BBOX = (32.775, 41.229, 32.783, 41.236)
URL = 'https://api.openstreetmap.org/api/0.6/map'
TARGET = ROOT / 'data/roads/konari_osm.xml'


def main():
    response = httpx.get(URL, params={'bbox': ','.join(map(str, BBOX))},
                         timeout=30, headers={'User-Agent': 'GolgeKoridor-hackathon-pilot/0.3 (OSM road analysis)'})
    response.raise_for_status()
    if not response.content.startswith(b'<?xml') or b'<osm ' not in response.content[:500]:
        raise ValueError('OSM XML response is invalid')
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(response.content)
    metadata = {'provider': 'OpenStreetMap API v0.6', 'url': str(response.url),
                'bbox_lonlat': BBOX, 'retrieved_at_utc': datetime.now(timezone.utc).isoformat(),
                'sha256': hashlib.sha256(response.content).hexdigest(), 'license': 'ODbL 1.0',
                'attribution': '© OpenStreetMap contributors', 'bytes': len(response.content)}
    (TARGET.parent / 'konari_metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(json.dumps(metadata, indent=2))


if __name__ == '__main__':
    main()
