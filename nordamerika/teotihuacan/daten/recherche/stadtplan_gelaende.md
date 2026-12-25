# Teotihuacán: Stadtplan und Gelände

Koordinaten: lokale Meter, x = Ost, y = Nord, Nullpunkt 19,6925 / −98,8439 (wie `standort.json`). Umrechnung wie in `tools/new_city.py`: 110.574 m je Grad Breite, 111.320 m × cos(Breite) je Grad Länge.

## Raster und Richtung

| Angabe | Wert | Quelle | Konf. |
|---|---|---|---|
| Straße der Toten | 15° 28′ östlich von Nord | Q04 | A |
| Sonnenpyramide, Ost-West-Achse gemessen | 105° 45′ ± 1° | Q04 Tab. 1 | A |
| Sonnenpyramide, beabsichtigt | 105° 28′ | Q04 | A |
| Ciudadela, Ost-West-Achse | 106° 26′ ± 15′ | Q04 Tab. 1 | A |
| Mittel der OSM-Umrisse am Mondplatz | 15,9° | Q02, gemessen | B |
| Erstes Gebäude der Mondpyramide | rund 4° gegen das Raster verdreht | Q18 | C |

Empfehlung: ganze Stadt mit 15,5° drehen, Ciudadela und Schlangenpyramide mit 16,4°.

Die Straße der Toten ist die Mittelachse. Gamio legt die Hauptbauten auf Querachsen dazu (Q01 S. 110 f.):

- Die Achse der Sonnenpyramide liegt genau in der Mitte zwischen dem San-Juan-Kanal und der Nordseite der Mondpyramide.
- Die Mittelpunkte von Sonnenpyramide und Ciudadela liegen auf einer Linie parallel zur Straße.
- Rund 300 m östlich und westlich der Mondpyramide steht je eine Gruppe aus drei Hügeln (Q01). In OSM sind sie erfasst (Q02, Wege 1073687065 bis 1073687070).

## Straßen

Breiten in [`strassen.csv`](strassen.csv). In den OSM-Umrissen liegen die Plattformen an der Straße 33 bis 36 m (Nordteil), einmal 48 m (Viking-Gruppe) und 35 bis 40 m (vor dem Kanal) auseinander. Q09 nennt 45 m. Die Straße reicht rund 4 km weit; im Süden ist sie in den Tepetate (weicher Tuff) eingetieft (Q16, Q20).

Stufen, Quermauern und versenkte Höfe zwischen Sonnenpyramide und Kanal sind heute zu sehen. In den gelesenen Quellen fehlen dafür Maße (Lücke).

## Stadtviertel und Dichte

[`bebauungsdichte.csv`](bebauungsdichte.csv) gibt für jedes 500-m-Quadrat der Stadtkarte an, wie viel Prozent Wohnbau und Kultbau die Karte zeigt.

Verfahren: Abb. 3 in Q07 (Druckbild 731 × 680 Pixel, 11,1 m je Pixel) wurde mit fünf bekannten Bauten eingepasst (Tetitla, Yayahuala, Atetelco, Sonnenpyramide, Ciudadela). Restfehler bis 35 m. Das Raster ist um 15,1° gedreht. Probe: Das Quadrat N1E1 liegt auf der Ciudadela, N5W1 am Mondplatz, N2W2 auf Tetitla, S2E2 auf Teopancazco. Das stimmt mit den Bezeichnungen in Q08 und Q17 überein.

- Dicht: N1W2, N2W2, N1W3, N3W2 (36 bis 44 % Wohnbau), also westlich der Straße.
- Die Karte ist klein; benachbarte Blöcke verschmelzen. Die Zahl der Blöcke ist deshalb eine Untergrenze.
- Spalte `verdeckt_prozent`: Teile der Karte liegen unter Beschriftungen.
- Rand: Die Bebauung endet nicht an einer Mauer. Millon setzte die Grenze dort, wo 300 m lang keine Funde mehr kamen (Q03).

Eine umlaufende Stadtmauer nennt keine der gelesenen Quellen. Einzelne große Anlagen und Wohnkomplexe haben eigene Außenmauern (Q07).

Wohnbauten in der Datenbank der Kartierung nach Rang (Q07): 1.860 mittlere, 275 hohe, 545 einfache. Eine andere Spalte derselben Tabelle nennt 1.994 / 283 / 796.

## Wasser

