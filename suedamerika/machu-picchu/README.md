# Machu Picchu (Machu Picchu)

Status: in progress. **Stage F is current** (25.12.2026): the mapped city in the project's detail standard, with walkable houses, people in Inca dress, llamas and maize fields. Sources, assumptions and check results: [`daten/stufe_f.md`](daten/stufe_f.md). Stages A to D used the coordinates of the data file, which are up to about 135 m off; they are kept for reference only. Preview level, not survey-accurate.

All development of this city's model lives in this folder and is edited only here:

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON, approximate DEM), with sources |
| `modell/` | `.blend` and `.glb` files per stage |
| `skripte/` | Blender build scripts (`bpy`) |
| `viewer/` | Viewer sources (settings, views, people and paths, textures, model payload); the page itself is built by `tools/build_site.py` |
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

## Stage D

Build: `python3 -I skripte/build_stufe_d.py`, then `python3 -I skripte/baue_viewer.py` (viewer payload and page).

Adds to stage C:
- Curved MP_02 wall as a half ring (outer radius = half the stated length) with one door on the curve
- Real openings: Boolean cut-outs (0.5 m pockets) for the windows and doors of MP_01, MP_02, MP_03, MP_07 and the 66 kancha houses
- Red ochre painted frames around every opening (the double jamb motif from MP_WALL_01)
- Two sculpted rock outcrops (MP_01, MP_07) under the sacred sites
- Textures reduced to 512 px for the viewer; overview from the north-west so the afternoon light falls on the visible slopes
- Detail camera on the Sun Temple (MP_02)

Viewer: `viewer/index.html` with `viewer/model.b64.txt` (glTF payload, 3.2 MB). It loads three.js r128 from jsdelivr, like the Ephesos viewer. Views: overview, main plaza, Intihuatana, Sun Temple, view to Huayna Picchu.

The points listed as missing here earlier (carved rock, wall painting, terrain beyond the grid) were added on 23.12.2026, see below.

### Revision of 23.12.2026: everything follows the terrain

Run `skripte/erzeuge_texturen.py` once before the build (needs numpy, scipy, Pillow; the build also needs shapely and contourpy).
This replaces the corresponding points of stages B to D above:

