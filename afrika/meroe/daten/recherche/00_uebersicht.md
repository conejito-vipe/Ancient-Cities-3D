# Meroë: Recherche für das 3D-Modell, Übersicht

Stand: 26.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde (auch Maße aus deren Plänen mit Maßstab); B Fachliteratur, OSM oder an eingepasster Karte gemessen; C Wikipedia, Webseite, grobe Messung; D Annahme. Die Quellen Q01 bis Q33 stehen mit Link in [`quellen.csv`](quellen.csv).

Der Auftrag lief als geplante Aufgabe ohne Rückfragen. Entscheidungen, die der Nutzer trifft, stehen hier als Vorschlag.

## Zeitschnitt

**Vorschlag: um 100 n. Chr.**, eine Generation nach Natakamani und Amanitore

- Die Bäder werden bis zum Ende des 1. Jh. genutzt und im 2. Jh. aufgegeben (Q02 S. 171). Der große Palast M 750 entsteht im späten 1. oder frühen 2. Jh. (Q03). Um 100 stehen beide.
- Der Amuntempel hat Hof und Kiosk des Königspaars (Mitte 1. Jh.; der Hof ist spätestens im 3. Jh. da, Q01).
- Die Königspyramiden bis N 1 und N 22 stehen, darunter alle großen mit 17 bis 19 m Seite (Q12, Q13).
- Für diese Zeit sind Wohnviertel ausgegraben, am besten im Nachbarort Hamadab (Q02, Q19).

**Alternative: um 50 n. Chr.**, Regierung von Natakamani und Amanitore. Vorteil: bekanntes Königspaar, Bäder in voller Nutzung. Nachteil: Der Südbau von M 750 fehlt noch, N 1 und N 22 wären Baustellen.

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 38 Bauten und Orte mit Lage, Maßen, Bauzeit, Quelle, Konfidenz |
| [`pyramiden.csv`](pyramiden.csv) | 167 Grabbauten der drei Friedhöfe: Lage, Seite, Typ, errechnete Höhe, Datierung, steht um 100 |
| [`raeume_masse.csv`](raeume_masse.csv) | 47 Räume, Höfe und Bauteile, dazu Vergleichsmaße aus Hamadab |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Pläne, Mauer und Tore, Nil, Höhen, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Tempel, Bäder, Paläste, Wohnhäuser |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Pyramidenbau, Stein, Ziegel, Farben, Statuen, Pflanzen, Licht, 3D-Daten |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer besorgen könnte |
| [`plan_umrechnen.py`](plan_umrechnen.py) | rechnet vier Pläne in lokale Meter um |
| [`quellen.csv`](quellen.csv) | 33 Quellen mit Lizenz |

## Kerndaten

| Angabe | Wert | Quelle | Konf. |
|---|---|---|---|
| Königsstadt | Trapez 295-365 × 195 m, Mauer 3,5-7,75 m dick | Q05 | A |
| Amuntempel M 260 | 120 m bis zur Stadtmauer, Kern 49 m; Achse 114° | Q08, Q01 | A |
| Königliche Bäder | über 60 × knapp 40 m; Becken 7,25 × 7,15 m, 2,4 m tief | Q02 | A |
| Palast M 750 | 75,6 m lang, Südbau 34 × 34 m | Q09 gemessen | B |
| Paläste M 294, M 295 | je rund 53 × 53 m | Q09 gemessen | B |
| Sonnentempel M 250 | Terrasse 34,8 × 24,1 m; Umfassung 112 × 112 m | Q08, Q05 | A |
| Größte Pyramide N 11 | Seite 19,3 m; Höhe gerechnet 28 m, belegt „bis 30 m“ | Q12; Q15 | C; A |
| Pyramiden | 44 im Norden, mindestens 24 im Süden, 82 im Westen | Q05; Q12 | A; C |
| Einwohner | 20.000-25.000 (Grzymski 1984, nach Q05); 9.000 (Q18) | Q05; Q18 | A; C |

## Größte Lücken

1. **Höhen.** Außer den Pyramiden ist fast kein Bau höher als 1 bis 3 m erhalten. Pylone, Paläste und Stadtmauer sind in der Höhe Annahme.
2. **Wohnviertel auf Nord- und Südhügel.** Die Hauspläne von Shinnie (Meroitica 4 und 20) sind nicht frei zugänglich. Hamadab, 3 km südlich, liefert den Ersatz.
3. **Tempel an der Prozessionsstraße.** Lage bekannt, Nummern und Maße nicht sicher.
4. **Plan der Königsstadt von 1912 und 1914.** Die Tafel fehlt im Digitalisat; bei der Universität Liverpool ist sie hinter einer Sperre.
5. **Daten der Pyramiden.** Bei 27 Bauten ist offen, ob sie um 100 schon standen.

Fortschritt der Recherche: rund 88 % (eigene Schätzung).
