# Priene

Status: in progress, **stage E**: the whole town around 100 BC with interiors, vegetation and people. The western quarter is deliberately shown inhabited. Viewer: https://conejito-vipe.github.io/Ancient-Cities-3D/priene/viewer/

| Folder | Content |
|---|---|
| `daten/recherche/` | research on plans, dimensions, materials, licences |
| `daten/annahmen_modell.md` | what is attested and what is assumed in the model |
| `daten/plan/` | wall lines of the excavated houses, measured from the 1904 plates |
| `daten/texturen/` | textures with sources |
| `modell/` | `priene_stufe_e.glb` and `.blend`, `priene_gelaende.glb` (terrain only). There are no stages A to D: the highest stage was built directly |
| `skripte/` | build scripts, see below |
| `viewer/` | `model.b64.txt`, `views.json`, `config.json`; the page is made from the Ephesos template |
| `renderings/` | previews |

Coordinates: local metres, x = east, y = north, z = height above sea level. Origin 37.6597, 27.2978.

## Build

```
pip install numpy scipy shapely mapbox_earcut opencv-python-headless pillow bpy
cd skripte
python3 build_stufe_e.py        # about 3 min, plus the .blend; --ohne-blend skips Blender, --fehler lists all hits of the check
python3 baue_viewer.py          # viewer data
cd ../../.. && python3 tools/build_site.py
```

`kern.py` mesh builder and glTF writer (16-bit positions, `KHR_mesh_quantization`; needs Blender 4 or later to import) · `gelaende.py` terrain, terraces, streets · `haeuser.py` houses · `bauten.py` public buildings and walls · `ausstattung.py` columns, furniture, people, plants · `pruefung.py` plausibility check · `umgebung.py` landscape and placement · `erzeuge_texturen.py` textures · `lade_umland_copernicus.py` wide terrain.

Terrain: Copernicus DEM GLO-30, © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved.
