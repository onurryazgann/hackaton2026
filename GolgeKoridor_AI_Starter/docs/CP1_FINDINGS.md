# CP1: Real Karabük pilot image checks — 12 December 2026

**Technical gate passed for a rural pilot.** Two CC BY 4.0 UAV GeoTIFFs from Konarı Köyü, Karabük, were sampled into five 512×512 RGB crops at 0.30 m/pixel. Original 0.051–0.057 m pixels were resampled with bilinear interpolation, so no new detail was invented. Each class mask is saved as an EPSG:32636 GeoTIFF with the matching affine transform; transparent PNG overlay and EPSG:4326 lon/lat bounds share the same grid. No-data uses class ID 255, separate from model Background ID 0.

| Crop | Source | Valid | Predicted Tree | Predicted Road | GPU inference after model load |
|---|---|---:|---:|---:|---:|
| upper_west | `635a64355f1fd800066121f3` | >99.99% | 25.8% | 5.8% | 0.22 s |
| upper_east | same | >99.99% | 28.3% | 0.2% | 0.02 s |
| lower_west | same | >99.99% | 41.5% | 2.4% | 0.02 s |
| lower_east | same | >99.99% | 38.7% | 4.0% | 0.02 s |
| second_mosaic | `635a63dc5f1fd800066121f0` | 100% | 29.6% | 3.5% | 0.02 s |

These are **model class fractions of valid sample pixels**, not measured canopy cover or local accuracy. GPU times exclude model loading, raster crop, output writing and the first-request setup. The source date is 17 May 2021; the scene is rural and cannot establish present-day shade need around KBÜ.

## Manual inspection

- On the five side-by-side RGB/overlay/mask images, large tree groups, most visible roofs and main roads align spatially. A short river reach in the second mosaic is classified as Water.
- Narrow paths and some road sections are missed or put in Developed space. Some bright surfaces, small roofs and field/ground boundaries are confused. Rangeland occupies broad pale ground and should not be interpreted as safe planting space.
- The masks are plausible for a visual pilot but not sufficient for automated planting decisions. There are no human pixel labels here, so IoU, precision, recall and Karabük-wide accuracy remain **unknown**. Seasonal and rural-to-urban domain shift remain open.
- The source has true transparent/black exterior. A separate source-edge probe (.20,.20) had about 61% valid pixels; the test checks that the other 39% is excluded from the class denominator. The five selected crops have nearly full coverage.

## Reproducibility and grid checks

`scripts/run_cp1.py --device cuda` loads the pinned SegFormer only once, validates the source's metric CRS and raster orientation, resamples source imagery to 0.30 m, tracks valid data, runs the real checkpoint, writes `mask_ids.tif` and per-crop reports. `pytest -q`: 8 passed. Every output class count equals valid pixels; mask NoData matches the report; EPSG:4326 bounds computed from the saved GeoTIFF agree with JSON to 1e-8 degrees. The contact sheet is `outputs/cp1/contact_sheet.jpg`.

CP2 needs a legal imagery provider for a **city-center or campus** demonstration, or must offer the rural pilot explicitly as a limited offline sample. The existing two mosaics do not establish coverage of all Karabük or 81 provinces.
