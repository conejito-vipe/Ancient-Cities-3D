# Rome (Rom)

Status: in progress. Stages A (blockout), B (details), C (CC0 textures, Pantheon interior) and D (interiors: Pantheon dome, Colosseum arena and tiers, Basilica Ulpia) built in `modell/`. Viewer in `viewer/`.

All development of this city's model lives in this folder and is edited only here:

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON, DEM), with sources |
| `modell/` | `.blend` and `.glb` files per stage (stages A, B, C) |
| `skripte/` | Blender build scripts (`bpy`) |
| `viewer/` | Viewer sources (template, views, textures, model payload) |
| `renderings/` | Preview renderings |

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).
