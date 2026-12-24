# Olympia: Materialien, Farben, Ausstattung

Quellen-IDs siehe [`quellen.csv`](quellen.csv). Standorte: [`ausstattung_orte.csv`](ausstattung_orte.csv).

## Baustoffe

| Stoff | Verwendung | Quelle | Konfidenz |
|---|---|---|---|
| Muschelkalk („Poros“), grob und porös | fast alle Bauten; immer mit feinem Stuck überzogen, am Zeustempel rund 1 mm dick | Q03; Q05 | A |
| Marmor von Paros | Dach, Sima und Bildwerke des Zeustempels; Stufen und Dachrand des Philippeions | Q03 S. 8; Q06 | A |
| Marmor vom Pentelikon | Ersatzziegel der Kaiserzeit am Zeustempel; Nymphäum | Q03 S. 8, 136 | A |
| Grobkörniger weißer Marmor | Stufen der Echohalle | Q03 S. 70 | A |
| Weißer Kalkstein | Stufen der Südhalle; Säulen des Philippeions | Q03 S. 80; Q06 | A |
| Konglomerat | Altismauern, Statuensockel | Q04 S. 179, 186; Q03 S. 157 | A |
| Schwarzer Kalkstein von Eleusis | Boden vor dem Kultbild, Statuenbasis | Q03 S. 12, 27 | A |
| Lehmziegel auf Steinsockel | Heraion; vermutlich Heroon, Gymnasion (Ziegel) | Q03 S. 31, 127; Q04 S. 204 | A |
| Backstein mit Mörtel | römische Bauten; Nymphäum mit Marmorplatten in Weiß, Grau, Rot und Grün | Q03 S. 135 | A |
| Dachziegel aus Ton | alle Bauten außer Zeustempel, Schatzhaus Sikyon und den Rundbauten am Nymphäum | Q03, Q04 | A |

## Farben

Nach Graefs Untersuchung galt für dorische Bauten in Olympia eine feste Regel (Q03 S. 184, 185, A):

| Bauteil | Farbe |
|---|---|
| Triglyphen, Mutuli | Blauschwarz, später auch leuchtendes Ultramarin |
| Metopen | weiß, ohne Muster |
| Bänder über dem Architrav, Flächen zwischen den Mutuli | Rot |
| Kapitelle (Abakus, Echinus) | ohne Muster; einfarbiger Anstrich möglich, in der Palästra vermutlich gelb |
| Kymatien | bunte Blätter, Grund Ockergelb |

| Bau | Besonderheit | Quelle | Konfidenz |
|---|---|---|---|
| Zeustempel | Sima mit hellblauem Grund, Ornament rötlich gelb, wohl Unterlage für Vergoldung; Metopen mit Relief auf hellblauem Grund; Ringe am Säulenhals rot | Q03 S. 23, 184, 185; Q04 S. 236, 237 | A |
| Südostbau | Giebelgeison: blaue Blätter mit roten Spitzen auf Gelb; Triglyphen dunkelblau; Tonsima auf Schwarz | Q03 S. 73, 74 | A |
| Leonidaion | Triglyphen tief schwarzblau, Mäander rot auf blau; Tonsima gelb mit Rot, Braun, Weiß; Löwenmäuler rot | Q03 S. 88; Q04 S. 282 | A |
| Schatzhaus Gela | Tonverkleidung: gelber Grund, Rot und Schwarz | Q04 S. 223 | B |
| Schatzhaus Megara | Giebelgrund hellblau, Rot an Rüstungen | Q04 S. 228 | B |
| Metroon | Triglyphen hellblau, Band am Architrav rot | Q03 S. 39 | A |
| Philippeion | Cella rot mit weißen Fugen wie Ziegelwerk, Säulen gelb getönt | Q03 S. 132; Q04 S. 132 | A und B |
| Stadiontor | Kapitelle rot, grün, gelb | Q03 S. 69 | A |
| Gymnasion | Rest von Rot an der Innenwand | Q03 S. 128 | A |
| Kultbild | Schranken vorn blau, sonst bemalt von Panainos | Q03 S. 13 | A |

Farbtöne sind nur in Worten belegt. RGB-Werte im Modell bleiben Annahmen.

## Böden

- Zeustempel: Ringhalle mit Platten, darüber Kieselestrich; in der Kaiserzeit sechseckige Marmorplatten; im Pronaos griechisches Kieselmosaik mit Triton (Q03 S. 9, 10, A).
- Palästra: Hof aus Erde, Säle mit Estrich, ein Streifen geriefelter Ziegel (Q03 S. 115, A).
- Römische Mosaike in Prytaneion, Kronion-Thermen, Haus des Nero (Q03 S. 181, 182, A).
- Freie Flächen der Altis: Erde und Gras annehmen (D).

## CC0-Texturen (Vorschlag, D)

Poly-Haven-Namen am 24.12.2026 über die Schnittstelle geprüft (Q27). ambientCG-Kennungen aus der Recherche zu Pergamon übernommen (Q28). Bilder nicht angesehen; vor dem Einsatz prüfen.

