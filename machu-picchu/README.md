# Machu Picchu (Machu Picchu)

Status: in progress. Stage A (framework) built, not yet reviewed. Terrain is an approximation.

All development of this city's model lives in this folder and is edited only here:

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON, approximate DEM), with sources |
| `modell/` | `.blend` and `.glb` files per stage |
| `skripte/` | Blender build scripts (`bpy`) |
| `viewer/` | Viewer sources (template, views, textures, model payload) |
| `renderings/` | Preview renderings |

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).

## Stage A (framework)

Build: `python3 -I skripte/erzeuge_dem_naeherung.py`, then `python3 -I skripte/build_stufe_a.py` (needs the `bpy` module).

Contents:
- Terrain: approximate 10 m grid, 161 × 181 points, 2020–3082 m ü. NN
- 7 structures (MP_01–MP_07) as blocks with the stated footprint, height and azimuth
- 8 terrace steps for MP_04 (simplified)
- 16 fountain basins for MP_06
- 2 road axes as segments between the waypoints
- 5 PBR materials from the data file, 1 sun (14:30 preset), 2 cameras from the data file

Not in stage A: trapezoidal walls, roofs, sculpted rock, vegetation, frescoes, viewer.

## Sources and limits

- Input: `daten/machu_picchu_alles_komplett_v5.json` (user-supplied, 17.12.2026). The JSON's root key is `ephesus_3d_master` (copied from the Ephesos file); it holds the Machu Picchu data.
- Terrain: `daten/machu_picchu_dem_naeherung_10m.asc` is NOT a real DEM. It is interpolated from the peak, structure and waypoint elevations in the JSON (inverse-distance, power 2). The referenced heightmap files were not delivered. A real DEM (e.g. Copernicus GLO-30 via OpenTopography) is still open.
- Structure dimensions and heights are reconstruction values from the data file, not survey data.
