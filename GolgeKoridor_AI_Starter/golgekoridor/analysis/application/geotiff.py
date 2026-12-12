"""Georeferenced RGB sampling with explicit valid/NoData pixels."""

import numpy as np
from affine import Affine
from rasterio.enums import Resampling
from rasterio.windows import Window


def sample_rgb(src, center_x_fraction, center_y_fraction, output_size=512, target_gsd_m=0.30):
    if src.crs is None or not src.crs.is_projected or src.count < 3:
        raise ValueError('Expected georeferenced projected RGB GeoTIFF')
    if src.transform.b or src.transform.d or src.transform.a <= 0 or src.transform.e >= 0:
        raise ValueError('Only north-up, positive-resolution rasters are supported')
    source_span_x = output_size * target_gsd_m / src.transform.a
    source_span_y = output_size * target_gsd_m / abs(src.transform.e)
    if source_span_x > src.width or source_span_y > src.height:
        raise ValueError('Source raster is smaller than the requested native-scale crop')
    x = center_x_fraction * src.width - source_span_x / 2
    y = center_y_fraction * src.height - source_span_y / 2
    if x < 0 or y < 0 or x + source_span_x > src.width or y + source_span_y > src.height:
        raise ValueError('Requested crop leaves the source raster')
    window = Window(x, y, source_span_x, source_span_y)
    bands = src.read((1, 2, 3), window=window, out_shape=(3, output_size, output_size), resampling=Resampling.bilinear)
    rgb = np.moveaxis(bands, 0, -1)
    source_valid = src.dataset_mask(window=window, out_shape=(output_size, output_size), resampling=Resampling.nearest) != 0
    # These OAM UAV COGs have all-zero exterior without a declared NoData value.
    # This exact-black heuristic is source-specific and could exclude truly black pixels.
    valid = source_valid & np.any(rgb != 0, axis=2)
    transform = src.window_transform(window) @ Affine.scale(source_span_x / output_size, source_span_y / output_size)
    return rgb, valid, transform


def valid_histogram(mask, valid):
    if mask.shape != valid.shape or mask.ndim != 2 or mask.min() < 0 or mask.max() > 8:
        raise ValueError('Model mask and source valid mask are incompatible')
    counts = np.bincount(mask[valid].ravel(), minlength=9)
    if int(counts.sum()) != int(valid.sum()):
        raise AssertionError('Valid class totals disagree with source coverage')
    return counts
