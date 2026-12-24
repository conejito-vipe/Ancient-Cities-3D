# Detail standard for all cities

Set by the project owner on 23 December 2026: the detailed Colosseum (`europa/rom/renderings/kolosseum_*.jpg`) is the level of detail for **every** city, and for everything in it: buildings, streets, terrain, trees, mountains, grass, sand. Plain boxes, cones and flat single-colour ground are interim states only.

## What it means

| Element | Required |
|---|---|
| Buildings | Real geometry for arches, columns (base, shaft, capital), entablatures, cornices, steps, doors, windows, roofs with tiles. Main sizes from sources; everything else listed as an assumption. |
| Ordinary houses | Walls with openings, cornices, tiled roofs, varied heights and colours. |
| Streets and paths | Paving with visible slabs, kerbs or pavements. They follow the terrain every few metres, never float above it and never disappear in it; the build script checks this against the terrain mesh. |
| Terrain | Different ground types (grass, dry grass, earth, sand, rock) by slope and use; no uniform colour. |
| Horizon | Mountains or sea around the model, no visible edge of the terrain plate. |
| Plants | Species that fit the place, with trunk, branches and foliage; grass and shrubs near the viewer. |
| Light | Low sun with clear shadows; nothing overexposed. |
| People | Where they show scale or use. |

## Rules

1. **Nothing floats, nothing sinks.** This includes streets, paths, stairs, trees and people. Large buildings stand on levelled terraces (see `europa/rom/skripte/planum.py`). Check every model for gaps between building and ground before publishing.
2. **Sources first.** Model only from sources; official bodies take precedence when sources disagree. List sources and assumptions in the city's `daten/` folder.
3. **It must run on a phone.** Repeat parts as instances, export one bay instead of eighty, keep textures at 1024 px or below, show crowds only up close. Guide value: at most about 1.5 million triangles in view on a phone.
4. **Orient faces outwards**, otherwise the browser draws false shadows.
5. **Look at it.** Check at least one overview, one street-level view and one close-up per area as an image, in desktop and phone format.
6. Textures and photos only with a checked licence (CC0 preferred), listed with source.
7. **Plausibility check before every publication.** The build script tests the finished scene and prints a list; every hit is fixed or named in the city's `daten/` file. Working example: `asien/priene/skripte/pruefung.py`. Checked at least:
8. **Roofs are closed and joined.** Every outer wall and gable reaches the underside of the roof; no inner wall sticks out through the tiles. Halls, shops and wings that belong together share one ridge or join in hipped corners, and rows along a sloping street follow the slope without gaps. The check `dachkanten()` in `asien/ephesos/skripte/pruefung_i.py` finds open edges; use it in every city.
   - **Doors:** free space of 0.9 m on both sides (no furniture, column, fountain or cart), no wall behind them, no drop at the threshold without steps. Every room can be reached from the street.
   - **Furniture:** not in walls, columns or other furniture; beds, chests and looms under a roof, never in an open court.
   - **Windows:** not underground, not against a neighbour's wall. Painted interior walls do not face the street.
   - **Upper floors** have a stair. **Buildings** do not overlap each other or a street.
   - **People, animals, statues, plants:** not inside walls or each other, feet on the ground; tree crowns not inside houses.
   - After the numbers, look at interiors with the roofs switched off: numbers alone miss errors.

## Deutsch (Kurzfassung)

Vorgabe des Projektinhabers vom 23.12.2026: Der Detailgrad des neuen Kolosseums gilt für **alle** Städte und für alles darin: Gebäude, Straßen, Gelände, Bäume, Berge, Gras, Sand. Einfache Quader, Kegel und einfarbiger Boden sind nur Zwischenstände. Nichts schwebt, nichts versinkt, auch Wege, Treppen und Bäume nicht; Maße nur nach Quellen, Annahmen werden aufgeführt; es muss auf dem Handy laufen; jedes Ergebnis wird als Bild geprüft.

**Plausibilitätsprüfung (Vorgabe vom 24.12.2026):** Vor jeder Veröffentlichung prüft das Bauskript die fertige Szene: Türen frei und begehbar, jeder Raum erreichbar, Möbel nicht in Wänden, vor Türen oder im Freien, Fenster nicht vor Mauern, Obergeschosse mit Treppe, keine Überlappungen, Menschen, Statuen und Pflanzen nicht in Mauern. Danach Innenräume ohne Dach ansehen. Jeder Treffer wird behoben oder in `daten/` genannt.
Dächer: Wände und Giebel reichen bis unter das Dach, Innenwände stoßen nicht durch die Ziegel, zusammengehörige Dächer liegen in einer Flucht und sind verbunden. Zurück-Knopf oben links und gemeinsame Kollision (`tools/walk_core.js`) in jeder Stadt.

## People, statues, animals and the avatar (all cities)

The detail level applies to every element, without exception.

- Every city uses the shared figures from `tools/figures/`: people, statues, riders, horses and the walk-through avatar. No city keeps figures made of boxes, cylinders or cones.
- Bodies have correct anatomy (face, hands, feet) and natural poses. Clothing has real folds, simulated as fabric over the posed body.
- Dress, hair and colours follow the culture and period of the city (tunic, toga and stola for Rome; chiton and himation for Greek cities; the city's own dress elsewhere). The source goes into the city's `daten/` file; undocumented choices are marked as assumptions.
- Men, women, children and old people appear, in several poses and colours, so that no two neighbours look alike.
- Statues use the same bodies in marble or bronze, on a plinth, with clothing and pose that fit the documented type.
- The avatar is dressed for the city, walks with a real gait and casts a shadow.
- Figures have reduced versions for distance and phones; close to the viewer the full version is shown.

## Phone interface (binding for all cities)

The 3D view has priority. On phones every viewer shows the same interface, defined once in `tools/mobile_bar.py` and added by `tools/build_site.py`; no city builds its own.

- One slim, translucent bar at the bottom: Places, Map, Display, Walk (Exit during a walk). The camera coordinates (east, north, height) are always visible in a small box at the top right edge; a tap copies them. Nothing else stays on the screen permanently.
- A round back button at the top left edge always leads out of the city to the overview.
- Walking uses the shared collision in `tools/walk_core.js` (put into every viewer by `build_site.py`): the walker slides along walls and frees himself if he is caught.
- Places, map, layers, language, light/dark, notes, sources and the way back to the overview are in a sheet that opens from the bar and closes on a tap into the scene.
- During a walk only a translucent stick (left) and a small jump button (right) are added. Hints appear for a few seconds, without keyboard or mouse shortcuts.
- At least 80 % of the scene stays free, in portrait and landscape.
- New controls go into the sheet, never on top of the scene. Desktop keeps its panels.
