# Provenance

Every published file can be traced to (1) a pinned upstream input with its SHA-256, (2) the licence page it was
checked against, with the retrieval date, and (3) the code that produced it.

- Pinned inputs: [`manifests/sources.json`](../manifests/sources.json)
- Dataset records (provider, URLs, licence, version, dates, digests, history, attribution, redistribution,
  pipeline, derivative-database status): [`manifests/datasets.json`](../manifests/datasets.json)
- Licence checks: [`provenance/licence-checks.json`](../provenance/licence-checks.json)
- Build record of the admin-1 layers (input digest, parameters, library versions, output digests):
  [`provenance/natural-earth-admin1.build.json`](../provenance/natural-earth-admin1.build.json)
- geoBoundaries files behind the blocked coastline candidate, with each file's declared licence and our verdict:
  [`provenance/geoboundaries-gbopen-files.json`](../provenance/geoboundaries-gbopen-files.json)
- Committed-file digests: [`checksums/SHA256SUMS`](../checksums/SHA256SUMS)

## Per dataset

<!-- BEGIN GENERATED: provenance -->
| Dataset | Source URL | Licence URL | Download date | SHA-256 (committed files) | Derivative-database status | Reproducible |
|---|---|---|---|---|---|---|
| `natural-earth-admin1-simplified` | https://github.com/nvkelso/natural-earth-vector/tree/v5.1.2/geojson | https://www.naturalearthdata.com/about/terms-of-use/ | 2026-12-13 | `74179c140bf1a627…` admin1-simplified.geojson | not-applicable | full |
| `natural-earth-admin1-adjacency` | https://github.com/nvkelso/natural-earth-vector/tree/v5.1.2/geojson | https://www.naturalearthdata.com/about/terms-of-use/ | 2026-12-13 | `9535238dbfc08390…` admin1-adjacency.csv | not-applicable | full |
| `grid-mercator-v1` | – | https://creativecommons.org/publicdomain/zero/1.0/ | – | `87cbeefdbbbc6b9b…` grid-mercator-v1.json | not-applicable | full |
| `terrain-natural-earth-1-hr` | https://naciscdn.org/naturalearth/10m/raster/NE1_HR_LC_SR_W_DR.zip | https://www.naturalearthdata.com/about/terms-of-use/ | – | `acd37a48b92ded8b…` overview.webp<br>`c81024b715b04645…` manifest.json<br>`8141d994ee978a09…` NOTICE.md | not-applicable | partial |
| `relief-natural-earth-sr-hr` | https://naciscdn.org/naturalearth/10m/raster/SR_HR.zip | https://www.naturalearthdata.com/about/terms-of-use/ | – | `8ee6565b595657a3…` overview.webp<br>`ad705e1c8e8050dd…` manifest.json<br>`716bb83f229e130a…` NOTICE.md | not-applicable | partial |
| `satellite-nasa-blue-marble-ng` | https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi (layer BlueMarble_NextGeneration) | https://www.nasa.gov/nasa-brand-center/images-and-media/ | 2026-12-02 | `735163694cfbd19c…` overview.webp<br>`f2922d41840ef640…` manifest.json<br>`69bbc450a83f4528…` NOTICE.md | not-applicable | partial |
| `hydrography-natural-earth-inland-water` | https://github.com/nvkelso/natural-earth-vector/tree/v5.1.2/geojson | https://www.naturalearthdata.com/about/terms-of-use/ | 2026-12-13 | `66e4fda72da66b4a…` water-mask.webp<br>`26e0438e2bbf52cd…` NOTICE.md | not-applicable | full |
| `coastline-garabogazkol-osm-extract` | https://www.openstreetmap.org/relation/3202653 | https://opendatacommons.org/licenses/odbl/1-0/ | 2026-10-08 | `a100b21f105338b6…` garabogazkol-osm.geojson<br>`0e3712beb7077006…` NOTICE.md | odbl-derivative-database | partial |
| `admin1-osm-coastline` | https://osmdata.openstreetmap.de/data/land-polygons.html | https://opendatacommons.org/licenses/odbl/1-0/ | 2026-10-08 | – | odbl-derivative-database | partial |
| `elevation-terrarium` | https://registry.opendata.aws/terrain-tiles/ | https://github.com/tilezen/joerd/blob/master/docs/attribution.md | – | – | not-applicable | full |
<!-- END GENERATED: provenance -->

## Upstream inputs

