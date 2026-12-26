# Meroë: Stadtplan und Gelände

Lokale Meter: x = Ost, y = Nord, Nullpunkt aus `standort.json`. Umrechnung in [`plan_umrechnen.py`](plan_umrechnen.py).

## Beste Pläne

| Plan | Quelle | Maßstab | Genauigkeit nach Einpassung | Rechte |
|---|---|---|---|---|
| Stadt mit Mauer, Tempeln, Hügeln, Schlacken (GPS, genordet) | Q14 Abb. 3 | Balken 100 m | 1 bis 2 m an drei Punkten | nur Messwerte |
| Königsstadt, Blockplan 1911 | Q09 Taf. IX | Balken 100 m | Formen gut, Lage aus Q14 | EU: geschützt bis Ende 2026 |
| Amuntempel 1911, korrigiert 2017 | Q09 Taf. VIII; Q01 Abb. 5 | Balken | Grundriss nach Q01, Maße nach Q09 | wie oben; © SARS |
| Königliche Bäder 1912 | Q10 Taf. VII | Balken 40 m | gut | wie Q09 |
| Nordfriedhof mit Höhenlinien (2 m) | Q07 Abb. 2 | Balken 150 m | unter 2,5 m an zehn Pyramiden | © SARS |
| West- und Südfriedhof mit Höhenlinien (0,5 m) | Q11, Karten am Ende | Balken 25 m | untereinander sehr genau; Lage im Gelände ± 5 m (Süd), ± 10 m (West) | nur Messwerte |
| Übersicht Nil bis Steinbrüche | Q07 Abb. 1 | Gradnetz, 3 km | ± 30 m | © SARS |

## Aufbau der Stadt

- **Königsstadt** im Westen: ummauertes Trapez. Ecken: NW (−1766, 652), NO (−1588, 579), SO (−1723, 313), SW (−1913, 300). Die Ostmauer hat bei (−1667, 441) einen Versatz am Osttor. Tore: Nord (−1689, 619), Ost (−1660, 455), Süd (−1746, 314), West (−1844, 499) (Q14, B).
- **Innen:** im Südwesten Bäder und Paläste M 295 und M 294; in der Mitte eine Reihe kleiner Kultbauten (M 296, M 292, M 298); im Norden dicht gesetzte große Häuser um einen Säulengang vom Nordtor (Q14, Q10). Eine freie Straße mit belegter Breite ist nicht veröffentlicht.
- **Amuntempel** östlich vor der Mauer, eigene Umfassung. Davor die **Prozessionsstraße** nach Osten mit Widdern, Kiosk und mindestens drei kleinen Tempeln auf der Nordseite bei x = −1493 bis −1438 (Q14, Q16). Sie läuft 114° in Richtung Ebene.
- **Palast M 750** südlich davon, (−1569, 238).
- **Nordhügel und Südhügel:** Wohnviertel; dazwischen führt die Prozessionsstraße in die Stadt.
- **Eisenschlacke** am Ostrand: MIS 4 und MIS 1-3 mit den Tempeln M 6 und M 70 darauf. 34 Halden insgesamt (Q14, A).
- **Isistempel M 600** rund 300 m nördlich der Mauer, dazu Töpferöfen, Bad und Haus (Q09).
- **Sonnentempel** 1 km östlich der Stadt mit Priesterhaus, Hafir und Bau M 255.
- **Friedhöfe:** einfache Gräber direkt östlich der heutigen Bahn (Q07: Nord, Mitte, Süd, West); Pyramiden im Westfriedhof bei (270, −70), im Süd- und Nordfriedhof bei x = 2300 bis 2700.
- Größe der Stadt: Ruinenfeld nach Q18 rund 10 km² samt Friedhöfen (C). Aus Q14 gemessen: umschlossene Fläche von Königsstadt, Tempeln und beiden Hügeln rund 0,45 km² (B).

## Straßen

