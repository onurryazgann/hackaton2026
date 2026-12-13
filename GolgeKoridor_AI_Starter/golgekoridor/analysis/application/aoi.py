"""Validated GeoJSON AOI shared by both analysis modes and downstream models."""

import math

import numpy as np
from pyproj import Transformer
from rasterio.features import geometry_mask
from shapely import transform as shapely_transform
from shapely.geometry import Polygon, mapping, shape


def parse_polygon(geojson):
    if geojson is None:
        return None
    if not isinstance(geojson, dict) or geojson.get('type') != 'Polygon':
        raise ValueError('AOI must be a GeoJSON Polygon')
    coordinates = geojson.get('coordinates')
    if not isinstance(coordinates, list) or len(coordinates) != 1:
        raise ValueError('AOI must have one exterior ring without holes')
    ring = coordinates[0]
    if not isinstance(ring, list) or not 4 <= len(ring) <= 501 or ring[0] != ring[-1]:
        raise ValueError('AOI ring must be closed with 3 to 500 vertices')
    if any(not isinstance(p, list) or len(p) != 2 or
           any(not isinstance(v, (int, float)) or not math.isfinite(v) for v in p) or
           not (-180 <= p[0] <= 180 and -85 <= p[1] <= 85) for p in ring):
        raise ValueError('AOI coordinates must be finite longitude/latitude pairs')
    polygon = shape(geojson)
    if not isinstance(polygon, Polygon) or not polygon.is_valid or polygon.is_empty:
        raise ValueError('AOI polygon is invalid or self-intersecting')
    projected = shapely_transform(polygon, Transformer.from_crs('EPSG:4326', 'EPSG:3857', always_xy=True).transform,
                                  interleaved=False)
    if projected.area < 1 or projected.area > 500_000_000:
        raise ValueError('AOI area is too small or too large')
    return polygon


def selection_mask(polygon, transform, shape):
    if polygon is None:
        return np.ones(shape, dtype=bool)
    projected = shapely_transform(polygon, Transformer.from_crs('EPSG:4326', 'EPSG:3857', always_xy=True).transform,
                                  interleaved=False)
    inside = geometry_mask([mapping(projected)], out_shape=shape,
                           transform=transform, invert=True)
    if not inside.any():
        raise ValueError('AOI does not contain any raster pixel; choose a larger area')
    return inside


def matching_bbox(polygon, bbox, tolerance=1e-6):
    if polygon is None:
        return
    if any(abs(a-b) > tolerance for a, b in zip(polygon.bounds, bbox)):
        raise ValueError('AOI polygon bounds do not match bbox')
