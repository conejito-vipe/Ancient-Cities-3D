# Ancient-Cities-3D

Procedural 3D reconstructions of ancient cities, built with Blender (Python, `bpy`) and shown in the browser (three.js).
Overview and viewers: https://conejito-vipe.github.io/Ancient-Cities-3D/

3D-Rekonstruktionen antiker Städte, prozedural mit Blender erstellt und im Browser gezeigt (deutsche Kurzfassung unten).

## Cities

| Continent | Folder | City | Status |
|---|---|---|---|
| Europe | [`europa/athen/`](europa/athen/) | Athens | live |
| Europe | [`europa/delphi/`](europa/delphi/) | Delphi | planning, terrain viewer |
| Europe | [`europa/herculaneum/`](europa/herculaneum/) | Herculaneum | planning, terrain viewer |
| Europe | [`europa/knossos/`](europa/knossos/) | Knossos | planning, terrain viewer |
| Europe | [`europa/konstantinopel/`](europa/konstantinopel/) | Constantinople | planning, terrain viewer |
| Europe | [`europa/olympia/`](europa/olympia/) | Olympia | planning, terrain viewer |
| Europe | [`europa/ostia/`](europa/ostia/) | Ostia | planning, terrain viewer |
| Europe | [`europa/pompeji/`](europa/pompeji/) | Pompeii | planning, terrain viewer |
| Europe | [`europa/rom/`](europa/rom/) | Rome | in progress, stage E |
| Asia | [`asien/angkor-wat/`](asien/angkor-wat/) | Angkor Wat | in progress, stage D |
| Asia | [`asien/babylon/`](asien/babylon/) | Babylon | in progress, stage C |
| Asia | [`asien/changan/`](asien/changan/) | Chang'an | planning, terrain viewer |
| Asia | [`asien/ephesos/`](asien/ephesos/) | Ephesos | live |
| Asia | [`asien/gerasa/`](asien/gerasa/) | Gerasa (Jerash) | planning, terrain viewer |
| Asia | [`asien/hattusa/`](asien/hattusa/) | Hattusa | planning, terrain viewer |
| Asia | [`asien/jerusalem/`](asien/jerusalem/) | Jerusalem | planning, terrain viewer |
| Asia | [`asien/milet/`](asien/milet/) | Miletus | planning, terrain viewer |
| Asia | [`asien/mohenjo-daro/`](asien/mohenjo-daro/) | Mohenjo-daro | planning, terrain viewer |
| Asia | [`asien/palmyra/`](asien/palmyra/) | Palmyra | planning, terrain viewer |
| Asia | [`asien/pergamon/`](asien/pergamon/) | Pergamon | planning, terrain viewer |
| Asia | [`asien/persepolis/`](asien/persepolis/) | Persepolis | planning, terrain viewer |
| Asia | [`asien/petra/`](asien/petra/) | Petra | in progress, stage B |
| Asia | [`asien/priene/`](asien/priene/) | Priene | planning, terrain viewer |
| Asia | [`asien/troja/`](asien/troja/) | Troy | planning, terrain viewer |
| Asia | [`asien/ur/`](asien/ur/) | Ur | planning, terrain viewer |
| Asia | [`asien/vijayanagara/`](asien/vijayanagara/) | Vijayanagara (Hampi) | planning, terrain viewer |
| Africa | [`afrika/aksum/`](afrika/aksum/) | Aksum | planning, terrain viewer |
| Africa | [`afrika/alexandria/`](afrika/alexandria/) | Alexandria | in progress, stage E |
| Africa | [`afrika/amarna/`](afrika/amarna/) | Amarna | planning, terrain viewer |
| Africa | [`afrika/karthago/`](afrika/karthago/) | Carthage | live |
| Africa | [`afrika/leptis-magna/`](afrika/leptis-magna/) | Leptis Magna | planning, terrain viewer |
| Africa | [`afrika/meroe/`](afrika/meroe/) | Meroë | planning, terrain viewer |
| Africa | [`afrika/theben/`](afrika/theben/) | Thebes | planning, terrain viewer |
| Africa | [`afrika/timgad/`](afrika/timgad/) | Timgad | planning, terrain viewer |
| North America | [`nordamerika/chichen-itza/`](nordamerika/chichen-itza/) | Chichén Itzá | planning, terrain viewer |
| North America | [`nordamerika/tenochtitlan/`](nordamerika/tenochtitlan/) | Tenochtitlan | planning, terrain viewer |
| North America | [`nordamerika/teotihuacan/`](nordamerika/teotihuacan/) | Teotihuacan | planning, terrain viewer |
| North America | [`nordamerika/tikal/`](nordamerika/tikal/) | Tikal | planning, terrain viewer |
| South America | [`suedamerika/machu-picchu/`](suedamerika/machu-picchu/) | Machu Picchu | in progress, stage E |

## Project rule: one folder per city, grouped by continent

Every development of a city's model lands in that city's folder and is edited only there. Nothing city-specific goes into the repo root, `docs/`, `tools/` or another city's folder.

```
<continent>/<city>/     afrika, asien, europa, nordamerika, suedamerika (by geographic location of the site)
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

A new city: create `<continent>/<slug>/` with `city.json` and `daten/standort.json`, add the slug to `site/order.json` and an entry to `site/map.json`, then run `python3 tools/new_city.py <slug>` (real terrain and viewer data) and `python3 tools/build_site.py`. New cities get the Ephesos viewer (coordinates, minimap, walk mode, place list) from `viewer/config.json`. Published addresses stay `docs/<slug>/`, without the continent. The build stops if a folder outside this layout appears.

## Project rule: level of detail

The detailed Colosseum is the standard for every city and everything in it (buildings, streets, terrain, mountains, trees, grass, sand). Requirements and checks: [`tools/DETAIL_STANDARD.md`](tools/DETAIL_STANDARD.md).

## Publishing

`python3 tools/build_site.py` builds `docs/` (overview, one page per city, the Ephesos viewer under `docs/ephesos/`). GitHub Pages serves the `docs/` folder of `main`. After a model change, regenerate the viewer payload first: `gzip -c -9 asien/ephesos/modell/<model>.glb | base64 -w0 > asien/ephesos/viewer/model.b64.txt`.

## Sources

Listed on the overview page (section "Sources"): project data set v5 and its research references, ambientCG textures (CC0), three.js (MIT), Blender (GPL). All models are reconstructions based on these data, not surveys. Terrain: Ephesos uses a synthetic 10 m grid; the cities added in December 2026 use Copernicus DEM GLO-30 (© DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved).

## Deutsch

Jede Stadt hat einen eigenen Ordner im Ordner ihres Kontinents (`asien/ephesos/`, `europa/rom/`, …). Jede Entwicklung am Modell einer Stadt landet in deren Ordner und wird nur dort bearbeitet. Gemeinsame Werkzeuge liegen in `tools/`, die erzeugte Webseite in `docs/`. Neue Stadt: `<kontinent>/<stadt>/` mit `city.json` und `daten/standort.json` anlegen, in `site/order.json` und `site/map.json` eintragen, dann `python3 tools/new_city.py <stadt>` und `python3 tools/build_site.py` ausführen.