- Straßenbreiten in Meroë: Lücke.
- Hamadab als Ersatz: Hauptstraße von Tor zu Tempel, Vorplatz 13 m breit; Gassen eng; 4 m (Q02) oder 2,9 m (Q06) zwischen Stadtmauer und Palastbau (A). Vorschlag: Gassen 1,5 bis 2,5 m (D).

## Nil

- Der Fluss lag nie östlich der Stadt; eine wandernde Westlage ist für die historische Zeit unwahrscheinlich (Q06, A). Die Uferkante der Terrasse läuft seit dem 19. Jh. fast gerade rund 200 m westlich der Stadt.
- 1910 rechtes Ufer (Q09 Taf. VI, umgerechnet, B): (−1860, 1630), (−2070, 1130), (−2180, 860), (−2160, 650), (−2160, 350), (−2290, 40). Terrassenkante: (−1790, 1570), (−2000, 1030), (−2050, 890), (−2060, 600), (−2080, 400), (−2220, 0).
- **Vorschlag für das Modell:** Ufer von 1910 verwenden, Westtor mit Kai in Richtung Fluss (Garstang vermutet Kaimauern, Q09). Sandbänke im Flussbett wechseln in Jahrzehnten.
- Im Sommer konnten Hochwasser und die Wadis Meroë zeitweise zur Insel machen (Q06, A als Vermutung). Das Wadi Hadjala verläuft südlich der Stadt.
- Das Gelände im Repo zeigt am 1910er Flusslauf rund 356 m und heutige Felder.

## Höhen

- Fußboden im Amuntempel 356,73 m, oberste Stufe am Nordtor des Vorhofs 357,79 m über dem Meer (Q01, A). Das Repo-Gelände zeigt dort rund 359,1 m. Es liegt also 1,3 bis 2,4 m über den antiken Flächen, durch Schutt, Bewuchs, Zellgröße und anderes Höhensystem.
- **Vorschlag:** antike Gehfläche an der Prozessionsstraße 357,5 m, im Tempel 356,7 m. Rund um die Königsstadt das Gelände auf 357,5 bis 359 m glätten.
- Schichten: Nord- und Südhügel bis 6 m Ablagerung (Q14, A). Um 100 n. Chr. war ein großer Teil davon schon da; Vorschlag: heutige Hügel um 1 bis 2 m senken (D).
- Nordfriedhof: Höhenlinien von 44 bis 60 m in örtlicher Höhe, Kuppe 60,28 m (Q07). Repo-Gelände 385,4 m an der Kuppe; Umrechnung rund +325 m, aber der Rücken ist im 30-m-Raster zu flach. Für diesen Hügel ein eigenes feines Gelände aus Q07 bauen.
- Südfriedhof: 42,5 bis 58,5 m örtlich (Q11). Westfriedhof: fast eben, 31,5 bis 34 m (Q11).
- Dünen an den Pyramiden sind jung (Q07 S. 16, A) und gehören nicht ins Modell.

## Richtungen

Garstang nennt Achsen gegen magnetisch Nord 1910 (Q08 S. 26). Am Amuntempel ergibt OSM 114,2° gegen 117,5° magnetisch, am Sonnentempel 104° gegen 107°. Abzug also rund 3,2°; so sind die Azimute in `bauwerke.csv` umgerechnet.

## Prüfung von `standort.json`

- Der Nullpunkt 16,9333 / 33,7264 liegt **nicht im Stadtzentrum**, sondern zwischen Stadt und Pyramiden. Die Königsstadt liegt 1,75 km westlich, der Nordfriedhof 2,4 km östlich.
- Mit `extent_m` 3000 liegen Stadt, Ufer von 1910, Westfriedhof und alle Pyramiden im Gelände. Der Südfriedhof reicht bis x = 2680, N 22 liegt bei x = 2640.
- Außerhalb liegen nur Steinbrüche und Berge im Osten.
- **Vorschlag: nichts ändern.** Der Nullpunkt in der Mitte ist hier günstig. Startansicht des Viewers auf (−1550, 350) setzen. Für Stadt und Friedhöfe zusätzlich feineres Gelände anlegen, weil 30 m je Zelle für die Pyramidenhügel zu grob ist.
