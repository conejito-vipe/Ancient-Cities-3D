# Athens (Athen)

Status: in progress. Stage B (Texturen, Details, Vegetation, Copernicus-DEM für das Gelände) gebaut; Viewer unter `viewer/` (Rundgang nicht im Headless-Test geprüft).

Builds: `python3 athen/skripte/build_stufe_b.py build` (dann `render`), Viewer: `python3 athen/skripte/build_viewer.py`. DEM neu erzeugen: `python3 athen/skripte/make_dem_athen.py <Pfad/zur/Copernicus_DEM.tif>`.
Stage A (`build_stufe_a.py`) bleibt als Vorstufe erhalten.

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
