# Aksum: Stadtplan und Gelände

Koordinaten: lokale Meter, x = Ost, y = Nord, Nullpunkt 14,1208 / 38,7278 (wie `standort.json`). Umrechnung wie in `tools/new_city.py`: 110.574 m je Grad Breite, 111.320 m × cos(Breite) je Grad Länge.

## Beste Pläne

| Plan | Inhalt | Maßstab | Lizenz |
|---|---|---|---|
| Q06 Taf. 27, von Lüpke 1907 | ganze Stadt mit allen damals sichtbaren Resten, Bach, Wegen, Hängen | Maßstabsleiste bis 800 m | Todesjahr des Zeichners nicht geprüft; nur Messwerte |
| Q04 Abb. 7, Phillipson 2000 | Stadt mit 24 nummerierten Fundplätzen, Höhenlinien | Leiste 500 m | keine freie Lizenz gefunden |
| Q04 Abb. 20 | Stelenpark, alle Stelen und Gräber, Längsschnitt | Leiste 50 m | wie oben |
| Q01 Abb. 247, 248, 250, 253, 278, 294; Q06 Taf. 17-21 | Grundrisse von Palästen, Königsgräbern, Kirche | Leisten 25-100 m | Krencker † 1941; nur Messwerte |

**Einpassung** ([`plan_umrechnen.py`](plan_umrechnen.py)):

- Stelenpark: vier Punkte (Stele 1, 2, 3, Nefas Mawcha) gegen Satellitenbild, Restfehler 2 bis 4 m.
- Stadtplan 1907: sechs Punkte, Restfehler 1 bis 19 m. Die linke Blatthälfte ist durch den Buchfalz verschoben. Sie wurde um (−70, −25) m korrigiert, weil über Ta'akha Maryam, Enda Mika'el und Enda Sem'on heute unbebaute Flächen liegen. Genauigkeit dort rund ± 30 m.
- Unabhängige Probe: Der Plan von 1907 setzt die Stelengruppe im Südosten auf (−190, 447). Das Grab des Bazen in OSM liegt bei (−190, 481).

## Lage der Stadt

- Die Stadt liegt auf flachen Terrassen zwischen den Hügeln Beta Giyorgis (Nordwesten) und Mai Qoho (Osten), um das Tal des Baches Mai Hejja (Q02, Q04, A).
- Drei Achsen gehen von der Kathedrale aus (Q02, A): nach Nordosten das Tal hinauf mit den Stelen bis zu den Königsgräbern; nach Osten am Fuß des Mai Qoho mit Thronen und Ezana-Stein; nach Südwesten am Fuß von Beta Giyorgis mit den Palästen.
- Westviertel (Malake Aksum): Paläste und Oberschicht. Mitte: heiliger Bezirk (Däbtärä). Norden: Gräber. Rand: Höfe mit Landwirtschaft (Viertel D), vom Stadtgebiet durch offenes Land getrennt (Q03 S. 268, A).
- **Keine Stadtmauer und keine Tore** (Q02; Q03 S. 476, A). Im Modell keine Mauer bauen.
- **Fläche:** rund 75 ha um 500, 10.000 bis 20.000 Einwohner (Q08, A). Q17 nennt rund 100 ha und beschreibt dichte Bebauung um die Monumente, sonst lockere Höfe mit offenen Flächen (B).

## Straßen

Kein antiker Straßenbelag und keine Breite ist belegt (Lücke). Anhaltspunkte:

- Krencker nennt eine alte Hauptstraße vor der Südseite von Enda Mika'el. Ruine C liegt wohl an derselben Straße, auf dem Weg nach Enda Sem'on (Q01 S. 108, 124, A für die Beobachtung).
- Eine Straße trennt Ruine A von Ta'akha Maryam (Q01 S. 122); ob sie antik ist, sagt der Text nicht.
- Die Paläste stehen nicht in einem gemeinsamen Raster: Richtungen 327°, 344°, 345° und 23° (Dungur).
- Weg nach Norden: Die Ezana-Inschrift steht am Weg zu den Königsgräbern (Q03 S. 268).
- Weg der Stelen von den Steinbrüchen: am Südhang von Beta Giyorgis entlang (Q04 S. 247-250, Vermutung der Ausgräber).

