"""Conditional planting scenarios from a class raster and mapped road axes.

Every proposed point is a map-screening candidate, never a planting approval.
"""

import numpy as np
from pyproj import Transformer
from rasterio.features import geometry_mask
from rasterio.transform import rowcol
from shapely.geometry import Point, shape, mapping
from shapely import transform as shapely_transform
from shapely.ops import unary_union


OPEN_CLASSES = {1, 2}  # bare ground/rangeland predictions; no ownership inference
PAVED_CLASSES = {3, 4, 8}  # developed/road/building proxy, not drainage delineation
CROWN_RADIUS_M = 5.0  # illustrative assumption for both strategies and all species
CATCHMENT_RADIUS_M = 25.0  # illustrative radius, not a mapped drainage basin


def scenario_litres(rainfall_mm, unique_paved_area_m2, runoff_coefficient):
    """1 mm over 1 m² is one litre; potential requires physical routing."""
    return rainfall_mm * unique_paved_area_m2 * runoff_coefficient


def _raster_area(geometry, mask, affine, metric_to_web):
    footprint = shapely_transform(geometry, metric_to_web, interleaved=False)
    return geometry_mask([mapping(footprint)], out_shape=mask.shape,
                         transform=affine, invert=True)


def build_candidates(mask, affine, roads, bounds, max_candidates=60, aoi_geometry=None):
    """Find illustrative open-looking points near assessable OSM road segments."""
    to_metric = Transformer.from_crs('EPSG:4326', 'EPSG:32636', always_xy=True).transform
    to_web = Transformer.from_crs('EPSG:32636', 'EPSG:3857', always_xy=True).transform
    to_lonlat = Transformer.from_crs('EPSG:32636', 'EPSG:4326', always_xy=True).transform
    aoi_metric = (shapely_transform(aoi_geometry, to_metric, interleaved=False)
                  if aoi_geometry is not None else None)
    center_lat = (bounds[1] + bounds[3]) / 2
    # Web Mercator pixel areas shrink by cos(latitude)^2 on the ground.
    pixel_m2 = abs(affine.a * affine.e) * np.cos(np.deg2rad(center_lat)) ** 2
    result = []
    features = sorted(roads.get('features', []),
                      key=lambda f: -(f['properties'].get('priority_score') or 0))
    for f in features:
        props = f['properties']
        if props.get('priority_score') is None:
            continue
        line = shapely_transform(shape(f['geometry']), to_metric, interleaved=False)
        for fraction in (.25, .5, .75):
            middle = line.interpolate(line.length * fraction)
            before = line.interpolate(max(0, line.length * fraction - 2))
            after = line.interpolate(min(line.length, line.length * fraction + 2))
            dx, dy = after.x - before.x, after.y - before.y
            distance = np.hypot(dx, dy)
            if distance < .01:
                continue
            for side in (-1, 1):
                for offset in (7, 11, 15):
                    point = Point(middle.x + side * -dy / distance * offset,
                                  middle.y + side * dx / distance * offset)
                    wx, wy = to_web(point.x, point.y)
                    if aoi_metric is not None and not aoi_metric.covers(point):
                        continue
                    r, c = rowcol(affine, wx, wy)
                    if not (0 <= r < mask.shape[0] and 0 <= c < mask.shape[1]):
                        continue
                    if int(mask[r, c]) not in OPEN_CLASSES:
                        continue
                    crown = point.buffer(CROWN_RADIUS_M, quad_segs=12)
                    if aoi_metric is not None:
                        crown = crown.intersection(aoi_metric)
                    covered = _raster_area(crown, mask, affine, to_web)
                    if covered.sum() == 0 or np.isin(mask[covered], list(OPEN_CLASSES)).mean() < .55:
                        continue
                    catchment = point.buffer(CATCHMENT_RADIUS_M, quad_segs=16)
                    if aoi_metric is not None:
                        catchment = catchment.intersection(aoi_metric)
                    pixels = _raster_area(catchment, mask, affine, to_web) & np.isin(mask, list(PAVED_CLASSES))
                    # Road axis proximity only; there is no measured footpath, permission, slope, or drainage.
                    corridor = crown.intersection(line.buffer(10))
                    result.append({'id':f"{props['segment_id']}:{fraction}:{side}:{offset}",
                                   'point':point, 'crown':crown, 'paved_pixels':pixels,
                                   'pixel_m2':float(pixel_m2), 'corridor':corridor,
                                   'segment_id':props['segment_id'],
                                   'priority':props['priority_score'],
                                   'gap':props.get('corridor_gain_proxy') or 0,
                                   'lonlat':to_lonlat(point.x, point.y),
                                   'paved_area_m2':float(pixels.sum() * pixel_m2)})
                    break
                if len(result) >= max_candidates:
                    return result
    return result


