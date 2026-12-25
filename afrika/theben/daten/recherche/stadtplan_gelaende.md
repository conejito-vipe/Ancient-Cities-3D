# Theben: Stadtplan und Gelände

Quellen-IDs stehen in [`quellen.csv`](quellen.csv). Konfidenz: A Grabung oder Behörde, B Fachliteratur, C Lexikon, Reiseseite oder OpenStreetMap, D Annahme. Koordinaten in Metern vom Nullpunkt in `standort.json` (x Ost, y Nord).

## Lage der Teile

| Teil | Lage x / y | Entfernung zu Karnak | Quelle |
|---|---|---|---|
| Amun-Bezirk von Karnak | 0 / 0 | – | Q01 |
| Mut-Bezirk | –140 / –760 | rund 0,8 km südlich | Q01 |
| Luxortempel | –1850 / –2150 | rund 2,8 km südwestlich | Q01 |
| Ramesseum | –4710 / 1000 | 4,8 km westlich | Q01 |
| Memnonkolosse | –4700 / 190 | 4,7 km westlich | Q01 |
| Medinet Habu | –5640 / 95 | 5,6 km westlich | Q01 |
| Deir el-Medina | –5610 / 1020 | 5,7 km westlich | Q01 |
| Deir el-Bahari | –5000 / 2120 | 5,4 km westlich | Q01 |
| Tal der Könige | –5570 / 2290 | 6,0 km westlich | Q01 |
| Birket Habu | –6290 / –1500 | 6,5 km südwestlich | Q01 |

Alle Umrisse stehen in [`plan_umrisse.csv`](plan_umrisse.csv), alle Bauten in [`bauwerke.csv`](bauwerke.csv).

## Achsen

- **Karnak, Ost-West-Achse:** Die Umrisse der Pylone I bis VI ergeben im Mittel rund 117 bis 118° (Q01). Sparavigna misst 27,2° südlich von Ost, also 117,2° (Q19). Die Achse zielt auf den Sonnenaufgang der Wintersonnenwende (Q12, Q19).
- **Süd-Achse:** Die Pylone VII bis X stehen quer dazu, ihre Fronten laufen bei 112 bis 116° (Q01). Sie sind nicht genau parallel.
- **Luxortempel:** Längsachse rund 36° im Süden und rund 40° am Hof Ramses’ II. (Q01). Der Knick entstand, weil Ramses II. auf eine ältere Kapelle Rücksicht nahm (Q05).
- **Prozessionsweg:** Azimut 45° (Q12).

## Karnak um 1155 v. Chr.

Von West nach Ost: Landeplatz (Lage unbekannt), frei stehende Bauten Sethos’ II. und Ramses’ III., Pylon II, Säulensaal, Pylon III, Obelisken, Pylon IV, Wadjit-Halle, Pylon V, Pylon VI, Barkenraum, Hof, Ach-menu, Ostmauer, Gegentempel, Osttempel. Nach Süden: Hof und Pylone VII bis X, danach die Widderallee zum Mut-Bezirk.

- **Umfassungsmauer:** Lehmziegel, 6 m dick, außen Bastionen alle 17 m (Q02, B). Sie wird Thutmosis III. zugeschrieben, kann aber älter sein (Q07). Der Verlauf steht nur im gedruckten Plan von Carlotti 2001. **Die heutige Mauer (12 m dick, 21 m hoch) stammt von Nektanebos I. und gehört nicht ins Modell** (Q02, Q07).
- **Sphingen:** Die Widdersphingen vor dem ersten Pylon standen um 1155 wahrscheinlich noch **am Luxortempel**; erst Pinodjem brachte rund 100 davon nach Karnak (Q02, B). Zwischen Pylon X und Mut-Bezirk standen schon seit Tutanchamun zwei Reihen (Q02, B).
- **Allee Karnak–Luxor:** Der Weg bestand (Q12). Die Sphingen mit Menschenkopf, die man heute sieht, kamen erst mit Nektanebos I. (Q02, Q07). Breite der Fahrbahn: nicht gefunden.

## Wohnstadt

Die Stadt des Neuen Reichs ist „noch sehr schlecht bekannt“ (Q10, S. 8). Belegt ist nur:

