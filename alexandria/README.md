# Alexandria (Alexandria)

Status: in progress. Stage A (rough model) is built; no viewer yet.

Stage A contains terrain and sea (synthetic 10 m DEM, meshed at 20 m), Pharos, Heptastadion, Königsviertel, Serapeion, the Kom el-Dikka theatre (marked late antique), Canopic Street with 400 columns, three cameras and three light presets from the data set. Open points: `daten/korrekturen.md`.

Build (from this folder):

    python3 skripte/generate_dem.py                       # DEM, only once or after changes
    python3 skripte/build_stufe_a.py build modell         # .blend and .glb (needs bpy)
    python3 skripte/build_stufe_a.py render modell        # previews to renderings/stufe_a/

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
