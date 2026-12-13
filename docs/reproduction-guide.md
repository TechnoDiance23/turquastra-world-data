# Reproduction guide

Requirements: Python ≥ 3.11 and the packages in `pyproject.toml` (`pip install -e ".[test]"`). The coastline
pipeline additionally needs `pip install -e ".[coast]"` (pyogrio, scipy, rasterio). All commands run from
`scripts/` unless noted. Downloads go to `.cache/downloads/<source-id>/` and are verified against
`manifests/sources.json` before use; a mismatch aborts the build.

## 1. Admin-1 boundaries and adjacency (fully reproducible)

```sh
python -m twd.admin1
```

Downloads `natural-earth-admin1-10m` (SHA-256 `22d0e3ad…`), writes the GeoJSON, the CSV and
`provenance/natural-earth-admin1.build.json`. With shapely 2.2.0 / GEOS 3.14.1 the outputs match
`checksums/SHA256SUMS`; other GEOS versions may change simplification vertex choices (the topology tests still
apply). Parameters live in `config/pipeline.toml` `[admin1]`.

## 2. Inland water mask (fully reproducible)

```sh
python -m twd.water
```

Byte-identical with Pillow 13.0 / libwebp as bundled in its wheels; a different libwebp may change the encoded
bytes but not the decoded pixels.

## 3. Terrain, relief and satellite rasters (reproducible with the original inputs)

```sh
python -m twd.download natural-earth-1-hr-lc-sr-w-dr natural-earth-sr-hr
python -m twd.raster ../.cache/downloads/natural-earth-1-hr-lc-sr-w-dr/NE1_HR_LC_SR_W_DR.zip ../.cache/work/terrain --source-id natural-earth-1-hr-lc-sr-w-dr
python -m twd.raster ../.cache/downloads/natural-earth-sr-hr/SR_HR.zip ../.cache/work/relief --source-id natural-earth-sr-hr

python -m twd.gibs ../.cache/work/bluemarble.png          # NASA GIBS WMS mosaic
python -m twd.raster ../.cache/work/bluemarble.png ../.cache/work/satellite --source-id nasa-blue-marble-ng-gibs
```

If Natural Earth has re-issued the raster archives, `twd.download` stops with a digest mismatch: that is
intended. Record the new digest as a new source version and treat the output as a new dataset version. GIBS
mosaics are not guaranteed to be byte-identical across retrievals (see `manifests/sources.json`). The mosaic is
pinned to the digest the 0.1.0 satellite tiles were built from (`e498ab9c…`, also recorded as `sourceSha256` in the
tiles' `manifest.json`), and the release workflow does not pass `--allow-unpinned`: if a fresh `twd.gibs` mosaic
differs, `twd.raster` stops. Treat that like a re-issued Natural Earth archive: record the new digest (written to
`bluemarble.json` by `twd.gibs`) as a new source version and release the satellite tiles as a new dataset version.
`--allow-unpinned` is for local experiments only; even then, the asset digests in `manifests/datasets.json` (checked
by `python -m twd.validate --dist`) stop a release whose tiles differ from the recorded ones.

## 4. Release assets

```sh
python -m twd.package tiles --version 0.1.0 --name terrain-natural-earth-1-hr-tiles \
    --tiles-dir ../.cache/work/terrain/tiles --notice ../terrain/natural-earth-1-hr/NOTICE.md \
    --notice ../terrain/natural-earth-1-hr/manifest.json
# … same for relief and satellite …
python -m twd.package sums --version 0.1.0
python -m twd.validate --dist ../dist/0.1.0
```

Archives are deterministic, so identical tiles give identical archive digests.

## 5. Elevation tiles (script only)

```sh
python -m twd.terrarium --bbox 26 36 45 42 --zoom 7 --out ../.cache/terrarium
```

Writes the tiles, `manifest.json` (URL and SHA-256 of each tile) and `ATTRIBUTION.txt`. Do not commit the tiles.

## 6. OSM coastline candidate (blocked; documented for completeness)

See [`scripts/coast/README.md`](../scripts/coast/README.md). Needs ~8 GB RAM and several hours.

## 7. Checks

```sh
cd .. && pytest
cd scripts && python -m twd.validate && python -m twd.catalogue --check
reuse lint
```
