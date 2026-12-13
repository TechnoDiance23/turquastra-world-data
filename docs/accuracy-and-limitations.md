# Geographic accuracy and limitations

## Disputed and de facto boundaries

All administrative boundaries, names and country assignments are taken unchanged from Natural Earth, which
generally depicts de facto control and documents its editorial choices on its website. **Turquastra World Data
does not express any opinion concerning the legal status of any country, territory, city or area, or of its
authorities, or concerning the delimitation of its frontiers or boundaries.** The `border_type = international`
value in the adjacency table only means that two regions have different Natural Earth admin-0 codes; it does not
imply recognition of any border or state. Users who need a particular official view (for example a national
mapping agency's) must apply it themselves.

## Positional accuracy

| Dataset | Indicative accuracy | Notes |
|---|---|---|
| Admin-1 boundaries | Natural Earth 1:10m nominal scale; simplification moves vertices by up to ~0.08° in places | For small-scale (world/continent/country) mapping only. Coastlines are Natural Earth's generalised coast. |
| Adjacency | Derived from 1:10m source geometry | Neighbours separated by Natural Earth slivers > ~110 m are missed; `near_within_tolerance` pairs may be across very narrow water. |
| Terrain / relief / satellite | ≈ 1.96 km per detail pixel at the equator (Mercator: ground size shrinks with cos φ); sources are ~1.85 km (Natural Earth, 1/60°) and ~500 m (Blue Marble) | Mercator crop excludes latitudes north of 83.63° N and south of 80.00° S. |
| Inland water | ≈ 4.9 km per pixel at the equator | Small lakes and rivers are exaggerated or absent; G is not depth. |
| Coastline candidate (blocked) | Grid of ~611 m at the equator | About 3.4% of the OSM land mask (Antarctic ice shelves, Greenland islets, Aral Sea bed) is not assigned to any region. |

## Temporal coverage

Natural Earth 5.1.2 (boundaries as of that edition); Blue Marble NG: 2004 composite;
OpenStreetMap extract: object versions cited in each feature.

## Not suitable for

Navigation, legal or cadastral use, boundary delimitation, emergency response, or any use where errors of
kilometres matter. The data is provided as is, without warranty (see the providers' own disclaimers).
