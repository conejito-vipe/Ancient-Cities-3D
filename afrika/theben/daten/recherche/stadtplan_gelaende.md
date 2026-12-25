# Theben: Stadtplan und Gelände

Quellen-IDs stehen in [`quellen.csv`](quellen.csv). Konfidenz: A Grabung oder Behörde, B Fachliteratur, C Lexikon, Reiseseite oder OpenStreetMap, D Annahme. Koordinaten in Metern vom Nullpunkt in `standort.json` (x Ost, y Nord).

## Lage der Teile

| Teil | Lage x / y | Entfernung zu Karnak | Quelle |
|---|---|---|---|
| Amun-Bezirk von Karnak (Pylon II) | 3135 / –206 | – | Q01 |
| Mut-Tempel | 2957 / –959 | rund 0,8 km südlich | Q01 |
| Luxortempel | 1252 / –2343 | 2,8 km südwestlich | Q01 |
| Ramesseum | –1610 / 797 | 4,8 km westlich | Q01 |
| Memnonkolosse | –1601 / –11 | 4,7 km westlich | Q01 |
| Medinet Habu | –2540 / –104 | 5,7 km westlich | Q01 |
| Deir el-Medina | –2511 / 819 | 5,7 km westlich | Q01 |
| Deir el-Bahari | –1896 / 1913 | 5,5 km westlich | Q01 |
| Tal der Könige | –2468 / 2088 | 6,1 km westlich | Q01 |
| Birket Habu | –3189 / –1691 | 6,5 km südwestlich | Q01 |

Alle Umrisse stehen in [`plan_umrisse.csv`](plan_umrisse.csv), alle Bauten in [`bauwerke.csv`](bauwerke.csv).

## Achsen

- **Karnak, Ost-West-Achse:** Die Umrisse der Pylone I bis VI ergeben im Mittel rund 117 bis 118° (Q01). Sparavigna misst 27,2° südlich von Ost, also 117,2° (Q19). Die Achse zielt auf den Sonnenaufgang der Wintersonnenwende (Q12, Q19).
- **Süd-Achse:** Die Pylone VII bis X stehen quer dazu, ihre Fronten laufen bei 112 bis 116° (Q01). Sie sind nicht genau parallel.
- **Luxortempel:** Längsachse rund 36° im Süden und rund 40° am Hof Ramses’ II. (Q01). Der Knick entstand, weil Ramses II. auf eine ältere Kapelle Rücksicht nahm (Q05).
- **Heutige Sphinxallee:** Azimut 45° (Q12).
- **Medinet Habu:** Tempelachse 138,0°; Tempel des Eje und Haremhab 131,8° (Q35, A, vom Ausgräber gemessen).

## Karnak um 1155 v. Chr.

Von West nach Ost: Landeplatz (Lage unbekannt), frei stehende Bauten Sethos’ II. und Ramses’ III., Pylon II, Säulensaal, Pylon III, Obelisken, Pylon IV, Wadjit-Halle, Pylon V, Pylon VI, Barkenraum, Hof, Ach-menu, Ostmauer, Gegentempel, Osttempel. Nach Süden: Hof und Pylone VII bis X, danach die Widderallee zum Mut-Bezirk.

