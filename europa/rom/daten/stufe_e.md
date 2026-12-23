# Rome, stage E: sources and assumptions

Script `skripte/build_stufe_e.py` (parts: `tools/detail_kit.py`), terraces `skripte/planum_e.py`, browser code `tools/detail_viewer.js`. Period c. AD 100-150. The Colosseum is a separate model: `kolosseum_detail.md`.

## Sourced sizes used

| Building | Values | Source |
|---|---|---|
| Pantheon | interior 43.3 m, wall 6.4 m, oculus 9.1 m, 5 x 28 coffers, 8 + 2 x 4 granite columns (shaft 11.9 m, 1.5 m thick), door 4.45 x 7.53 m, seven steps (1.30 m), front to the north | Wikipedia: Pantheon, Rome |
| Trajan's Forum | square 91 x 120 m, marble paving, porticoes, exedrae, southern arch, libraries, three-storey eastern market | Wikipedia: Trajan's Forum |
| Basilica Ulpia | 117 x 55 m, floor 1 m above the square, three porches, bronze tiles | Wikipedia: Basilica Ulpia |
| Trajan's Column | pedestal 6.16 m, shaft 26.92 m, diameter 3.695 m, 23 turns, 35.07 m to the top | Wikipedia: Trajan's Column |
| Circus Maximus | 621 x 118 m, twelve gates, three posts at each end, eggs and dolphins, obelisk | Wikipedia; project file (28 m height: ancientromelive.org) |
| Temple of Castor and Pollux | podium 32 x 49.5 x 7 m, 8 x 11 Corinthian columns | Wikipedia |
| Basilica Julia | central hall 82 x 18 m, five aisles, two arcaded storeys | Wikipedia |
| Basilica Aemilia | interior nearly 100 x 30 m, portico, shops | Wikipedia |
| Curia Julia | interior 25.2 x 17.61 m, corner buttresses, marble below, stucco above | Wikipedia |
| Palace | stadium garden 160 x 48 m; total 210 x 160 x 24 m from the project file | Wikipedia: Palace of Domitian; project file |
| Baths of Trajan | 330 x 340 m, enclosure on three sides, large southern exedra, room sequence, three cross vaults on eight columns, rotundas | Wikipedia: Baths of Trajan |
| Arch of Titus | 13.50 x 4.75 x 15.40 m, opening 5.36 x 8.30 m, attic 4.40 m | Platner & Ashby 1929 via ancientromelive.org |

## Conflict and deliberate deviation

Wikipedia gives about 50 m for the roof of the Basilica Ulpia; the model has 34.7 m above the basilica floor level, so that Trajan's Column stays visible above it. No further source was checked.

## Assumptions

- All dwellings (839 blocks in eight variants), side streets, gardens and trees: character of the city, not documented buildings.
- Overall sizes of the Basilica Julia (101 x 49 m), temples of Saturn, Vespasian and Divus Iulius, Rostra; heights of most buildings; column diameters.
- Palace rooms other than the stadium garden; interior of the baths; forecourt of the Pantheon; statues, chariots, colours, awnings, shutters.
- Trajan's Forum and the Baths are turned to the map axes; their real axes are oblique.
- The temple of the deified Trajan is left out: its existence and position are disputed.
- Course and width (88 m) of the Tiber outside the project data; water level 4.6 m.
- Hills on the horizon: position and height approximate the Alban, Tiburtine and Sabine mountains and the Janiculum; not measured terrain.
- Terrain: control-point model, levelled under large buildings and graded along the streets.

- People: 957 standing figures in groups and 394 passers-by; number, places, dress colours and routes are assumptions. Statue types (togatus, commander, draped woman, rider, four-horse chariot) are generic; which statue stood where is not documented here. Figures and their sources: `tools/figures/README.md`.

## Checks

The build script stops if a street surface lies below the terrain or a street edge ends above it (last run: surface 0.08 to 2.55 m above the terrain mesh, lower edges at least 1.14 m below it).

## Licences

Textures: ambientCG (CC0) Travertine009, Bricks060, Plaster003, Marble001, Grass004, Ground037, Ground054, Rock030; tiles, road and block patterns are procedural (`tools/detail_textures.py`).

Links: https://en.wikipedia.org/wiki/Pantheon,_Rome, https://en.wikipedia.org/wiki/Trajan%27s_Forum, https://en.wikipedia.org/wiki/Basilica_Ulpia, https://en.wikipedia.org/wiki/Trajan%27s_Column, https://en.wikipedia.org/wiki/Circus_Maximus, https://en.wikipedia.org/wiki/Temple_of_Castor_and_Pollux, https://en.wikipedia.org/wiki/Basilica_Julia, https://en.wikipedia.org/wiki/Basilica_Aemilia, https://en.wikipedia.org/wiki/Curia_Julia, https://en.wikipedia.org/wiki/Palace_of_Domitian, https://en.wikipedia.org/wiki/Baths_of_Trajan