<!-- BEGIN GENERATED: sources -->
| Source id | Provider | Version | Role | Licence | SHA-256 pinned |
|---|---|---|---|---|---|
| `natural-earth-admin1-10m` | Natural Earth (NACIS) | 5.1.2 (git tag v5.1.2, commit f1890d9f152c896d250a77557a5751a93d494776) | published-derivative | `LicenseRef-NaturalEarth-PD` | yes, verified 2026-12-13 |
| `natural-earth-lakes-10m` | Natural Earth (NACIS) | 5.1.2 (git tag v5.1.2) | published-derivative | `LicenseRef-NaturalEarth-PD` | yes, verified 2026-12-13 |
| `natural-earth-lakes-europe-10m` | Natural Earth (NACIS) | 5.1.2 (git tag v5.1.2) | published-derivative | `LicenseRef-NaturalEarth-PD` | yes, verified 2026-12-13 |
| `natural-earth-lakes-north-america-10m` | Natural Earth (NACIS) | 5.1.2 (git tag v5.1.2) | published-derivative | `LicenseRef-NaturalEarth-PD` | yes, verified 2026-12-13 |
| `natural-earth-rivers-10m` | Natural Earth (NACIS) | 5.1.2 (git tag v5.1.2) | published-derivative | `LicenseRef-NaturalEarth-PD` | yes, verified 2026-12-13 |
| `natural-earth-1-hr-lc-sr-w-dr` | Natural Earth (NACIS) | as served by naciscdn.org; archive digest recorded by the legacy build (2026) | published-derivative | `LicenseRef-NaturalEarth-PD` | recorded, not re-verified |
| `natural-earth-sr-hr` | Natural Earth (NACIS) | as served by naciscdn.org; archive digest recorded by the legacy build (2026) | published-derivative | `LicenseRef-NaturalEarth-PD` | recorded, not re-verified |
| `nasa-blue-marble-ng-gibs` | NASA Earth Observatory (Reto Stöckli), served by NASA GIBS | GIBS layer BlueMarble_NextGeneration, retrieved via WMS (EPSG:4326) on 2026-12-02 for the legacy build | published-derivative | `LicenseRef-NASA-Imagery` | recorded, not re-verified |
| `osm-land-polygons-split-4326` | OpenStreetMap contributors, processed by osmdata.openstreetmap.de | rolling; the legacy candidate used the data of 2026-10-08 | candidate-input | `ODbL-1.0` | no (rolling or per-file) |
| `geoboundaries-gbopen` | geoBoundaries (William & Mary geoLab); per-country upstream providers | wmgeolab/geoBoundaries commit 9469f09 (files listed in provenance/geoboundaries-gbopen-files.json) | candidate-input | `LicenseRef-geoBoundaries-PerFile` | no (rolling or per-file) |
| `terrain-tiles-terrarium` | Terrain Tiles on AWS Open Data (Mapzen / Linux Foundation; tilezen/joerd) | elevation-tiles-prod/terrarium (rolling bucket) | script-only | `LicenseRef-TerrainTiles-MultiSource` | no (rolling or per-file) |
| `gshhg-2.3.7` | P. Wessel (SOEST, University of Hawaiʻi) and W. H. F. Smith (NOAA) | 2.3.7 (2017-06-15) | qa-only | `LGPL-3.0-or-later` | no (rolling or per-file) |
| `esa-worldcover-2021-v200` | ESA WorldCover consortium | v200 (2021), DOI 10.5281/zenodo.7254221 | qa-only | `CC-BY-4.0` | no (rolling or per-file) |
<!-- END GENERATED: sources -->

## How the 0.1.0 files were obtained

| Dataset | How |
|---|---|
| Admin-1 boundaries, adjacency | Built in this repository from the pinned Natural Earth v5.1.2 GeoJSON (downloaded 2026-12-13 from the `nvkelso/natural-earth-vector` tag; byte-identical to the file on the default branch at commit `ca96624`). |
| Inland water mask | Built in this repository from four pinned Natural Earth v5.1.2 GeoJSON files; the result is byte-identical to the file the source game shipped (SHA-256 `66e4fda7…`), which confirms that legacy file's provenance. |
| Terrain, relief, satellite rasters | Imported unchanged from the source game's map assets (overview + 1,360 tiles each). The legacy build recorded the SHA-256 of each input archive/mosaic; those digests are carried into `manifests/sources.json`. The Natural Earth raster CDN and NASA GIBS were not reachable from the environment that prepared 0.1.0, so the inputs were not re-downloaded; the pipeline (`twd.raster`, `twd.gibs`) checks the digests when re-run. |
| Garabogazköl extract | Imported unchanged from the source game's coastline scripts; feature properties cite the exact OSM object versions. |
| Coastline candidate (blocked) | Converted from the source game's detail map file; not published. |

## What was deliberately left out of the source game's map data

- Application metadata: the game's own region identifiers, localised and policy names, grouping of regions into game
  states, development-world fixtures, coastal/landlocked flags tuned for gameplay.
- Region groupings and their scripts (they encode gameplay).
- Live runtime feeds (NOAA/NESDIS IMS snow cover, NOAA Aviation Weather Center METAR and other event feeds).
- The game's compiled map mesh and WebAssembly artefacts (code, not data).
- Internal notes and QA reports written in Turkish (their method is re-documented here in English).
