# Ancient-Cities-3D

Procedural 3D reconstructions of ancient cities, built with Blender (Python, `bpy`) and shown in the browser (three.js).
Overview and viewers: https://conejito-vipe.github.io/Ancient-Cities-3D/

3D-Rekonstruktionen antiker Städte, prozedural mit Blender erstellt und im Browser gezeigt (deutsche Kurzfassung unten).

## Cities

| Folder | City | Status |
|---|---|---|
| [`ephesos/`](ephesos/) | Ephesos (c. AD 130–160) | live, walkable viewer |
| `rom/` | Rome | in progress (stage A blockout) |
| `athen/` | Athens | in progress (planning) |
| `babylon/` | Babylon | in progress (planning) |
| `karthago/` | Carthage | in progress (planning) |
| `alexandria/` | Alexandria | in progress (planning) |
| `petra/` | Petra | in progress (planning) |
| `machu-picchu/` | Machu Picchu | in progress (planning) |
| `angkor-wat/` | Angkor Wat | in progress (stage B and viewer built) |

## Project rule: one folder per city

Every development of a city's model lands in that city's folder and is edited only there. Nothing city-specific goes into the repo root, `docs/`, `tools/` or another city's folder.

```
<city>/
  city.json       text for the overview and city pages (English and German)
  daten/          input data (JSON, DEM) with sources
  modell/         .blend and .glb per stage
  skripte/        Blender build scripts (bpy), paths relative to the repo
  viewer/         viewer sources (template, views, textures, model payload)
  renderings/     preview renderings
site/order.json   order of the cities on the overview page
tools/            shared tools (build_site.py)
docs/             generated GitHub Pages output, never edited by hand
```

A new city: create `<slug>/` with `city.json`, add the slug to `site/order.json`, run `python3 tools/build_site.py`. The build stops if a folder outside this layout appears.

## Publishing

`python3 tools/build_site.py` builds `docs/` (overview, one page per city, the Ephesos viewer under `docs/ephesos/`). GitHub Pages serves the `docs/` folder of `main`. After a model change, regenerate the viewer payload first: `gzip -c -9 ephesos/modell/<model>.glb | base64 -w0 > ephesos/viewer/model.b64.txt`.

## Sources

Listed on the overview page (section "Sources"): project data set v5 and its research references, ambientCG textures (CC0), three.js (MIT), Blender (GPL). All models are reconstructions based on these data, not surveys. The terrain is a synthetic 10 m grid.

## Deutsch

Jede Stadt hat einen eigenen Ordner (`ephesos/`, `rom/`, …). Jede Entwicklung am Modell einer Stadt landet in deren Ordner und wird nur dort bearbeitet. Gemeinsame Werkzeuge liegen in `tools/`, die erzeugte Webseite in `docs/`. Neue Stadt: Ordner mit `city.json` anlegen, in `site/order.json` eintragen, `python3 tools/build_site.py` ausführen.
