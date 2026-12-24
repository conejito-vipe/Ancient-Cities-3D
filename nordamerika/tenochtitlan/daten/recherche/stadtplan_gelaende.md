# Tenochtitlan: Stadtplan und Gelände

Quellen-IDs in [`quellen.csv`](quellen.csv). Koordinaten in Metern, Nullpunkt 19,4350 / −99,1314, x = Ost, y = Nord. Konfidenz: A Grabung oder Behörde, B Fachliteratur, C Wikipedia, OpenStreetMap oder nur als Zusammenfassung gelesen, D Annahme.

## Ausdehnung

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Fläche mit Tlatelolco | 13,5 km² | Q15; Q01 S. 36 f.; Q03 S. 23 | A |
| Fläche nach neuerer Berechnung | 9,44 km² | Q25 S. 15 | B |
| ursprüngliche Insel um 1325 | rund 180 ha | Q26 S. 1 | B |
| Einwohner | rund 200.000 | Q03 S. 23, Q04 S. 62 | A (Schätzung) |
| Einwohner, höhere Schätzung | 250.000 bis 400.000 mit Umland | Q27 S. 19 nach Gibson | B |

**Grenzen in heutigen Straßen** nach Caso 1956 (Q24 S. 12, B):

- Norden: Eje 1 Norte. Dort trennte der Kanal Tetzontlalli Tenochtitlan von Tlatelolco.
- Lerdo, Moctezuma, Zarco, Pedro Moreno, Guerrero, Abraham González, Dr. Lavista, Lucas Alamán bis Calzada San Antonio Abad. Q24 nennt diese Linie die Ostgrenze. Lerdo, Zarco und Guerrero liegen aber westlich des Templo Mayor; sie ist daher als **Westgrenze** zu lesen (eigene Prüfung, D).
- Süden: ungefähr Calzada Chabacano. Osten: ungefähr Eje 2 Oriente.

Eine Uferlinie mit Koordinaten war nicht frei verfügbar (Lücke).

## Viertel

Vier Stadtteile: Atzacoalco im Nordosten, Teopan im Südosten, Moyotlan im Südwesten, Cuepopan im Nordwesten (Q24 S. 12, B). Mit Tlatelolco sind es fünf. Jeder Teil zerfiel in kleinere Viertel (tlaxilacalli) mit je 1.875 bis 2.500 Menschen (Q26 S. 14, B) und eigenem Schutzgott.

## Dämme, Straßen, Kanäle

Tabelle: [`strassen.csv`](strassen.csv). Das Wichtigste:

- Drei Dämme vom Bezirk aus: Tlacopan (Westen), Iztapalapa (Süden), Tepeyac (Norden); dazu ein kurzer Weg zum Anleger Tetamazolco im Osten (Q24 S. 13, Q25 S. 19).
- Der Damm nach Tlacopan ist ergraben: **13,50 m** breites Pflaster zwischen Pfahlreihen (Q19 S. 56, A).
- Cortés beschreibt breite, gerade Hauptstraßen, ganz aus Erde oder halb Erde und halb Wasser, mit Durchlässen und Holzbrücken (Q19 S. 53).
- Ergrabene Kanäle: 3 m breit und 1,90 m tief (Q19 S. 55); kleinere bis 1,80 m (Q21).
- **Raster:** Die heutigen Straßen der Altstadt laufen bei 97 bis 98° (Ost-West) und 7 bis 8° (Nord-Süd), aus Q31 gemessen. Die späten Bauten des Templo Mayor liegen bei 95 bis 96° (Q11), also 2 bis 3° anders. Beide Werte getrennt modellieren.
- Breiten der gewöhnlichen Straßen und Wege: Lücke.

## Heiliger Bezirk

- Neuere Schätzung der Grabung: **340 m Nord-Süd × 360 m Ost-West, 12,24 ha** (Q02 S. 44, A). Rund 44 % davon waren Höfe und Plätze (Marquina 1960, in Q02).
- Ältere Schätzung: 460 × 430 m (Q05 S. 67, Q22, Q24). Sie hält sich in vielen Texten und in Rekonstruktionen.
- Begrenzung: breite Plattform mit Treppen, keine Schlangenmauer (Q05 S. 66 f.). Q18 und Q23 schreiben von einer Mauer.
- Zugänge im Norden, Westen und Süden (Q18 S. 9).

**Lagevorschlag (D)**, gerechnet aus der Ostkante der Plattform N20 (x = 80, y = 7), der Straße González Obregón als Nordrand und einer Achse von 6,7°:

