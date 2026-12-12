"""Crop licensed GeoTIFF to a display-aligned Web Mercator raster grid."""

import math

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import from_bounds
from rasterio.warp import reproject, transform_bounds

MAX_PIXELS = 4_194_304


def crop_bbox(src, bbox, target_ground_gsd_m=.30, max_pixels=MAX_PIXELS):
    west, south, east, north = bbox
    if src.crs is None or src.count < 3 or not src.crs.is_projected:
        raise ValueError('A projected georeferenced RGB raster is required')
    if not (-180 <= west < east <= 180 and -85 < south < north <= 85):
        raise ValueError('Invalid longitude/latitude bbox')
    source_bounds = transform_bounds(src.crs, 'EPSG:4326', *src.bounds)
    if west < source_bounds[0] or south < source_bounds[1] or east > source_bounds[2] or north > source_bounds[3]:
        raise ValueError('Selected area is outside the licensed pilot raster')
    bounds_3857 = transform_bounds('EPSG:4326', 'EPSG:3857', west, south, east, north)
    scale = target_ground_gsd_m / math.cos(math.radians((south+north)/2))
    width = math.ceil((bounds_3857[2]-bounds_3857[0])/scale)
    height = math.ceil((bounds_3857[3]-bounds_3857[1])/scale)
    if width < 32 or height < 32:
        raise ValueError('Selected area is too small; choose at least about 10 m in each direction')
    if width*height > max_pixels:
        raise ValueError('Selected area exceeds the 4,194,304-pixel limit')
    transform = from_bounds(*bounds_3857, width=width, height=height)
    rgb = np.zeros((3,height,width),dtype=np.uint8)
    for channel in range(3):
        reproject(source=rasterio.band(src,channel+1), destination=rgb[channel],
                  src_transform=src.transform, src_crs=src.crs,
                  dst_transform=transform, dst_crs='EPSG:3857',
                  src_nodata=src.nodata, dst_nodata=0, resampling=Resampling.bilinear)
    valid = np.zeros((height,width),dtype=np.uint8)
    reproject(source=src.dataset_mask(), destination=valid, src_transform=src.transform,
              src_crs=src.crs, dst_transform=transform, dst_crs='EPSG:3857',
              src_nodata=0, dst_nodata=0, resampling=Resampling.nearest)
    image = np.moveaxis(rgb,0,-1)
    valid = (valid != 0) & np.any(image != 0,axis=2)
    image[~valid] = 0
    return image, valid, transform
