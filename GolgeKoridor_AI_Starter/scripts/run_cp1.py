"""Five reproducible samples from two licensed Konarı Köyü UAV orthomosaics."""

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import rasterio
from PIL import Image
from rasterio.transform import array_bounds
from rasterio.warp import transform_bounds

from golgekoridor.analysis.application.geotiff import sample_rgb, valid_histogram
from golgekoridor.analysis.data.segformer import SegFormerAdapter
from golgekoridor.analysis.domain.labels import LABELS, PALETTE
from golgekoridor.analysis.domain.model_spec import REVISION

CASES = [
    ('635a64355f1fd800066121f3', .34, .38, 'upper_west'),
    ('635a64355f1fd800066121f3', .68, .38, 'upper_east'),
    ('635a64355f1fd800066121f3', .34, .68, 'lower_west'),
    ('635a64355f1fd800066121f3', .68, .68, 'lower_east'),
    ('635a63dc5f1fd800066121f0', .51, .50, 'second_mosaic'),
]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--source-dir', type=Path, default=ROOT / 'data' / 'imagery')
    p.add_argument('--out', type=Path, default=ROOT / 'outputs' / 'cp1')
    p.add_argument('--device', choices=('auto', 'cpu', 'cuda'), default='auto')
    args = p.parse_args()
    catalog = json.loads((ROOT / 'data' / 'karabuk_oam_stac_search.json').read_text(encoding='utf-8-sig'))
    items = {item['id']: item for item in catalog['features']}
    model = SegFormerAdapter(device=args.device)
    args.out.mkdir(parents=True, exist_ok=True)
    reports = []
    for source_id, fx, fy, name in CASES:
        item = items[source_id]
        with rasterio.open(args.source_dir / f'{source_id}.tif') as src:
            rgb, valid, transform = sample_rgb(src, fx, fy)
            if valid.mean() < .50:
                raise ValueError(f'{name}: valid coverage below 50%; choose another crop')
            image = Image.fromarray(rgb)
            started = time.perf_counter()
            prediction = model.predict(image)
            elapsed = time.perf_counter() - started
            counts = valid_histogram(prediction, valid)
            mask = prediction.copy()
            mask[~valid] = 255
            tile = args.out / name
            tile.mkdir(parents=True, exist_ok=True)
            image.save(tile / 'rgb.png')
            Image.fromarray(mask).save(tile / 'mask_ids.png')
            colors = PALETTE[prediction]
            rgba = np.dstack((colors, np.where(valid, 255, 0).astype(np.uint8)))
            Image.fromarray(rgba).save(tile / 'mask_color.png')
            overlay = np.round(.55 * rgb + .45 * colors).astype(np.uint8)
            Image.fromarray(np.dstack((overlay, np.where(valid, 255, 0).astype(np.uint8)))).save(tile / 'overlay.png')
            profile = src.profile.copy()
            profile.update(driver='GTiff', width=512, height=512, count=1, dtype='uint8', nodata=255,
                           transform=transform, compress='deflate', photometric='MINISBLACK')
            with rasterio.open(tile / 'mask_ids.tif', 'w', **profile) as dst:
                dst.write(mask, 1)
            bounds = array_bounds(512, 512, transform)
            bounds_4326 = transform_bounds(src.crs, 'EPSG:4326', *bounds)
            valid_count = int(valid.sum())
            report = {
                'name': name, 'source_id': source_id, 'source_title': item['properties']['title'],
                'source_url': item['assets']['visual']['href'], 'source_license': item['properties']['license'],
                'source_providers': item['properties']['providers'], 'image_start': item['properties']['start_datetime'],
                'model_revision': REVISION,
                'device': str(model.device), 'source_crs': str(src.crs), 'output_crs': str(src.crs),
                'transform': tuple(transform)[:6], 'bounds_source_crs': bounds,
                'bounds_epsg4326_lonlat': bounds_4326, 'output_gsd_m': (abs(transform.a), abs(transform.e)),
                'width': 512, 'height': 512, 'valid_pixels': valid_count,
                'nodata_pixels': int((~valid).sum()), 'valid_fraction': round(valid.mean().item(), 5),
                'classes': {LABELS[i]: {'pixels': int(c), 'percent_of_valid': round(100*int(c)/valid_count, 3)} for i,c in enumerate(counts)},
                'inference_seconds_excluding_load': round(elapsed, 3),
                'accuracy_validated': False,
                'warnings': ['Rural Karabük pilot, not KBÜ/urban-center evidence',
                             'All-zero source exterior excluded as NoData; exact-black interior could be excluded',
                             '0.05 m source resampled to 0.30 m; class confidence is not calibrated'],
            }
            (tile / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
            reports.append(report)
            print(f'{name}: {valid.mean():.1%} valid, Tree {report["classes"]["Tree"]["percent_of_valid"]:.1f}%, '
                  f'Road {report["classes"]["Road"]["percent_of_valid"]:.1f}%, {elapsed:.2f}s')
    (args.out / 'summary.json').write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
