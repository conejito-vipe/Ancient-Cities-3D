# Carthage (Karthago)

Status: **Stage B (details, textures) built** from the user's data set. Stage A (backdrop) is kept for comparison.
Not done: site integration (`tools/build_site.py` is shared), real DEM, sourced plans, interiors.

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON, placeholder DEM), see `daten/README.md` |
| `modell/` | `karthago_stufe_a.blend/.glb` (backdrop), `karthago_stufe_b.blend/.glb` (details) |
| `skripte/` | `make_dem.py`, `make_textures.py`, `build_stufe_a.py`, `build_stufe_b.py` (Blender 5.x, `bpy`) |
| `tex/` | Procedural PBR textures (colour, normal, roughness), 512 px, seamless |
| `renderings/` | Preview renders per stage and a viewer check |
| `viewer/index.html` | Standalone three.js viewer, loads `../modell/karthago_stufe_b.glb` |

## Stage B: what it adds
- Textures on all materials (box projection, tile sizes 2–40 m), procedural and without licence questions
- Byrsa: forum colonnade (2 rows, order ratio ~9:1), entablature, Eshmun temple block
- Cothon: 64-block ring quay, 24 shipsheds, central island with kiosk
- Thermae: stepped roof, 2 × 18 columns, 4 granite monoliths, mosaic plate in front
- Theatre: cavea in 5 cylinder steps (simplified), stage wall with columns
- Tophet: 4 × 4 courtyard houses, 30 votive stelae (0.8–3.5 m per the data)
- Wall: 8 towers; cardo and decumanus on a 200 m grid
- 80 trees (olive and cypress mix) outside the structures

## Assumptions (not in the source data)
- Positions of colonnades, stelae, houses, shipsheds, mosaic plate, towers and trees
- Street grid spacing 200 m, width 8 m
- Tree species and distribution
- All dimensions of the six structures: unverified (see `daten/README.md`)

## Rebuild
    python3 skripte/make_dem.py
    python3 skripte/make_textures.py
    python3 -I skripte/build_stufe_a.py build modell
    python3 -I skripte/build_stufe_b.py build modell
    python3 -I skripte/build_stufe_b.py render renderings/stufe_b

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).
