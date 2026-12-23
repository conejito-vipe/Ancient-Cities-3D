# Alexandria (Alexandria)

Status: in progress. Stage B (details, textures, viewer) is built. Not yet linked into the project site.

All development of this city's model lives in this folder and is edited only here:

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON, DEM), with sources and open points (`korrekturen.md`) |
| `modell/` | `.blend` and `.glb` per stage (A: rough model, B: details and textures) |
| `skripte/` | Blender build scripts (`bpy`), DEM and texture generators, viewer build |
| `viewer/` | Browser viewer (`index.html`, `model.b64.txt`, `tex/`) |
| `renderings/` | Preview renderings per stage |

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).

## Build (from this folder)

    python3 skripte/generate_dem.py                      # DEM (only after changes)
    python3 skripte/generate_textures.py                 # textures into viewer/tex/
    python3 skripte/build_stufe_b.py build modell        # .blend and .glb (needs bpy)
    python3 skripte/build_stufe_b.py render modell       # previews to renderings/stufe_b/
    python3 skripte/build_viewer.py                      # viewer/index.html and model payload

Stage A (`build_stufe_a.py`) is kept as the rough model. The viewer template `viewer/index.template.html` is a copy of the Ephesos viewer template, adapted by `build_viewer.py`.

Placing the viewer into the project site (`docs/alexandria/`) needs a change in the shared `tools/build_site.py`. That is outside this folder and not done here.

## Stufe C

- Gelände: `skripte/generate_dem.py` liest `daten/quellen/dem_n31e029.tif` (Copernicus GLO-30) und schreibt DEM, Metadaten und Stadtmauer-Trace.
- Bau: `skripte/build_stufe_c.py` → `modell/alexandria_stufe_c.blend` / `.glb`, Renderings in `renderings/stufe_c/`.
- Viewer: `skripte/build_viewer.py` nutzt Stufe C. Maßangaben und offene Punkte siehe `daten/korrekturen.md`.

## Stufe D

- Bau: `skripte/build_stufe_d.py` → `modell/alexandria_stufe_d.blend` / `.glb`, Renderings in `renderings/stufe_d/`.
- Neu gegenüber C: Caesareum mit Obelisken, Timonium, Gymnasion, Paneion. Viewer nutzt Stufe D.

## Stufe E (aktuell)

- Bau: `skripte/build_stufe_e.py` → `modell/alexandria_stufe_e.blend` / `.glb`, Renderings in `renderings/stufe_e/`.
- Texturen: `skripte/import_cc0_textures.py <Ordner mit ambientCG-Sets>` (Lizenz: `daten/texturen/LIZENZ.md`).
- Viewer: `python3 skripte/build_viewer.py` (nutzt Stufe E).

## Stand gegenüber dem Ephesos-Standard (17.12.2026)

| Punkt | Ephesos | Alexandria |
|---|---|---|
| Bauwerke | ca. 30 | 24 nach Quelle (Strabon) plus Stadtmauer mit 2 Toren |
| Gelände | DEM | Copernicus GLO-30 (echt) |
| Texturen | CC0-Fotosets | CC0-Fotosets (ambientCG) |
| Wohnhäuser | 4 Typen | 4 Typen |
| Innenräume | Celsus, Odeon | Serapeion, Caesareum, Museion-Oikos |
| Straßenmobiliar, Statuen | ja | Laternen, Statuen, Säulen an der Kanobos-Straße |
| Rundgang mit Avatar | ja | ja |
| Rücklink, Telefon-Layout | ja | ja (Headless geprüft) |
| Offen | Test auf echten Geräten | Test auf echten Geräten; angenommene Maße sind mit `_RW` markiert (siehe `daten/quellen.md`) |
