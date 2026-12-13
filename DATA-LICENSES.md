# Data licences

This repository holds code and data under **different** licences. The AGPL-3.0-only licence in `LICENSE` covers the
code only. No third-party dataset is relicensed: each dataset stays under the terms of its source, and where the
author of this repository added original work (processing, selection, specifications) that contribution is
licensed as stated below. The machine-readable source of truth is `REUSE.toml` (per path) and
`manifests/datasets.json` (per dataset).

| Path | Licence (SPDX) | What it means |
|---|---|---|
| `scripts/`, `tests/`, `.github/`, `config/`, `pyproject.toml`, `Makefile` | `AGPL-3.0-only` | Original code by Mehmet Timur AKGÜL. |
| `boundaries/natural-earth-admin1/`, `adjacency/natural-earth-admin1/`, `terrain/natural-earth-1-hr/`, `relief/natural-earth-sr-hr/`, `hydrography/natural-earth-inland-water/` | `LicenseRef-NaturalEarth-PD AND CC0-1.0` | Natural Earth data is in the public domain. Any rights in the processing are waived under CC0 1.0. Credit is optional; we ask for "Made with Natural Earth." |
| `satellite/nasa-blue-marble-ng/` | `LicenseRef-NASA-Imagery` | NASA imagery, generally not subject to copyright in the United States. Credit NASA Earth Observatory; no NASA endorsement may be implied; no NASA insignia. Status outside the US is not addressed by NASA. |
| `coastlines/garabogazkol/` | `ODbL-1.0` | Extract of OpenStreetMap, a Derivative Database: © OpenStreetMap contributors; share-alike under ODbL 1.0. |
| `geometry/`, `manifests/`, `provenance/`, `checksums/` | `CC0-1.0` | Specifications and metadata written for this repository. |
| `provenance/geoboundaries-gbopen-files.json` | `CC-BY-4.0` | Licence/source statements copied from geoBoundaries metadata; credit geoBoundaries (Runfola et al. 2020). |
| `README.md`, `docs/`, other Markdown | `CC-BY-4.0` | Documentation. `CODE_OF_CONDUCT.md` is the Contributor Covenant 2.1 (CC BY 4.0). |
| `docs/brand/` | `LicenseRef-Turquastra-Brand` | © Mehmet Timur AKGÜL, all rights reserved; may be used unmodified to refer to the project. |

## Release assets

Release assets (tile archives) carry the licence of the dataset they belong to, and include a `NOTICE.md` inside the
archive. See `manifests/datasets.json` → `release_assets`.

## Not redistributed

- **Elevation tiles** (Terrain Tiles on AWS): mixed per-source terms; fetch them yourself with
  `python -m twd.terrarium`, which writes the required attribution next to the download.
- **Admin-1 clipped to the OpenStreetMap coastline**: blocked until the owner decides whether certain geoBoundaries
  per-country licences may be combined into an ODbL database (see docs/licensing-matrix.md).
- **GSHHG** (LGPL-3.0-or-later) and **ESA WorldCover** (CC BY 4.0): quality-assurance references only; never enter a
  published file.
- Live feeds used by the source game (NOAA/NESDIS IMS snow cover, NOAA Aviation Weather Center METAR, and other
  event feeds) are runtime inputs, not datasets, and are out of scope.

The identifiers `LicenseRef-TerrainTiles-MultiSource` and `LicenseRef-geoBoundaries-PerFile` appear only in the
manifests, to label sources whose terms differ per tile or per file; no file in this repository is distributed
under them.
