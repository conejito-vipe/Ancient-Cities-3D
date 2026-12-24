# Timgad

Status: in progress, stage A. The viewer shows the whole city about AD 215 with streets, public buildings and houses, no interiors yet. Assumptions: [`daten/modell_annahmen.md`](daten/modell_annahmen.md).

| Folder | Content |
|---|---|
| `daten/` | `standort.json` (origin and extent), terrain grid, surroundings `timgad_umland_300m.asc`, model assumptions |
| `daten/recherche/` | research on plans, dimensions, materials, licences |
| `modell/` | `timgad_gelaende.glb` (terrain), `timgad_stufe_a.glb` (stage A) |
| `skripte/` | build scripts in Python with numpy and shapely, no Blender needed |
| `viewer/` | `model.b64.txt`, `views.json`, `config.json`, `extra.js`, `tex/`; the page is made from the Ephesos template |
| `renderings/` | previews |

Coordinates: local metres, x = east, y = north, z = height above sea level. Origin 35.4842, 6.4686 (https://en.wikipedia.org/wiki/Timgad).
Terrain: `python3 tools/new_city.py timgad` (Copernicus DEM GLO-30, © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved).

## Build

```
pip install numpy scipy shapely mapbox_earcut pyproj pillow
cd afrika/timgad/skripte
python3 ansichten.py        # camera views -> viewer/views.json
python3 build_stufe_a.py    # model, plausibility check, viewer payload
cd ../../.. && python3 tools/build_site.py
```

`texturen_holen.py` and `lade_umland_copernicus.py` fetched the textures (Poly Haven and ambientCG, CC0) and the surroundings (Copernicus GLO-30); they are only needed to repeat the download. Object name prefixes: `Spaet_` later buildings, `Weg_` hidden while those are shown, `Unsicher_` date uncertain.
