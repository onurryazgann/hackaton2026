import numpy as np
import pytest
import rasterio
from affine import Affine
from rasterio.io import MemoryFile

from golgekoridor.analysis.application.geotiff import sample_rgb, valid_histogram


def test_georeferenced_sampling_retains_metric_grid_and_excludes_black_nodata():
    pixels = np.full((3, 10, 10), 80, dtype=np.uint8)
    pixels[:, :2, :] = 0
    with MemoryFile() as mem:
        with mem.open(driver='GTiff', width=10, height=10, count=3, dtype='uint8',
                      crs='EPSG:32636', transform=Affine(1, 0, 500000, 0, -1, 4500000)) as dst:
            dst.write(pixels)
        with mem.open() as src:
            rgb, valid, transform = sample_rgb(src, .5, .5, output_size=10, target_gsd_m=1)
    assert rgb.shape == (10, 10, 3)
    assert transform == Affine(1, 0, 500000, 0, -1, 4500000)
    assert valid.sum() == 80
    mask = np.full((10, 10), 5, dtype=np.uint8)
    assert valid_histogram(mask, valid)[5] == 80


def test_invalid_size_and_invalid_class_rejected():
    with pytest.raises(ValueError):
        valid_histogram(np.full((2, 2), 9, dtype=np.uint8), np.ones((2, 2), dtype=bool))
    with pytest.raises(ValueError):
        valid_histogram(np.zeros((2, 2), dtype=np.uint8), np.ones((1, 2), dtype=bool))
