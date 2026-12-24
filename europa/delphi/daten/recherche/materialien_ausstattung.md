# Delphi: Materialien, Farben, Ausstattung

Quellen-IDs siehe [`quellen.csv`](quellen.csv). Standorte: [`ausstattung_orte.csv`](ausstattung_orte.csv).

## Baustoffe

| Stoff | Verwendung | Quelle | Konfidenz |
|---|---|---|---|
| Kalkstein von St. Elias, blaugrau bis dunkelgrau | Fundament, Stufen und Boden des Apollontempels, Schatzhaus der Thebaner, Stufen der Tholos, viele Statuensockel | Q06; Q29; Q04; Q07b | A |
| Kalkstein vom Parnass, rötlich bis grau | Polygonalmauer, Terrassenmauern | Q06 S. 215; Q11 | A |
| Brekzie | Fundamente, Terrassenmauern im Norden | Q04; Q11 | A |
| Poros (heller, weicher Kalkstein) mit feinem Stuck | Säulen, Kapitelle und Gebälk des Apollontempels; Lesche, obere Lagen der Polygonalmauer, dorischer Xystos | Q04 S. 16 bis 20; Q08 S. 45; Q11 | A |
| Kalkanstrich, der Marmor vortäuscht | Abakus und Architrav des Apollontempels | Q04 S. 18 | A |
| Parischer Marmor | Schatzhäuser von Athen, Knidos, Massalia; Sima des Tempels (Marmorsorte dort nicht geprüft) | Q27; Q35; Q42 | A und C |
| Naxischer, siphnischer und parischer Marmor | Schatzhaus der Siphnier | Q30 | A |
| Pentelischer Marmor | Tholos, Säulen der Halle der Athener, Teile des Schatzhauses von Kyrene | Q07b; Q37; Q26 | A |
| Schwarzer Marmor | Verkleidung am Altar der Chier | Q04 S. 120 | A |
| Dunkler Kalkstein von Eleusis | Sockel und Boden der Tholoscella | Q07b, Tholos; Q40 | A |
| Blaugrauer Marmor geringer Güte | römische Säulen des Xystos | Q08 S. 41 | A |
| Tuff („Poros“) | älterer Athenatempel | Q07b | A |
| Backstein und Mörtel | Thermen, späte Bauten | Q08 S. 79; Q13 | A |

**Oberfläche der Polygonalmauer:** große Blöcke bis 2,20 m Länge mit geschwungenen Fugen, dicht mit kleinen Inschriften bedeckt (Q04 S. 158 bis 160; Q17, B).

## Farben

| Bau | Farbe | Quelle | Konfidenz |
|---|---|---|---|
| Apollontempel | weißer Anstrich; rote Reste an Metopenrand und Unterkante der Leiste am Architrav; roter Mäander und gemalter Eierstab am Dachrand | Q04 S. 18, 20 | A |
| Siphnos, Fries | Grund blau; Kleider rot mit blauem Rand, dazu Grün, Hellrot, Goldrot; Helme blau; Schilde außen im Wechsel blau und rot, innen rot; Pferdemähnen rot oder blau | Q17 S. 141; Q30 | B und A |
| Sikyon, ältere Metopen | Grund ungefärbt, Figuren schwarz und dunkelrot | Q17 S. 78 bis 82 | B |
| Schatzhaus der Athener | Marmordach rot bemalt | Q27 | A |
| Dorisches Schatzhaus | Cellawand innen rot, weiße Leiste | Q07b, Trésors S. 87 | A |
| Tholos | Wirkung aus weißem und dunklem Stein; am Rand gemalter Mäander | Q07b, Tholos S. 9, 23; Q40 | A |
| Sphinx der Naxier | Ritzungen mit Farbe | Q43 | A |

Farbtöne sind nur in Worten belegt. RGB-Werte im Modell bleiben Annahmen.

## Dächer

- Schatzhäuser von Athen, Siphnos, Knidos und das dorische in der Pronaia: Neigung 15 Grad (Q12 S. 122, A).
- Apollontempel: 13 Grad ist nur ein Vergleichswert der Quelle (Q12 S. 215, D).
- Marmordächer: Apollontempel, Tholos, Schatzhäuser von Athen und Kyrene. Tonziegel: Tuffsteintempel, Gymnasion, Lesche (Q04, Q07b, Q12, Q26, Q27, Q38, A).

## CC0-Texturen (Vorschlag, D)

Poly-Haven-Namen aus der Recherche zu Olympia übernommen (dort am 24.12.2026 über die Schnittstelle geprüft), ambientCG-Kennungen aus der zu Pergamon. Hier nicht neu geprüft, Bilder nicht angesehen.

