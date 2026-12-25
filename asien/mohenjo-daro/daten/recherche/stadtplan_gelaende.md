# Mohenjo-Daro: Stadtplan und Gelände

Stand 25.12.2026. Quellen-IDs in [`quellen.csv`](quellen.csv).

## Beste Pläne

| Plan | Inhalt | Maßstab | Lizenz |
|---|---|---|---|
| Q05 Pl. I | ganze Stätte mit Höhenlinien alle 5 ft und Höhen über dem Meer, Grabungen rot | Balken in Fuß | keine freie Lizenz angegeben |
| Q03 Pl. XXII | Großes Bad mit Raumnummern | Balken | wie oben |
| Q03 Pl. XXVII, XXX | Südbauten, L-Areal mit Pfeilerhalle | Balken | wie oben |
| Q03 Pl. XXXIX | HR-Areal, Sektion A und B | Balken | wie oben |
| Q03 Pl. LIII, LVII | VS-Areal | Balken | wie oben |
| Q05 Pl. VI | „College“ und Badehaus | Balken | wie oben |
| Q05 Pl. XVI bis XX | DK-G Süd, je Phase ein Plan | Balken | wie oben |
| Q06 S. 27 Fig. 9 | neue Topographie mit 100-m-Raster | Koordinaten | wie oben |

Die Pläne liegen nicht im Repo. Alle sind über archive.org frei lesbar. Q05 und Q03 haben dort nur rund 100 ppi; die JP2-Pakete derselben Seiten sind größer und wurden nicht geprüft.

## Einpassung

Sieben Pläne sind auf das Luftbild eingepasst ([`plan_einpassung.csv`](plan_einpassung.csv)). Formel: `u = a·x − b·y + c`, `v = b·x + a·y + d`, danach WGS84 wie in [`plan_umrechnen.py`](plan_umrechnen.py). x und y sind Bildpunkte des Scans in der angegebenen Größe.

- Genauigkeit: HR, L und Südbauten unter 1,5 m an den Passpunkten; VS und DK-G nach Augenschein 1 bis 2 m; Großes Bad rund 2 m; Gesamtplan rund 3 m. Dazu kommt die unbekannte Lagegenauigkeit des Luftbilds (meist einige Meter).
- Der Scan von Pl. XXII hat in der Mitte eine Falz, die rund 2 m verschluckt. Das Skript gleicht das aus.
- Kontrolle: Der Umriss von Haus VIII ergibt am eingepassten Plan rund 24,5 bis 25 × 28 m, im Text stehen 25,9 × 29,6 m.
- **Umrechnung des Aachener Rasters:** Die Stupa-Mitte liegt dort bei rund E 2120 / N 1536 (Q07 S. 86, gemessen) und hier bei x −544, y −424. Daraus folgt ungefähr: x = E − 2664, y = N − 1960. Die Südostecke von HR passt damit auf wenige Meter.

## Aufbau der Stadt

- **Zwei Teile:** im Westen die Zitadelle, im Osten die Unterstadt (Q10 S. 724). Dazwischen liegt eine breite Senke. Marshall hält sie für eine durch Fluten verbreiterte Straße (Q01 S. 8), Beweise fehlen.
- **Zitadelle:** künstliche Plattform rund 200 × 400 m, mindestens 5 m hoch (Q07 S. 13, 21, A).
- **Unterstadt:** rund 80 ha (Q07 S. 15, A).
- **Umrisse der heutigen Hügel:** G01 und G02 in [`plan_umrisse.csv`](plan_umrisse.csv), grob ±15 m. Die antike Stadt reichte darüber hinaus (Q01 S. 9).

## Straßen

- **First Street** läuft Nord-Süd durch HR, VS und DK-G und ist die Hauptachse (Q01 S. 8). Breite 9 bis 10,7 m, in VS am Plan 6,4 bis 8,5 m. Das Stück zwischen VS und DK-G ist nicht ausgegraben.
- **East Street** kreuzt sie zwischen VS und HR. Sie ist nur als Senke bekannt, eine Breite nennt niemand.
- **Central Street** in DK-G: 4,6 bis 6,4 m (Q04 S. 32 bis 34).
- **Weitere Nord-Süd-Achsen** im Abstand von 190 bis 195 m (Q07 S. 33 f.).
- **Drehung gegen Nord, im Uhrzeigersinn** (Q07 S. 33 f., A): Unterstadt 7 bis 10°, Straßen der Zitadelle 4 bis 6°, Moneer-Areal genau nach Norden. Es gab also kein einheitliches Schachbrett. Wheelers Raster mit gleichen Blöcken gilt als nicht belegt.
- **Belag:** Erde. Nur First Street hatte in Intermediate II eine Schicht aus Ziegelbruch und Scherben (Q04 S. 28).
- **Kanäle:** Ziegelrinnen, 50 bis 60 cm unter der Straße, Gefälle rund 2 cm je Meter, mit Ziegeln oder Steinplatten gedeckt; Sickergruben an den Ecken (Q08 S. 64).
- **Eingänge** meist von der Seitengasse, nicht von der Hauptstraße (Q10 S. 725).
- Alle Breiten: [`strassen.csv`](strassen.csv).

