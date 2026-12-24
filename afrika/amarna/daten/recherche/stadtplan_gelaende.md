# Amarna: Stadtplan und Gelände

## 1. Ausdehnung und Viertel

- Stadtband rund 6 km entlang des Nils und rund 1 km tief (Q18, B); Borchardt nennt 7 km und höchstens 1,5 km (Q17, A).
- Keine Stadtmauer. Die Stadt lag offen (Q02, A). Ummauert waren nur Tempel, Paläste, Gehöfte und das Arbeiterdorf.
- Gesamtgebiet Achet-Aton zwischen den Grenzstelen: 20 bis 25 km × 13 km (Q34, A).

| Viertel | Lage und Größe | Quelle | Konfidenz |
|---|---|---|---|
| Nordstadt mit Uferpalast | 800 m N-S, höchstens 250 m breit | Q07 | A |
| Nordpalast | 148 × 115 m, frei stehend | Q06, Q16 | B |
| Nordvorstadt | durch ein Wadi geteilt; rund 850 × 550 m | Q05, Q03 gemessen | C |
| Zentralstadt | Tempel, Paläste, Verwaltung; rund 1.050 × 900 m | Q02-1 gemessen | B |
| Hauptstadt (Main City) | 2,7 km nach Süden; ab 1,8 km Südvorstadt | Q04 | A |
| Kom el-Nana, Maru-Aton | Sonnentempel im Süden | Q25, Q26 | A |
| Arbeiterdorf, Steindorf | in der Wüste östlich | Q27, Q29 | A |

## 2. Straßen

- **Königsstraße:** gerade Achse, an der beide Tempel und beide Paläste ausgerichtet sind (Q02, A); vermutlich bis zum Nördlichen Uferpalast (Q07). Breite 37 bis 45 m, gemessen am Plan Q02-5 (B); vor dem Großen Tempel weitet sie sich zu einem Platz (Q49, A).
- **Hauptstadt:** East Road South, West Road South und Main Road laufen etwa parallel zum Fluss, weder gerade noch genau parallel (Q04, A). Quergassen 1,50 bis 10 m (Q17, A). Die östliche Hauptstraße ist stellenweise über 50 m breit; eine schmalere läuft rund 160 m westlich davon (Q47, A).
- **Nordvorstadt:** East Road North rund 23 m, West Road North rund 26 m (Q48 Tafel 2, gemessen, B).
- **Wüstenwege:** 1,5 bis 11 m breit, freigeräumt mit Steinrändern (Q18, B).
- Keine Straße war gepflastert (Q47, A). **Annahme (D):** Sand und festgetretener Schutt; im Kasernenviertel eine 15 cm dicke Mistschicht (Q02, A).

Alle Breiten: [`strassen.csv`](strassen.csv).

## 3. Achsen

- Tempel und Paläste: Azimut der langen Achse 102° (Plan Q02-1) bis 104,5° (OSM), Mittel **103°**. Die Königsstraße läuft quer dazu bei 13°.
- Das Verwaltungsviertel im Osten liegt schräg dazu (Kaserne 114°).
- Wohnhäuser: Nordseite 15° bis 30° östlich von Nord (Q15, A).

## 4. Pläne