| Zweck | Poly Haven | ambientCG |
|---|---|---|
| Muschelkalk, unverputzt | `large_sandstone_blocks`, `white_sandstone_blocks_02` | `Travertine009` |
| Feiner Stuck | `white_plaster_02`, `yellow_plaster` | `Plaster001` |
| Weißer Marmor | `marble_01` | `Marble012` |
| Konglomerat | `pebble_embedded_concrete`, `pebble_cemented_floor` | Lücke |
| Tonziegel | `clay_roof_tiles`, `clay_roof_tiles_02` | `RoofingTiles013A` |
| Backstein römisch | `red_brick`, `brick_wall_001` | Lücke |
| Lehmziegel, Lehmputz | `clay_block_wall`, `clay_plaster` | Lücke |
| Kiesweg | `gravelly_sand`, `gravel_ground_01` | `Ground054` |
| Laufbahn, Palästrahof | `park_sand`, `dense_sand` | Lücke |
| Hain, Wälle | `forest_leaves_02`, `sparse_grass`, `withered_grass` | Lücke |
| Mosaik | `old_mosaic_floor`, `floor_pebbles_01` | Lücke |

## Ausstattung

- 16 Denkmäler mit Lage stehen in `ausstattung_orte.csv`. Die meisten älteren Statuen standen östlich und südöstlich des Zeustempels, die späteren entlang der Süd- und Westmauer und vor der Echohalle (Q04 S. 177 bis 182, B).
- **Altäre:** Pausanias zählt rund 70 (Q04 S. 197, B; Q08 nennt 69). Einzelne Reste mit Maßen: Q03 S. 161 bis 166.
- **Kaiserzeit:** Statuen von Kaisern im Metroon und im Schatzhaus von Kyrene (Q04 S. 229; Q07).
- **Inschriften:** Texte in Olympia V (gemeinfrei, [archive.org](https://archive.org/details/bub_gb_0OJZAAAAYAAJ_2)); zugeordnet sind bisher nur Beispiele. Gut nutzbar: Bauinschrift des Leonidas am Architrav, Buchstaben 6 bis 7 cm hoch (Q03 S. 86, A).
- **Bilder der Skulpturen:** nicht gesucht; Lizenzen müssten je Foto geprüft werden.

## Pflanzen

| Pflanze | Ort | Quelle | Konfidenz |
|---|---|---|---|
| Wilder Ölbaum (Siegerkranz) | Einzelbaum südwestlich des Zeustempels | Q04 S. 176, 188 | B |
| Platanen | Hain in der Mitte der Altis, nördlich des Zeustempels | Q04 S. 176 | B |
| Bäume im Pelopion | Art nicht genannt | Q04 S. 176 | B |
| Rasen | Stadionwälle | Q03 S. 64 | A |
| Aleppo-Kiefer | Kronoshügel, bis zu den Bränden 2007 | Q09 | C, für die Antike Annahme |
| Judasbaum | heute verbreitet; antik nicht belegt | Q09 | C |

Uferpflanzen am See (Schilf, Weiden): Annahme D.

## Licht

Sonnenstand für 37,638 N, eigene Rechnung (astronomische Näherungsformel, Fehler unter 0,1 Grad):

| Tag (174 n. Chr., julianisch) | Mittag | 3 Stunden vor und nach Mittag | 5 Stunden |
|---|---|---|---|
| 24. Juni, Sonnenwende | 76,0 Grad Höhe | 49,3 Grad; Azimut 97 und 263 | 25,7 Grad; Azimut 79 und 281 |
| 10. August, Festzeit | 68,6 Grad | 45,1 Grad; Azimut 106 und 254 | 21,5 Grad; Azimut 86 und 274 |
| 22. März, Tagundnachtgleiche | 52,6 Grad | 34,2 Grad; Azimut 121 und 239 | 12,0 Grad; Azimut 99 und 261 |

Die Spiele fanden im Hochsommer statt (Juli und August, Q14, C). Vorschlag: 10. August, 3 Stunden vor Mittag; die Ostfront des Zeustempels liegt dann in der Sonne. Der genaue Tag ist eine Annahme.

## Vorhandene Rekonstruktionen

| Projekt | Inhalt | Lizenz | Nutzbar |
|---|---|---|---|
| Ancient Olympia: Common Grounds, Microsoft und Kulturministerium 2021 (Q25) | 27 Bauten in 3D, mit Fachleuten erarbeitet | keine offene Lizenz genannt | nur zum Vergleich |
| Tafeln zu Olympia II, 1892 bis 1896 | Aufrisse und Farbtafeln | gemeinfrei | ja, als Vorlage |
| Bohns Rekonstruktion, abgebildet in Q04 | Gesamtansicht | vermutlich gemeinfrei, Sterbejahr prüfen | als Vergleich |
| Offene Laserscans oder Drohnenmodelle | keine gefunden | | Lücke |
