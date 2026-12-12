"""Regional 10 m land-cover summary from ESA WorldCover 2021 categorical data.

This is a published remote-sensing classification, not an inference by our
high-resolution SegFormer. The Planetary Computer crops the original map COG.
"""

import io
import math

import httpx
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.io import MemoryFile
from rasterio.transform import from_bounds
from rasterio.warp import reproject, transform_bounds

STAC = 'https://planetarycomputer.microsoft.com/api/stac/v1/collections/esa-worldcover/items'
DATA = 'https://planetarycomputer.microsoft.com/api/data/v1/collections/esa-worldcover/items'
COLORS = {
    10: (0, 100, 0), 20: (255, 187, 34), 30: (255, 255, 76),
    40: (240, 150, 255), 50: (250, 0, 0), 60: (180, 180, 180),
    70: (240, 240, 240), 80: (0, 100, 200), 90: (0, 150, 160),
    95: (0, 207, 117), 100: (250, 230, 160),
}
NAMES = {
    10: 'Ağaç örtüsü', 20: 'Çalılık', 30: 'Otlak', 40: 'Tarım',
    50: 'Yapılaşmış', 60: 'Çıplak zemin', 70: 'Kar/buz', 80: 'Su',
    90: 'Sulak alan', 95: 'Mangrov', 100: 'Yosun/liken',
}


class RegionalDataError(ValueError):
    pass


def fetch_worldcover(bbox, client=None):
    """Return categorical EPSG:3857 pixels, transform and coverage.

    Remote hosts and dataset IDs are fixed; caller coordinates are validated
    and do not become arbitrary URLs. Up to four adjacent source tiles merge.
    """
    west, south, east, north = bbox
    if not all(math.isfinite(v) for v in bbox) or not (-180 <= west < east <= 180 and -60 < south < north < 84):
        raise RegionalDataError('Geçerli bir kara bölgesi seçin (60°G–84°K).')
    projected = transform_bounds('EPSG:4326', 'EPSG:3857', *bbox)
    scale = 10 / math.cos(math.radians((south + north) / 2))
    width = math.ceil((projected[2] - projected[0]) / scale)
    height = math.ceil((projected[3] - projected[1]) / scale)
    if width < 2 or height < 2:
        raise RegionalDataError('Bölgesel analiz için alanı biraz büyütün (en az yaklaşık 20 m).')
    if width > 2048 or height > 2048 or width * height > 1_048_576:
        raise RegionalDataError('10 m bölgesel analiz için alan çok büyük; daha küçük bir alan seçin.')
    transform = from_bounds(*projected, width=width, height=height)
    result = np.zeros((height, width), dtype=np.uint8)

    owned = client is None
    if owned:
        client = httpx.Client(timeout=25, follow_redirects=False)
    try:
        response = client.get(STAC, params={'bbox': ','.join(str(x) for x in bbox), 'limit': 20})
        response.raise_for_status()
        features = [f for f in response.json().get('features', [])
                    if f.get('id', '').startswith('ESA_WorldCover_10m_2021_v200_')]
        if not features:
            raise RegionalDataError('Bu alan için ESA WorldCover 2021 verisi bulunamadı.')
        if len(features) > 4:
            raise RegionalDataError('Alan çok fazla veri döşemesine yayılıyor; küçültün.')
        for feature in features:
            item_id = feature['id']
            # Reject unexpected STAC identifiers before placing one in a URL.
            if not item_id.removeprefix('ESA_WorldCover_10m_2021_v200_').isalnum():
                raise RegionalDataError('Kaynak döşeme kimliği geçersiz.')
            url = f'{DATA}/{item_id}/crop/{west},{south},{east},{north}.tif'
            crop = client.get(url, params={'assets': 'map'})
            crop.raise_for_status()
            if len(crop.content) > 8_000_000 or not crop.content.startswith((b'II*\x00', b'MM\x00*')):
                raise RegionalDataError('Kaynak geçerli bir küçük GeoTIFF döndürmedi.')
            with MemoryFile(crop.content) as memory, memory.open() as src:
                # Planetary Computer returns a classification band plus alpha.
                if src.count < 1 or src.crs is None:
                    raise RegionalDataError('Kaynak sınıf rasterı doğrulanamadı.')
                tile = np.zeros_like(result)
                reproject(rasterio.band(src, 1), tile,
                          src_transform=src.transform, src_crs=src.crs,
                          dst_transform=transform, dst_crs='EPSG:3857',
                          src_nodata=0, dst_nodata=0, resampling=Resampling.nearest)
                result[(result == 0) & (tile != 0)] = tile[(result == 0) & (tile != 0)]
    except httpx.HTTPError as exc:
        raise RegionalDataError('Açık bölgesel veri servisine erişilemedi; bağlantıyı kontrol edip tekrar deneyin.') from exc
    finally:
        if owned:
            client.close()
    if not np.isin(result, list(COLORS)).mean() >= .25:
        raise RegionalDataError('Seçilen alanda yeterli geçerli kara örtüsü verisi yok.')
    return result, transform


def colorize(values):
    rgba = np.zeros((*values.shape, 4), dtype=np.uint8)
    for code, rgb in COLORS.items():
        rgba[values == code] = (*rgb, 255)
    return rgba
