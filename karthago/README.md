# Carthage (Karthago)

Status: **Stage C (interiors, textures, details) built** from the user's data set.
Stage A (backdrop) and B (details, textures) are kept for comparison.
Not done: site integration (`tools/build_site.py` is shared), real DEM, sourced plans, detailed interior fittings.

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON, placeholder DEM), see `daten/README.md` |
| `modell/` | `karthago_stufe_a`, `_b`, `_c` as `.blend` and `.glb` (C is current) |
| `skripte/` | `make_dem.py`, `make_textures.py`, `karthago_lib.py` (shared helpers), `build_stufe_a.py`, `build_stufe_b.py`, `build_stufe_c.py` |
| `tex/` | Procedural PBR textures (colour, normal, roughness), 512 px, seamless; fresco set added in C |
| `renderings/` | Preview renders per stage, incl. interior cameras, and a viewer check |
| `viewer/index.html` | Standalone three.js viewer for Stage C, with a roof toggle ("Dächer") |

## Stage C: what it adds
- Closed shells with doors: Eshmun temple (cella, cult plinth, altar, floor mosaic), kiosk on the Cothon island, 24 shipsheds, Thermae, 16 courtyard houses
- Thermae rooms in sequence: Apodyterium, Frigidarium (basin, 4 columns), Tepidarium, Caldarium, with mosaic floors and doorways
- Courtyard houses: court, cistern, well, rear rooms; one house with fresco walls
- Frescoes (procedural): red dado, ochre and Egyptian-blue fields, meander frieze
- Harbour: 48 bollards on the ring quay
- All roofs are named "...Dach" and can be hidden in the viewer

## Assumptions (not in the source data)
- Floor plans of all interiors are typological, based on common Roman bath and Punic courtyard-house arrangements
- Positions of colonnades, statue bases, stelae, houses, shipsheds, mosaics, towers, trees
- Street grid spacing 200 m, width 8 m; tree species and distribution
- The theatre cavea stays open (no interior)
- Dimensions of the six structures: unverified (see `daten/README.md`)

## Rebuild
    python3 skripte/make_dem.py
    python3 skripte/make_textures.py
    python3 -I skripte/build_stufe_c.py build modell
    python3 -I skripte/build_stufe_c.py render renderings/stufe_c

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).
