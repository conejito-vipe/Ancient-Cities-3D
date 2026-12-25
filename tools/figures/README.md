# Figures: people, statues, horses, avatar

Shared by all cities (rule: `tools/DETAIL_STANDARD.md`). The browser files are in `data/`; `tools/build_site.py` copies them with `figures.js` to `docs/assets/figures/` and adds them to every viewer.

| File | Content |
|---|---|
| `walker.bin` | walking man in a tunic: avatar and passer-by |
| `people.bin` | walking woman and man, nine standing or seated people, one cheering man, one child |
| `inka_walker.bin`, `inka_people.bin` | Machu Picchu: people in Inca dress (uncu, yacolla, anaku, lliclla), avatar in everyday uncu, llamas (`inka.py`) |
| `bab_walker.bin`, `bab_people.bin` | Babylon: people in Neo-Babylonian dress (long fringed linen tunic, short white mantle, staff, beard and headband after Herodotus 1.195; short work tunics; long dresses with a shawl), avatar in the citizen's tunic (`babylon.py`) |
| `statues.bin` | togatus, commander in muscle cuirass, draped woman, rider, four-horse chariot |

## How they are made

1. `body.py` poses the MakeHuman body with its skeleton.
2. `cloth.py` sews tunic, toga, palla and cloak from flat panels and drapes them with Blender's cloth simulation. Walking figures are simulated through a full step cycle.
3. `people.py` adds hair, face colours, sandals, cuirass; `horse.py` re-poses the horse; `chariot.py` builds the chariot.
4. `catalog.py` holds the list of figures, `pack.py` writes three levels of detail with baked soft shadow.

Rebuild: download the sources below into a folder, then `FIG_SRC=<folder> python3 catalog.py <tmp> <names…>` and `python3 pack.py <tmp> data`.

## Use in a city

The viewer's scene data holds `inst` lists `Fig_<name>` (people), `Fig_st_<name>` (marble) and `Fig_gold_st_<name>` (gilded), each entry `[x, y, z, turn, scale]`, and `ways` with paths for passers-by. Call `AC_FIG.populate(inst, ways)` or set `window.AC_FIG_DATA`. `window.AC_AVATAR = {cloth: 0x…}` changes the avatar's cloth colour. Cities of other cultures add their own dress to `catalog.py`.

## Sources

- Body, shapes, rig, weights: MakeHuman, https://github.com/makehumancommunity/makehuman (`base.obj`, `default.mhskel`, `default_weights.mhw`, macrodetail targets), CC0 1.0 for the assets.
- Horse: Poly Haven "Horse Statue 01", https://polyhaven.com/a/horse_statue_01, CC0.
- Portrait head of the male statues: Poly Haven "Marble Bust 01", https://polyhaven.com/a/marble_bust_01, CC0. The head is a stand-in and shows no identified person.

## Assumptions

Cut and length of the clothes follow the general form of Roman dress (belted tunic, toga over the left shoulder, stola with palla). Exact patterns, colours, hair and body heights are assumptions, as are the statue types at each place. All male statues share one head.

### Walkers

`AC_FIG.populate(inst, ways)`: a way is either a plain path `[[x, y, z], …]` (speed and offset chosen by chance) or an object `{w: path, v: speed in m/s, t: start 0…1 of the round trip, o: metres to the left of the walking direction, negative = right}`. With objects, walkers on one path never run into each other: same `v`, evenly spaced `t`, `o` = -0.46. Working example with a test: `laufprobe()` in `suedamerika/machu-picchu/skripte/pruefung_f.py`.
