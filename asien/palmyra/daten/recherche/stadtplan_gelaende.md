# Palmyra: Stadtplan und Gelände

Koordinaten in lokalen Metern wie im README: x Ost, y Nord, Nullpunkt 34.5514 N, 38.2681 E. Konfidenz A bis D, Quellen in [`quellen.csv`](quellen.csv).

## Beste Pläne

| Plan | Maßstab | Zugang | Lizenz |
|---|---|---|---|
| Schnädelbach 2010, General Map (Q01) | 1:20 000, Vektor | [frei abrufbar](https://www.asg.ed.tum.de/fileadmin/w00cip/gds/content_images/forschung/projekte/palmyra/TopographiaPalmyra.pdf) | geschützt, nur Messwerte im Repo |
| Schnädelbach 2010, Einzelblätter | genauer, Maßstab nicht geprüft | nur gedruckt | geschützt |
| Wiegand 1932, Stadtplan | nicht geprüft | [Heidelberg](https://digi.ub.uni-heidelberg.de/diglit/wiegand1932), im Browser | Wiegand starb 1936; Rechte der Mitautoren prüfen |
| Wood 1753, Tafel I und II (Q04) | Fußmaßstab | [Internet Archive](https://archive.org/details/ruinsPalmyraoth00Wood) | gemeinfrei |
| OpenStreetMap (Q02) | Geodaten | [Karte](https://www.openstreetmap.org/#map=16/34.5514/38.2681) | ODbL |

**Genauigkeit:** Das UTM-Gitter von Q01 passt mit weniger als 0,4 m Restfehler. Mit Ablesefehler rechne ich mit rund 2 m. OpenStreetMap liegt dagegen rund 5 m zu weit westlich und 4 m zu weit nördlich. Für das Modell gilt Q01.

**Lesart der Karte:** Die Legende steht nur im gedruckten Band. Schwarz sind vermutlich sichtbare oder ergrabene Mauern, Grau unsichere, Violett durch Messung erfasste. Das ist eine Annahme (D).

## Ausdehnung

- Stadt zur Blütezeit: „rund 140 ha“ und „rund 120 ha“, beide Werte im selben Aufsatz (Q31, B).
- Innerhalb der späten Mauer: 117 ha, Umfang 4,9 km (aus Q01 gerechnet; die Südostecke ist ergänzt).
- Das ältere Viertel liegt südlich des Wadis, um (-400, -150).

## Straßen

| Straße | Verlauf | Breite | Quelle | Konfidenz |
|---|---|---|---|---|
| Säulenstraße West | (-403, 394) bis (-36, 34), Richtung 134° | Fahrbahn 11,7, Hallen 7; gemessen 12,6 zwischen den Säulenachsen, Hallen 7,6 und 7,8 | Q14, Q01 | A |
| Säulenstraße Mitte | Tetrapylon bis Bogentor, Richtung 121° | Fahrbahn 14 bis 10; Hallen 6,3 bis 8,95 | Q14, Q01 | A |
| Säulenstraße Ost | Bogentor Richtung Bel, um 150° | Fahrbahn 22,7, Hallen 6,7 | Q14, Q01 | A |
| Querkolonnade | Ovalplatz (-547, 216) bis (-420, 390), Richtung 35° | nicht gemessen | Q01 | A (Lage) |
| 13 Querstraßen | Richtung 40°, meist nördlich der Säulenstraße | 3,6 bis 5,5 zwischen den Mauern | Q01 | A |
| Wadistraße | vor Agora und Nabu | 11,0 | Q05 | A an drei Stellen, sonst C |

- **Blöcke:** Im Norden liegen die Querstraßen meist 25 bis 30 m auseinander, zwei Blöcke sind rund 50 m breit (Q01). Gawlikowski misst am Haus N 25,5 bis 26,5 m (Q25).
- **Belag:** Die Säulenstraße war geschottert, nicht gepflastert: im 2. Jh. Kies mit Lehm, im 3. Jh. Kalksteinschotter (Q18, A). Die Wadistraße hatte große unregelmäßige Kalksteinplatten. Sie war die Hauptachse, bevor die Säulenstraße fertig war (Q05, A).
- **Kanal:** unter der Säulenstraße, aus kleinen Steinen mit Rinne und Deckplatten (Q18).
- **Läden:** Reihen hinter beiden Hallen, im Plan rund 4 m Jochbreite (Q01).

## Mauern und Tore

- **Um 270 keine geschlossene Mauer** (Q13). Eine „Zollmauer“ des 1. Jh. fasste Teile der Oase und der Höhen. Sie hatte keine Türme (Q30, C). Für die Stadtmauer nennt Q10 Lehmziegel auf Steinsockel, 2 m hoch. Der Verlauf ist offen; vorerst weglassen.
- **Späte Mauer, ab 272/273:** Verlauf in [`mauern_strassen.csv`](mauern_strassen.csv). Rechteckige Türme gehören zu Aurelian, U-förmige zur Zeit um 300 (Q29, A). Sie bindet Grabbauten als Türme ein (Q01). Stein: weicher, rosafarbener Kalk an der Mauer, blassgelbe Platten an den U-Türmen (Q29). Dicke und Höhe fehlen.
- **Tore:** Lage des Damaskustors und des Südtors bei der Agora aus Q01; Bauformen offen.

## Wasser

- **Efqa-Quelle** bei (-845, -363): schwefelhaltig, Bäche in die Oase (Q04, Q28, Q32).
- **Westlicher Aquädukt:** Quelle rund 7 km westlich. Ab Abu Fawares, 3 km vor der Stadt, steingefasster Kanal über Boden bis zum Lager. Hauptversorgung ab dem 1. Jh. (Q32, A).
- **Nördlicher Aquädukt:** vor allem byzantinisch, für 270 weglassen (Q32).
- **Brunnen:** viele private, auch öffentliche an der Säulenstraße. In Haus N 4,5 und 8 m tief (Q26, Q32).
- **Wadi al-Qubur:** meist trocken, zwischen Stadt und altem Viertel. Der heutige Lauf steht in `mauern_strassen.csv`. Grabungen sprechen dafür, dass der Bach um 100 n. Chr. südlich um den Bel-Hügel umgeleitet wurde (Q28, C); das passt zum heutigen Lauf.
- Hafen: keiner.

## Gelände

Heutige Höhen aus dem Copernicus-Modell (Q03), Meter über dem Meer:

| Punkt | Höhe | Punkt | Höhe |
|---|---|---|---|
| Bel-Tempel | 413,8 | Agora | 406,1 |
| Fläche nördlich des Bel-Hofs | 405,8 | Tetrapylon | 410,3 |
| Bogentor | 405,6 | Westende der Säulenstraße | 416,0 |
| Theater | 407,7 | Principia | 420,0 |
| Efqa | 412,6 | Umm Belqis (Turmhügel) | 455,9 |
| Burghügel | 536,8 | Osten der Oase | 404,9 |

- Das Modell ist ein Oberflächenmodell: Ruinen, Bäume und Schutt sind enthalten. Der Bel-Tempel stand bei der Aufnahme noch.
- Das Gelände fällt entlang der Säulenstraße um rund 10 m nach Osten.

**Belegte antike Höhenunterschiede:**

| Stelle | Befund | Quelle | Konfidenz |
|---|---|---|---|
| Wadistraße an der Agora | 2,5 m unter der Agora, rund 3 m unter dem Boden von 2010 | Q05 | A |
| Agora | auf 1,3 bis 1,6 m hoher Anschüttung; 7 oder 8 Stufen zur Straße | Q05 | A |
| Basilika neben der Agora | Boden 0,5 m über der Agora | Q06 | A |
| Theaterplatz | lag vor der Grabung unter bis zu 5 m Sand | Q10 | B |
| Bel-Hof | auf künstlich erhöhtem Hügel, Mauer außen 4,9 m Unterbau bei Wood | Q04 | B |

**Vorgehen:** Copernicus-Gelände glätten, unter Ruinen und Bäumen absenken, Wadistraße um 2,5 m unter die Agora legen. Die Höhenlinien in Q01 tragen online keine Zahlen; sie zeigen nur die Form.

## Prüfung von `daten/standort.json`

- **Nullpunkt:** passt. Er liegt 8 m neben dem Großen Tetrapylon, also in der Stadtmitte.
- **Ausdehnung:** 1500 m reichen für die Stadt, den Burghügel und den stadtnahen Teil der Oase. **Nicht** drin sind der Grabturm des Elahbel (x = -1632), der Turm des Atenatan (x = -1736) und das Westende des Tals der Gräber (bis etwa x = -2170, Q02).
- **Vorschlag, nicht umgesetzt:** `extent_m` von 1500 auf 2250 erhöhen, `step_m` 15 beibehalten, dann `python3 tools/new_city.py palmyra` neu laufen lassen. Das ergibt 301 × 301 Punkte statt 201 × 201.
