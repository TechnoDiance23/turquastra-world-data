# Licensing matrix

Verdicts were made against the providers' current official pages on 2026-12-13 (URLs and retrieval times in
[`provenance/licence-checks.json`](../provenance/licence-checks.json)). This is a careful engineering assessment,
not legal advice; open questions for the owner are listed at the end.

## Datasets

<!-- BEGIN GENERATED: licensing -->
| Dataset | Source licence | Licence of this repository's files | Redistribution | Attribution required | Conditions |
|---|---|---|---|---|---|
| `natural-earth-admin1-simplified` | Public domain (Natural Earth terms of use) | `LicenseRef-NaturalEarth-PD AND CC0-1.0` | **yes** | no (given anyway) | – |
| `natural-earth-admin1-adjacency` | Public domain (Natural Earth terms of use) | `LicenseRef-NaturalEarth-PD AND CC0-1.0` | **yes** | no (given anyway) | – |
| `grid-mercator-v1` | Original work | `CC0-1.0` | **yes** | no (given anyway) | – |
| `terrain-natural-earth-1-hr` | Public domain (Natural Earth terms of use) | `LicenseRef-NaturalEarth-PD AND CC0-1.0` | **yes** | no (given anyway) | – |
| `relief-natural-earth-sr-hr` | Public domain (Natural Earth terms of use) | `LicenseRef-NaturalEarth-PD AND CC0-1.0` | **yes** | no (given anyway) | – |
| `satellite-nasa-blue-marble-ng` | NASA imagery: generally not subject to copyright in the United States; acknowledgement and no-endorsement conditions | `LicenseRef-NASA-Imagery` | **conditional** | yes | Acknowledge NASA Earth Observatory as the source.; State or imply no NASA endorsement.; No NASA insignia/logotype.; Copyright status outside the United States is not addressed by NASA; users abroad should check local law. |
| `hydrography-natural-earth-inland-water` | Public domain (Natural Earth terms of use) | `LicenseRef-NaturalEarth-PD AND CC0-1.0` | **yes** | no (given anyway) | – |
| `coastline-garabogazkol-osm-extract` | ODbL 1.0 (contents DbCL 1.0) | `ODbL-1.0` | **conditional** | yes | Attribute OpenStreetMap contributors.; Keep ODbL 1.0 (share-alike) for this file and any derivative database.; Offer the database or the method of derivation (ODbL 4.6): the object history URLs are in each feature. |
| `admin1-osm-coastline` | ODbL 1.0 (OSM) + public domain (NE) + per-file gbOpen licences | `ODbL-1.0` | **no** | yes | Rebuild with the default allow-list, or obtain a legal decision on the review list. |
| `elevation-terrarium` | Per source: public domain (USGS SRTM/GMTED/3DEP, NOAA ETOPO1), CC BY 4.0 (Geoscience Australia, Kartverket), CC BY 3.0 NZ (LINZ), CC BY 3.0 AT, OGL-Canada, OGL v3 (UK EA), EU-DEM (Copernicus), INEGI free use, ArcticDEM unlicensed | `LicenseRef-TerrainTiles-MultiSource` | **no** | yes | – |
<!-- END GENERATED: licensing -->

## Sources and their roles

| Source | Licence | Verdict | Role here |
|---|---|---|---|
| Natural Earth (vector 5.1.2, rasters NE1_HR_LC_SR_W_DR and SR_HR) | Public domain | **Redistributable** | Published derivatives |
| OpenStreetMap (land polygons; Garabogazköl extract) | ODbL 1.0 | **Conditional**: attribution + share-alike + offer of the database or method | Extract published under ODbL; full coastline layer blocked (see below) |
| geoBoundaries gbOpen | Per file (14 different statements) | **Conditional, file by file** | Only in the blocked candidate |
| NASA Blue Marble NG via GIBS | NASA imagery guidelines | **Conditional**: credit, no endorsement, no insignia; US-copyright basis | Published overview + tiles |
| Terrain Tiles (AWS; SRTM, GMTED2010, 3DEP, ETOPO1, EU-DEM, ArcticDEM, CDEM, Geoscience Australia, INEGI, LINZ, Kartverket, Austria DGM, UK EA) | Per source | **Not redistributed** (mixed terms; some entries say "All rights reserved") | Fetch script only |
| NOAA/NESDIS IMS, NOAA Aviation Weather Center, other live feeds | US Government works / per feed | Out of scope (runtime only) | None |
| GSHHG 2.3.7 | LGPL-3.0-or-later | Not distributed | QA reference only |
| ESA WorldCover 2021 v200 | CC BY 4.0 | Not distributed | QA reference only |

