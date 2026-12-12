from pathlib import Path

import numpy as np
import pytest
import rasterio

from golgekoridor.analysis.application.geotiff import sample_rgb, valid_histogram


def test_real_orthomosaic_exterior_excluded_from_class_denominator():
    source = Path(__file__).resolve().parents[1] / 'data' / 'imagery' / '635a64355f1fd800066121f3.tif'
    if not source.exists():
        pytest.skip('Licensed private pilot imagery is not in this source checkout')
    with rasterio.open(source) as src:
        rgb, valid, transform = sample_rgb(src, .2, .2)
        assert str(src.crs) == 'EPSG:32636'
    assert .5 < valid.mean() < .8  # A true source-edge crop, with black exterior.
    assert transform.a == pytest.approx(.3)
    known_mask = np.full(valid.shape, 5, dtype=np.uint8)
    counts = valid_histogram(known_mask, valid)
    assert counts[5] == int(valid.sum())
    assert counts.sum() < 512 * 512
