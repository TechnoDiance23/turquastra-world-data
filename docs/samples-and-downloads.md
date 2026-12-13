# Samples and downloads

## In this repository (small, ready to use)

| File | Size | Use it as |
|---|---|---|
| `boundaries/natural-earth-admin1/admin1-simplified.geojson` | 4.1 MB | Full dataset (sample-sized already) |
| `adjacency/natural-earth-admin1/admin1-adjacency.csv` | 0.6 MB | Full dataset |
| `terrain/natural-earth-1-hr/overview.webp` | 1.3 MB | Sample / overview of the terrain layer |
| `relief/natural-earth-sr-hr/overview.webp` | 0.6 MB | Sample / overview of the relief layer |
| `satellite/nasa-blue-marble-ng/overview.webp` | 0.9 MB | Sample / overview of the satellite layer |
| `hydrography/natural-earth-inland-water/water-mask.webp` | 0.4 MB | Full dataset |
| `coastlines/garabogazkol/garabogazkol-osm.geojson` | small | Full dataset (ODbL) |

## Release assets (large)

Release assets will be attached to GitHub Releases tagged `data-vX.Y.Z`. **No release exists yet; the URLs below
are placeholders** and will return 404 until `data-v0.1.0` is published.

| Asset | Size | SHA-256 | Placeholder URL |
|---|---|---|---|
| `terrain-natural-earth-1-hr-tiles.tar` | see `manifests/datasets.json` | see `manifests/datasets.json` | `https://github.com/TechnoDiance23/turquastra-world-data/releases/download/data-v0.1.0/terrain-natural-earth-1-hr-tiles.tar` |
| `relief-natural-earth-sr-hr-tiles.tar` | ″ | ″ | `…/data-v0.1.0/relief-natural-earth-sr-hr-tiles.tar` |
| `satellite-nasa-blue-marble-ng-tiles.tar` | ″ | ″ | `…/data-v0.1.0/satellite-nasa-blue-marble-ng-tiles.tar` |
| `SHA256SUMS`, `release-manifest.json` | – | – | `…/data-v0.1.0/` |

Verify after download:

```sh
sha256sum -c SHA256SUMS --ignore-missing
```

The admin-1 OSM-coastline layer is **not** available for download (blocked, see the licensing matrix).
