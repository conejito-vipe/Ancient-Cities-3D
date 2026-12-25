# Mohenjo-Daro: Widersprüche, Lücken, Annahmen

Stand 25.12.2026.

## Widersprüche

| Thema | Angaben | Vorschlag |
|---|---|---|
| Ebene um 2500 v. Chr. | 41 m (Jansen) oder 33 m (Cucarzi), Q07 S. 10; über 6 m Schlick (Lambrick, Q15); Jansen setzt in Q08 S. 67 die unterste Schicht von DK-G (47,15 m) auf Höhe der Ebene | 41 m |
| Stadtgröße | 240 bis 300 ha (Q08, Q18, Q19); sichtbar 100 bis 125 ha (Q08, Q06 S. 15) | nur die sichtbaren Hügel bauen |
| Gründung | um 2500 (Q19); erste Mauer 2700 bis 2600, ältere Siedlung ab rund 3300 v. Chr. (Q11) | für 2300 v. Chr. ohne Folgen |
| „Kein Hinweis auf Stadtmauer“ (Q01, Q07) gegen „Mauer bestätigt“ (Q11, Q12) | die Grabung 2025/26 ist jünger und vom Denkmalamt der Provinz getragen | Mauer an der Zitadelle bauen, Verlauf als Annahme |
| Dicke dieser Mauer | 6,5 m (Q12), über 6 m (Q07), 13,1 m (Wheeler nach Q12) | 6,5 m |
| Ziegelsockel | 45,7 × 22,9 m (Wheeler) oder 50 × 27 m (Q17); im Luftbild rund 50 × 27 m | 50 × 27 m |
| Nutzung des Ziegelsockels | Heißluftbad (Marshall), Getreidespeicher (Wheeler), große Halle (Kenoyer) | offen lassen |
| Großes Bad, Länge | 54,9 m (Q01 S. 25); am Plan nach Ausgleich der Falz rund 51 m ohne die spätere Nordmauer | 54,9 m mit, rund 51 m ohne Vormauer |
| Becken | 12,0 × 7,0 m (Q01); 11,98 × 10,31 m nach Wheeler in Q06 S. 204 | 12,0 × 7,0 m |
| Abflussgang | 1,8 oder 2,07 m hoch (beides Q08); 6,8 ft = 2,07 m (Q01) | 2,07 m |
| Badehaus | 56,4 × 25 m im Text, am Plan nur rund 33 m lang | gezeichneter Teil 33 m; Text vielleicht mit Block 8 |
| Bezugshöhe DK | 162,7 ft (Q01) und 178,7 ft (Q04) | zwei verschiedene Punkte; Werte nie mischen |
| Bezugshöhe SD | 168,1 ft Brunnenkranz (Q01), 180,9 ft Nordostecke des Bades (Q04); rechnerisch 179,1 ft | bis 0,55 m Unterschied, Q01 und Q08 folgen |
| Pfeilerhalle, spätes Pflaster | 52,55 m (Q04, SD-Bezug) und 52,58 m (Q01, L-Bezug) | gleich |
| Drehung der Straßen | Tabelle 7 bis 10°, Text derselben Arbeit 1 bis 2° (Q07 S. 34, 37) | Tabelle; First Street im Luftbild ebenfalls schräg |
| Grenzen „HR-A“ in Q06 S. 42 | Nord und Süd vertauscht gedruckt | getauscht lesen |
| Stupa | buddhistisch (Marshall, Jansen) oder harappischer Stufentempel (Q14) | weglassen |
| Haus I in HR-A | Tempel oder Wohnhaus | neutral benennen |
| Schichtenfolge | Mackays Phasen gelten Jansen als unzuverlässig (Q08 S. 67 f.) | Phasen nur als grobe Ordnung |
| Hausflächen in Q09 | 309 Flächen im Text, 162 in der Tabelle (nach Auszug) | am Artikel prüfen |

## Lücken

- Höhe aller Bauten über dem Erdgeschoss, Dachränder, Holzbau, Farbe der Fassaden.
- Grundriss unter der Stupa, also der höchste Punkt der Zitadelle.
- Verlauf, Höhe und Tore der Mauer; Ränder der Unterstadt.
- Breite von East Street; Straßennetz zwischen den Grabungsflächen.
- Flusslauf und Lage eines Hafens.
- Haus XXVII und Sektion A Nord im VS-Areal (Q03 Pl. LVII) sind nicht eingepasst, ebenso DK-A, DK-B, DK-C, DK-G Nord und Moneer.
- Wandstärken, Türen und Räume sind nicht als Vektorplan erfasst. Mit [`plan_einpassung.csv`](plan_einpassung.csv) lassen sich die Pläne beim Modellieren direkt unterlegen.
- Räume in B-Zeilen der Tabellen sind am 100-ppi-Scan gemessen, Fehler rund ±0,3 bis 0,6 m, in DK-G bei Hausumrissen bis ±1,5 m.
- UNESCO- und Behördenseiten: whc.unesco.org lehnte den Abruf ab.

## Annahmen dieser Recherche (D)

1. Zeitschnitt um 2300 v. Chr. gleich „Intermediate II bis I“.
2. Ist eine Phase nicht angegeben, steht in `bauwerke.csv` „ja (Annahme)“ oder „unbekannt“.
3. Pläne der Spätzeit dienen als Näherung, wo ältere Schichten nicht ausgegraben sind.
4. Das Luftbild gilt als lagerichtig.
5. Geschosshöhen, Dachaufbau und Putzanteil wie in den Themendateien vorgeschlagen.

## Vorgehen und Prüfung

- Die Bände von Marshall und Mackay sowie die Berichte von Jansen und Urban wurden als Volltext von archive.org ausgewertet. Die Texterkennung liest Brüche und Dezimalpunkte manchmal falsch. Schlüsselzahlen sind am Seitenbild geprüft, die übrigen in Stichproben (13 Raum- und Hausmaße, alle bestätigt).
- Die Haus- und Raumtabellen sind maschinell aus dem Text gezogen. Vor dem Bau eines einzelnen Hauses die angegebene Seite kurz ansehen.
