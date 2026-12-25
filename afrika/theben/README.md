# Thebes

Status: planning. The viewer shows the real terrain only; no buildings are modelled yet.

| Folder | Content |
|---|---|
| `daten/` | `standort.json` (origin and extent), terrain grid, later the data set with sources |
| `daten/recherche/` | research on plans, dimensions, materials, licences |
| `modell/` | `theben_gelaende.glb`, later `theben_stufe_a.glb` and so on |
| `skripte/` | Blender build scripts (bpy), paths relative to this folder |
| `viewer/` | `model.b64.txt`, `views.json`, `config.json`; the page is made from the Ephesos template |
| `renderings/` | previews |

Coordinates: local metres, x = east, y = north, z = height above sea level. Origin 25.7206, 32.6264, between the two river banks; Karnak (second pylon) is at x 3135, y −206, Medinet Habu at about x −2540, y −104. Period: c. 1155 BC, end of the reign of Ramesses III.
Terrain: `python3 tools/new_city.py theben`, then `python3 afrika/theben/skripte/gelaende_ansichten.py` for the camera views (Copernicus DEM GLO-30, © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved).

Viewer after the first building stage: `gzip -c -9 modell/theben_stufe_a.glb | base64 -w0 > viewer/model.b64.txt`, extend `views.json` and the `groups` in `config.json`, and remove `terrain_only` there. Name the terrain mesh `Gelaende`; prefixes `Baum`, `Haus_`, `Dach` and `Mauer` give the viewer its switches.
