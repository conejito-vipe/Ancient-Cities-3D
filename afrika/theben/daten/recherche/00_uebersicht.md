# Theben: Recherche für das 3D-Modell, Übersicht

Stand: 25.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation, Vermessung oder Behörde; B Fachliteratur, Museum oder ältere Bauaufnahme; C Wikipedia, Reiseseite oder OpenStreetMap; D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

Der Auftrag lief als geplante Aufgabe ohne Rückfragen. Der Nutzer hat danach den Zeitschnitt und das größere Gelände bestätigt und zwei fehlende Quellen geliefert (Q34, Q35).

## Zeitschnitt

**Um 1155 v. Chr., Ende der Regierung Ramses’ III., vom Nutzer bestätigt am 25.12.2026** (Regierung 1184 bis 1153 nach Q02).

- Die großen Bauten des Neuen Reichs stehen: der Säulensaal in Karnak, der Luxortempel mit Pylon, Ramesseum und Medinet Habu.
- Medinet Habu ist frisch vollendet und als einziger Bezirk bis zu Türbreiten vermessen und frei veröffentlicht (Q04, Q04b).
- Nur für diese Zeit gibt es zugleich Wohnhäuser, Kanal, Kai und Wasserstände mit Höhen über Meer.
- Deir el-Medina ist bewohnt, mit rund 68 Häusern im Mauerring (Q13).

**Folgen für das Modell.** Vieles, was Besucher heute in Karnak sehen, gibt es um 1155 **noch nicht**: erster Pylon, erster Hof, Taharqa-Kiosk, die 21 m hohe Umfassungsmauer, Opet-Tempel, Kaitribüne und die Sphingen mit Menschenkopf an der Allee. Front des Tempels ist der zweite Pylon. Der Totentempel Amenophis’ III. ist seit dem Erdbeben um 1200 Ruine (Q23, C).

**Verworfene Alternative: um 1355 v. Chr. unter Amenophis III.** mit dem Palast von Malqata, dem Hafen Birket Habu und dem größten Totentempel. Dagegen spricht: Für Malqata und den Totentempel fanden sich keine Maße, und der Säulensaal, das Ramesseum und Medinet Habu fehlen.

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 73 Bauten mit Lage, Maßen, Säulen, Bauzeit und Zustand um 1155; S01 bis S06 sind jünger |
| [`plan_umrisse.csv`](plan_umrisse.csv) | Ecken von 43 Umrissen aus OpenStreetMap |
| [`strassen_wasser.csv`](strassen_wasser.csv) | Prozessionsweg, heutiger Nil, heutige Umfassungsmauern |
| [`karnak_ufer_1155.csv`](karnak_ufer_1155.csv) | Uferlinie, Insel, Becken und Kanal vor Karnak nach Abb. 19 der Ausgräber (hypothetisch), Ostmauer des Neuen Reichs |
| [`statuen_karnak.csv`](statuen_karnak.csv) | 19 Statuen aus der Cachette mit Höhe und Material; Standort um 1155 unbekannt |
| [`graeber.csv`](graeber.csv) | 111 Gräber mit Lage |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Lage, Achsen, Wohnstadt, Nil, Höhen, Nullpunkt und Gelände, Pläne |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Raummaße, Haustypen |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Farben, Texturen, Statuen, Pflanzen, Licht, 3D-Modelle |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | was der Nutzer selbst besorgen müsste |
| [`osm_auslesen.py`](osm_auslesen.py) | erzeugt die drei OSM-Tabellen neu |

`plan_umrisse.csv`, `strassen_wasser.csv`, `graeber.csv` und die Lagespalten in `bauwerke.csv` sind aus OpenStreetMap abgeleitet: © OpenStreetMap-Mitwirkende, ODbL 1.0.

## Kerndaten

| Angabe | Wert | Quelle | Konf. |
|---|---|---|---|
| Großer Säulensaal | 103 × 52 m, 134 Säulen, bis 24 m hoch | Q02, Q05 | B |
| Mittel- und Seitensäulen | 21 m und rund 13 m hoch, 3,6 und 2,6 m dick | Q02, Q05, Q29 | B |
| Achse von Karnak | rund 117°, Sonnenaufgang der Wintersonnenwende | Q19, Q01 | B |
| Luxortempel | 260 m lang; Pylon 65 × 24 m; Kolonnade 15,9 m | Q05, Q14 | B, Pylon C |
| Medinet Habu, Mauerring | 210 × 315 m, 10 bis 11 m dick, rund 18,4 m hoch | Q04b | A |
| Medinet Habu, Großer Pylon | 67,8 m breit, rund 24,45 m hoch | Q04 | A |
| Ramesseum | Bezirk rund 177 × 274 m, Pylon rund 68 m | Q04 | A |
| Hochwasser Jahr 7 Ramses’ IX. | 74,87 m ü. M. in Medinet Habu (rund 74,2 m im neueren Höhensystem) | Q04b | A |
| Niedrigwasser unter Ramses III. | rund 66,5 m ü. M., geschätzt (rund 65,8 m neu) | Q04b | A |
| Reihenhäuser Medinet Habu | 16,5 × 6,2 m und 11 × 6,2 m, Gasse 1,60 m | Q04b | A |

**Probe:** Zwei unabhängige Quellen passen zusammen. OpenStreetMap und Digital Karnak weichen bei Säulensaal, Pylon I, VII und VIII nur um 0,2 bis 2,3 m in der Länge ab. Bei Pylon IV, V und VI schließt OSM offenbar Seitenmauern ein.

## Größte Lücken

1. **Die Wohnstadt am Ostufer** ist kaum ausgegraben. Fläche, Straßen und Häuser wären dort Annahme.
2. **Nilufer und Landeplatz vor Karnak** um 1155: Es gibt einen Vorschlag der Ausgräber, aber keinen Nachweis.
3. **Umfassungsmauer des Neuen Reichs** in Karnak: Ostseite und Dicke bekannt, übrige Seiten und Höhe nicht.
4. **Säulenraster** in Karnak und Luxor.
5. **Raummaße** der Königsgräber, Maße von Malqata und des Totentempels Amenophis’ III.

## Vorschlag für die ersten Stufen (nicht umgesetzt)

- **Stufe A:** Gelände, Nil und Nebenarm, Karnak (Pylone II bis X, Säulensaal, Ach-menu), Luxortempel, Ramesseum, Medinet Habu, Totentempel als Grobformen.
- **Stufe B:** Medinet Habu begehbar nach Hölscher, Säulensaal mit Obergaden, Obelisken, Masten, bemalte Tünche.
- **Stufe C:** Reihenhäuser Medinet Habu, Deir el-Medina, ein Königsgrab, Menschen; Wohnstadt am Ostufer als gekennzeichnete Annahme.

Fortschritt Theben: Rechercheauftrag rund 88 %, Gesamtprojekt rund 9 % (eigene Schätzung).
