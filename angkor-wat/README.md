# Angkor Wat (Angkor Wat)

Status: in progress. Stage A (overview) and stage B (medium detail) built, browser viewer included.

All development of this city's model lives in this folder and is edited only here:

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON), with sources and assumptions (`QUELLEN_UND_ANNAHMEN.md`) |
| `modell/` | `angkor_wat_stufe_a.blend`/`.glb` (stage A), `angkor_wat_stufe_b.blend`/`.glb` (stage B) |
| `skripte/` | `build_stufe_a.py`, `build_stufe_b.py` (bpy builds), `render_vorschau.py` (previews), `build_viewer.py` (viewer) |
| `viewer/` | Viewer: `index.template.html`, built `index.html` and `model.b64.txt` (stage B) |
| `renderings/` | Preview renderings for stages A and B |

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).

## Build

    python3 angkor-wat/skripte/build_stufe_a.py          # stage A, needs bpy (pip install bpy)
    python3 angkor-wat/skripte/build_stufe_b.py          # stage B
    python3 angkor-wat/skripte/render_vorschau.py -- b 24  # previews (a or b, samples)
    python3 angkor-wat/skripte/build_viewer.py           # viewer from stage B glb
    python3 tools/build_site.py                          # site incl. viewer
