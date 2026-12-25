# Teotihuacán: Recherche für das 3D-Modell, Übersicht

Stand: 25.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde; B Fachliteratur oder an Plan und Karte gemessen; C Wikipedia, Webseite, grobe Messung; D Annahme. Die Quellen Q01 bis Q30 stehen mit Link in [`quellen.csv`](quellen.csv).

Der Auftrag lief als geplante Aufgabe ohne Rückfragen. Entscheidungen, die der Nutzer trifft, stehen hier als Vorschlag.

## Zeitschnitt

**Vorschlag: um 450 n. Chr.** (Übergang von der frühen zur späten Xolalpan-Phase, Q19)

- Alle großen Bauten stehen in der Form, die heute zu sehen ist: Die Mondpyramide hat ihre siebte und letzte Phase (um 400, Q18), der Vorbau verdeckt die Westseite der Schlangenpyramide.
- Die Wohnkomplexe sind gebaut. Alle verfügbaren Grundrisse zeigen diese späte Stadt.
- Die meisten erhaltenen Wandbilder in den Wohnkomplexen passen zeitlich dazu (Pigmentstudie für die Xolalpan-Phase, Q21).
- Der große Brand kommt erst um 550 ± 25 (Q19). Um 450 ist die Stadt unversehrt.

**Alternative: um 250 n. Chr.** Dann ist die Schlangenpyramide auf allen Seiten sichtbar und frisch bemalt. Dagegen spricht: Die Mondpyramide ist kleiner (Gebäude 4, 89 × 89 m, Q18), der Palast des Quetzalpapálotl fehlt, und viele Wohnkomplexe entstehen gerade erst.

**Nicht übernehmen:** die kleine geknickte vierte Stufe der heutigen Sonnenpyramide. Sie geht auf den Umbau durch Batres (1905 bis 1910) zurück; ursprünglich hatte die Pyramide vier große Körper (Q01 S. 130, Q05, Q09).

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 64 Bauwerke mit Lage, Maßen, Bauzeit, Quelle und Konfidenz |
| [`osm_umrisse.csv`](osm_umrisse.csv) | 117 Umrisse als Rechtecke mit Lage, Größe und Richtung (Lizenz ODbL) |
| [`raeume_masse.csv`](raeume_masse.csv) | 97 Räume, Höfe und Treppen mit Maßen |
| [`bebauungsdichte.csv`](bebauungsdichte.csv) | Bebauung je 500-m-Quadrat der Stadtkarte von Millon, 209 Quadrate |
| [`strassen.csv`](strassen.csv) | Breiten und Verlauf der Straßen |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Pläne, Raster, Fluss, Höhen, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Paläste, Wohnkomplexe, Bauteile |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Putz, Farben, Texturen, Statuen, Pflanzen, Licht, 3D-Daten |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer besorgen könnte |

## Kerndaten

| Angabe | Wert | Quelle | Konf. |
|---|---|---|---|
| Stadtfläche | rund 20 km²; bebaut 18,76 km² | Q03; Q07 | A |
| Einwohner | rund 100.000 | Q03, Q07 | A |
| Richtung der Straße der Toten | 15° 28′ östlich von Nord | Q04 | A |
| Richtung der Ciudadela (Ost-West) | Azimut 106° 26′, also 16° 26′ gedreht | Q04 | A |
| Sonnenpyramide | 224 m Seite, 66 m hoch | Q05 | A |
| Mondpyramide | rund 150 × 140 m, 45,8 m hoch | Q06 | A |
| Schlangenpyramide | 65 × 66 m, rund 20 m hoch | Q02, Q14 | B / C |
| Ciudadela | rund 400 × 400 m | Q01, Q12 | A |
| Platz der Mondpyramide | 204,5 × 137 m | Q06 | A |
| Wohnkomplexe | rund 60 × 60 m; ausgegraben 535 bis 3.821 m² | Q02, Q07 | A |
| Wohnkomplexe | über 2.000 | Q09 | B |
| Maßeinheit | 0,83 m | Q11 | B |

**Probe:** Die OSM-Umrisse von Zacuala (61,9 × 59,4 m) und Yayahuala (60,2 × 59,9 m) passen zu den Flächen in Q07 (3.576 und 3.619 m²; Abweichung unter 3 %). Die Ciudadela misst in OSM 402 × 391 m statt 400 × 400 m.

## Größte Lücken

1. **Höhen der Gebäude.** Mauern stehen höchstens 0,75 bis 1 m hoch (Q01 S. 120). Raumhöhen, Pfeilerhöhen und Tempel auf den Pyramiden sind nicht erhalten.
2. **Stadtplan in hoher Auflösung.** Die Karte von Millon (1 : 2.000) und die Laserdaten des Projekts Q03 sind nicht frei abrufbar.
3. **Gassen.** Für die Breite zwischen den Wohnkomplexen fand sich keine Zahl.
4. **Höhen der Plattformen am Mondplatz und an der Straße.**
5. **Großer Komplex** gegenüber der Ciudadela: nur Umriss aus einer Übersichtskarte, ± 35 m.

Fortschritt der Recherche: rund 80 %.
