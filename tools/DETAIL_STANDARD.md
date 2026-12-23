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

## Deutsch (Kurzfassung)

Vorgabe des Projektinhabers vom 23.12.2026: Der Detailgrad des neuen Kolosseums gilt für **alle** Städte und für alles darin: Gebäude, Straßen, Gelände, Bäume, Berge, Gras, Sand. Einfache Quader, Kegel und einfarbiger Boden sind nur Zwischenstände. Nichts schwebt, nichts versinkt, auch Wege, Treppen und Bäume nicht; Maße nur nach Quellen, Annahmen werden aufgeführt; es muss auf dem Handy laufen; jedes Ergebnis wird als Bild geprüft.
