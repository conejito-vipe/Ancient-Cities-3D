# Alexandria – Korrekturen und offene Punkte zur Datei v5

Stand: 17.12.2026. Ausgangsdatei: `alexandria_alles_komplett_v5.json` (unverändert übernommen).
Die Modellierung in Stufe A verwendet die unten genannten Entscheidungen.

## Korrigiert bzw. ersetzt in Stufe A

| # | Thema | Datei v5 | Umsetzung in Stufe A | Grund |
|---|---|---|---|---|
| 1 | Geländeausdehnung | ±2200 m | ±3500 m (x), ±3000 m (y) in `alexandria_10m_dem.asc` | Pharos (x −3180), Heptastadion-Westende (x −2876) und Mareotis (y −2786) lagen außerhalb |
| 2 | Pharos-Inselhöhe | `peak_elevation_m: 120` | Insel 6 m, Turm steht auf Sockel 12 m | 120 m entspricht der Turmhöhe (110 m) plus Sockel, nicht dem Gelände |
| 3 | Kanobos-Straße Länge | Struktur 1200 m, Wegpunkte ca. 3900 m | 1200 m (Strukturdatensatz) | Die Wegpunkte weichen ab; offen, siehe unten |
| 4 | Kanobos-Straße Breite | Struktur 30 m, Achse 24 m | 24 m Fahrbahn + 3 m Kolonnade je Seite (= 30 m) | Beides ist vereinbar, wenn die Kolonnaden zählen |
| 5 | Gittermaß Modell | 10 m | 20 m (Export) | Dateigröße glTF ca. 10 MB statt ca. 36 MB; 10-m-Raster bleibt in `daten/` |
| 6 | Theater Kom el-Dikka | „römisch“, Zeitfenster 3. Jh. v. – 2. Jh. n. Chr. | Modell gekennzeichnet als `SPAETANTIK` | Bau 4. Jh. n. Chr. (Wikipedia nach Hemeda 2013), außerhalb des Zeitfensters |

## Offen (nicht geklärt, in Stufe A nur als Näherung)

- **Küstenlinie:** Aus dem Copernicus-DEM abgeleitet (Meeresniveau 0 m), Näherung.
- **Heptastadion-Breite 180 m:** Aus der Datei übernommen, nicht belegt. Quelle prüfen.
- **Stadtmauer:** Verlauf ist Annahme (Strabon 17.1.8), Tore angenommen. Siehe `daten/alexandria_stadtmauer_trace.json`.
- **Serapeion:** Lage und Podesthöhe nach Grabungsplänen prüfen. Obelisken sind Platzhalter (3 × 3 m, 18 m).
- **Königsviertel:** Vier Hallenblöcke sind Platzhalter, keine belegten Grundrisse.
- **Theater Kom el-Dikka:** In Stufe B gestuft, in Stufe C auf Quellmaße korrigiert (siehe unten).
- **Sonnenstände:** Die Werte der Lichtpresets sind übernommen, aber nicht gegen einen Sonnenstandsrechner geprüft.
- **Kameras:** Die Presets aus der Datei sind übernommen. Die Blickachse der Pharos-Kamera trifft den Turm nicht direkt (Ziel liegt bei x −1800 m, der Turm bei x −3180 m).

Quellen und Sicherheitsgrade werden mit der Recherche (siehe `00_auftrag`-Paket) nachgetragen.

## Stufe B (Details, Texturen, Viewer)

- Texturen sind prozedural erzeugt (`skripte/generate_textures.py`), keine externen Fotos. Damit entfallen Lizenzfragen, die Muster sind aber Platzhalter.
- Kulisse: rund 4000 Wohnhäuser und 220 Palmen als schematische Platzhalter. Ihre Lage ist eine Näherung auf Basis des Stadtrasters, nicht belegt.
- Theater: Sitzreihen sind als zehn Stufen modelliert, weiterhin spätantik gekennzeichnet.
- Serapeion-Treppe, Peristyl und Architrav sind Näherungen ohne Quelle.
- Stadtmauer bleibt ungebaut.