- **Umfassungsmauer:** Lehmziegel, 6 m dick, außen Bastionen alle 17 m (Q02, B). Sie wird Thutmosis III. zugeschrieben, kann aber älter sein (Q07). Die Ostseite ist auf rund 317 m ergraben und läuft schräg östlich am Heiligen See vorbei; ihre Punkte stehen in [`karnak_ufer_1155.csv`](karnak_ufer_1155.csv) (Q34 Abb. 19, abgenommen). Die übrigen Seiten sind unbekannt. **Die heutige Mauer (12 m dick, 21 m hoch) stammt von Nektanebos I. und gehört nicht ins Modell** (Q02, Q07).
- **Sphingen:** Die Widdersphingen vor dem ersten Pylon standen um 1155 wahrscheinlich noch **am Luxortempel**; erst Pinodjem brachte rund 100 davon nach Karnak (Q02, B). Zwischen Pylon X und Mut-Bezirk standen schon seit Tutanchamun zwei Reihen (Q02, B).
- **Weg Karnak–Luxor:** Die heutige Allee mit Menschenkopf-Sphingen baute erst Nektanebos I. (Q02, Q07). Unter ihr liegt nur Nilschlamm: Sie füllt einen verlandeten Flussarm. **Der Weg des Neuen Reichs verlief wohl rund 100 m weiter östlich**, ausgehend vom Westtor der Hatschepsut im Mut-Bezirk (Q34, A). Breite und Belag: nicht gefunden. Beim Opet-Fest fuhren die Barken um 1155 in beide Richtungen auf dem Fluss (Q39).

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
- **Karnak von Tutanchamun bis Ramses III.:** Die Ausgräber schlagen eine Uferlinie, eine Insel, ein Becken und einen Kanal vor (Q34 Abb. 19). Sie nennen Lage und Form ausdrücklich hypothetisch, deshalb Konfidenz D. Abgenommen in [`karnak_ufer_1155.csv`](karnak_ufer_1155.csv), Lagegenauigkeit rund 5 m:
  - Uferkante am Tempel rund 210 m westlich von Pylon II, also rund 35 m vor der heutigen Kaitribüne.
  - Insel rund 910 × 150 m, dazwischen ein rund 100 m breiter Flussarm. Ramessidische Texte nennen mehrere Inseln vor Karnak.
  - Becken rund 152 × 86 m vor Pylon II, Kanal rund 95 × 40 m.
- **Becken um 1155:** Es überschneidet sich mit dem Barkentempel Ramses’ III. Nach Q07 wurde es schon beim Bau von Pylon II verfüllt. **Vorschlag (D):** Uferlinie und Insel übernehmen, das Becken weglassen und an der Uferkante auf der Tempelachse eine einfache Landestelle bauen.
- **Heutige Kaimauer:** mindestens 6,5 m hoch, über 500 m lang, vier Treppen von 1 m Breite, Ringsteine zum Festmachen. Sie stammt überwiegend aus der 25. bis 26. Dynastie; ein Beginn im späten Neuen Reich ist möglich, aber nicht bewiesen (Q34, A). Nicht ins Modell für 1155.
- **Westufer:** Am Rand der Talebene floss ein Nebenarm, höchstens rund 250 m breit, der im späten Neuen Reich verlandete. Ramesseum und vielleicht Medinet Habu waren auf ihn ausgerichtet (Q09, A; Breite nur aus einer Zusammenfassung).
- **Kanäle:** Vor dem Tempel von Medinet Habu lag ein Kanal mit T-förmigem Kopf und Kai (Q04b, A). Hölscher nimmt solche Kanäle vor allen Totentempeln an. Für die Kanäle Thutmosis’ I. und III. fehlt der Grabungsnachweis (Q11).
- **Birket Habu:** Aushubhügel um 2,4 × 1 km; die Südhälfte misst 850 × 1100 m (Q11, A).

## Höhen

**Achtung, zwei Höhensysteme.** Dasselbe Hochwasser (Jahr 6 des Taharqa) liegt bei Hölscher nach Legrain auf 75,09 m (Q04b), in den neueren Grabungen auf 74,40 m (Q34). Der Unterschied beträgt 0,69 m. Vorschlag: alles auf das neuere System umrechnen, also von Hölschers Höhen 0,7 m abziehen (D, der Grund des Versatzes ist nicht geklärt).

Medinet Habu (Q04b, A). Hölschers Nullpunkt ist die Schwelle des Großen Pylons mit 77,09 m:

| Punkt | Hölscher | m ü. M. alt | neues System |
|---|---|---|---|
| Schwelle des Großen Pylons | 0,00 | 77,09 | 76,4 |
| jüngere Straße hinter dem Osttor | –0,28 | 76,81 | 76,1 |
| Kaiplattform | –1,10 | 75,99 | 75,3 |
| Hochwasser Jahr 7 Ramses’ IX., außergewöhnlich hoch | –2,22 | 74,87 | 74,2 |
| Ufer des Kanals unter Ramses III. | –2,48 | 74,61 | 73,9 |
| Niedrigwasser, geschätzt | –10,59 | 66,50 | 65,8 |

