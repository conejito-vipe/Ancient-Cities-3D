# Pompeji: Recherche für das 3D-Modell, Übersicht

Stand: 23.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation/Behörde, B Fachliteratur/Museum, C Wikipedia/OSM, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt

**Entschieden (Nutzer, 23.12.2026): Pompeji unbeschädigt, um 60 n. Chr.**, vor dem Erdbeben von 62. Einzelheiten und Abweichungen vom Plan: [`zeitschnitt_60.md`](zeitschnitt_60.md).

Die ursprüngliche Empfehlung war der Zustand kurz vor dem Ausbruch 79 n. Chr., weil er am besten belegt ist. Angaben zu 79 bleiben als Beleg in den Dateien stehen; für das Modell gelten `modell_60` und `zustand_60`.

**Datum des Ausbruchs (nur zur Information):** Amtlich gilt der 24. August 79 (Q01, A). Die These „24. Oktober“ hat laut einem Beitrag im E-Journal des Parks keine handschriftliche Grundlage (berichtet in Q18, C).

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 97 Bauten mit Koordinaten, Ausrichtung, Maßen, Bodenhöhe, Säulen, Dach, Bauzeit, Quelle und Konfidenz |
| [`zeitschnitt_60.md`](zeitschnitt_60.md) | Was sich für den Zustand um 60 n. Chr. ändert |
| [`ergaenzung/`](ergaenzung/README.md) | Zweiter Recherchelauf: freie OSM-Umrisse als GeoJSON, Maße des Großen Theaters, weitere Räume und 15 weitere Bauten (Stand 79; Bauzeit vor dem Modellieren gegen `zeitschnitt_60.md` prüfen) |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Ausdehnung, Raster, Mauern, Tore, Höhen, Küste, Fluss, Prüfung von `standort.json` |
| [`mauer_tuerme_tore.md`](mauer_tuerme_tore.md) | Höhen, Aufbau und Zustand 79 von Mauer, Türmen und Toren |
| [`strassen.csv`](strassen.csv) | 69 Straßen: Länge, Fahrbahnbreite, Fassadenabstand, Richtung |
| [`brunnen_wassertuerme.csv`](brunnen_wassertuerme.csv) | 35 Brunnen-Umrisse und 14 Wassertürme mit Koordinaten |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md), [`raeume_masse.csv`](raeume_masse.csv) | Haustypen, Dichte, Geschosse; 141 Raummaße aus zehn Bauten |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Mauerwerk, Farben, Texturen, Statuen, Pflanzen, Licht, 3D-Modelle, freie Bilder |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer selbst laden müsste |

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Fläche innerhalb der Mauer | 63,5 ha (Führer) / 62,8 ha (OSM-Umriss, eigene Messung) | Q01 / Q10 | A / C |
| Größte Ausdehnung | rund 1.200 × 720 m | Q02 | B |
| Stadtmauer | über 3.200 m, zwölf Türme, sieben Tore | Q01 | A |
| Antike Bodenhöhe | 6 bis 50 m ü. M., Median 26 m | Q06 | B |
| Gebäude im Plan | 1.164 | Q07 | B |
| Einwohner | bis 11.500 nach Haushaltszählung; ältere Zahl 20.000 | Q21 | C |

## Wichtigste Lücken

1. **Gebäudehöhen:** Nur wenige sind belegt (Basilika, Eumachia, Larenheiligtum, einige Säulen und Räume). Stadtmauer (11 m) und Türme (18,10 m) sind seit der Auswertung von Q43 belegt. Die Bühnenfront des Großen Theaters ist rund 8,5 m hoch (`ergaenzung/`). Höhen von Amphitheater, Kleinem Theater, Toren und fast allen Häusern fehlen.
2. **Obergeschosse:** Das Vorhandensein ist gut belegt, die Form fast nie.
3. **Küste und Sarno-Mündung 79 n. Chr.:** Die Forschung nennt keine gesicherte Linie.
4. **Unausgegrabenes Drittel** (Teile der Regionen III, IV, V, IX, I): Nur vermutete Straßen sind bekannt.
5. **Lizenz der PBMP-Geodaten:** nicht angegeben. Vor einer Übernahme der Geometrie ins Repo beim Projekt anfragen.
6. **Farbwerte:** Farben sind beschrieben, aber nicht gemessen.

## Vorschlag für die ersten Modellstufen (nicht umgesetzt)

- Stufe A: Straßen, Insulae und die 97 Bauten als Volumen auf dem antiken Boden.
- Stufe B: Forum, Theaterviertel und Amphitheater im Detail.
- Stufe C: Innenräume in Häusern mit alter Ausstattung: Haus des Fauns, Haus des Sallust, Haus des Chirurgen, Haus der Silberhochzeit.

Fortschritt Pompeji: Recherche rund 87 %, Gesamtprojekt rund 15 % (eigene Schätzung).