Vorschlag für das Modell (D): gewundene Wege aus festgetretener Erde, 3 bis 5 m breit, Hauptachse 6 bis 8 m. Diese Breiten sind reine Annahme.

## Wasser

- **Mai Hejja / Mai Malahso:** Bach nur in der Regenzeit, dicht am Fuß des Mai Qoho (Q02, A).
- Heutiger Lauf in OSM, Stützpunkte: (−592, 2293), (−620, 2030), (−661, 1904), (−617, 1712), (−683, 1590), (−754, 1460), (−793, 1304), (−847, 1237), (−842, 1164), (−796, 1053), (−771, 970), (−774, 859), (−818, 728), (−862, 596), (−847, 476).
- **Antiker Zustand:** Bei der Kathedrale war das Bett flach und verzweigt. Heute ist es dort 5 bis 6 m tief und wohl künstlich vertieft (Q08 S. 484, A). Im Modell das Bett anheben und als breite, flache Rinne bauen.
- Der tiefste Teil des Kathedralbezirks war Überschwemmungsland; das hohe Podium der Kirche schützte davor (Q08, A).
- **Mai Shum:** Becken am Fuß des Mai Qoho. 1906 ein Halbkreis mit 65 m Durchmesser und höchstens 5 m Tiefe (Q01 S. 71, A). Heute größer.
- **Mai Lahlaha:** zweiter Bach vom Beta Giyorgis im Westen (Q04 Abb. 9, Q09).

## Höhen

| Ort | Copernicus-Höhe heute | Bemerkung |
|---|---|---|
| Kathedrale | 2.149 m | Podium 3,4 m im Wert enthalten möglich |
| Stelenpark, Stele 3 | 2.148 m | fällt mit rund 5° nach Süden (Q04 S. 136) |
| Ta'akha Maryam | 2.137 m | Nordkante rund 5 m höher als Südkante |
| Enda Sem'on, Enda Mika'el | 2.146 / 2.145 m | |
| Dungur | 2.134 m | |
| Königsgräber | 2.246-2.249 m | Sattel, 100 m über der Stadt |
| Beta Giyorgis, Ruine E | 2.256 m | Hangkante |

- **Höhenversatz:** Phillipsons Vermessung gibt 2.119,7 m am Fuß von Stele 1 an (Q04 S. 141), Copernicus rund 2.147 m. Der Unterschied von rund 28 m ist ein anderer Höhenbezug. Im Modell nur Copernicus verwenden und relative Höhen aus Q04 übernehmen.
- **Verschüttung:** Im Viertel K reicht die Schicht bis 4,2 m unter die heutige Oberfläche, in der Siedlung D bis 2,5 m, der Hof am Mausoleum bis rund 6,5 m (Q03, Q04, A). Unter Maria Zion liegen 3,5 bis 5,5 m Siedlungsschutt (Q08 Tab. 4, A).
- Vorschlag (D): Stadtgebiet im Westviertel um 2 bis 3 m tiefer legen als Copernicus; Terrassenkante im Stelenfeld mit 3 m Höhe ausbauen.
- Das Copernicus-Modell ist ein Oberflächenmodell. Häuser, Bäume und der heutige Kirchenneubau stecken darin.

## Prüfung von `standort.json`

| Punkt | Ergebnis |
|---|---|
| Nullpunkt im Stadtzentrum? | **Nein.** Er liegt 1,3 km südöstlich der Kathedrale in der Neustadt (Punkt aus Wikipedia, Q15) |
| Ausdehnung ± 1500 m | Dungur (x = −2300), Gudit-Stelenfeld (−2340), Ruinen E und F auf Beta Giyorgis (−1888, −1962), Ruine D, Teile der Paläste und die Königsgräber (y = 2388) fehlen |
| Vorschlag | `lat` 14.1328, `lon` 38.7178, `extent_m` 1500, `step_m` 15; `source` auf diese Datei |
| Reichweite danach | Kathedrale (156, −365), Dungur (−1220, −660), Königsgräber (1228, 1061), Gudit-Feld (−1260, −847), Ezana-Stein (688, −933) |
| Außerhalb bleiben | Steinbrüche Gobedra, Abba Pantalewon, sogenanntes Grab des Menelik |

Für den Stelenpark reicht das 30-m-Gelände nicht. Dort die Terrassen nach Q04 Abb. 20 und 21 von Hand formen.