- In Ost-Karnak lagen Wohn- und Speicherbauten der Ramessidenzeit (Q10, S. 4).
- Am Mut-Bezirk gab es Siedlungsreste des späten Neuen Reichs, wohl außerhalb des Bezirks (Q10, S. 6).
- Nord-Karnak war als Wohngebiet vermutlich teilweise aufgegeben (Q10, S. 3).
- Im Tempelbezirk standen wohl keine Häuser (Q10, S. 7).
- Bauten im Tempelbezirk folgen meist der Richtung der Umfassungsmauer (Q10, S. 7).

Stadtfläche, Straßenraster, Straßenbreiten, Stadtmauer und Einwohnerzahl: **keine belegbare Angabe gefunden.** Jede Wohnstadt im Modell ist eine Annahme (D) und muss so gekennzeichnet werden.

Für das Westufer gibt es dagegen vermessene Wohnbauten in Medinet Habu und Deir el-Medina, siehe [`innenraeume_wohnen.md`](innenraeume_wohnen.md).

## Medinet Habu: der am besten vermessene Bezirk (Q04, Q04b, A)

| Bauteil | Maß |
|---|---|
| Großer Mauerring | außen 210 × 315 m, unten 10 bis 11 m dick, Oberkante +18,40 m, Laufgang +16,43 m |
| Außenmauer mit Steinverkleidung (Ost) | 4,20 m dick, außen 4,40 m hoch ohne Zinnen |
| Innerer Mauerring | 136 × 171 m, unten 6 m und oben rund 2 m dick, rund 15 m hoch, Türme alle 42 bis 47 m, 3,80 m vorspringend |
| Pflasterstraße um den Tempel | 3,00 bis 3,50 m breit |
| Gasse zwischen den Reihenhäusern | 1,60 m |
| Weg hinter dem Mauerring (Pomerium) | im Osten 2,60 m höher als das Innere |
| Damm Kai–Pylon | 140 m |

## Wasser

- **Nil am Ostufer:** Um 1980 bis 1760 v. Chr. lag das Ostufer des Westarms nahe dem dritten Pylon; der Arm war 90 bis 150 m breit. Zu Beginn des Neuen Reichs wurde sein Rest bis zu 3,6 m hoch mit Sand verfüllt. Der Hauptarm wanderte nach Westen (Q06, A).
- **Ostarm:** Karnak lag noch im Neuen Reich zwischen zwei Flussarmen. Das Westufer des Ostarms lag im Norden rund 150 m weiter östlich als im Mittleren Reich. Der Arm verlandete erst in makedonisch-ptolemäischer Zeit. Breite 220 bis 500 m, aber für die Dritte Zwischenzeit angegeben (Q06, A).
- **T-förmiges Becken vor Karnak:** im Grab TT49 dargestellt. Es wurde wohl beim Bau des zweiten Pylons verfüllt (Q07, B). Maße fehlen.
- **Landeplatz um 1155:** nicht belegt. Pinodjems Allee war 200 m lang und reichte von Pylon II bis zum Kai (Q02). Das trifft fast genau die heutige Kaitribüne bei (–123, 66), 175 m vor Pylon II. **Annahme (D):** Uferkante 1155 v. Chr. rund 170 bis 200 m westlich von Pylon II.
- **Westufer:** Am Rand der Talebene floss ein Nebenarm, höchstens rund 250 m breit, der im späten Neuen Reich verlandete. Ramesseum und vielleicht Medinet Habu waren auf ihn ausgerichtet (Q09, A; Breite nur aus einer Zusammenfassung).
- **Kanäle:** Vor dem Tempel von Medinet Habu lag ein Kanal mit T-förmigem Kopf und Kai (Q04b, A). Hölscher nimmt solche Kanäle vor allen Totentempeln an. Für die Kanäle Thutmosis’ I. und III. fehlt der Grabungsnachweis (Q11).
- **Birket Habu:** Aushubhügel um 2,4 × 1 km; die Südhälfte misst 850 × 1100 m (Q11, A).

## Höhen