Karnak (neues System):

| Punkt | m ü. M. | Quelle |
|---|---|---|
| Oberkante der späteren Kaimauer, zugleich höchstes markiertes Hochwasser | 74,40 | Q34, A |
| übliche hohe Hochwasser, 22. bis 26. Dynastie | 73 bis 74 | Q34, A |
| Laufschichten der 18. Dynastie vor dem ersten Pylon | 72,40 bis 73,50 | Q34, A |
| alte Flussterrasse unter dem Tempel | rund 72 | Q06, A |
| Flussbett zur Zeit Thutmosis’ III., vermutet | 54,8 bis 58,8 | Q34, B |

**Vorschlag (D):** Talebene am Ufer in Karnak 73,5 m, Tempelhof rund 74 m, Säulensaal rund 74,5 m; Wasserstand im Modell 71 m (mittlerer Stand) oder 73,5 m (Flut). Laufhöhen im Tempel um 1155 sind nicht belegt. Medinet Habu steigt nach Westen um 7,4 m an (Q04b).

**Vorsicht beim DEM:** Copernicus ist ein Oberflächenmodell. Es zeigt am Säulensaal 85,6 m (Säulen und Mauern) und an der Kaitribüne 74,7 m. Der Nilspiegel liegt bei 69,5 m.

## Gelände und `daten/standort.json`

Am 25.12.2026 mit Zustimmung des Nutzers geändert:

- Mitte 25.7206, 32.6264; `extent_m` 4020, also 8,04 × 8,04 km. Das deckt Karnak, Luxor, alle Totentempel, das Tal der Könige und Birket Habu ab. (Vorher 6 × 6 km um Karnak, ohne die meisten Tempel des Westufers.)
- Alle Tabellen sind auf den neuen Nullpunkt umgerechnet. Sie benutzen dieselben Faktoren wie `tools/new_city.py` (110 574 m je Grad Breite), damit Bauten und Gelände zusammenpassen. Gegenüber echten Metern sind das 0,2 % in Nord-Süd-Richtung.
- Die Viewer-Ansichten schreibt `skripte/gelaende_ansichten.py`; nach jedem Lauf von `new_city.py` erneut starten.

## Pläne

| Plan | Maßstab, Inhalt | Lizenz |
|---|---|---|
| [OpenStreetMap](https://www.openstreetmap.org/#map=16/25.7188/32.6573) | Bauteile einzeln erfasst, auf wenige Meter genau | ODbL |
| [OIP 54, Tafel 2 und 10](https://isac.uchicago.edu/sites/default/files/uploads/shared/docs/oip54.pdf) | neun Totentempel und Ramesseum, 1:1000 | frei lesbar, nicht frei |
| [OIP 55, Abb. 1, Tafeln 6 bis 11](https://isac.uchicago.edu/sites/default/files/uploads/shared/docs/oip55.pdf) | Medinet Habu gesamt; Osttor 1:200 | frei lesbar, nicht frei |
| [Baedeker 1914](https://archive.org/details/egyptsdnhand00karl) | Karnak, Luxor, Westufer | vor 1929, in den USA gemeinfrei |
| [OIP 21](https://isac.uchicago.edu/sites/default/files/uploads/shared/docs/oip21.pdf) | Medinet Habu: Gesamtplan 1:1000, Aufmaß 1:333, Tempel 1:200, Osttor 1:100, Ostfront 1:500 | frei lesbar, nicht frei |
| [Karnak’s Quaysides, Abb. 18 bis 23](https://hal.science/hal-01894903) | Karnak und Mut-Bezirk in sechs Zeitstufen | Aufsatz CC BY-NC-ND 4.0, Plan © CFEETK; nur Messwerte übernommen |
| Carlotti 2001 (Cahiers de Karnak 11) | Gesamtplan Karnak, Grundlage von Digital Karnak | nur gedruckt oder über CFEETK, siehe `offene_downloads.md` |
