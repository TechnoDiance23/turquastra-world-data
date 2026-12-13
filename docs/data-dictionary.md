# Data dictionary

All vector coordinates are longitude/latitude in degrees on WGS84 (EPSG:4326, RFC 7946 axis order), unless stated.
Rasters use the grid in [`geometry/grid-mercator-v1.json`](../geometry/grid-mercator-v1.json).

## `boundaries/natural-earth-admin1/admin1-simplified.geojson`

FeatureCollection, one Feature per admin-1 region, `id` = `adm1_code`, geometry Polygon or MultiPolygon
(exterior rings counter-clockwise, holes clockwise), coordinates rounded to 0.0001° (≈ 11 m).

| Field | Type | Unit | Description (source: Natural Earth field of the same or noted name) |
|---|---|---|---|
| `adm1_code` | string | – | Natural Earth admin-1 code, e.g. `TUR-2271`. Stable within a Natural Earth version; unique. |
| `iso_3166_2` | string | – | ISO 3166-2 code as given by Natural Earth (may be a Natural Earth placeholder for non-ISO units). |
| `adm0_a3` | string | – | Natural Earth admin-0 code of the parent country/territory (Natural Earth's de facto view). |
| `admin` | string | – | Natural Earth name of the parent country/territory. |
| `name` | string | – | Region name as given by Natural Earth. |
| `name_en` | string\|null | – | English name. |
| `name_local` | string\|null | – | Local-language name, when Natural Earth has one. |
| `type_en` | string\|null | – | Unit type in English (Province, State, Region, …). |
| `wikidataid` | string\|null | – | Wikidata item id (264 regions have none). |
| `ne_id` | integer | – | Natural Earth feature id. |
| `label_lon`, `label_lat` | number | degrees | Natural Earth label point (`longitude`, `latitude`). |
| `area_km2` | number | km² | Geodesic area on the WGS84 ellipsoid of the **unsimplified** source geometry, 0.1 km² precision. |

Natural Earth values of `-99` and empty strings are written as `null`.

## `adjacency/natural-earth-admin1/admin1-adjacency.csv`

UTF-8 CSV, header row, one row per unordered pair, sorted, `adm1_code_a < adm1_code_b`.

| Column | Type | Unit | Description |
|---|---|---|---|
| `adm1_code_a`, `adm1_code_b` | string | – | Region codes (join to the boundary layer's `adm1_code`). |
| `shared_border_km` | number | km | Mean length of each region's boundary lying within 0.001° of the other's boundary (WGS84 geodesic, unsimplified geometry). |
| `exact_shared_km` | number | km | Length of identical shared boundary (common vertices). |
| `border_type` | enum | – | `domestic` (same `adm0_a3`) or `international`. "International" follows Natural Earth's admin-0 coding and does not imply recognition. |
| `contact` | enum | – | `shared_edge` (exact ≥ 0.05 km) or `near_within_tolerance`. Use `shared_edge` for strict land borders. |

## `geometry/grid-mercator-v1.json`

| Key | Description |
|---|---|
| `levels.overview` / `levels.detail` | `width` = grid units for 360°, `top` = Mercator ordinate of the crop's top edge, `height` = crop height, in grid units. Detail = overview × 8. |
| `clamp` | Latitudes are clamped to [−80°, 84°] before projecting. |
| `epsg3857_bounds` | Crop extent in EPSG:3857 metres (minx, miny, maxx, maxy); use it to georeference any overview or the full tile mosaic. |
| `raster_layout` | Tile size, columns, rows, naming and pixel registration of the detail rasters. |

Formulas: `x = (lon + 180) / 360 · width`; `y = (1 − ln(tan(π/4 + φ/2)) / π) / 2 · width − top`; inverse
`lat = atan(sinh(π · (1 − 2 (y + top) / width)))`.

## Rasters

| Dataset | Pixels | Values |
|---|---|---|
| Terrain (`terrain/natural-earth-1-hr`) | RGB 8-bit, lossy WebP | Cartographic colour: land cover tint, shaded relief, water, drainages. Not a classification. |
| Relief (`relief/natural-earth-sr-hr`) | RGB 8-bit (grey), lossy WebP | Hillshade brightness (flat ground ≈ 0.81). Not elevation. |
| Satellite (`satellite/nasa-blue-marble-ng`) | RGB 8-bit, lossy WebP | True colour, 2004 composite. |
| Inland water (`hydrography/natural-earth-inland-water`) | RGB 8-bit, lossless WebP | R = water cover 0–255; G = lake-interior proxy (0 at shore), not depth; B = 255 on river lines. |

Each raster directory's `manifest.json` gives overview size and digest, tile layout and the source digest.

## `coastlines/garabogazkol/garabogazkol-osm.geojson`

Three features with ids `lagoon-overview`, `lagoon-banks` (Polygons) and `caspian-coast` (LineString); properties
`name`, `source`/`sources` (OSM object history URLs), `license` (`ODbL-1.0`), and for the shoreline a `window`
`[west, south, east, north]` in degrees.

## Manifests

`manifests/sources.json` (schema `manifests/schema/sources.schema.json`) and `manifests/datasets.json` (schema
`manifests/schema/dataset-record.schema.json`) are documented by their JSON Schemas.
