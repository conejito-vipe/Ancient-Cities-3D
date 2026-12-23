# Pompeji: Recherche für das 3D-Modell, Übersicht

Stand: 23.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation/Behörde, B Fachliteratur/Museum, C Wikipedia/OSM, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Empfohlener Zeitschnitt

**Pompeji kurz vor dem Ausbruch, Spätsommer 79 n. Chr.** (24. August, Vormittag; Datum A, siehe unten)

Gründe:
- Grundrisse, Straßen, Brunnen, Bodenhöhen und Ausstattung sind genau für diesen Zustand erhalten. Straßen, Räume und Höhenpunkte liegen als Geodaten vor (Q03–Q09, B).
- Amtlicher Führer und Mau beschreiben jeden wichtigen Bau in diesem Zustand (Q01, A; Q02, B).

Folge für das Modell: Die Stadt war nach dem Beben von 62 noch Baustelle (Q01, A). Der Jupitertempel lag in Trümmern (Q02, B), der Venustempel bestand aus fünf Quaderlagen (Q02, B), die Zentralthermen waren unfertig (Q01, A).

**Alternative: um 60 n. Chr., vor dem Beben von 62.** Forum und Tempel wären vollständig und eindrucksvoller. Dafür fehlt für viele Bauten der Beleg, wie sie vor den Reparaturen aussahen. Vorschlag: Stadt im Zustand 79 bauen und den intakten Jupitertempel (Rekonstruktion nach Mau) als abschaltbare Variante anlegen.

**Datum:** Amtlich gilt der 24. August 79 (Q01, A). Die These „24. Oktober“ hat laut einem Beitrag im E-Journal des Parks keine handschriftliche Grundlage (berichtet in Q18, C). Für das Modell ändert das Sonnenstand und Vegetation.

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 97 Bauten mit Koordinaten, Ausrichtung, Maßen, Bodenhöhe, Säulen, Dach, Bauzeit, Quelle und Konfidenz |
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

1. **Gebäudehöhen:** Nur wenige sind belegt (Basilika, Eumachia, Larenheiligtum, einige Säulen und Räume). Stadtmauer (11 m) und Türme (18,10 m) sind seit der Auswertung von Q43 belegt. Höhen von Theatern, Amphitheater, Toren und fast allen Häusern fehlen.
2. **Obergeschosse:** Das Vorhandensein ist gut belegt, die Form fast nie.
3. **Küste und Sarno-Mündung 79 n. Chr.:** Die Forschung nennt keine gesicherte Linie.
4. **Unausgegrabenes Drittel** (Teile der Regionen III, IV, V, IX, I): Nur vermutete Straßen sind bekannt.
5. **Lizenz der PBMP-Geodaten:** nicht angegeben. Vor einer Übernahme der Geometrie ins Repo beim Projekt anfragen.
6. **Farbwerte:** Farben sind beschrieben, aber nicht gemessen.

## Vorschlag für die ersten Modellstufen (nicht umgesetzt)

- Stufe A: Straßen, Insulae und die 97 Bauten als Volumen auf dem antiken Boden.
- Stufe B: Forum, Theaterviertel und Amphitheater im Detail.
- Stufe C: Haus der Vettier, Haus des Pansa, Haus des Sallust und Haus des Chirurgen mit Innenräumen (Raumfunktion und Maße belegt).

Fortschritt Pompeji: Recherche rund 87 %, Gesamtprojekt rund 15 % (eigene Schätzung).
