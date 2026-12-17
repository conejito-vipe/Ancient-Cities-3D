# Angkor Wat (Angkor Wat)

Status: in progress. Stage A (overview) built, no viewer yet.

All development of this city's model lives in this folder and is edited only here:

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON), with sources and assumptions (`QUELLEN_UND_ANNAHMEN.md`) |
| `modell/` | `angkor_wat_stufe_a.blend` and `.glb` (stage A) |
| `skripte/` | `build_stufe_a.py` (bpy build), `render_stufe_a.py` (preview renderings) |
| `viewer/` | Viewer sources (not yet created) |
| `renderings/` | Preview renderings (stage A: overview, causeway/gopura) |

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).

## Build

    python3 angkor-wat/skripte/build_stufe_a.py      # needs bpy (pip install bpy)
    python3 angkor-wat/skripte/render_stufe_a.py 24  # optional previews
