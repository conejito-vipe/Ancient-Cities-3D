# Hattuša: Recherche für das 3D-Modell, Übersicht

Stand: 24.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungsbericht oder Behörde; B Fachliteratur oder eigene Messung im Plan; C Wikipedia, Kultur- und Reiseseiten; D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt

**Vorschlag: um 1200 v. Chr., unter Šuppiluliuma II., kurz bevor die Stadt verlassen wird.** Das ist eine Annahme dieser Recherche; der Nutzer konnte nicht gefragt werden.

| | um 1400 v. Chr. (Alternative) | um 1200 v. Chr. (Vorschlag) |
|---|---|---|
| Großer Tempel, Stadtmauer, Poternenmauer | stehen (Q11) | stehen |
| Palast auf Büyükkale | ältere Burg, Grundriss kaum belegt | Ausbau BK III, Plan vorhanden (Q08) |
| Tempelviertel der Oberstadt | in Betrieb (Q11) | meist aufgegeben, Töpfereien und Wohnhäuser darüber (Q11) |
| Kammern der Südburg, Nişantaş, Reliefs von Yazılıkaya | fehlen | vorhanden (Q11) |
| Wohnviertel der Unterstadt | bewohnt | nur noch teilweise; Q08 sieht das Ende schon im 14. Jh. |

- Der Grund: Nur um 1200 stehen Palast, Tore, Großer Tempel und die späten Kultbauten gleichzeitig.
- Der Preis: Die meisten Tempel der Oberstadt sind dann keine Tempel mehr. Wer das volle Tempelviertel zeigen will, nimmt 1400.
- Eine Mischung beider Zustände wäre falsch und sollte nicht gebaut werden.

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 52 Einträge mit Lage, Achse, Maßen, Höhe, Stützen, Dach, Bauzeit, Zustand um 1200 und um 1400 |
| [`bauwerke_plan.csv`](bauwerke_plan.csv) | 49 gemessene Grundrisse, davon 22 im Tempelviertel |
| [`raeume_masse_plan.csv`](raeume_masse_plan.csv) | 998 Räume mit Länge, Breite, Achse und Lage |
| [`mauerzuege_osm.csv`](mauerzuege_osm.csv) | 1.381 Mauerzüge als Koordinaten (ODbL) |
| [`stadtmauer.csv`](stadtmauer.csv) | Verlauf der Mauern in 30 Abschnitten mit Stand: freigelegt, sichtbar, vermutet |
| [`gewaesser_felsen.csv`](gewaesser_felsen.csv) | Teiche, Felsen und heutige Bäche (ODbL) |
| [`karte_auslesen.py`](karte_auslesen.py) | erzeugt die fünf Messtabellen neu |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Plan, Straßen, Mauern, Höhen, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Räume, Bauweise, Wohnhäuser |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Lehm, Texturen, Skulpturen, Pflanzen, Licht, 3D-Daten |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer selbst laden müsste |

Lizenz: `mauerzuege_osm.csv` und `gewaesser_felsen.csv` sind Auszüge aus OpenStreetMap, die übrigen Messtabellen teilweise daraus abgeleitet: © OpenStreetMap-Mitwirkende, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Wer sie weitergibt, muss das nennen und dieselbe Lizenz nutzen.

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Fläche | 1,8 km² | Q12 | C |
| Äußerer Mauerring | 6,6 km; eigene Messung 6,2 km | Q11; Q02 | C; B |
| Alle Mauern | über 9 km; eigene Messung 8,8 km | Q19, Q11; Q02 | A; B |
| Höhenunterschied | rund 280 m; heutiges Gelände 1.016 m am Bach bis 1.288 m am Sphinxtor | Q11; Q28 | C; A |
| Einwohner | 10.000 bis 12.000 (Schätzung Schachner) | Q11 | C |
| Großer Tempel | 65 × 42 m; eigene Messung 64,8 × 43,2 m | Q11; Q01 | C; B |
| Büyükkale | rund 250 × 140 m | Q08 | A |
| Yerkapı-Wall | 250 m lang, bis 80 m breit | Q20 | A |

## Wichtigste Lücken

1. Höhen fast aller Bauten. Belegt oder berechnet sind nur die Magazine (Q03), die Geschosshöhen (Q03, Q09) und der Mauernachbau (Q11).
2. Bemalung und Putzfarbe der hethitischen Bauten.
3. Neves Tempelnummern: Nur Tempel 2, 3, 5, 7, 30 und 31 sind im Plan benannt.
4. Der Ostteil der Burg und der Oststreifen der Stadt: Q02 zeigt dort Räume, die nicht einzeln gemessen sind.
5. Antike Bodenhöhen als Zahlen.

## Vorschlag für die Modellstufen (nicht umgesetzt)

- **Stufe A:** Gelände mit verschobenem Nullpunkt, Mauern aus `stadtmauer.csv`, Bauten als Volumen.
- **Stufe B:** Großer Tempel mit Magazinen, Mauer nach dem Vorbild des Nachbaus, die drei Skulpturentore, Yerkapı, Büyükkale.
- **Stufe C:** Innenräume aus `raeume_masse_plan.csv`, Teiche, Südburg-Kammern, Yazılıkaya, Werkstätten im Tempelviertel.

Fortschritt Hattuša: Alle zehn Punkte des Rechercheauftrags sind bearbeitet, Lücken sind benannt. Rechercheauftrag 85 %, Gesamtprojekt rund 12 % (beides eigene Schätzung).
