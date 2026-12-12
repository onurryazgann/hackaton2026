import json
from pathlib import Path

import numpy as np
import pytest
import rasterio
from PIL import Image
from rasterio.warp import transform_bounds


def test_five_real_outputs_have_matching_grid_and_histogram():
    root = Path(__file__).resolve().parents[1] / 'outputs' / 'cp1'
    reports = sorted(root.glob('*/report.json'))
    if not reports:
        pytest.skip('CP1 real inference outputs have not been generated')
    assert len(reports) == 5
    for report_file in reports:
        report = json.loads(report_file.read_text(encoding='utf-8'))
        with rasterio.open(report_file.parent / 'mask_ids.tif') as src:
            ids = src.read(1)
            assert src.crs.to_epsg() == 32636
            assert src.nodata == 255
            assert src.res == pytest.approx((.3, .3), abs=1e-9)
            assert transform_bounds(src.crs, 'EPSG:4326', *src.bounds) == pytest.approx(report['bounds_epsg4326_lonlat'], abs=1e-8)
        with Image.open(report_file.parent / 'rgb.png') as im:
            assert im.size == (512, 512)
        with Image.open(report_file.parent / 'overlay.png') as im:
            assert im.size == (512, 512)
        assert np.count_nonzero(ids != 255) == report['valid_pixels']
        assert int(np.count_nonzero(ids == 255)) == report['nodata_pixels']
        assert sum(value['pixels'] for value in report['classes'].values()) == report['valid_pixels']
        assert report['source_license'] == 'CC-BY-4.0'
        assert report['accuracy_validated'] is False