| Zweck | Poly Haven | ambientCG |
|---|---|---|
| Weißer Marmor | `marble_01` | `Marble012` |
| Stuck, Kalkanstrich | `white_plaster_02` | `Plaster001` |
| Poros, Tuff | `large_sandstone_blocks`, `white_sandstone_blocks_02` | `Travertine009` |
| Brekzie | `pebble_embedded_concrete` | Lücke |
| Blaugrauer Kalkstein, Polygonalmauer | Lücke; Fugenbild am besten selbst erzeugen | Lücke |
| Tonziegel | `clay_roof_tiles`, `clay_roof_tiles_02` | `RoofingTiles013A` |
| Backstein römisch | `red_brick`, `brick_wall_001` | Lücke |
| Laufbahn, Sandboden | `park_sand`, `dense_sand` | Lücke |
| Hang, Gras | `sparse_grass`, `withered_grass` | Lücke |
| Weg | `gravel_ground_01` | `Ground054` |

## Ausstattung

- 28 Denkmäler stehen in `ausstattung_orte.csv`. Rund die Hälfte hat einen gemessenen Standort, der Rest folgt der Reihenfolge bei Pausanias.
- **Höchste Blickpunkte auf dem Vorplatz:** Apollon Sitalkas (35 Ellen, rund 15 m), Akanthossäule (rund 13 m), Naxiersphinx (12,10 m), Pfeiler des Prusias (9,70 m), Zwei-Säulen-Denkmal (Säulen rund 10 m).
- **Aufstellung:** Reiterstatuen auf schmalen, hohen Pfeilern sind typisch; die Form ist aus Q04 S. 275 bis 306 gut nachbaubar.
- **Inschriften:** Beispiele sind bekannt (Altar, Polygonalmauer, Halle der Athener), Texte wurden nicht erfasst.
- **Bilder der Skulpturen:** nicht gesucht; Lizenzen müssten je Foto geprüft werden.

## Pflanzen

| Pflanze | Beleg | Konfidenz |
|---|---|---|
| Lorbeer beim Tempel und am Dreifuß | Euripides, nach Q04 S. 63 und 64 | A für die literarische Nennung |
| Wildnis mit Bäumen, früher im Freien des Gymnasions | Pausanias 10,8,8 (Q18) | A, aber schon damals Vergangenheit |
| Dichter Wald am Parnass | Pausanias 10,14,7 (Q18) | A, allgemein |
| Ölbäume im Tal, Zypressen, Kiefern | heutiges Bild, nicht mit einer Quelle geprüft | D |

Pollendaten aus Delphi wurden nicht gefunden. Ein Titel dazu ist bekannt (Renault-Miskovsky und Thiébault 1997), aber nicht gelesen.

## Licht

Sonnenstand für 38,48 N, eigene Rechnung (astronomische Näherung, ohne Lichtbrechung, wahre Ortszeit):

| Tag | Mittag | 3 Stunden vor und nach Mittag | 5 Stunden |
|---|---|---|---|
| Sommersonnenwende | 75,2 Grad Höhe | 49,2 Grad; Azimut 98 und 262 | 25,8 Grad; Azimut 79 und 281 |
| Ende August | 62,7 Grad | 41,6 Grad; Azimut 112 und 248 | 18,7 Grad; Azimut 90 und 270 |
| Tagundnachtgleiche | 51,5 Grad | 33,6 Grad; Azimut 122 und 238 | 11,7 Grad; Azimut 99 und 261 |
| Wintersonnenwende | 27,8 Grad | 14,9 Grad; Azimut 138 und 222 | unter dem Horizont |

Die Pythischen Spiele werden meist in den Spätsommer gesetzt (Datum hier nicht geprüft, D). Vorschlag: Ende August, 3 Stunden vor Mittag; Südseite und Ostfront des Tempels liegen dann im Licht, die Ostfront nur streifend. Die Felswände und der Kirphis verdecken die tief stehende Sonne; die Horizontlinie muss das Modell selbst liefern.

## Vorhandene Rekonstruktionen

| Projekt | Inhalt | Lizenz | Nutzbar |
|---|---|---|---|
| Restituierter Plan Bommelaer/Laroche (Q03) | Grundriss des Apollonheiligtums | CC BY-SA 3.0 | ja, mit Namensnennung |
| Laserscan und FEM-Modell des Apollontempels (Q16) | Ruine, Faro-Scan und Drohne | Artikel CC BY 4.0, Daten nur auf Anfrage | Artikelbilder ja |
| Delphi4Delphi (Q48, Q49) | Theater, Tempel, Gymnasion, Tholos; Theater 120 Mio. Punkte | keine offene Lizenz | nur zum Vergleich |
| [Akanthossäule](https://sketchfab.com/3d-models/acanthus-column-temple-of-apollo-at-delphi-1b8a647544df47849706484531b9c7b3) und [Tänzerinnen](https://sketchfab.com/3d-models/delphi-dancers-column-temple-of-apollo-6c35c1b3ba394ea9b259aec2c21100a7), INSIGHT | Scans der Fragmente | keine Lizenz genannt | nur zum Vergleich |
| Schatzhaus von Massalia, farbig (Q50) | Bild der 3D-Rekonstruktion | nur mit Genehmigung | nur zum Vergleich |
