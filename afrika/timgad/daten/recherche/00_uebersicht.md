# Timgad: Recherche für das 3D-Modell, Übersicht

Stand: 24.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde, B Fachliteratur oder Museum, C Wikipedia, OSM oder Reiseseite, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt

**Entschieden (Nutzer, 24.12.2026): um 215 n. Chr.**, nach der Einweihung des Quellheiligtums 213. Für das Modell gilt die Spalte `um_215` in `bauwerke.csv`. Gründe:

- Die Stadt steht auf einem Höhepunkt, und fast alle gut vermessenen Bauten sind da: Raster von 100, Forum, Theater (158 bis 168), Trajansbogen (spätestens 203), Markt des Sertius, Kapitol, Süd- und Ostthermen, Quellheiligtum (213).
- Die Stadtmauer ist spätestens in severischer Zeit gefallen, der Streifen im Westen und Süden überbaut (Q11). Genau diesen Zustand zeigen Grabung und Plan.
- Mehrere Bauten sind durch Inschriften datiert: 158, 167 bis 169, 197 bis 199, 203, 209 bis 211, 213.

**Verworfene Alternative: um 365 n. Chr.** Kapitol unter Valentinian und Valens erneuert (364 bis 367), Kleidermarkt, Bibliothek und erste Kirchen. Der heutige Mauerbestand passt noch besser, aber die Datierung vieler Umbauten ist offen, und die Portiken des Kapitols sind schlechter bekannt. Für einen zweiten Zeitschnitt genügt es, einzelne Bauten ein- und auszublenden (Spalte `um_215` in `bauwerke.csv`).

Nicht empfohlen: um 100 bis 120 (nur Raster, Mauer und Forum, Holz- und Lehmbauten unbekannt) und 539 (Festung gut belegt, Stadt zerstört).

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 60 Einträge (Bauten und Teilbauten) mit Koordinaten, Achse, Maßen, Säulen, Dach, Bauzeit, Zustand um 215 |
| [`insulae.csv`](insulae.csv) | 132 Rasterzellen (12 × 11) mit Eckpunkten und Belegung |
| [`strassen.csv`](strassen.csv) | Straßenachsen des Rasters und zwei Ausfallstraßen mit Breiten |
| [`forum_basen.csv`](forum_basen.csv) | 32 Statuenbasen auf dem Forum mit Lage, Maß, Statue |
| [`raeume_masse.csv`](raeume_masse.csv) | 70 Raummaße zu 19 Einträgen |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Ausdehnung, Raster, Mauer, Tore, Wasser, Gelände, Einpassung des Plans, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Innenräume, Haustypen, Dichte |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Farben, Texturen, Statuen, Brunnen, Pflanzen, Licht, freie Bilder, Rekonstruktionen |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer selbst laden müsste |

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Ummauerte Stadt | N 324,35 m, S 328 m, O 357 m, W 354,67 m | Q01 S. 343 | A |
| Raster | 132 Zellen; Insula meist 20 bis 21 m im Quadrat, im Plan 20,7 × 20,8 m (Median) | Q01, Q03, Q05 | A |
| Fahrbahnen | Decumanus 4,40 bis 5,10 m, Cardo 5,00 bis 5,30 m | Q01 S. 343-346 | A |
| Achse des Decumanus | rund 85° (Azimut, rechtweisend) | Q05 mit Q06 eingepasst; Q12 | B |
| Stadtgebiet in der Blütezeit | rund 60 ha; Welterbe 90,54 ha | Q02 S. 96; Q10 | A |
| Heutige Bodenhöhe | 1.040 m (Nordosttor) bis 1.071 m (Festung) | Q26 | B |
| Einwohner | 2.000 bis 4.000 (Gründung), bis 15.000 (Anfang 3. Jh.) | Q29; Q14 nach Courtois | C |

## Wichtigste Lücken

1. **Gesamthöhen** fast aller Bauten. Belegt sind nur Säulen, der Trajansbogen (rund 12 m) und die Rekonstruktionshöhe der Basilika (14 m).
2. **Aufgehendes der Wohnhäuser:** Obergeschosse sind belegt, ihre Höhe, Fenster und Dachformen nicht.
3. **Quellheiligtum und Festung:** die maßgebliche Publikation (Lassus 1981) liegt nicht vor.
4. **Datierung der Bibliothek** und mehrerer Thermen.
5. **Lage von elf Randbauten** nur auf ±25 bis 40 m bekannt.
6. **Farben und Pflanzen:** keine Farbanalyse und keine Pollendaten aus Timgad gefunden.

## Vorschlag für die ersten Modellstufen (nicht umgesetzt)

- Stufe A: Gelände, Straßen, 132 Insulae und die Großbauten als Volumen.
- Stufe B: Forum, Trajansbogen, Theater, Sertiusmarkt und Kapitol im Detail; hier sind Säulen und Grundrisse am besten belegt.
- Stufe C: Große Nord- und Südthermen, Häuser des Sertius, der Blumenkübel und des Hermaphroditen mit Innenräumen.

Fortschritt Timgad: Rechercheauftrag 100 % bearbeitet, Lücken benannt; Gesamtprojekt rund 15 % (eigene Schätzung).

## Entscheidung zum Zeitschnitt (24. Dezember 2026)

Das Modell zeigt Timgad um 215 n. Chr. Festung, Kirchen, Westkloster, Spätmauer, Liberalis-Brunnen und Bibliothek kommen in den Schalter „Spätere Bauten“, der beim Start aus ist. Bauten mit unsicherer Bauzeit haben einen eigenen Schalter. Näheres in [`../modell_annahmen.md`](../modell_annahmen.md).