## Stufe C (echtes Gelände, Stadtmauer, Maßkorrekturen)

- **Gelände:** Copernicus GLO-30 (Kachel N31_00_E029_00, DSM, ca. 30 m), Rohdatei in `daten/quellen/dem_n31e029.tif`. Geglättet (Gauß 80 m), Meer = 0 m, Mareotis-See leicht negativ. Monumente werden auf die Maßhöhe der Datei gesetzt, weil das DSM Gebäude mitmisst (Theater 34 m statt 11 m).
- **Pharos:** Mittleres Achteck 16,4 m Breite (Quelle: Wikipedia, nach Idrisi/Ausgrabungsangaben, Sicherheitsgrad mittel); Turmkopf Durchmesser 8,7 m (vorher 7 m falsch). Höhe 103–118 m (Schätzungen) bleibt offen.
- **Serapeion:** Obelisken aus Stufe B entfernt; die Quelle nennt keine Obelisken. Pompeius-Säule (298–302 n. Chr.) liegt außerhalb des Zeitfensters und ist nicht gebaut.
- **Stadtmauer:** Schmalseiten 2 × 1,35 km (Strabon 17.1.8), 7 m hoch, 2,5 m dick, Ecktürme und Torturm angenommen. Verlauf nicht belegt.
- **Quellen:** Strabon 17.1 (penelope.uchicago.edu), Wikipedia Lighthouse of Alexandria und Serapeum of Alexandria, Copernicus GLO-30 (copernicus-dem-30m.s3.amazonaws.com).
- **Kanobos-Länge** (1200 m vs. ca. 3900 m): Strabon nennt keine Länge; die Werte passen zum Heptastadion (1200 m / 3900 ft), vermutlich Verwechslung. Ungeklärt.
- **Heptastadion:** Länge 1260 m (Wikipedia, mittel). Breite: Modell nutzt 200 m (Wikipedia, ohne Quellenangabe, niedrig); Datei hatte 180 m.
- **Kom el-Dikka, Fachaufsatz Majcherek (2010, S. 472–475):** Theater oder Odeion im 4. Jh. errichtet, im späten 5. bis frühen 6. Jh. umgebaut. Die Bezeichnung „spätantik“ im Modell ist damit für die Umbauphase belegt; die Erstanlage ist 4. Jh. Die PCMA-Angabe „römisch 1.–3. Jh.“ ist damit nicht die Bauzeit des Theaters. Modell-Bezeichnung bleibt „spätantik“.
- **Kom el-Dikka, PCMA-Projektseite (p=23011, Screenshot):** Das Theater wird als römisch (1.–3. Jh.) beschrieben, im 6. Jh. zum überdachten Hufeisen umgebaut. Die Bezeichnung „spätantik“ im Modell ist damit offen (Entscheidung ausstehend).
- **Kom el-Dikka (Bericht Majcherek 2006, PAM XVIII, S. 29–40 geprüft):** Der Bericht nennt keine Theatermaße und datiert das Theater nicht. Die dort genannten spätantiken Hörsäle (5.–frühes 6. Jh.) liegen an der Portikus und sind nicht das Theater. Die Datierung des Theaters bleibt auf Wikipedia (4. Jh.) gestützt.
- **Kom el-Dikka:** Bau 4. Jh. n. Chr. (Wikipedia nach Hemeda 2013), bleibt als SPAETANTIK gekennzeichnet. Ein Vorgänger-Odeion des 2. Jh. wird nur auf einer Beschilderung genannt (niedrig). Maße korrigiert: Cavea 33 m statt ca. 68 m, 13 Reihen (laut Ancient Theatre Archive ursprünglich bis 17 Reihen) statt 10, Orchestra 6 m. Gründungsdatum widersprüchlich (Ende 4. Jh. oder spätes 2./frühes 3. Jh.). Stufenhöhe 0,4 m und Bühnenwand sind Annahmen.
- **Pharos-Höhe** 103–118 m (Schätzungen), nicht gesichert.
- Vollständige Liste mit Sicherheitsgraden: `daten/quellen.md`.

