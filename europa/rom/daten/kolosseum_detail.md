# Colosseum detail model: sources and assumptions

Script: `europa/rom/skripte/kolosseum_detail.py`. Stills: `europa/rom/renderings/kolosseum_*.jpg`. The model is separate from stages A-D; a light version of it is used in the web viewer (see below).

## Sourced

| Item | Value in model | Source |
|---|---|---|
| Plan | 189 x 156 m, 80 bays | Wikipedia (Platner & Ashby: 188 x 156 m) |
| Height of outer wall | 48.5 m | Platner & Ashby |
| Arches, ground floor | 4.20 m wide, 7.05 m high | Platner & Ashby |
| Arches, 2nd / 3rd storey | 6.45 m / 6.40 m high | Platner & Ashby |
| Piers | 2.70 m deep; 2.4 m wide in the source, about 2.6 m here (perimeter / 80 minus arch) | Platner & Ashby |
| Entablatures | 2.35 / 2.10 m; 3rd storey 2.10 m assumed equal | Platner & Ashby |
| Attic zones | 2nd storey 2.35 m, 3rd 1.95 m, 4th 2.10 m | Platner & Ashby |
| Orders | Tuscan, Ionic, Corinthian half columns; flat Corinthian pilasters on top | the-colosseum.net |
| 4th storey | window in every second bay, bronze shields between, three corbels per bay (240 masts) | Platner & Ashby; the-colosseum.net; Wikipedia |
| Statues | in the arches of the 2nd and 3rd storeys | Wikipedia |
| Second wall | 5.80 m behind the outer wall, next one 4.50 m further | Platner & Ashby |
| Podium | about 4 m above the arena | Platner & Ashby |
| Seating | about 20 rows, then about 16 rows, then a 5 m wall; colonnade on top | Platner & Ashby |
| Pavement | 17.50 m wide | Platner & Ashby |

Sources disagree on the arena: 87 x 55 m (Wikipedia, used here), 86 x 54 m (Platner & Ashby), 76 x 44 m (the-colosseum.net).

## Assumptions (no source found or not checked)

Column diameters and spandrel heights; height of the 4th-storey entablature (chosen so that the total is 48.5 m); row depth and height (0.66 x 0.48 m, about 36 degrees; source gives 37); six rows above the 5 m wall; colonnade dimensions and materials; number and position of stairs and doors; canopies of the two boxes; length and hanging of the awning strips; appearance of statues, spectators and passers-by; paving pattern; colours and weathering. Trees and houses around the building are a simplified setting, not a reconstruction. The hypogeum is not modelled (covered by the arena floor).

## Sources and licences

- S. B. Platner, T. Ashby, *A Topographical Dictionary of Ancient Rome* (1929): https://the-colosseum.net/docs/Colosseo(Platner%20&%20Ashby,%201929).pdf
- https://the-colosseum.net/wp/en/numbers/ and https://the-colosseum.net/wp/?p=67
- https://en.wikipedia.org/wiki/Colosseum
- Textures: ambientCG (CC0) Travertine009, Travertine013, Bricks060, Wood051, Plaster001, Ground054, Ground080, Fabric030
- Sky: Poly Haven (CC0) kloofendal_48d_partly_cloudy_puresky

## Web version

`skripte/kolosseum_detail.py --web` exports one light bay per part (`viewer/kolosseum.b64.txt`, about 270 KB); `skripte/kolosseum_viewer.js` repeats and bends them along the ellipse in the browser. It replaces the simple rings of stage D in the viewer only; `rom_stufe_d.blend/.glb` are unchanged. About 500,000 triangles plus up to 12,000 instanced spectators (5,000 on phones). `skripte/kolosseum_texturen.py` bakes the block and sand textures from ambientCG CC0 maps.

Assumption: the ground is levelled at 18 m under and around the building; the control-point terrain is a tilted plane there (13 to 23 m). Viewer light: sun 40 degrees high in the south-west, chosen for the picture, not for a date.

## Terraces (23 December 2026)

`skripte/planum.py` levels the control-point terrain under the Forum, Trajan's Forum, Palatine, Baths of Trajan, Pantheon, Arch of Titus and Colosseum. Before, buildings stood on the highest terrain point and hung up to 30 m above the slope. Levels are the median terrain height (Forum 14 m, Colosseum 18 m); they are model decisions, not sourced ancient levels.
