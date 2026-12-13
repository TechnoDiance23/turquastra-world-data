# Elevation

No elevation data is stored or redistributed in this repository.

The source game reads Terrarium-encoded tiles from **Terrain Tiles on AWS Open Data**
(<https://registry.opendata.aws/terrain-tiles/>), produced by Mapzen's tilezen/joerd from many national and global
DEMs. Their terms differ by source (public domain USGS/NOAA products, CC BY variants, Open Government Licences,
INEGI terms, and entries marked "All rights reserved" in the required attribution), so this project does not
re-host them.

To use them, fetch what you need from the official bucket:

```sh
cd scripts
python -m twd.terrarium --bbox <west> <south> <east> <north> --zoom <0-12> --out ../.cache/terrarium
```

The script writes the tiles, a `manifest.json` with each tile's URL and SHA-256, and an `ATTRIBUTION.txt` that you
must keep with any product made from them. Decode heights with `twd.terrarium.decode`
(metres = R × 256 + G + B / 256 − 32768).
