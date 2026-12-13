# Dataset catalogue

Release **0.1.0**. Generated tables come from `manifests/datasets.json` (run `python -m twd.catalogue` after editing
it; CI fails when this file is out of date). "Release asset" links are placeholders until a GitHub Release exists.

<!-- BEGIN GENERATED: catalogue -->
| Dataset | Status | Files in git | Release assets | Provider | Source version | Licence (SPDX) |
|---|---|---|---|---|---|---|
| **Admin-1 boundaries, coverage-simplified (Natural Earth 5.1.2)** (`natural-earth-admin1-simplified`) | in git | `boundaries/natural-earth-admin1/admin1-simplified.geojson` | – | Natural Earth (NACIS) | 5.1.2 | `LicenseRef-NaturalEarth-PD AND CC0-1.0` |
| **Admin-1 adjacency table with shared-border length** (`natural-earth-admin1-adjacency`) | in git | `adjacency/natural-earth-admin1/admin1-adjacency.csv` | – | Natural Earth (NACIS) | 5.1.2 | `LicenseRef-NaturalEarth-PD AND CC0-1.0` |
| **Cropped spherical-Mercator grid specification** (`grid-mercator-v1`) | in git | `geometry/grid-mercator-v1.json` | – | Mehmet Timur AKGÜL (original specification) | 1.0.0 | `CC0-1.0` |
| **Terrain colour raster (Natural Earth I, high resolution)** (`terrain-natural-earth-1-hr`) | in git + release asset | `terrain/natural-earth-1-hr/overview.webp`<br>`terrain/natural-earth-1-hr/manifest.json`<br>`terrain/natural-earth-1-hr/NOTICE.md` | `terrain-natural-earth-1-hr-tiles.tar` | Natural Earth (NACIS) | NE1_HR_LC_SR_W_DR (archive SHA-256 8841d081…) | `LicenseRef-NaturalEarth-PD AND CC0-1.0` |
| **Shaded relief raster (Natural Earth SR_HR)** (`relief-natural-earth-sr-hr`) | in git + release asset | `relief/natural-earth-sr-hr/overview.webp`<br>`relief/natural-earth-sr-hr/manifest.json`<br>`relief/natural-earth-sr-hr/NOTICE.md` | `relief-natural-earth-sr-hr-tiles.tar` | Natural Earth (NACIS) | SR_HR (archive SHA-256 b2619fff…) | `LicenseRef-NaturalEarth-PD AND CC0-1.0` |
| **Satellite colour raster (NASA Blue Marble: Next Generation)** (`satellite-nasa-blue-marble-ng`) | in git + release asset | `satellite/nasa-blue-marble-ng/overview.webp`<br>`satellite/nasa-blue-marble-ng/manifest.json`<br>`satellite/nasa-blue-marble-ng/NOTICE.md` | `satellite-nasa-blue-marble-ng-tiles.tar` | NASA Earth Observatory (Reto Stöckli); served by NASA GIBS | Blue Marble NG 2004 composite, 500 m | `LicenseRef-NASA-Imagery` |
| **Inland water mask (Natural Earth lakes and rivers)** (`hydrography-natural-earth-inland-water`) | in git | `hydrography/natural-earth-inland-water/water-mask.webp`<br>`hydrography/natural-earth-inland-water/NOTICE.md` | – | Natural Earth (NACIS) | 5.1.2 | `LicenseRef-NaturalEarth-PD AND CC0-1.0` |
| **Garabogazköl / Caspian shoreline extract (OpenStreetMap)** (`coastline-garabogazkol-osm-extract`) | in git | `coastlines/garabogazkol/garabogazkol-osm.geojson`<br>`coastlines/garabogazkol/NOTICE.md` | – | OpenStreetMap contributors | OSM relation 3202653 v59; ways 235843172 v37, 397182606 v17, 165072056 v45 | `ODbL-1.0` |
| **Admin-1 regions clipped to the OpenStreetMap coastline (candidate)** (`admin1-osm-coastline`) | BLOCKED (not published) | – | `admin1-osm-coastline-CANDIDATE.geojson.gz` | OpenStreetMap contributors; Natural Earth; geoBoundaries and its per-country providers | OSM land polygons of 2026-10-08; NE admin-1 (identical to 5.1.2); gbOpen commit 9469f09 | `ODbL-1.0` |
| **Elevation tiles (Terrarium) – fetch script only** (`elevation-terrarium`) | script only (no data) | – | – | Terrain Tiles on AWS Open Data (Mapzen; tilezen/joerd) and its upstream providers | rolling | `LicenseRef-TerrainTiles-MultiSource` |
<!-- END GENERATED: catalogue -->

## Summaries

**Admin-1 boundaries** – Natural Earth 1:10m states/provinces (4,596 features, every country and dependency in
Natural Earth). Simplified with `shapely.coverage_simplify` so neighbours keep identical shared edges; 132,808
vertices instead of 1,295,319; 4.1 MB. Attributes copied verbatim from Natural Earth plus a geodesic area.

**Admin-1 adjacency** – 10,979 neighbour pairs (1,996 international): 10,767 share identical edges, 212 are within
~110 m of each other (Natural Earth slivers, very narrow channels). Shared-border length in km on WGS84.

**Grid specification** – the cropped spherical-Mercator grid (83.63° N to 80.00° S) that all rasters use, with the
exact EPSG:3857 bounds needed to georeference them.

**Terrain / relief / satellite rasters** – each has a 4096 px overview (≈ 4.9 km per pixel at the equator) in git
and a 20,480 × 17,358 px detail layer (≈ 1.96 km per pixel at the equator) of 1,360 tiles of 512 px as a release
asset.

**Inland water mask** – 8192 × 6943 lossless WebP rasterised from Natural Earth lakes and rivers; rebuilt from the
pinned sources byte-for-byte.

**Garabogazköl shoreline extract** – three OSM-derived features used by the coastline pipeline.

**Admin-1 clipped to the OSM coastline (blocked)** – the higher-detail coastline layer used by the source game. It
is held back: see [licensing-matrix.md](licensing-matrix.md#merged-osm--gbopen-candidate).

**Elevation** – a fetch script for Terrarium tiles; no tiles are redistributed.
