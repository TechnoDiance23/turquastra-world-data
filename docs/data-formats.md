# Data formats

| Format | Used for | Notes |
|---|---|---|
| GeoJSON (RFC 7946) | Boundaries, coastline extract, coastline candidate | UTF-8, compact separators, CRS EPSG:4326 implied, CCW exteriors. Large layers ship gzip-compressed as release assets (`.geojson.gz`, gzip `mtime` 0 for reproducibility). |
| CSV (RFC 4180) | Adjacency | UTF-8, `\n` line endings, header row, no quoting needed (codes contain no commas). |
| WebP | Rasters | Overviews and tiles: lossy (quality 86 / 80, method 6). Water mask: lossless. Open with Pillow, GDAL ≥ 3.4 (`WEBP` driver), browsers. |
| JSON | Manifests, grid specification, provenance | Validated with JSON Schema 2020-12. |
| TAR (POSIX pax, uncompressed) | Release tile archives | Deterministic: sorted members, fixed mtime (2026-12-13T00:00:00Z), uid/gid 0, mode 0644. Each archive has `NOTICE.md` and `manifest.json` at its root. |
| SHA256SUMS | `checksums/`, release directories | Same format as GNU `sha256sum` (`<digest>␠␠<path>`). |

## Georeferencing a raster in GIS software

The rasters are not GeoTIFFs. To place an overview in EPSG:3857, use the extent from
`geometry/grid-mercator-v1.json` → `epsg3857_bounds`, e.g. with GDAL:

```sh
gdal_translate -of GTiff -a_srs EPSG:3857 \
  -a_ullr -20037508.342789244 18428050.275216572 20037508.342789244 -15536896.117358062 \
  terrain/natural-earth-1-hr/overview.webp terrain-overview-3857.tif
```

A detail tile `{col}_{row}.webp` covers pixels `[col·512, (col+1)·512) × [row·512, (row+1)·512)` of the
20480 × 17358 mosaic; the last row (row 33) is padded by repeating its bottom line, so crop it to 17358 rows before
georeferencing the assembled mosaic with the same extent.

## Grid-path encoding (legacy)

The module `scripts/twd/gridpath.py` documents the compact `M x y l dx dy … z` polygon encoding of the source game's map files.
It is supported for conversion only (`python -m twd.convert_gridpaths`); published vector data is GeoJSON.