Hölschers Nullpunkt in Medinet Habu liegt bei **77,09 m ü. M.** (Q04b, A). Daraus folgen die besten antiken Höhen für Theben:

| Punkt | Hölscher | m ü. M. |
|---|---|---|
| Hochwasser Jahr 7 Ramses’ IX., außergewöhnlich hoch | –2,22 | 74,87 |
| Ufer des Kanals unter Ramses III. | –2,48 | 74,61 |
| Kaiplattform | –1,10 | 75,99 |
| älterer Damm hinter dem Osttor | –1,53 | 75,56 |
| jüngere Straße hinter dem Osttor | –0,28 | 76,81 |
| Niedrigwasser, geschätzt | –10,59 | 66,50 |

Weitere Punkte:

- Der Nil fällt zwischen Luxor und Karnak um 18 cm (Q04b, nach Legrain). Das Hochwasser Ramses’ IX. lag in Karnak also bei rund 74,7 m.
- Alte Flussterrasse unter Karnak: rund 72 m; umliegendes Land im frühen Mittleren Reich rund 71 m (Q06, A).
- Talebene am Westufer heute 75,2 bis 76,6 m an den Bohrungen (Q09, A). Hölscher schätzt das Ackerland auf rund 3 m höher als unter Ramses III.
- Laufhöhen in Karnak um 1155: keine Angabe gefunden.

**Vorschlag (D):** Talebene um 1155 bei 74,5 m, Hochwasser normal knapp darunter bis darüber, Niedrigwasser 66,5 m, Säulensaal bei rund 75 m. Medinet Habu steigt nach Westen um 7,4 m an (Q04b).

**Vorsicht beim DEM:** Copernicus ist ein Oberflächenmodell. Es zeigt am Säulensaal 83,5 m (Säulen und Mauern) und am Kai 74,0 m. Der Nilspiegel liegt im Modell bei 69,5 m, passend zu Hölschers heutigem Niedrigwasser. Der Versatz zwischen Copernicus und der ägyptischen Landeshöhe ist nicht geprüft.

## Prüfung von `daten/standort.json` (nur Vorschlag)

- Der Nullpunkt 25.7188, 32.6573 liegt richtig: rund 37 m westlich vor dem zweiten Pylon, 68 m vor der Mitte des Säulensaals, also auf der Tempelachse (Q01).
- **Die Ausdehnung reicht nicht.** Das Raster deckt 6 × 6 km um Karnak ab. Alle Tempel des Westufers außer dem von Sethos I. liegen westlich von x = –3000.
- **Vorschlag 1 (empfohlen):** Mitte 25.7206, 32.6264, `extent_m` 4000. Das deckt x von –7100 bis 900 und y von –3800 bis 4200 (gerechnet vom heutigen Nullpunkt), also Karnak, Luxor, alle Totentempel, das Tal der Könige und Birket Habu. Alle Tabellen führen Breite und Länge und lassen sich umrechnen.
- **Vorschlag 2:** Nur Ostufer mit unverändertem Nullpunkt. Dann fehlt der am besten vermessene Teil.

## Pläne

| Plan | Maßstab, Inhalt | Lizenz |
|---|---|---|
| [OpenStreetMap](https://www.openstreetmap.org/#map=16/25.7188/32.6573) | Bauteile einzeln erfasst, auf wenige Meter genau | ODbL |
| [OIP 54, Tafel 2 und 10](https://isac.uchicago.edu/sites/default/files/uploads/shared/docs/oip54.pdf) | neun Totentempel und Ramesseum, 1:1000 | frei lesbar, nicht frei |
| [OIP 55, Abb. 1, Tafeln 6 bis 11](https://isac.uchicago.edu/sites/default/files/uploads/shared/docs/oip55.pdf) | Medinet Habu gesamt; Osttor 1:200 | frei lesbar, nicht frei |
| [Baedeker 1914](https://archive.org/details/egyptsdnhand00karl) | Karnak, Luxor, Westufer | vor 1929, in den USA gemeinfrei |
| Carlotti 2001 (Cahiers de Karnak 11) | Gesamtplan Karnak, Grundlage von Digital Karnak | nur gedruckt oder über CFEETK, siehe `offene_downloads.md` |
