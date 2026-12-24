# Ephesos, stage I: the whole city in the detail standard (c. AD 150)

Built with `skripte/build_stufe_i.py` (Blender as a Python module), page with `skripte/build_viewer.py`. The older stage H (`modell/ephesos_stufe_h.*`) stays in the repository unchanged.

## What is new compared with stage H

- Positions come from OpenStreetMap footprints. The coordinates in the older project data set v5 were wrong in several places (the stadium by about 300 m; the Terrace Houses and the Baths of Scholastikia lay across Curetes Street).
- Terrain is measured (Copernicus DEM GLO-30), not synthetic. Large buildings stand on levelled terraces; streets are cut and filled along their course.
- About 740 houses, of which the courtyard houses have furnished rooms, colonnades along the main streets, about 2,700 trees, about 1,480 standing or sitting people and 204 passers-by.

## Sources

| Subject | Source | Licence |
| --- | --- | --- |
| Footprints, walls, streets | OpenStreetMap contributors, extract in `osm/` | ODbL 1.0 |
| Terrain | Copernicus DEM GLO-30, `ephesos_dem_cop30_10m.asc`, `ephesos_umland_200m.asc` | © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved |
| Sizes, dates, materials | project data set v5, `ephesus_alles_komplett_v5.json`, with the references listed there | as stated there, often unconfirmed |
| People, statues, horses | `tools/figures/README.md` (MakeHuman, Poly Haven) | CC0 |
| Textures | ambientCG; tiles, roads, blocks and mosaic are procedural | CC0 |

## Time slice

The model shows the city around AD 150. Left out because they are later: the Church of Mary (its site shows the precinct of the Olympieion), the Gate of Heracles, the Tetrakionion of the Arcadiane, the late antique houses and churches. The Harbour Street is shown with colonnades, although its name and its last form are late antique.

## Assumptions

- Elevations, roofs and upper storeys of nearly all buildings; interiors of the library, Odeon, baths and houses; colours and wall paintings; mosaic patterns.
- All houses outside the Terrace Houses, the side streets and the shops behind the colonnades. Eight house units stand for the Terrace Houses; their real plans are not reproduced.
- Course of the city wall on Panayırdağ and all tower positions; the shoreline and quays west of the harbour baths.
- Vegetation: number, places and species.
- People: number, places and routes. They wear the generic Roman dress of the shared figures. Which statue stood where is not documented here; statue types are generic.
- Small shifts to avoid overlaps between mapped footprints: Octagon, Gate of Mazeus and Mithridates, Hydreion, Pollio monument and the fountain at the theatre. The State Agora is 156 m long.
- The identification of the Serapeion and of the precinct of the Olympieion follows the usual names; both are debated.
- The hillside under the theatre and the Odeon is hollowed out to fit the seating.
- Street embankments reach up to 3.7 m where the 30 m terrain model does not follow the ancient ground.

## Checks

The build runs `skripte/pruefung_i.py`: overlaps of buildings, buildings and houses in streets, door height above the ground, terrain inside houses, colonnades and seating, floating houses and trees. It also checks that the space in front of every house door is free. Last run: 0 hits. In the browser, 82 houses (every ninth of each type) were entered with the avatar through the front door; all 82 worked. Street surfaces lie 0.10 to 3.69 m above the terrain, their lower edges at least 2.31 m below it.

Not checked: agreement of single buildings with excavation reports.
