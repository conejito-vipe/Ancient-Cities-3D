# Timgad, stage A: what the model shows and what is assumed

Date shown: about AD 215 (decision of the project owner, 24 December 2026). Sources Qxx: [recherche/quellen.csv](recherche/quellen.csv).

## Switches in the viewer

| Switch | At the start | Content |
|---|---|---|
| Later buildings (after 215) | off | Byzantine fort (539), west basilica and monastery, north basilica, cemetery church, chapel of John, two smaller churches, late city wall, fountain of Liberalis, library of Rogatianus |
| Date uncertain | on | several baths, clothes market, temple of Saturn, houses in the northern suburb and at the Lambaesis gate |
| Roofs (except houses) | on | roofs of public buildings; houses keep theirs because they have no interiors yet |

When the later buildings are on, the water sanctuary (finished 213) disappears because the fort stands on it. An ordinary house (assumption) stands on the plot of the library while they are off.

## Measured

- Position and outline of public buildings and of the 132 grid cells: own measurement on plan DZ-194 (OGEBC/UNESCO), fitted to OpenStreetMap; check against OSM 0.3–1.6 m. The plan is not in the repository.
- Terrain: Copernicus GLO-30, present-day surface.
- Column heights, orders, room sizes and the arch: excavation reports where `recherche/bauwerke.csv` gives a value.

## Assumed (confidence C)

- Heights of all buildings without a value in `bauwerke.csv`; vault shapes and vault heights of the baths; all heights of the later buildings.
- Houses: division of a cell into one to four houses, courts, storeys, doors, windows, roofs, wall colours. Named houses have the documented outline and court, the rest is assumed. Stairs to upper floors are thought to be inside.
- Tile roofs, plaster colours, colour of the limestone and sandstone parts.
- Porticoes follow the slope in sections; their roofs therefore step.
- Statues: figure types and exact places of several bases. The four-horse chariot on the Arch of Trajan is a conjecture of the excavators.
- Temples of the water sanctuary: elevation. Fort: height of the walls and barracks.
- Streets outside the town ±3 m; fields, orchards, trees and shrubs.
- Terrain under large buildings is levelled; the embankments around the levelled areas are not documented.

## Not in stage A

- No interiors. Doors are closed.
- No people, carts, stalls or inscriptions.

## Plausibility check

`skripte/pruefung.py` runs with every build: 398 doors, 2,255 windows and 139 blocks, no open hits. It tests space in front of doors, thresholds, window height, overlaps and terrain above streets. Kleine_Ostthermen, Unsicher_Nordostthermen and Spaet_Bibliothek are exempt from the overlap test against their own grid cell, because they stand on it.

---

Deutsch: Das Modell zeigt Timgad um 215 n. Chr. Spätere Bauten sind beim Start ausgeblendet und lassen sich zuschalten; dann verschwindet das Quellheiligtum, weil die Festung darauf steht. Lage und Umrisse sind gemessen; Höhen, Häuser, Dächer, Farben und Bewuchs sind überwiegend angenommen. Innenräume fehlen in Stufe A.