- **San Juan:** in der Antike umgeleitet. Er folgt in der Stadt auf 3 km dem Stadtraster, erst Ost-West, dann Nord-Süd (Q03, A).
- **San Lorenzo:** auf 4,9 km begradigt, 8° südlich von Ost (Q03, A).
- Insgesamt gehen 16,9 km der heutigen Wasserläufe auf die antike Stadt zurück (Q03, A).
- Heutiger Lauf in OSM: Stützpunkte des San Juan in lokalen Metern: (919, −718), (697, −838), (502, −929), (352, −958), (92, −883), (−78, −835), (−260, −770), (−468, −720), (−671, −649), (−879, −598), (−920, −737), (−980, −899), (−1323, −812). Quer zur Straße der Toten bei etwa (−423, −727).
- **Brücke:** so breit wie die Straße, Reste großer Pfeiler im Bett (Q01 S. 111, A).
- Kanalbreite und -tiefe in der Stadt: Lücke. Bewässerungskanäle in Tlajinga waren 0,6 bis 1 m breit und 0,5 bis 0,6 m tief (Q30, C).

## Höhen

Heutiges Copernicus-Gelände im Repo (Oberfläche, 30-m-Raster), entlang der Achse der Straße:

| Stelle | Höhe über dem Meer |
|---|---|
| Mondplatz | rund 2.307 m |
| Höhe Sonnenpyramide | rund 2.297 m |
| Viking-Gruppe | rund 2.289 m |
| Überlagerte Gebäude | rund 2.281 m |
| Ciudadela, Straße | rund 2.278 m |

Die Straße fällt also auf rund 1,9 km um etwa 29 m nach Süden. Konfidenz B, Rasterhöhen, ± einige Meter.

**Achtung beim Bauen:** Das Höhenmodell enthält die Pyramiden selbst (Sonnenpyramide bis 2.354 m, Mondpyramide bis 2.342 m, Schlangenpyramide bis 2.290 m). Vor dem Bauen müssen diese Buckel und die Plattformen der Ciudadela entfernt und das Gelände darunter geglättet werden.

Antiker Boden:

- Der Untergrund ist Tepetate. Im Zentrum wurde er für Plätze und Mauern eben abgearbeitet (Q03, A).
- Am Säulenplatz liegt der Fels an einer Stelle 4 m unter der heutigen Oberfläche (Projektseite, Ergebnisse 2015: http://ppcteotihuacan.org/en/results/2015-2/, A).
- Die künstliche Aufschüttung am Säulenplatz umfasst 372.056 m³ (Q03, A).
- Im Umland haben Tagebau und Bebauung viel verändert: 205 Fundstellen sind seit 2015 verschwunden (Q03).

Vorschlag (D): Für die Straße und die Plätze heutige Höhe verwenden, da das Zentrum freigelegt ist. In den Wohnvierteln das heutige Gelände minus 0,5 bis 1 m.

## Pläne

| Plan | Maßstab | Zugang | Lizenz |
|---|---|---|---|
| Millon, Drewitt, Cowgill 1973, Teotihuacan Map | 1 : 2.000 | nur gedruckt | geschützt |
| Q07 Abb. 3, ganze Stadt | Balken 2 km | frei lesbar | © Cambridge |
| Q07 Abb. 4 bis 10, 10 Grundrisse | Balken 20 oder 50 m | frei lesbar | © S. Stewart |
| Q01 Taf. 8 und 9, Zentrum 1922 | Taf. 9 mit 1-m-Höhenlinien | Archive.org | Rechte unklar |
| Q01 Taf. 46, Mondpyramide | 1 : 1.000 | Archive.org | Rechte unklar |
| Q02 OpenStreetMap | Vektordaten | frei | ODbL |
| Q29 INAH-Lageskizze | Balken 200 m | frei lesbar | © INAH |

Pläne liegen nicht im Repo, nur Messwerte. `osm_umrisse.csv` ist aus OpenStreetMap abgeleitet: Bei Veröffentlichung „© OpenStreetMap-Mitwirkende, ODbL“ nennen.

## Prüfung von `standort.json`

- **Nullpunkt:** Er liegt am Westhang der Sonnenpyramide, rund 32 m westlich ihres Gipfels. Das ist im Stadtzentrum und brauchbar. Vorschlag: so lassen.
- **Ausdehnung:** ± 3.000 m erfasst rund 93 % der kartierten Wohnfläche (aus `bebauungsdichte.csv`). Außerhalb liegen einzelne Gruppen im Westen und Osten sowie das Südende.
- **Vorschlag, nicht ausgeführt:** Ausdehnung beibehalten. Für den Horizont fehlt der Cerro Gordo im Norden. Er gehört ins Bild, weil die Mondpyramide vor ihm steht. Dafür ein grobes Umland von ± 10 km ergänzen.
