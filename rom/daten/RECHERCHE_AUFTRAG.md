# Rome: research brief (Recherche-Auftrag)

Status: planning. No model is built yet. The brief is for an external LLM with web access.

## Scope (variant A)
- Period: AD 100–150 (Kaiserzeit).
- Structures: the eight landmarks in `rom_alles_komplett_v5.json` (ROM_01 to ROM_08).
- Terrain: Tiber, the seven hills, valley floors (Forum, Velabrum, Circus Maximus, Campus Martius).
- Roads: Via Sacra, Tiber axis (Pons Fabricius / Isola Tiberina), southern axis towards the Circus Maximus.
- Materials: seven PBR materials, CC0 textures only.
- Lighting: three presets (15:00, 18:00, 12:30 at 41.89° N). Cameras: three presets.
- Coordinates: WGS84. Origin Forum Romanum 41.8925 N, 12.4853 E, 15 m a.s.l.

## Tasks
1. **Epoch check.** Document the construction date of each structure. Flag anything outside AD 100–150. Known cases: Baths of Caracalla (AD 212–216), Basilica of Maxentius (from c. AD 306). Check whether the Baths of Trajan (c. AD 109) can replace ROM_08.
2. **Dimensions.** For each structure: length, width, height, arena or interior dimensions, column order. Give both values where sources conflict. Check especially: Colosseum arena (JSON: 87 × 54 m), Pantheon portico (33.4 × 15.8 m) and rotunda (Ø 43.3 m, oculus Ø 8.9 m), Circus Maximus (621 × 118 m), Trajan's Column (c. 38 m).
3. **Terrain.** Find a real 10 m or 30 m DEM for Rome (candidates: TINITALY/INGV 10 m, Copernicus GLO-30). Record licence and download link. Confirm the ancient Tiber level (c. 6–7 m a.s.l.). The JSON's DEM is synthetic and its files were not delivered.
4. **Plans.** At least one plan or measured source per structure. Priority: Arachne (iDAI), Forma Urbis Romae (Stanford), LTUR, peer-reviewed literature. Wikipedia is a pointer, never the only source.
5. **Material colours.** Colour values for the seven JSON materials, from photos of real remains or published data. Record value, source, access date.
6. **Textures.** CC0 sources per material (ambientCG, Poly Haven, others). Check licence on the asset page, not from memory.
7. **Sun position.** Compute or verify solar elevation and azimuth for the three presets at 41.89° N. Document method and time zone.
8. **Vegetation.** Evidence for Pinus pinea, Cupressus sempervirens, Quercus ilex, Laurus nobilis in Rome, AD 100–150.

## Rules
- Every fact: source (URL or citation), access date, confidence (high / medium / low).
- Never invent a value. If nothing is found, write "not found".
- Document source conflicts with both values.
- Output language: German. Original quotes may stay in their language.
- If web search is unavailable, stop and say so. Do not produce a package with made-up values.

## Deliverable
A single ZIP, `rom_recherche_paket.zip`, with this layout:

```
README.md                  date, search strategy, gaps, conflicts
01_gelaende/               DEM sources, metadata, licences, Tiber level
02_bauwerke/ROM_01.md … ROM_08.md   dimensions, date, plans, sources, confidence
03_epoche_check.md         construction dates, replacements for anachronisms
04_materialien/            colour values with sources, reference photos with licence
05_licht_sonne.csv         preset, date, time, time zone, elevation, azimuth, method
06_lizenzen.csv            asset/source, URL, licence, access date, attribution required
07_offene_fragen.md        only items that need the owner's decision
```

## Known issues in the input data
- The referenced DEM (`rom_antike_3d_komplett_10m.asc`) and heightmap PNG were not delivered.
- Anachronisms for AD 100–150: ROM_08 and ROM_07 (Maxentius part).
- Pantheon bounding box covers the rotunda only.
- Forma Urbis Romae is a Severan plan (AD 203–211); use it as a layout reference with that caveat.

## Open decisions for the owner
- Scope: A, B or C (see the effort estimate).
- Keep the Baths of Caracalla and the Basilica of Maxentius with a changed period, or replace them.
- Web export of the model: yes or no (adds effort).
