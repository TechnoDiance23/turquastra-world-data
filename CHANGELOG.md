# Changelog

All notable changes to the data and the pipeline. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and data releases follow [docs/versioning-policy.md](docs/versioning-policy.md).

## [Unreleased]

### Added – data release 0.1.0 (prepared, not yet published)

- Admin-1 boundaries (Natural Earth 5.1.2, coverage-simplified GeoJSON, 4,596 regions).
- Admin-1 adjacency table with geodesic shared-border length (10,979 pairs).
- Cropped spherical-Mercator grid specification.
- Terrain (Natural Earth I), relief (Natural Earth SR_HR) and satellite (NASA Blue Marble NG) overviews; their
  detail tiles prepared as deterministic release archives.
- Inland water mask rebuilt from Natural Earth 5.1.2 (byte-identical to the legacy file).
- Garabogazköl / Caspian shoreline extract (OpenStreetMap, ODbL 1.0).
- Machine-readable dataset records, pinned sources, licence-check log, SHA-256 checksums, JSON Schemas.
- Pipeline (`scripts/twd`, `scripts/coast`), tests, REUSE metadata, CI and release workflows.

### Not released

- Admin-1 clipped to the OpenStreetMap coastline: blocked pending a licence decision on geoBoundaries inputs.
- Elevation tiles: fetch script only.
