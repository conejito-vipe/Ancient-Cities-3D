# Athens (Athen)

Status: in progress. Stage A (Gelände-Näherung, Akropolis, Unterstadt, Straßen als vereinfachte Volumen) gebaut; Viewer und Texturen folgen.

Stage A build: `python3 athen/skripte/build_stufe_a.py build`, previews: `... render`.

All development of this city's model lives in this folder and is edited only here:

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON, DEM), with sources |
| `modell/` | `.blend` and `.glb` files per stage |
| `skripte/` | Blender build scripts (`bpy`) |
| `viewer/` | Viewer sources (template, views, textures, model payload) |
| `renderings/` | Preview renderings |

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).
