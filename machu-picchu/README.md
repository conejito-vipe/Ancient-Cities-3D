# Machu Picchu (Machu Picchu)

Status: in progress. Stage C built (details and CC0 materials on top of stage B). Not yet in the viewer; the model is at preview level, not survey-accurate.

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

Build: `python3 -I skripte/lade_dem_copernicus.py <tile.tif>` (once, see sources), then `python3 -I skripte/build_stufe_a.py` (needs the `bpy` module).

Contents:
- Terrain: Copernicus GLO-30 resampled to 10 m, 161 × 181 points, approx. 1857–2750 m ü. NN
- 7 structures (MP_01–MP_07) as blocks with the stated footprint, height and azimuth
- 8 terrace steps for MP_04 (simplified)
- 16 fountain basins for MP_06
- 2 road axes as segments between the waypoints
- 5 PBR materials from the data file, 1 sun (14:30 preset), 2 cameras from the data file

Not in stage A: trapezoidal walls, roofs, sculpted rock, vegetation, frescoes, viewer.

## Stage B

Build: `python3 -I skripte/build_stufe_b.py` (needs `bpy`; `SAMPLES=n` sets render samples).

Adds to stage A:
- Walls lean inward by 4°, so each block is a tapered prism
- Gabled thatch roofs on MP_03 and on 66 kancha houses in MP_05 (courtyards left open)
- 12 terrace steps for MP_04 (was 8)
- Procedural surface colour (noise + colour ramp) on all materials; base colour and roughness from the data file
- 260 trees (trunk and crown, shared mesh) on slopes outside the central area
- World light, an overview camera (added here, not in the data file), 3 renders at the lighting presets from the data file (morning, afternoon, golden ridge)

Stage B fixes: the terrain face winding was inverted in stages A and B (surfaces rendered dark); stage C corrects it. Camera 02 is lifted 3 m above the data file's position because it sat inside the terrain. The dark band at the top of the afternoon view is most likely the shadowed flank of Huayna Picchu in the Copernicus terrain, not a rendering fault.

## Stage C

Build: `python3 -I skripte/build_stufe_c.py` (needs `bpy`; `SAMPLES=n` sets samples, `RENDER=0` skips renders).

Adds to stage B:
- Materials: CC0 photo textures from ambientCG (Granite002A, Rock035, Grass005, Plaster001; see `daten/texturen/README.md`), mapped with object coordinates. Thatch, water and openings stay procedural.
- Kancha walls: plaster with horizontal pigment bands from MP_WALL_01 (red ochre, yellow ochre, kaolin white, charcoal).
- Details: trapezoidal doors and windows with lintels on the main structures and on the 66 kancha houses; MP_03 has three windows.
- Intihuatana monolith on MP_01; water channel along the fountain cascade MP_06.
- Stepped treads on the terrace stair road; grass tops on the 12 terrace steps of MP_04.
- 40 boulders on the slopes.
- A detail camera on the Intihuatana and an overview with the afternoon light.

Not modelled: sculpted rock, frescoes beyond the pigment bands, trapezoidal wall openings cut into the masonry (they are added on the surface), the curved wall of MP_02 (still a block), viewer integration.

## Sources and limits

- Input: `daten/machu_picchu_alles_komplett_v5.json` (user-supplied, 17.12.2026). The JSON's root key is `ephesus_3d_master` (copied from the Ephesos file); it holds the Machu Picchu data.
- Terrain: `daten/machu_picchu_dem_cop30_10m.asc` is resampled from Copernicus DEM GLO-30 (tile `Copernicus_DSM_COG_10_S14_00_W073_00_DEM.tif`, https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S14_00_W073_00_DEM/Copernicus_DSM_COG_10_S14_00_W073_00_DEM.tif, listed at https://registry.opendata.aws/copernicus-dem). Free for the general public under the Copernicus licence; the full licence text was not read and should be checked before publication.
- GLO-30 is a surface model (includes trees and buildings), not a bare-earth terrain. Its minimum (1857 m) is below the 2020 m in the data file, so the river valley differs from the JSON.
- `daten/machu_picchu_dem_naeherung_10m.asc` and `skripte/erzeuge_dem_naeherung.py` are an earlier fallback built from the JSON anchor points; no longer used.
- Structure dimensions and heights are reconstruction values from the data file, not survey data.
