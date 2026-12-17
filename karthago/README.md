# Carthage (Karthago)

Status: **Stage A (backdrop) built** from the user's data set. Detail stages (B and higher) are not started.

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON, placeholder DEM), see `daten/README.md` |
| `modell/` | `karthago_stufe_a.blend` and `.glb` |
| `skripte/` | `make_dem.py` (placeholder terrain), `build_stufe_a.py` (Blender 5.x, `bpy`) |
| `renderings/stufe_a/` | Preview renders of the three camera presets, and a viewer screenshot |
| `viewer/index.html` | Standalone three.js viewer for Stage A (loads `../modell/karthago_stufe_a.glb`). Not yet wired into the site build (`tools/build_site.py` is shared). |

## Stage A contents
- Terrain from the placeholder DEM, sea plane at −0.2 m
- Six main structures as block volumes at terrain height, using the JSON dimensions
- Harbour simplified: quay rectangle and central island, no ring harbour
- City wall as a rectangle (assumed course), 4 m thick, 12 m high
- Two road axes as strips; no street grid (not in the data)
- Basic PBR materials from the JSON (no textures yet)
- Noon sun preset and three cameras from the JSON; sky world added

## Rebuild
    python3 skripte/make_dem.py
    python3 -I skripte/build_stufe_a.py build modell
    python3 -I skripte/build_stufe_a.py render renderings/stufe_a

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).