## Stufe C, Nachtrag 17.12.2026 (Kanobos-Straße, Mauer, Heptastadion)

- **Kanobos-Straße:** 5,3 km statt 1200 m (Strabon: 30 Stadien). Achse 65,25° statt 285° (Ferro & Magli 2012). Mitte 450 m westlich des Ursprungs, damit das Serapeion innerhalb der Westmauer liegt (Annahme). Die Straße folgt jetzt dem Gelände (50-m-Abschnitte) und ist nicht mehr eingeebnet.
- **Stadtmauer:** an beiden Straßenenden senkrecht zur Straße, je 1340 m (Strabon 7–8 Stadien), mittig auf dem Tor. Das heutige DEM zeigt dort weder Küste noch Seeufer (Verlandung); die Lage der Enden ist deshalb eine Annahme. Tore: Mondtor (Westen), Sonnentor / Kanobisches Tor (Osten).
- **Heptastadion:** 1300 m (Goiran et al. 2009), am Festlandende gekürzt. Breite weiter 200 m, unbelegt (keine Fachquelle nennt eine Breite).
- **Häuser:** Raster an der Straßenachse ausgerichtet (65,25° / 155,25°), Bereich zwischen den Toren.
- **Pharos:** 110 m bleibt; mittelalterliche Messungen ergeben 106–132 m.

## Stufe D (weitere Bauten nach Strabon)

- Neu: Caesareum mit zwei Obelisken (ALX_07), Timonium (ALX_08), Gymnasion (ALX_09), Paneion (ALX_10). Lage nach Strabon 17.1.9–10 geschätzt; nur Obeliskenhöhe (21 m), Timonium-Esplanade (50 × 22 m) und die Mindestlänge der Gymnasion-Portiken (1 Stadion) sind belegt.
- Das heutige Ufer liegt durch Aufschüttungen (Corniche) weiter nördlich als das antike; Caesareum und Timonium sind am heutigen Ufer ausgerichtet.
- Viewer: Rücklink „← Übersicht“ ergänzt (Projektregel).

## Stufe E (Ausbau auf Ephesos-Standard)

- 14 weitere Bauten nach Strabon 17.1.6–10 (ALX_11 bis ALX_24), insgesamt 24. Lage meist nach Strabons Reihenfolge geschätzt, Maße meist angenommen (siehe `quellen.md`).
- Begehbare Innenräume: Serapeion-Tempel mit Kultbild, Caesareum-Cella mit Statue, Speisehaus (Oikos) des Museion. Kultbilder schematisch.
- Vier Haustypen: Ziegelhaus mit Ziegeldach, Putzhaus mit Flachdach, Hofhaus (Peristyl), zweigeschossiges Haus. Verteilung angenommen.
- Texturen: CC0-Sets von ambientCG statt prozeduraler Muster (`daten/texturen/LIZENZ.md`).
- Caesareum steht auf 2,5 m, weil das DEM dort eine Senke unter 0 m hat (Messfehler des Oberflächenmodells).
- Kibotos: Becken im DEM auf −2 m eingetieft (`generate_dem.py`).
- Getestet: Headless-Chromium am Desktop (alle Ansichten, Rundgang, keine JS-Fehler) und Telefon-Emulation (kein horizontales Scrollen, Rücklink sichtbar). Kein echtes Gerät.

## Stufe E, Nachtrag (Quellenregel 17.12.2026: nur belegbare Quellen, Behörde hat Vorrang)

- Serapeion auf belegte Maße umgestellt: Bezirk 174 × 77 m, Tempel 27,5 × 24,6 m, Granitsäulen 7,1 m (Janssen nach Rowe & Rees 1957). Vorher Dateiwerte 150 × 120 m und 60 × 40 m.
- Kom el-Dikka: Behörde nennt „spätrömisch bis byzantinisch“ (Odeion); Kennzeichnung „spätantik“ bleibt.
- Alle Objekte mit angenommenen Maßen tragen im Namen das Suffix `_RW` (Richtwert), wie im Rom-Modell (533 Objekte). Ohne `_RW` sind die Maße belegt oder stammen aus der Projektdatei.
