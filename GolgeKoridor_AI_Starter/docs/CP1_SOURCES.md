# CP1 source provenance

Checked 12 December 2026. The pilot is **Konarı Köyü, Karabük**, not the Karabük city center or KBÜ campus. Two overlapping UAV orthomosaics are from 17 May 2021; source pixel sizes are about 0.051 m and 0.057 m. Output samples use 0.30 m pixels to approach the model's training scale. No temperature, air-quality, pedestrian count or planting-permission information is contained in these images.

| OAM STAC item | Source | Date | GSD | Rights |
|---|---|---|---:|---|
| `635a64355f1fd800066121f3` | [GeoTIFF](https://oin-hotosm-prod.s3.amazonaws.com/635a64105f1fd800066121f1/0/635a64105f1fd800066121f2.tif) | 2021-05-17 | 0.0565 m | CC BY 4.0, OAM metadata |
| `635a63dc5f1fd800066121f0` | [GeoTIFF](https://oin-hotosm-prod.s3.amazonaws.com/635a638a5f1fd800066121ee/0/635a638a5f1fd800066121ef.tif) | 2021-05-17 | 0.0508 m | CC BY 4.0, OAM metadata |

Source records were obtained from [OAM STAC search](https://api.imagery.hotosm.org/stac/search?collections=openaerialmap&bbox=32.50,41.10,32.80,41.30&limit=10). Provider field is WebODM; its contributor description contains a damaged character in the API response. Attribution: OpenAerialMap / Open Imagery Network contributor via WebODM. [OAM legal terms](https://openaerialmap.org/legal/) describe CC BY 4.0 imagery terms. The original STAC response is in `data/karabuk_oam_stac_search.json`.

Both files are EPSG:32636 GeoTIFFs with internal valid-data masks. The source license and model repository's MIT metadata are separate. Raster copies and outputs are excluded from Git; any public demo must retain imagery attribution and the site-specific limitations.