- Terraces (MP_04): flat steps between contour lines, 3.5 m high (data file), 44 areas, about 2.7 ha. Before, 12 level slabs 140 m wide lay on ground that differs by up to 97 m. Ground steeper than 48° stays natural slope (assumption).
- Buildings have foundations down to the lowest terrain point under them. The build script prints a check ("schwebend: 0" = nothing floats).
- Residential quarter (MP_05): 63 houses and 21 courtyards inside the 95 × 130 m of the data file, in rows along the contour lines, long side and door facing the valley, each on its own platform; after three houses one place stays open as a courtyard. A stepped lane crosses the quarter. Rubble walls (the data file's primary material) with stone gables replace the plaster with pigment bands; the red ochre frames stay. House size (8 × 5.2 m), positions, courtyards and lane are assumptions.
- Condor temple (MP_07): terraces in 2 m steps with two stone chambers and a rock outcrop instead of one solid block (step height and chambers are assumptions).
- MP_01 is a stepped terrace with three tiers; MP_02 stands on a rock outcrop and has two windows; the three windows of MP_03 are on the long side facing the plaza. Tiers and window positions are assumptions.
- Paths and water channel are stepped along the terrain; 1200 trees.
- Materials: ashlar, rubble and thatch textures generated by script; grass, rock and ground recoloured from ambientCG (CC0). Ground cover depends on slope; its thresholds are assumptions.

### Added on 23.12.2026: carved rock, painting, surroundings, plants

| Element | Model | Source | Assumption |
|---|---|---|---|
| Intihuatana (MP_01) | stone 1.80 m high, irregular base, prismatic top leaning 13° north; polygonal stepped hill; south stair as one rock, north stair | Lumbreras pp. 216-217; es.wikipedia (13°, about 2 m across, stairs) | outline, three tiers, stair width |
| Sun Temple (MP_02) | curved wall with windows to NE, E, SE; straight vestibule; conical thatch roof; rock with cave, carved steps, carved light rock inside | Lumbreras pp. 202-203, 212-213; size from the data file | rock and cave size, roof pitch, doorway. The curve faces east, not 45° as in the data file, so that the windows match Lumbreras |
| Temple of the Condor (MP_07) | two rock wings, head stone with collar | Lumbreras pp. 210, 218 | all dimensions |
| Painted plaster | light ochre and red walls on half of the houses, bands | Gibaja pp. 329-330 (red, yellow, light ochre traces); bands from the data file | which houses, band heights |
| Climbing stones | 82 flights in the terrace walls, 0.45 m | data file (0.35-0.50 m) | positions |
| Roofs | 52° | es.wikipedia: up to 63° | pitch |
| Surroundings | mountains to ±9 km, Urubamba valley line | Copernicus GLO-30 (`lade_umland_copernicus.py`, `urubamba_verlauf.py`) | river width 35 m |
| Plants | broadleaf trees, tree ferns, shrubs, ichu grass (3300) | data file (vegetation) | positions, density |

Conflict: Gibaja (p. 332) calls the Temple of the Three Windows, the Sun Temple and the Intihuatana group unfinished; Lumbreras describes a conical roof. The model shows the finished state; roofs can be switched off in the viewer.

(The monuments missing here were added in stage E.)

- A. Gibaja, "Aspectos constructivos en Machupicchu", in: Astete/Bastante (eds.), Machupicchu. Investigaciones interdisciplinarias I, Cusco 2020, pp. 327-333: https://www.machupicchu.gob.pe/wp-content/uploads/2022/02/10-Art.-Aspectos-constructivos-en-Machupicchu.pdf
- L. G. Lumbreras, "Machu Piqchu, el mausoleo del emperador" (2005), reprinted ibid. II, Cusco 2020, pp. 193-222: https://www.machupicchu.gob.pe/wp-content/uploads/2022/02/26-Art.-Machu-Piqchu-el-mausoleo-del-emperador.pdf
- https://es.wikipedia.org/wiki/Machu_Picchu, https://es.wikipedia.org/wiki/Intihuatana_de_Machu_Picchu

Open: test on a real phone (owner).

## Stage E: mapped plan

Build: `python3 -I skripte/erzeuge_texturen.py`, `python3 -I skripte/build_stufe_e.py`, `python3 -I skripte/baue_viewer.py`, then `python3 tools/build_site.py`. Input data: `skripte/lade_osm.py`, `lade_dem_copernicus.py`, `lade_umland_copernicus.py`, `urubamba_verlauf.py`.

**Why the plan changed.** Against the ruins mapped in OpenStreetMap the data file places the Sun Temple about 135 m, the Three Windows about 90 m and the Intihuatana about 50 m from their real position. The terrain grid was also about 15 m off (pixel edge instead of pixel centre) and is corrected. Check: the main plaza now lies level within about 1 m.

| Element | Model | Source | Assumption |
|---|---|---|---|
| Houses | 94 buildings on mapped footprints (longest and shortest side of the footprint) | OpenStreetMap (ODbL) | wall height, roof, openings, plaster |
| Terraces | level strip behind each of 166 mapped wall sections, up to the next wall or 7 m | OpenStreetMap; height from the terrain | fill depth where no next wall is mapped |
| Principal Temple | three walls open to the plaza; 7 niches in the back wall, 5 on each side; altar 4.27 m (14 feet); no roof | Bingham 1922, p. 322; Lumbreras pp. 216-217; about 12 × 8 m: boletomachupicchu.com (tour site); mapped 10.8 × 9.3 m | wall height 3.8 m, wall thickness, niche size |
| Annex (House of the Ornaments) | small three-walled room behind the temple | OpenStreetMap | height |
| Temple of the Three Windows | three windows in the east wall, open to the plaza | Bingham 1922, p. 322; footprint OpenStreetMap | window size, roof (data file) |
| Sacred Rock | slab 3 m high, 7 m wide, on a low pedestal; two gabled wayranas at a square court | Lumbreras pp. 218-219; width: boletomachupicchu.com; place OpenStreetMap | outline, thickness; set about 4 m from the mapped point to close the court |
| Three Doorways | west front 50 m with three double-jamb doorways | Lumbreras p. 220; buildings OpenStreetMap | door spacing, wall height |
| Sun Temple | as in stage D, 8.8 m wide after the mapped footprint (data file: 10.5 m); cave towards the mapped "Tumba Real" | OpenStreetMap, Lumbreras | rock size |
| City gate, granite chaos, funerary rock | at the mapped points | OpenStreetMap | shape and size |
| Fountains | 16 basins along the mapped channel | number: data file, es.wikipedia; line: OpenStreetMap | basin size, spacing |

Limits: OpenStreetMap maps part of the ruins (es.wikipedia: at least 172 enclosures); several mapped paths are today's visitor paths; modern buildings are left out.

- OpenStreetMap extract and licence: `daten/osm/`
- H. Bingham, Inca Land, Boston 1922 (public domain): https://www.gutenberg.org/files/10772/10772-h/10772-h.htm
- https://www.boletomachupicchu.com/plaza-sagrada-machu-picchu/, https://www.boletomachupicchu.com/templos-machu-picchu-peru/

## Stage F: detail standard (current)

Build, in this order:

1. `python3 -I skripte/erzeuge_texturen_f.py` (once; needs numpy, scipy, Pillow)
2. `python3 skripte/build_stufe_f.py` (needs `bpy`, shapely, scipy, opencv, Pillow; about 2 minutes; prints the plausibility check)
3. `python3 -I skripte/baue_viewer_f.py` (model payload, views, settings)
4. `python3 tools/build_site.py`

| File | Content |
|---|---|
| `skripte/bau_f.py` | building kit: walls, openings, stone relief, thatch, household goods |
| `skripte/pruefung_f.py` | plausibility check of the finished scene |
| `viewer/extra.js` | materials, near grass, reduced versions for distance and phones |
| `viewer/szene.json` | people, llamas and paths (written by the build) |
| `tools/figures/inka.py` | people in Inca dress, avatar and llamas |

`skripte/baue_viewer.py` belongs to stages D and E. Do not run it for stage F: it overwrites the model payload.

![Classic view](renderings/stufe_f_klassischer_blick.jpg)

## Sources and limits

- Input: `daten/machu_picchu_alles_komplett_v5.json` (user-supplied, 17.12.2026). The JSON's root key is `ephesus_3d_master` (copied from the Ephesos file); it holds the Machu Picchu data.
- Terrain: `daten/machu_picchu_dem_cop30_10m.asc` is resampled from Copernicus DEM GLO-30 (tile `Copernicus_DSM_COG_10_S14_00_W073_00_DEM.tif`, https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S14_00_W073_00_DEM/Copernicus_DSM_COG_10_S14_00_W073_00_DEM.tif, listed at https://registry.opendata.aws/copernicus-dem). Licence checked on 23.12.2026 (https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf): use, adaptation and distribution are free; adapted data need the notice below, the liability sentence, and recipients are bound by the same terms.

  > produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.

- GLO-30 is a surface model (includes trees and buildings), not a bare-earth terrain. Its minimum (1857 m) is below the 2020 m in the data file, so the river valley differs from the JSON.
- `daten/machu_picchu_dem_naeherung_10m.asc` and `skripte/erzeuge_dem_naeherung.py` are an earlier fallback built from the JSON anchor points; no longer used.
- Structure dimensions and heights are reconstruction values from the data file, not survey data.