def _choose(candidates, count, rainfall_mm, coefficient, balanced, species):
    selected, union_crown = [], None
    allocated_paved = np.zeros_like(candidates[0]['paved_pixels']) if candidates else None
    for _ in range(min(count, len(candidates))):
        best = None
        best_score = -1.
        for candidate in candidates:
            if candidate['id'] in {x['id'] for x in selected}:
                continue
            if any(candidate['point'].distance(x['point']) < 10 for x in selected):
                continue
            marginal_crown = candidate['crown'] if union_crown is None else candidate['crown'].difference(union_crown)
            added_road = marginal_crown.intersection(candidate['corridor']).area
            new_paved = candidate['paved_pixels'] & ~allocated_paved
            added_paved_m2 = float(new_paved.sum() * candidate['pixel_m2'])
            shade = (added_road / (np.pi * CROWN_RADIUS_M ** 2)) * candidate['priority'] / 100
            water = min(added_paved_m2 / (np.pi * CATCHMENT_RADIUS_M ** 2), 1)
            gap = candidate['gap'] / 100
            # Prototype priorities, not calibrated health/ecological impact scores.
            water_active = rainfall_mm > 0 and coefficient > 0
            score = shade if not balanced else (.5 * shade + (.35 * water if water_active else 0) +
                                                (.15 if water_active else .5) * gap)
            if score > best_score:
                best, best_score = candidate, score
        if best is None:
            break
        union_crown = best['crown'] if union_crown is None else union_crown.union(best['crown'])
        allocated_paved |= best['paved_pixels']
        selected.append(best)
    # Union of all candidate crown-to-road intersections avoids overlap across road areas.
    unique_road = unary_union([c['corridor'] for c in selected]).area if selected else 0
    paved_area = float(allocated_paved.sum() * candidates[0]['pixel_m2']) if selected else 0
    points = []
    for i, c in enumerate(selected):
        points.append({'id':c['id'], 'segment_id':c['segment_id'],
                       'coordinates':list(c['lonlat']), 'species_alternative':species[i % len(species)]['scientific_name'],
                       'scenario_crown_radius_m':CROWN_RADIUS_M,
                       'field_review_required':True})
    return {'selected_count':len(points), 'candidate_ids':[p['id'] for p in points],
            'points':points, 'unique_crown_area_m2':round(union_crown.area, 1) if selected else 0,
            'unique_road_corridor_crown_m2':round(unique_road, 1),
            'unique_paved_proxy_catchment_m2':round(paved_area, 1),
            'potential_runoff_litres':round(scenario_litres(rainfall_mm, paved_area, coefficient), 1),
            'potential_runoff_m3':round(scenario_litres(rainfall_mm, paved_area, coefficient) / 1000, 3)}


def create_plans(mask, affine, bounds, roads, species, rainfall_mm=20., runoff_coefficient=.8,
                 intervention_count=3, aoi_geometry=None):
    if not (0 <= rainfall_mm <= 200 and 0 <= runoff_coefficient <= 1 and 1 <= intervention_count <= 10):
        raise ValueError('Scenario inputs outside allowed range')
    candidates = build_candidates(mask, affine, roads, bounds, aoi_geometry=aoi_geometry)
    plans = {'maximum_shade':_choose(candidates, intervention_count, rainfall_mm, runoff_coefficient, False, species),
             'balanced_sustainability':_choose(candidates, intervention_count, rainfall_mm, runoff_coefficient, True, species)}
    return {'status':'success' if candidates else 'no_candidates', 'candidate_count':len(candidates),
            'inputs':{'rainfall_mm':rainfall_mm, 'runoff_coefficient':runoff_coefficient,
                      'intervention_count':intervention_count},
            'plans':plans, 'species_alternatives':species,
            'assumptions':{'crown_radius_m':CROWN_RADIUS_M,'catchment_radius_m':CATCHMENT_RADIUS_M,
                           'eligible_pixel_classes':'Bareland/Rangeland predicted; no site clearance',
                           'paved_proxy_classes':'Developed space/Road/Building predicted',
                           'rainwater_formula':'rainfall_mm × unique paved proxy area_m2 × runoff coefficient = potential litres',
                           'runoff_condition':'Only if slope, drainage and a designed inlet can route water to an approved tree pit; no storage or capture efficiency measured',
                           'score_max_shade':'marginal road-corridor crown fraction × segment priority / 100',
                           'score_balanced':'0.50 shade + 0.35 paved-area proxy + 0.15 corridor proxy; when rainfall or runoff coefficient is 0, 0.50 shade + 0.50 corridor',
                           'weights_calibrated':False,'species_crown_size_sourced':False,
                           'uncertainties':['model classification unvalidated locally','2021 rural imagery','OSM centerline not sidewalk',
                                            'parcel ownership/permissions unknown','soil volume and utilities unknown',
                                            'rainfall and runoff coefficient entered by user; no hydrological network',
                                            'species suitability and exact local distribution unverified']}}
