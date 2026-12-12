# Architecture and checkpoints

Reference: Tugrainan/weather-app (README, docs/ARCHITECTURE.md, docs/GIT-HISTORY.md, PR workflow). Adopt feature-first, data/domain/presentation separation, provider interfaces, fake-to-real adapters, UI states, checkpoint branches and tests. Do not copy Android-specific Kotlin, Room, Hilt or Retrofit.

## Target structure
- `golgekoridor/core/`: settings, typed errors, shared geo utilities
- `golgekoridor/analysis/`: model contract, real SegFormer adapter, analyze use case (included)
- `golgekoridor/imagery/`: imagery provider, georeferenced image metadata, licensed local raster adapter; optional authorized remote adapter
- `golgekoridor/roads/`: OSM provider, metric CRS buffers, mask coverage calculation
- `golgekoridor/planning/`: rainwater, species constraints, ranking and budget selection
- `golgekoridor/api/`: FastAPI routes, request/response validation, composition root
- `frontend/`: Leaflet province map, independent satellite map, rectangle selection, state and result layers
- `tests/`: domain/application and integration tests

Dependency direction: presentation -> application -> domain <- data; wire actual adapters at composition root. UI never talks to PyTorch directly. Model instantiated once per server process. For geo raster, preserve CRS and affine transform; don't overlay a screenshot by treating Mercator pixels as linear latitude. Reproject mask with nearest-neighbor for display. For road buffer use metric local CRS. Unknown/background is missing evidence, not treeless ground. Data source, image date, GSD, selection bounds and model revision belong in analysis result. No user-supplied arbitrary tile URL fetching on server.

## EkineraGo ZIP review
`public/map.php`, `public/assets/js/map.js`, `public/assets/css/map.css` use Leaflet 1.9.4, province polygons, Turkish name normalization, plate mapping, hover/click/selection styles, search, API panel states, GeoJSON fallbacks. `public/api/producers-by-province.php` is unrelated. Local `assets/tr-cities-utf8.json` is referenced but not present in ZIP. Use the same interaction pattern; replace producer fetching with `satelliteMap.fitBounds(layer.getBounds())` on a separate map. Include a permitted local province dataset with attribution for resilience. Left map is currently fixed (drag/zoom disabled); enable these only for the right map. Use a request identifier or AbortController to prevent stale results when changing province/selection. Do not copy PHP/MySQL dependencies. Ensure right map `invalidateSize()` after layout changes.

## Checkpoint gates (create real branches only after passing)
| CP | Deliverable | Pass gate |
|---|---|---|
| CP0 | Model preparation and checks | Files, hash, label mapping, dependencies verified; synthetic inference passes |
| CP1 | Actual licensed pilot image | Three to five real images analyzed; tree/road quality manually inspected, mask matches image grid |
| CP2 | Interactive dual map | City selection, zoom, pan, AOI rectangle; permitted imagery crop and correct overlay |
| CP3 | GIS road priorities | OSM walkable roads clipped and buffered in metric CRS; valid-data tree fractions and transparent priority scores |
| CP4 | Sustainability planning | Rainwater runoff scenario, sourced species rules, fixed-budget comparison with no double counting |
| CP5 | Submission | Cold-start test, offline licensed pilot, README, sources, limitations, video and presentation |

Branches: main (stable), develop, feature/ai-model, feature/dual-map, feature/imagery, feature/roads, feature/planning. After each real gate passes, create cpN-bitis branch from develop; no artificial history. Keep UI loading/success/empty/error states, do not pass fake results as real. CI should run pytest and formatting checks; heavyweight inference optional separate job. Do not commit model binaries or unlicensed imagery.

## Implemented pilot API (CP5)

- `GET /api/health`, `/api/pilot`, `/api/pilot/preview.png`, `/api/provinces`: model status and local pilot metadata/assets.
- `POST /api/analyses`: validated WGS84 AOI, known source ID, licensed GeoTIFF crop, locked real SegFormer inference, mask/overlay and report, OSM road analysis. UUID-scoped assets; no arbitrary URL/file fetching.
- `POST /api/analyses/{id}/plans`: validated rainfall/coefficient/count, saved class mask and OSM segment inputs; no repeated model run. Two strategies with explicit assumptions.
- `GET /api/analyses/{id}/{allowlisted asset}`: only generated images, GeoTIFF, GeoJSON and reports.

Frontend is served by FastAPI from local files. It uses request sequence checks to discard stale results. Offline pilot switch removes remote basemap tile layers while retaining local province GeoJSON and licensed orthophoto preview. Outside the pilot there is no validated analysis imagery. This is a synchronous, single-machine demo, not a production multiuser job queue.

Rainwater yield is potential runoff, not captured water; canopy coverage is a shade-need proxy, not a measured shadow or temperature. Native species require site/region evidence and field review; drainage, planting and slope decisions require specialist verification.
