# Tenochtitlan

Status: planning. The viewer shows the real terrain only; no buildings are modelled yet.

| Folder | Content |
|---|---|
| `daten/` | `standort.json` (origin and extent), terrain grid, later the data set with sources |
| `daten/recherche/` | research on plans, dimensions, materials, licences |
| `modell/` | `tenochtitlan_gelaende.glb`, later `tenochtitlan_stufe_a.glb` and so on |
| `skripte/` | Blender build scripts (bpy), paths relative to this folder |
| `viewer/` | `model.b64.txt`, `views.json`, `config.json`; the page is made from the Ephesos template |
| `renderings/` | previews |

Coordinates: local metres, x = east, y = north, z = height above sea level. Origin 19.4350, -99.1314 (Approximate point set by hand (Templo Mayor); verify in the research).
Terrain: `python3 tools/new_city.py tenochtitlan` (Copernicus DEM GLO-30, © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved).

Viewer after the first building stage: `gzip -c -9 modell/tenochtitlan_stufe_a.glb | base64 -w0 > viewer/model.b64.txt`, extend `views.json` and the `groups` in `config.json`, and remove `terrain_only` there. Name the terrain mesh `Gelaende`; prefixes `Baum`, `Haus_`, `Dach` and `Mauer` give the viewer its switches.