| Plan | Maßstab | Lizenz |
|---|---|---|
| Zentralstadt (Q02-1) | Balken 400 m, 1,41 m/px | geschützt, nur Messwerte |
| Speicherbauten mit Straßen (Q02-5) | Balken 200 m, 1,61 m/px | geschützt, nur Messwerte |
| Großer Palast, Königshaus, Kleiner Tempel (Q02-2 bis -4) | 0,25 bis 0,77 m/px im Webbild | geschützt, nur Messwerte |
| Nordpalast (Q06-1), Arbeiterdorf (Q27-1), Kom el-Nana (Q25-1), Wüstenaltäre (Q24-1) | mit Balken | geschützt, nur Messwerte |
| Zentralstadt mit 200-m-Raster (Q50 Tafel 1) | Balken 400 m, 0,64 m/px | ohne Lizenzangabe, nur Messwerte |
| Nordvorstadt mit Raster und Hausnummern (Q48 Tafel 2) | Raster 200 m, 0,55 m/px | ohne Lizenzangabe, nur Messwerte |
| Maru-Aton (Q47 Tafel 29), Haus des Nacht (Q47 Tafel 3) | mit Balken | ohne Lizenzangabe, nur Messwerte |
| Lepsius, General- und Spezialplan der Ruinen ([Commons](https://commons.wikimedia.org/wiki/File:Specialplan_der_Ruinen_von_El_Amarna_(NYPL_b14291191-37567).jpg)) | 19. Jh. | gemeinfrei |
| Borchardt, Grabungsfläche bis 1914 (Q17, Tafel 1) | 1:4000 | gemeinfrei |
| Petrie, Tafeln 34 bis 42 (Q15) | verschieden | gemeinfrei |
| Kemp und Garfi 1993, acht Blätter | großmaßstäblich | nicht frei, siehe [`offene_downloads.md`](offene_downloads.md) |

Borchardts Raster hat Quadrate von 200 m; Buchstabe plus Zahl bezeichnen das Feld, etwa P47.2 (Q04, A). Die Feldgrenzen sind aus Q50 Tafel 1 abgeleitet und stehen in [`raster_200m.csv`](raster_200m.csv): Ein Feld reicht von der genannten Südostecke 200 m nach Westen und Norden. Genauigkeit ±20 m in der Zentralstadt, nach außen bis ±100 m. Probe: K50 trifft die Südvorstadt, U25 die Nordstadt, T34 bis V37 die Nordvorstadt.

## 5. Einpassung

- Feste Punkte: OSM-Umrisse von Königshaus, Kleinem Tempel, Krönungshalle, Großem Aton-Tempel (Q20, C).
- Zentralstadtplan affin eingepasst über 14 Ecken: mittlerer Restfehler **17 m**. Zweiter Plan (Q02-5) über 11 Ecken: ebenfalls 17 m. Am Ostrand (S40.1) weichen beide um rund 40 m voneinander ab.
- Grabungsplan von 1951 (Q50 Tafel 1), affin über 16 Ecken: ebenfalls 17 m. Er bestätigt die meisten Lagen aus Q02-1 auf 1 bis 20 m und liefert jetzt die Koordinaten der Zentralstadt.
- Übersichtskarte (Q03) über sieben Punkte: Restfehler 15 bis 120 m, im Mittel rund 60 m.
- OSM-Umrisse sind bis 12 m größer als die Maße der Ausgräber. Für die Größe gelten die Grabungsmaße, für die Mitte OSM.

## 6. Gelände und Höhen

- Heutige Oberfläche (Q45): Nil 36 m, Felder 39 bis 46 m, Zentralstadt 46 bis 52 m, Arbeiterdorf rund 71 m.
- Der Bericht Q11 gibt antike Böden am Eingang des Langen Tempels an: 47,30 m Lehmboden, 48,11 m Pflaster. Das Geländemodell zeigt dort 46,6 bis 47,2 m. Der Höhenbezug des Berichts ist nicht genannt, passt aber auf rund 1 m.
- Plan des Arbeiterdorfs (Q27-1): Höhenlinien 66 bis 72 m am Dorf, Modell 71 m.
- **Folgerung (D):** In der Wüstenzone taugt das heutige Gelände als antiker Boden. Schutthügel, Friedhof und Dorf et-Till müssen geglättet werden.
- Der Boden steigt nach Osten: 4,50 m auf 480 m zwischen zwei Häusern (Q17, A).
- Klippen im Osten: rund 85 m über der Ebene bei den Nordgräbern (Q30, A).

## 7. Nil und Wasser

- Die antike Flussfront ist wahrscheinlich unter dem Feldstreifen zerstört (Q18, B). Der Große Palast reichte bis ans Wasser; Q49 schätzt ihn auf rund 300 m Breite; ein Grabbild zeigt Kolonnade, Ufer mit Pflanzen und Boote mit Landestegen (Q02, A).
- Eine Vermessung des antiken Flusslaufs bei Amarna wurde nicht gefunden (Lücke).
- **Annahme (D):** Ostufer in der Zentralstadt bei x rund −320 m, also gleich westlich der Staatsgemächer, deren Westende bei rund −275 m liegt. Heute liegt das Ufer rund 200 bis 450 m weiter westlich.
- Kein gebauter Hafen belegt. Das Modell braucht nur Uferböschung und Stege.
- Zwei Wadis durchziehen Nordvorstadt und Hauptstadt; in der Nordvorstadt führten Treppen einige Meter in das Wadi hinab (Q05, A).
- Brunnen in Gehöften und auf offenen Plätzen (Q04, A). Das Arbeiterdorf hatte keinen (Q27, A).

## 8. Prüfung von `daten/standort.json`

- Der Nullpunkt 27,6453 / 30,8964 liegt 11 m neben der Mitte des Kleinen Aton-Tempels (Q20). Für die Zentralstadt passt das; nicht ändern.
- Die Ausdehnung von ±3.000 m reicht für Zentralstadt, Nordvorstadt, Nordpalast, Hauptstadt, Arbeiterdorf und Steindorf. Sie schneidet Kom el-Nana am Südrand an und lässt Nordstadt (y bis 4.090), Nordgräber (x 3.070) und Südgräber (y −3.590) aus.
- **Vorschlag, nicht umgesetzt:** `extent_m` auf 4700 setzen. Dann liegen alle Stadtteile, beide Gräbergruppen und die Mündung des Königswadis (x rund 4.580) im Gelände. Das Königsgrab (x 8.760) bleibt draußen.
