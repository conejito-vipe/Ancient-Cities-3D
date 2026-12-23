# Angkor Wat (Angkor Wat)

Status: in progress. Stages A to D built (C: details and CC0 materials, D: interiors and a CC BY 2.0 relief photo). Browser viewer for stage D.

All development of this city's model lives in this folder and is edited only here:

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON), with sources and assumptions (`QUELLEN_UND_ANNAHMEN.md`) |
| `modell/` | `angkor_wat_stufe_a/b/c/d.blend` and `.glb` per stage, `tex/` (textures for stage C) |
| `skripte/` | `build_stufe_a/b/c/d.py` (bpy builds), `prepare_textures.py` (CC0 textures), `render_vorschau.py` (previews), `build_viewer.py` (viewer) |
| `viewer/` | Viewer: `index.template.html`, built `index.html` and `model.b64.txt` (stage D) |
| `renderings/` | Preview renderings for stages A and B |

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).

## Build

    python3 asien/angkor-wat/skripte/build_stufe_a.py            # needs bpy (pip install bpy)
    python3 asien/angkor-wat/skripte/build_stufe_b.py
    python3 asien/angkor-wat/skripte/prepare_textures.py         # downloads CC0 sets (ambientCG) and tints them
    python3 asien/angkor-wat/skripte/build_stufe_c.py
    python3 asien/angkor-wat/skripte/build_stufe_d.py
    python3 asien/angkor-wat/skripte/render_vorschau.py -- d 16  # previews (a, b, c or d)
    python3 asien/angkor-wat/skripte/build_viewer.py             # viewer from stage D glb
    python3 tools/build_site.py                            # site incl. viewer (city.json "viewer": true)
