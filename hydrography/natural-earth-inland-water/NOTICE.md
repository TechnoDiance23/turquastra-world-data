# Inland water mask (Natural Earth lakes and rivers) – notice

- **Sources:** Natural Earth 1:10m Lakes + Reservoirs, Lakes supplements (Europe, North America) and Rivers + lake centerlines, version 5.1.2, by Natural Earth (NACIS).
- **Source licence:** public domain (<https://www.naturalearthdata.com/about/terms-of-use/>, checked 2026-12-13).
- **Modification:** rasterised onto the cropped spherical-Mercator grid (8192 × 6943 px); channels R = water cover, G = lake-interior proxy (not bathymetry), B = river line flag. Reproduced byte-for-byte from the pinned sources by `python -m twd.water`.
- **This derivative:** processing contributions dedicated under CC0 1.0; Natural Earth data remains public domain.
