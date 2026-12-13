# OSM coastline conflation pipeline

Produces the admin-1 layer clipped to the OpenStreetMap coastline: each Natural Earth admin-1 region is intersected
with the OSM land mask; land that no region covers is assigned by a single shared border or by geoBoundaries gbOpen
membership; everything ambiguous goes to a manual-review list. **The output is an ODbL 1.0 Derivative Database of
OpenStreetMap.** Its publication is currently blocked (see `docs/licensing-matrix.md`).

All work happens on the detail grid of `geometry/grid-mercator-v1.json` (65,536 units for 360°, ≈ 611 m at the
equator); overlays snap to one grid unit.

```sh
pip install -e ".[coast]"
cd scripts
python -m twd.download osm-land-polygons-split-4326 --record      # pin the digest you build from
python -m twd.download natural-earth-admin1-10m
W=../.cache/work/coast && mkdir -p $W/gb
python -m coast.land ../.cache/downloads/osm-land-polygons-split-4326/land-polygons-split-4326.zip $W/land.npy
# Put the geoBoundaries API listings in $W/gb/adm1.json and $W/gb/adm2.json, then:
python -m coast.gbdl $W/gb                                          # obeys [coast] gbopen_allow
python -m coast.gbproj $W/gb $W/gb.npy
python -m coast.conflate ../.cache/downloads/natural-earth-admin1-10m/ne_10m_admin_1_states_provinces.geojson $W/land.npy $W/gb.npy $W/run
python -m coast.repair $W/run $W/land.npy
python -m coast.qa $W/run $W/land.npy [--gshhg GSHHS_f_L1.shp] [--worldcover <tiles dir>]
python -m coast.write_geojson $W/run ../.cache/downloads/natural-earth-admin1-10m/ne_10m_admin_1_states_provinces.geojson ../dist/admin1-osm-coastline.geojson.gz
```

| Stage | Module | What it does |
|---|---|---|
| 1 | `land` | OSM land polygons → clipped to 80° S–84° N, projected, simplified below the grid (0.3 units), snapped |
| 2 | `gbdl`, `gbproj` | Download gbOpen ADM2 (else ADM1) for allowed licences, record every decision; project and simplify |
| 3 | `conflate` | Region = NE region ∩ land. Uncovered land: single shared border → that region (unless gbOpen says another country); island → the region holding ≥ 90% of its gbOpen-covered area; several borders → split by gbOpen units mapped to those regions (≥ 70% rule); otherwise manual review |
| 3b | `repair`, `lagoon` | Clip sea crumbs, resolve sub-cell overlaps (earlier adm1_code keeps), rebuild the Garabogazköl strip from `coastlines/garabogazkol` |
| 4 | `qa` | Validity, overlaps, sea area, unexplained gaps; optional GSHHG and ESA WorldCover agreement at 10 check sites (QA only, never in outputs) |
| 5 | `write_geojson` | Drop specks < 4 units², write GeoJSON keyed by `adm1_code` with ODbL attribution |

Ported from the source game's scripts: production paths, game identifiers and game-specific ordering were replaced
by configuration and Natural Earth codes. The method is otherwise unchanged. The legacy run's results (4,596
regions, 0 invalid, 0 overlaps after 21 repairs, 3.44% of land left for manual review) were measured on the
game's own file and are not re-measured here.