| Ecke | x | y |
|---|---|---|
| Nordost | 98 | 160 |
| Nordwest | −259 | 202 |
| Südwest | −299 | −136 |
| Südost | 58 | −178 |

Gegenprobe: Der Westrand fällt damit auf wenige Meter genau auf die Calle Monte de Piedad / República de Brasil (x = −251 bis −277), die auch Q18 als Westgrenze nennt. Als Ostgrenze passt nicht Correo Mayor (Q18), sondern die Plattform unter dem Museum.

## Pläne

| Plan | Maßstab | Lizenz | Nutzen |
|---|---|---|---|
| Grabungsplan 1991–2017, Q01 S. 40 f. | Balken 20 m, Nordpfeil | geschützt, nur Messwerte | Grundrisse N01 bis N20 |
| Gesamtansicht Ostseite des Bezirks, Q03 S. 26 | Balken 30 m | geschützt | Baukörper, Dächer |
| Tlatelolco, Q32 | Koordinaten | ODbL | 31 Umrisse in [`tlatelolco_ruinen.csv`](tlatelolco_ruinen.csv) |
| Altstadt, Q31 | Koordinaten | ODbL | Straßenachsen, Adressen |
| González Aparicio, Plano reconstructivo (1968) | nicht eingesehen | nicht geprüft | Dämme, Ufer, Orte am See |
| Karten von T. Filsinger | nicht eingesehen | nicht geprüft | Kanäle, Viertel; Grundlage von Q33 |

**So wurde der Grabungsplan gemessen:** Bild mit 220 dpi, zwei Passpunkte (Mitten der Roten Tempel Nord und Süd, Schutzdächer in Q31). Ergebnis: 13,33 Bildpunkte je Meter, Drehung 0,03°. Der Maßstabsbalken allein ergibt 13,65 (2,4 % Abweichung). Proben: Casa de las Águilas 50,9 m gemessen gegen 52 m in Q04; Cuauhxicalco 16,1 gegen 16,44 m in Q02. Fehler der Maße daher bis ± 5 %, der Lage rund ± 3 m plus Fehler von OpenStreetMap.

## Höhen und See

- Der See war in der Trockenzeit 1 bis 3 m tief, in der Regenzeit ein einziger Spiegel (Q29 S. 148, B). Die Südseen lagen rund 3 m höher als der Texcoco-See.
- Von 1440 bis 1520 wurde der Platz vor dem Templo Mayor 14-mal erhöht, zusammen **5,84 m** (Q02 S. 42, A).
- Tiefen unter der heutigen Straße: Platz der Phase IVa 4,8 m (Q08 S. 9), Boden der Phase VI 3,78 m (Q20 S. 99), Tzompantli rund 2 m (Q18 S. 27). Für 1519 folgen daraus **rund 2 bis 3 m** (D). Die Werte streuen, weil der Untergrund ungleich nachgab.
- Setzung unter dem Templo Mayor: bis 11 m (Q11, B).
- Heutiges Höhenmodell (Q37): Zócalo 2.229 m, Templo Mayor 2.231 m, Tlatelolco 2.232 m; Oberflächen mit Gebäuden. Die Altstadt ist durch Grundwasserentnahme gesunken. Diese Höhen eignen sich **nicht** für die Zeit um 1519.
- Absolute Höhe des Seespiegels um 1519: Lücke. Auch die Höhe der Stadt über dem Wasser ist nicht belegt.

**Vorschlag für das Modell (D):** eigenes, fast ebenes Gelände statt Copernicus: Wasser 0 m, Wohnviertel und Chinampas 0,5 bis 1 m, Dämme 1,5 bis 2 m, Platz im Bezirk 2 bis 3 m. Copernicus nur für die Berge am Horizont verwenden.

## Prüfung von `standort.json` (nur Vorschlag)

- Nullpunkt 19,4350 / −99,1314 liegt auf dem Templo Mayor, rund 20 m nördlich der Mitte der letzten Bauphase (19,43480 / −99,13137). **Beibehalten.**
- Quellenvermerk ändern auf: „Templo Mayor, geprüft mit OpenStreetMap way 1423783282 und Grabungsplan 2017“.
- `extent_m` 3000 (also 6 × 6 km) reicht für Insel und Tlatelolco (y = 1.720 bis 1.910). Tlacopan, Chapultepec, Tepeyac und Iztapalapa liegen außerhalb. Für Dammenden, Seeufer und Vulkane zusätzlich ein grobes Gelände, etwa 60 × 60 km mit 250 m Raster.
