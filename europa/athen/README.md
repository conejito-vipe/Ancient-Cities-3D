# Athens (Athen)

Status: live (since 17.12.2026). Stage A and B complete: textures, details, vegetation, Copernicus DEM terrain, Agora after ToposText (Tholos, Bouleuterion, Stoa of Attalos), marble roofs on Parthenon and Hephaisteion. Viewer under `viewer/`; walk mode not tested on a real device yet. Sources and decisions: `daten/README.md`.

Builds: `python3 europa/athen/skripte/build_stufe_b.py build` (dann `render`), Viewer: `python3 europa/athen/skripte/build_viewer.py`. DEM neu erzeugen: `python3 europa/athen/skripte/make_dem_athen.py <Pfad/zur/Copernicus_DEM.tif>`.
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
