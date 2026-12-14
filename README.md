# Turquastra World Data

Open, provenance-aware geospatial datasets: administrative boundaries, adjacency, terrain, relief, satellite
colour and inland water layers, with a reproducible pipeline that downloads every input from its official
provider, verifies it by SHA-256, and rebuilds the published files.

The datasets come from the map pipeline of the game Hegomonica. Only material that may be redistributed has been
published here, after its licence was checked against the provider's current official terms. Nothing in this
repository encodes gameplay, player data or server details.

> **Status:** release 0.1.0 is prepared. No GitHub Release exists yet, so every download link to a
> release asset in this repository is a **placeholder** until the first `data-v0.1.0` release is published.

## Why it is open

Turquastra projects are published in the open so that anyone can use, study, change and build on them, whether they are
people doing the work by hand or AI agents working on their behalf. The aim is useful software and data that helps both
people and AI systems do good work.

Good maps start with trustworthy data. Every file here records where it came from, under which licence, and how it was
built, so that people and AI systems alike can verify a dataset before relying on it, and rebuild it from the original
sources. Third-party data keeps its original licence.

## What is here

| Layer | Path | Source | Licence of the data |
|---|---|---|---|
| Admin-1 boundaries (4,596 regions, coverage-simplified GeoJSON) | `boundaries/natural-earth-admin1/` | Natural Earth 5.1.2 | public domain (+ CC0 for processing) |
| Admin-1 adjacency with shared-border length | `adjacency/natural-earth-admin1/` | Natural Earth 5.1.2 | public domain (+ CC0) |
| Grid / projection specification | `geometry/` | original | CC0 1.0 |
| Terrain colour raster (overview; tiles as release asset) | `terrain/natural-earth-1-hr/` | Natural Earth I | public domain (+ CC0) |
| Shaded relief raster (overview; tiles as release asset) | `relief/natural-earth-sr-hr/` | Natural Earth SR_HR | public domain (+ CC0) |
| Satellite colour raster (overview; tiles as release asset) | `satellite/nasa-blue-marble-ng/` | NASA Blue Marble NG | NASA terms: credit, no endorsement |
| Inland water mask | `hydrography/natural-earth-inland-water/` | Natural Earth 5.1.2 | public domain (+ CC0) |
| Garabogazköl shoreline extract | `coastlines/garabogazkol/` | OpenStreetMap | ODbL 1.0 |
| Elevation tiles | `elevation/` | Terrain Tiles (AWS) | **script only**, nothing redistributed |
| Admin-1 clipped to the OSM coastline | not in git | OSM + NE + geoBoundaries | **blocked** pending a licence decision |

The full list, with SHA-256 digests and provenance for every file, is in
[docs/dataset-catalogue.md](docs/dataset-catalogue.md) and the machine-readable
[manifests/datasets.json](manifests/datasets.json).

## Licences – code and data are separate

- **Code** (`scripts/`, `tests/`, `.github/`, `config/`): GNU AGPL-3.0-only, see [LICENSE](LICENSE).
- **Data**: each dataset keeps its own terms. Third-party data is never relicensed. See
  [DATA-LICENSES.md](DATA-LICENSES.md) and the [licensing matrix](docs/licensing-matrix.md).
- **Documentation**: CC BY 4.0. **Brand assets** in `docs/brand/`: all rights reserved.
- Per-path licensing is declared in [REUSE.toml](REUSE.toml) ([REUSE](https://reuse.software) 3.x); licence texts are in [LICENSES/](LICENSES).

Required credits are collected in [ATTRIBUTION.md](ATTRIBUTION.md).

## Quick start

```sh
python -m venv .venv && . .venv/bin/activate
pip install -e ".[test]"
pytest                         # checksums, manifest schemas, topology, codecs
cd scripts
python -m twd.validate         # manifests, licences, SHA256SUMS
python -m twd.admin1           # rebuild boundaries + adjacency from the pinned Natural Earth download
python -m twd.water            # rebuild the inland water mask (byte-identical to the committed file)
```

See the [reproduction guide](docs/reproduction-guide.md) for every dataset.

## Documentation

- [Dataset catalogue](docs/dataset-catalogue.md) · [Data dictionary](docs/data-dictionary.md) · [Data formats](docs/data-formats.md)
- [Provenance](docs/provenance.md) · [Reproduction guide](docs/reproduction-guide.md)
- [Attribution guide](docs/attribution-guide.md) · [Licensing matrix](docs/licensing-matrix.md)
- [Versioning policy](docs/versioning-policy.md) · [Accuracy and limitations](docs/accuracy-and-limitations.md)
- [Samples and downloads](docs/samples-and-downloads.md)
- [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Changelog](CHANGELOG.md)

## Disclaimer

Boundaries are shown as drawn by the upstream sources. They do not express any opinion on the legal status of any
country, territory or area, or on the delimitation of its frontiers. The data is not suitable for navigation,
legal or cadastral purposes. Data providers named here do not endorse this project.

## Credits

Developed by Mehmet Timur AKGÜL with AI-assisted tooling, including Claude (Anthropic) and OpenAI Codex.

Made with Natural Earth. © OpenStreetMap contributors. Blue Marble: Next Generation imagery courtesy of NASA Earth
Observatory. Full credits: [ATTRIBUTION.md](ATTRIBUTION.md).
