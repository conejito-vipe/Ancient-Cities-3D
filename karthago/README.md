# Carthage (Karthago)

Status: **Stage C (interiors, textures, details) built** from the user's data set.
Stage A (backdrop) and B (details, textures) are kept for comparison.
Terrain: real Copernicus GLO-30 (DSM) since 17.12.2026, all stages rebuilt. Not done: sourced plans, relief and inscription art (no verified licensed image yet), sourced fittings. Site publication: opt-in not set (`city.json`).

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON, placeholder DEM), see `daten/README.md` |
| `modell/` | `karthago_stufe_a`, `_b`, `_c` as `.blend` and `.glb` (C is current) |
| `skripte/` | `make_textures.py`, `karthago_lib.py` (shared helpers), `build_stufe_a.py`, `build_stufe_b.py`, `build_stufe_c.py`, `vergleich_dem.py` (placeholder vs. Copernicus), `make_dem.py` (old placeholder, no longer used) |
| `tex/` | Procedural PBR textures (colour, normal, roughness), 512 px, seamless; fresco set added in C |
| `renderings/` | Preview renders per stage (rebuilt with the Copernicus terrain), incl. interior cameras |
| `daten/vergleich_dem.md` | Comparison of JSON, placeholder and Copernicus heights at the structures and peaks |
| `viewer/index.html` | Standalone three.js viewer for Stage C, with a roof toggle ("Dächer") |

## Stage C: what it adds
- Closed shells with doors: Eshmun temple (cella, cult plinth, altar, floor mosaic), kiosk on the Cothon island, 170 shipsheds (30 on the island, 140 on the basin edge), Thermae, 16 courtyard houses
- Thermae rooms in sequence: Apodyterium, Frigidarium (basin, 4 columns), Tepidarium, Caldarium, with mosaic floors and doorways
- Courtyard houses: court, cistern, well, rear rooms; one house with fresco walls
- Surfaces: ashlar sandstone (coursed blocks), relief panels with a typological meander band on the Eshmun temple (procedural, no depicted motif, no inscriptions)
- Frescoes (procedural): red dado, ochre and Egyptian-blue fields, meander frieze
- Harbour: 48 bollards on the ring quay, boats with masts in the shipsheds
- Furniture (typological): Thermae benches, labra, lamp stands, basin; temple cult statue, altar with offerings; kiosk table and stools; houses with bed, table, amphorae, hearth
- Frescoes: inner liners on the Thermae and temple walls, partitions of the Thermae, one courtyard house
- All roofs are named "...Dach" and can be hidden in the viewer
- Interior camera presets: Thermae, temple, Tophet courtyard

## Assumptions (not in the source data)
- Floor plans and furniture of all interiors are typological, based on common Roman bath and Punic courtyard-house arrangements
- Positions of colonnades, statue bases, stelae, houses, shipsheds, mosaics, towers, trees
- Street grid spacing 200 m, width 8 m; tree species and distribution
- The theatre cavea stays open (no interior)
- Dimensions of the six structures: unverified except CAR_03 Thermae (see `daten/README.md`, section "Sourced dimensions")
- Cothon: island radius, shipshed size and quay height are assumptions; radius, depth, shipshed count and block size are sourced (see `daten/README.md`)
- 200 m street grid: assumption, not sourced

## Viewer
Published on the site (status live since 17.12.2026). Stage C model with merged meshes (about 50 objects, JPEG textures), 9 views, coordinate HUD, minimap and back link. Build: `python3 -I skripte/build_viewer.py` after `build_stufe_c.py build modell`.

## Rebuild
    python3 -I skripte/make_photo_textures.py    # stele texture from a CC BY-SA 4.0 photo (daten/bilder/LIZENZEN.md)
    python3 skripte/make_textures.py
    python3 -I skripte/build_stufe_c.py build modell
    python3 -I skripte/build_stufe_c.py render renderings/stufe_c

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).