## Stadtmauer und Tore

- **2025/26 bestätigt:** westlich des Großen Bades stand eine Mauer aus Lehmziegeln, die mehrfach erweitert wurde. Erste Phase 2700 bis 2600 v. Chr., in Gebrauch bis mindestens 2200 (Q11, C). Breite an der Grabungsstelle rund 6,5 m, Ziegel 10 × 20 × 40 cm (Q12, C). Um 2300 v. Chr. stand sie also.
- Nach einer Untersuchung von 1986 umläuft eine über 6 m dicke Stützmauer die ganze Zitadelle (Q07 S. 17, A).
- **Türme** aus Brennziegeln an der Südostecke, der älteste rund 9,1 × 6,7 m (Q16 S. 40, nur Auszug, C).
- **Tore:** keines gesichert. Mackay sah nördlich von Site 3 ein kleines Tor in einer dicken Mauer und brach die Grabung ab (Q04).
- **Unterstadt:** keine Mauer nachgewiesen. Jansen vermutet Lehmziegelplattformen mit Rampen (Q07 S. 13, 21, C).

## Fluss

- Heute fließt der Indus im Osten (Q18).
- Um 2300 v. Chr.: Lambrick nimmt einen stabilen Lauf „in bequemer Reichweite“ der Stadt an (Q15 S. 492 f.). Jansen hält eine Lage direkt am Ufer für unwahrscheinlich (Q07 S. 13). Mackay vermutete ein Flussbett dicht im Westen (Q04). Eine magnetische Störung im Süden könnte ein alter Arm oder der Rand der Plattform sein (Q06 S. 194, Q07 S. 81).
- **Vorschlag (D):** keinen Hafen und keinen Kai bauen. Fluss nur im Hintergrund oder weglassen und das im Viewer sagen.
- **Fluten:** Mackay nennt zwei große, am Ende von Intermediate III und von Late III (Q04).

## Höhen

| Fläche | über dem Meer | Quelle | Konf. |
|---|---|---|---|
| Ebene heute | rund 48 m; im Raster des Repos 46 bis 48 m | Q07 S. 10, Q22 | A |
| Ebene um 2500 v. Chr. | rund 41 m | Q07 S. 10; über 7 m Schlick: Q08 S. 52 | C |
| Umgang am Großen Bad | 51,5 m | Q01 S. 135 | A |
| Boden des Beckens | 48,9 m | Q01 S. 135 | A |
| Pfeilerhalle | 50,9 m | Q01 S. 160 ff. | A |
| DK-G, Intermediate II und I | 49,6 und 50,5 m | Q04 S. XIV f. | A |
| Haus VIII, Hof | 54,25 m | Q06 S. 46 bis 48 | A |
| Haus I in HR-A, zwei Höfe | 51 und 54 m | Q06 S. 58 | A |

**Folgerungen für das Gelände:**

- Bewohnte Flächen derselben Zeit lagen bis 5 m verschieden hoch (Q06 S. 43). Die Stadt war terrassiert, nicht eben.
- Zwischen antiker Ebene (41 m) und Häusern (50 bis 54 m) lagen 9 bis 13 m, überbrückt durch Plattformen und ältere Schichten. Wie die Ränder aussahen, ist offen.
- Das Raster im Repo zeigt heutige Schutthügel mit Bäumen (Copernicus ist ein Oberflächenmodell). Für das Modell sollte es nur außerhalb der Stadt dienen und um rund 7 m abgesenkt werden (D).
- Alle Höhen der Zitadelle beziehen sich auf den Brunnenkranz in Raum 16: 168,1 ft = 51,24 m. Jansen nennt denselben Wert (Q08 S. 62).

## Prüfung von `daten/standort.json`

- **Nullpunkt liegt nicht im Stadtzentrum.** 27,3292 / 68,1389 trifft das Gelände am Nordrand der Unterstadt. Das Große Bad liegt bei x −618, y −431.
- Die Hügel reichen von x −728 bis 308 und von y −951 bis −65.
- **Ausdehnung reicht:** Das Raster geht von −1500 bis +1500 m und deckt die ganze Stätte ab.
- **Vorschlag:** Nullpunkt auf 27,3246 / 68,1368 legen (Mitte der Hügel) und das Gelände neu erzeugen. Bleibt der alte Nullpunkt, stimmen alle x- und y-Werte in diesem Ordner sofort. Bei neuem Nullpunkt `LAT0` und `LON0` in `plan_umrechnen.py` ändern und die Werte in `bauwerke.csv` um +210 / +508 m verschieben.
- Ansicht „Zentrum“ in `viewer/views.json` zielt deshalb heute neben die Stadt. Nichts davon wurde geändert.
