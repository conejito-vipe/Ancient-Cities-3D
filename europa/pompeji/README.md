# Pompeii

Status: stage D. Whole city about AD 60, undamaged (before the earthquake of 62), with public buildings, interiors, textures and a walkable viewer. Stages A to C were skipped on purpose.

| Folder | Content |
|---|---|
| `daten/recherche/` | research: plans, dimensions, materials, licences; every value with source and confidence |
| `daten/osm_pompeji.json` | ancient geometry from OpenStreetMap: 4,404 wall lines, outlines, gardens, tombs, city wall, paths (© OpenStreetMap contributors, ODbL 1.0) |
| `daten/pompeji_dem_cop30.asc` | terrain grid (Copernicus DEM GLO-30) |
| `modell/pompeji_stufe_d.glb` | the model (standard GLB, positions quantised with KHR_mesh_quantization) |
| `skripte/` | build scripts, Python without Blender |
| `viewer/` | `model.b64.txt`, `views.json`, `config.json`, `extra.js` (textures, payload decoder, "uncertain" note, fast walking), `tex/` |
| `renderings/` | previews |

## Build

```
pip install numpy scipy shapely mapbox_earcut pillow
python3 skripte/osm_mauern.py osm.xml     # only to refresh the OpenStreetMap extract
python3 skripte/texturen_holen.py         # textures (Poly Haven, ambientCG, all CC0); tex_gras and tex_trocken are copied from europa/rom/viewer/tex
python3 skripte/build_stufe_d.py          # model and viewer payload, about 5 minutes
python3 skripte/ansichten.py              # views and viewer texts
python3 ../../tools/build_site.py
```

`grundriss.py` holds ground heights and insula blocks, `haeuser.py` the houses, `bauten.py` the public buildings, city wall, gates and tombs, `kit.py` the mesh kit and GLB export.

## What is attested, what is assumed

- **Excavated houses:** the walls follow the mapped ground plan (state of AD 79) including door gaps. Which rooms are atria, gardens or roofed is decided by size and position. Gaps in the mapping are filled with typical rooms.
- **Unexcavated parts:** typical atrium houses from a generator. These objects end in `_RW`.
- **Heights:** public buildings after `daten/recherche/hoehen_saeulen.md` and `bauwerke.csv`; house eaves 4 to 7.1 m and roof pitch 17 degrees within the range given there.
- **Doric temple:** shown intact by decision of the project owner, marked "uncertain" in the viewer and on the city page.
- **Left out for AD 60:** Central Baths, Forum Granary, tombs of Vestorius Priscus and Aesquillia Polla.
- **Simplified:** stepping stones stand at street corners (their exact positions are not in the data set), tomb shapes are chosen from documented types, statues are plain figures, wall paintings are colour fields.
- **Horizon:** Vesuvius, Monti Lattari and the bay in their present-day shape (`daten/umland_cop30.npz`, `skripte/umland_holen.py`).
- **Open against `tools/DETAIL_STANDARD.md`:** no people yet, statues and riders are still simple shapes; both wait for the shared figures in `tools/figures/`.
- **Not reconstructed:** ancient coastline, harbour and the river Sarno.

Coordinates: local metres, x = east, y = north, z = height above sea level. Origin 40.7500, 14.4861.
Terrain: © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved.
