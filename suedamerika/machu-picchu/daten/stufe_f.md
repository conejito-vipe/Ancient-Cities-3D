# Stage F: detail standard (25 December 2026)

Machu Picchu around 1500 in the level of detail set by `tools/DETAIL_STANDARD.md`. The layout is unchanged from stage E (OpenStreetMap). A reconstruction, not a survey.

## What is modelled, with source and assumption

| Element | Model | Source | Assumption |
|---|---|---|---|
| Houses | 90 hollow, walkable houses with leaning walls, trapezoidal doors, windows and niches, gables, thatch on poles | footprints: OpenStreetMap; leaning walls, trapezoidal openings, wooden beams and ichu thatch: [Inca architecture](https://en.wikipedia.org/wiki/Inca_architecture); paint traces: Gibaja pp. 329-330 | wall height, number of openings, roof pitch, which houses were plastered and in which colour, stairs at the doors |
| Masonry of the sanctuaries | every stone as geometry with recessed joints | courses and large base blocks of the Principal Temple: Bingham 1922, p. 322; Lumbreras pp. 202-220 | pattern of the single stones |
| Three-walled halls | open front with stone pillar and timber beam | Lumbreras pp. 216-219; Bingham 1922, p. 322 | pillar and beam sizes, roof of the Three Windows |
| Household goods (1118) | mats, blankets, clay stoves, jars, plates, beakers, grinding stones, stools, sacks, firewood | [ancient-history-sites.com](https://www.ancient-history-sites.com/?p=141780); plates in pairs, keros: Met, essay on the capac hucha | place in each house, use of the houses |
| Jars (urpu) | cream, red and black bands, pointed base | [Met 1978.412.68](https://www.metmuseum.org/art/collection/search/310520) | larger sizes, scaled from the small museum piece (21.9 cm) |
| Dress | men: uncu to just above the knee, yacolla, headband, coca bag, sandals; women: ankle-length anaku, sash, lliclla with tupu, two plaits | [Andean textiles](https://en.wikipedia.org/wiki/Andean_textiles); uncu sizes: [Met 2017.674](https://www.metmuseum.org/art/collection/search/751901) (87 × 76.5 cm), [LACMA](https://www.lacma.org/andean-uncu) (97.8 × 78.1 cm) | colours and patterns of single garments |
| Avatar | man in an everyday uncu with patterned hem, headband, coca bag, sandals | as above | colours |
| Guards | checkerboard tunic with red yoke | Met 2017.674 | that such tunics were worn here |
| People and llamas (234) and walkers (83, of them 16 llamas) | several poses, ages and colours; llamas standing, grazing, lying, walking | about 750 inhabitants, llama and alpaca bones: [Machu Picchu](https://en.wikipedia.org/wiki/Machu_Picchu); size and colours: [Llama](https://en.wikipedia.org/wiki/Llama) | all positions and routes; faces and proportions (MakeHuman mix) |
| Maize (5368 plants) | on terraces south-east of the town | maize and potatoes grown: [Machu Picchu](https://en.wikipedia.org/wiki/Machu_Picchu) | which terraces were planted |
| Ground | dry grass, grass, rock and trodden earth by slope and use; grass near the viewer | terrain: Copernicus GLO-30 | thresholds, plant positions |

Lumbreras, Gibaja and Bingham: full references in `../README.md`.

## Changes against stage E

- Stage E had 94 houses. **Four mapped rectangles are left out** because they overlap other buildings or the monuments; the plausibility rule does not allow overlapping buildings.
- The ground is levelled under each building and in front of its doors, and around the condor rock.

## Plausibility check (`skripte/pruefung_f.py`, runs in the build)

95 buildings, 149 doors, 1118 objects, 234 people and llamas standing or seated, 8289 plants. Nothing floats, **no hits in any category**: doors, stairs, overlaps, ground, windows, furniture, people, plants, paths, access to every room.

Three houses on steep ground had doors in front of a cliff or a long stair; their door sides are now set by hand (`TUER_FEST`, `EINE_TUER` in `skripte/build_stufe_f.py`, an assumption): Haus_085 and Haus_075 open to a level side, Haus_044 has one door instead of two.

Walking test (`laufprobe`): one hour of traffic is simulated for all 83 walkers and llamas. Everybody keeps to the right and routes end before other routes and standing people. No collisions.

Triangles in view (browser, software rendering): phone format 0.56 to 0.65 million, desktop 0.5 to 1.8 million. Not yet tested on a real phone.

## Licences

- Layout: © OpenStreetMap contributors, ODbL. Terrain: Copernicus notice in `../README.md`.
- Bodies: MakeHuman (CC0); clothing simulated in Blender, `tools/figures/inka.py`. Llamas: own model.
- Textures: ambientCG (CC0) and own, see `texturen/README.md`. Museum photos were only looked at; none is included.

## Deutsch (Kurzfassung)

Stufe F bringt Machu Picchu auf den Detailstandard: 90 begehbare Häuser mit Hausrat, Steine der Heiligtümer als Geometrie, Menschen und Avatar in Inka-Kleidung, Lamas, Maisfelder. Lage und Grundrisse, Heiligtümer, Kleidung und Gefäßformen folgen Quellen. Wandhöhen, Dächer, Nutzung und Einrichtung der Häuser, Farben, Felder sowie Menschen und Wege der Lamas sind Annahmen. Vier kartierte Rechtecke fehlen, weil sie andere Bauten überlappen. Die Plausibilitätsprüfung und die Laufprobe (eine Stunde Verkehr auf den Wegen) sind ohne Treffer.
