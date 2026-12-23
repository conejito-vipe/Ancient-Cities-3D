# Textures (Machu Picchu, stage C)

Source: ambientCG, CC0 (public domain), https://ambientcg.com/
Downloaded 17.12.2026 as `<ID>_1K-JPG.zip`; only Color, NormalGL and Roughness maps are kept.

| Folder | ambientCG ID | Used for |
|---|---|---|
| `Granite002A/` | Granite002A | Ashlar granite (MP_01, MP_02, MP_03, MP_06, roads, terrace stairs) |
| `Rock035/` | Rock035 | Rubble masonry, terrace walls, bedrock, boulders |
| `Grass005/` | Grass005 | Terrace tops, grass ground |
| `Plaster001/` | Plaster001 | Kancha walls (with pigment bands from the data file) |

Thatch roofs have no ambientCG match and stay procedural.

## Inka/ (used by stage D since 23.12.2026)

Written by `skripte/erzeuge_texturen.py`: `Quader`, `Bruchstein` and `Ichu` are generated procedurally; `Gras` and `Boden` are recoloured from Grass005, `Fels` from Rock035 (ambientCG, CC0). Base colours follow the data file.