## Merged OSM + gbOpen candidate

The higher-detail admin-1 layer ("Admin-1 clipped to the OpenStreetMap coastline") is an ODbL Derivative Database
of OpenStreetMap that also contains geometry derived from geoBoundaries gbOpen files: gbOpen boundaries split 617
coastal land components, and gbOpen membership decided the assignment of others. Publishing it under ODbL 1.0
requires every contributing gbOpen file's licence to allow redistribution of an adaptation under ODbL.

| gbOpen licence statement | Files | Verdict | Reason |
|---|---|---|---|
| Open Data Commons ODbL 1.0 | 52 | allowed | Same licence (mostly OSM-derived) |
| Public Domain | 34 | allowed* | No conditions. *Several cite Wikimedia Commons as licence source; geoBoundaries' claim is taken at face value. |
| CC BY 4.0 (two spellings) | 40 | allowed | Adaptations may carry another licence if attribution is given and no further restrictions are imposed on the original |
| CC0 1.0 | 5 | allowed | Waiver |
| ODC PDDL 1.0 | 1 | allowed | Public-domain dedication |
| CC BY 3.0 IGO | 48 | **owner decision** | Adaptation permitted, but whether it may be offered under ODbL is not explicit; IGO dispute-resolution and immunity clauses |
| CC BY 3.0 ("License", unported/unspecified) | 7 | **owner decision** | Version/port not identified by geoBoundaries |
| CC BY 2.5 Generic | 3 | **owner decision** | Older CC; compatibility with ODbL share-alike not stated |
| Open Government Licence v3.0 (UK) | 1 | **owner decision** | Official page not re-verified in this session |
| Open Government Licence – Canada 2.0 | 1 | **owner decision** | Not re-verified |
| Etalab Open License 2.0 | 1 | **owner decision** | Not re-verified |
| Data licence Germany – Attribution 2.0 | 1 | **owner decision** | Not re-verified |
| Singapore Open Data Licence 1.0 | 1 (SGP) | **excluded** | Sub-licensing limited to users of your application; downstream users get no rights; indemnity; termination – incompatible with ODbL redistribution |

Six countries were already excluded by the source game's build (ShareAlike or bespoke licences: AUT, CHE, GRD,
GRL, KNA, XKX). The per-file list is in `provenance/geoboundaries-gbopen-files.json`; the allow/review/exclude lists
that the pipeline enforces are in `config/pipeline.toml` `[coast]`.

**Clean route:** rebuild with `scripts/coast` using the default allow-list (132 files), which yields an ODbL
database whose inputs are all verified. Islands and coastal slivers in the 63 excluded countries then stay
unassigned (listed for manual review) instead of being assigned by gbOpen evidence.

## Open questions for the owner

1. **Coastline candidate**: rebuild with the allow-list only (recommended), or obtain legal advice on CC BY 3.0 IGO /
   CC BY 2.5 / CC BY 3.0 / national open-government licences and then release the full layer under ODbL?
2. **CC0 for processing contributions** on Natural Earth derivatives and for metadata/specifications: confirm (the
   alternative is to state "public domain, no additional terms" without CC0).
3. **Documentation licence**: CC BY 4.0 chosen for prose; confirm or choose another.
4. **NASA imagery outside the US**: NASA's guidelines address US copyright only. Keep the satellite layer as a
   release asset with the conditions stated, or restrict it?
5. **Code-of-conduct contact**: provide an enforcement contact address (CODE_OF_CONDUCT.md currently points to
   GitHub private reporting).
