# Stage E: what is attested, what is assumed

Time slice: about 100 BC. Research and sources: [`recherche/`](recherche/) (source numbers Q01 to Q28 in `quellen.csv`).

## Deliberate deviation

The western quarter was probably largely abandoned after about 140/130 BC (Q11, Q23). It is shown **inhabited** by decision of the project owner (23 December 2026). The viewer says so.

## Based on sources

| Part | Basis |
|---|---|
| Street grid, widths, gates, course of the walls | plan 1:1000 of 1904 (Q01), widths Q01 and Q03 |
| Heights inside the walls | 65 surveyed heights of 1904; Copernicus only in between |
| Walls and doors of about 60 plots in the west and on Theatre Street | plates XXI and XXII (Q28), see [`plan/`](plan/) |
| Temple of Athena | plan, columns, steps, entablature, roof slope 1:4, no pediment figures (Q01, Q03, Q05); unfinished in the west around 100 BC (Q03) |
| Altar, Athena stoa, agora stoas, Sacred Stoa, bouleuterion, sanctuary of Asklepios or Zeus, theatre, stadium, lower gymnasium, Demeter sanctuary, Egyptian sanctuary | main dimensions, column numbers and heights in `bauwerke.csv` |
| Colours of the proskenion, the temple ornaments and the first-style wall painting | Q01 pp. 117, 246–247, 308–326 (tones chosen) |
| Agora monuments | positions read from plate XIII (Q01), about ±1 m; choice of statues free |

## Assumptions

| Topic | Value in the model |
|---|---|
| City wall | walkway 6.8 m, acropolis 5.5 m, plus 1.5 m merlons. The research suggested 9 m; lower here so that the wall fits the visible remains and towers of 10.5 to 12.5 m. Loopholes, tower roofs and gate heights are free |
| Houses in unexcavated blocks | 131 houses in six types after the measured houses, some plots as gardens. Not excavated, additions |
| Roofs, wall heights, windows, upper floors | main rooms 4.6 to 5 m, others 3.3 to 3.75 m, about one roof in six two-storeyed; roof slope 15°; window size 0.79 × 0.52 m (Q01) |
| Gaps in the excavated plans | outer walls closed along the plot edge, courts added where none was drawn |
| Floor levels | one level per plot, taken from the street or slope beside it |
| Furniture, people, animals, goods | typical finds (Q01), positions free |
| Theatre | 42 rows modelled (sources name 22 + 25); upper part cut by the side walls of the plan; stage house upper floor plain; panel paintings free |
| Bouleuterion | hipped roof with trusses; form of the roof is disputed |
| Temple of Athena | state of the building site in the west, scaffold, crane; cult statue about 6 m, pose and colours free |
| Prytaneion, upper gymnasium | courtyard building on the known area, inner plan free |
| Lower gymnasium | rooms after the plan, roofs and heights partly free |
| Dentils, mouldings, coffers, lion heads | simplified, number of dentils free |
| Landscape | lagoon in the west, lake and marsh in the east, river arms: position free, water level 0.5 m; the plain is lowered against today |
| Plants | plane, poplar, willow, fig, almond, vine observed 1895–1898 (Q01); olive and cypress added as typical |
| Marble | light grey, less blue than described in Q02 so that details stay readable |

## Still open

- People and statues are simple own figures. The detail standard asks for the shared figures from `tools/figures/`; they exist since 24 December 2026 in Roman dress, Greek dress for Priene is still missing. They are placed under the names `Person_*` and `Statue_*` and can be swapped.
- Koenigs 2016 for the temple (roof, final measurements); licences of individual Commons photos.

## Terrain and licences

Copernicus DEM GLO-30, © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved. Grids: 15 m (±1.5 km) and 200 m (±13 km, `priene_umland_200m.asc`). Textures: [`texturen/README.md`](texturen/README.md).

## Checks (24 December 2026)

`skripte/pruefung.py` runs with every build (list of places: `build_stufe_e.py --fehler`). Result for 1,649 pieces of furniture, 1,679 doors, 1,217 windows and 1,631 rooms:

- Zero hits: furniture in front of doors, in walls, in columns, in each other or outdoors; doors against walls; columns in front of doors; windows underground or against a neighbour; painted walls facing the street; people, statues, plants, fountains and carts in walls or in the way.
- One threshold is 1.1 m high (x -246, y -65).
- Seven rooms of the excavated quarter have no way in, or the measured room centre lies in a wall: x/y -155/-60, -252/-92, -254/-98, -251/-98, -105/-134, -139/-135, -320/10. The plates show no door there.
- Added for access: about 100 doors that the plates do not show. 47 door gaps of the plates were closed because the floor levels of the model differ too much there or a wall stands behind them. Upper floors only where an inner wooden stair fits.
- Ground above floors: 120 of 579,314 cells (0.02 %), at most 0.7 m, at terrace edges.
- Triangles: 1.74 million in the whole scene, 0.59 million unique; about 1.2 to 1.7 million drawn per view, shadow pass included.
- Viewer tested without a real graphics card (headless Chromium). A real phone has not been tested.
