# Tikal: Stadtplan und Gelände

Koordinaten: lokale Meter, x = Ost, y = Nord, Nullpunkt 17,2219 / −89,6236 (wie `standort.json`). Umrechnung wie in `tools/new_city.py`: 110.574 m je Grad Breite, 111.320 m × cos(Breite) je Grad Länge.

## Karte von 1961 (Q01)

Zehn Blätter: neun Blätter 1 : 2.000 mit Höhenlinien alle 1 m, eine Übersicht 1 : 6.250 mit Höhenlinien alle 5 m. Das Gitter teilt die Stadt in Quadrate von 500 m, Spalten A bis H von West nach Ost, Reihen 1 bis 8 von Nord nach Süd. Baunummern wie 5D-1 nennen Reihe, Spalte und laufende Nummer.

**Umrechnung in lokale Meter** (X, Y = Meter östlich und nördlich der Gitterecke 4D/4E/5D/5E):

- x = X · cos(5,98°) + Y · sin(5,98°) + 186,7
- y = −X · sin(5,98°) + Y · cos(5,98°) + 151,4

Das Kartengitter liegt 5° 59′ östlich von Nord (Q01 S. 3, A). Der Versatz ist an OpenStreetMap eingepasst (B). Randquadrate (Reihe 1, 8 und Spalte A, H) sind nur mit Kompass aufgenommen und ungenauer.

**Grabungsraster der Großen Plaza (Q03):** X = E − 198,0; Y = N − 121,5. Kontrolle: Tempel I und II treffen das Kartenblatt auf 1 bis 2 m, die Bauten der Nordakropolis auf 4 m.

`bauten_karte1961.csv` ist automatisch aus der Übersicht gemessen. Ein Pixel entspricht 1,05 m. Zusammengebaute Häuser erscheinen als ein Umriss; dann liegt der Füllgrad unter 0,8. Sehr schmale Mauern fehlen. Kleine Rechtecke können um einige Grad falsch gedreht sein.

## Ausrichtung

| Bau | Achse Ost-West (Azimut) | Quelle | Konf. |
|---|---|---|---|
| Tempel I, VI, 5E-38, 3D-43, 5D-33 | rund 98° | Q08 | A |
| Tempel I, Fassade | 9° 3′ östlich von Nord | Q07 | A |
| Tempel II | 100° 35′ | Q08 | A |
| Tempel III, Heiligtum | 103° 39′; Fassade 18° 44′ östlich von Nord | Q08 | A |
| Tempel IV und V | rund 102° | Q08 | A |
| Komplexe O und Q, 5D-96 | rund 97° | Q08 | A |
| Mundo Perdido | rund 94° 30′ | Q08 | A |
| Komplex P | rund 91° | Q08 | A |

Sichtlinien (Q08, A): Tempel I nach Tempel III 269° 54′; Tempel IV nach Tempel I 104° 14′. Diese Linien eignen sich als Prüfung der Lage im fertigen Modell.

## Aufbau der Stadt

- Zentrum auf einem Höhenrücken: Große Plaza, Nordakropolis, Zentralakropolis, Ostplaza, Westplaza.
- Westlich davon Tempel III und Tempel IV; Tempel IV steht am höchsten Punkt.
- Südlich der Schlucht mit dem Palast-Reservoir: Tempel V, Südakropolis, Plaza der Sieben Tempel (rund 25.000 m², Q12), Mundo Perdido (rund 60.000 m², Q12).
- Norden: Komplexe Q, R, O; am Ende des Maler-Damms der Nordbezirk mit Gruppe H und Komplex P.
- Südosten: Tempel VI am Ende des Méndez-Damms.

**Straßen:** Fünf breite Dämme, siehe [`strassen.csv`](strassen.csv), gepflastert mit Kalkputz und mit Brüstungsmauern. Sonst gibt es kein Straßennetz; Wege laufen frei zwischen den Hausgruppen (Q01 S. 8, A).

**Mauern und Tore:** Eine Stadtmauer im Zentrum gibt es nicht. Erdwerke liegen rund 4,5 km nördlich und 8 km südöstlich, also außerhalb des Modells (Q18, A). Die Nordseite von Mundo Perdido und Sieben Tempel hat eine mindestens 10 m hohe Stützmauer (Q32, A).

**Hafen, Fluss, Küste:** keine.

## Wasser

13 Speicher in [`wasserspeicher.csv`](wasserspeicher.csv). Umrisse stehen in Q01.

- Palast-Reservoir: 74.631 m³, Damm 80 × 60 m am Fuß und 10 m hoch, 14.000 m³ Masse (Q13, A). Der Damm trug zugleich einen Weg.
- Temple-Reservoir: 27.140 m³ (Q13, A).
- Corriental: 57.559 m³, Damm 4 bis 7 m hoch, zwei Zuläufe (Q13, A).
- Plätze sind geneigt und leiten den Regen in die Speicher. Die Große Plaza fällt von 251,0 m (Nordost-Ecke Tempel II) auf 250,5 m (Südwest-Ecke) (Q03 S. 626, A).
- Einzugsgebiet von Palast- und Temple-Reservoir: rund 147.000 m², fast ganz verputzt (Q01 S. 14, A).
- Regen: mindestens 1.500 mm im Jahr (Q01 S. 14).
- Die Senken (Bajos) sind Saisonsümpfe; in Q01 mit Zeichen eingetragen.

## Höhen

Kartenhöhen beziehen sich auf einen Messpunkt im Lager, der willkürlich auf 200 m gesetzt wurde (Q01 S. 2). Es sind keine echten Meereshöhen.

| Ort | Kartenhöhe |
|---|---|
| Sockel Tempel IV | 265,1 m |
| Gipfel Südakropolis | 282,7 m |
| Mundo Perdido, Sieben Tempel | 259 bis 262 m |
| Große Plaza | 251 m |
| Nordterrasse / Boden der Nordakropolis | 254 / 265 m |
| Ostplaza | 244 m |
| Komplex Q | 219 m |
| Tempel VI | 213 bis 215 m |
| Grund Palast-Reservoir | rund 230 m |

57 Punkte stehen in [`hoehenpunkte.csv`](hoehenpunkte.csv).

**Vergleich mit Copernicus im Repo:** Das Modell liegt 42 bis 64 m über den Kartenhöhen, im Mittel 57 m. Am kleinsten ist der Abstand auf der freien Zentralakropolis und der Großen Plaza (42 bis 48 m). Im Wald ist er rund 10 bis 15 m größer: Copernicus misst dort die Baumkronen. Es glättet außerdem Tempel und Schluchten.

**Vorschlag:**

1. Für das Modell das Gelände aus Q01 aufbauen: 1-m-Höhenlinien der neun Blätter nachzeichnen, mindestens Great Plaza, Temple IV und North Zone.
2. Copernicus nur für den Horizont nutzen, um den Kronenabstand gesenkt.
3. Als Umrechnung Kartenhöhe + 42 m ansetzen (D). Die Große Plaza läge dann auf 293 m.

**Veränderungen seit der Antike:** Humus und Schutt bedecken die Plätze; das Hidden-Reservoir ist rund 2 m verlandet (Q01 S. 13, A). Steinbrüche sind in Q01 eingezeichnet und können antik sein. Grundform des Geländes und der Bajos: kaum verändert (D).

## Pläne

| Plan | Maßstab | Zugang | Lizenz |
|---|---|---|---|
| Q01, neun Blätter | 1 : 2.000 | frei lesbar, PDF 35 MB | © Penn Museum |
| Q01 mit Koordinaten bei tDAR, https://core.tdar.org/project/390922 | GIS | Zugang siehe `offene_downloads.md` | nicht angezeigt |
| Q03 Fig. 6l, Große Plaza im Endzustand | Maßstabsbalken 10 m, Raster | frei lesbar | © Penn Museum |
| Q03 Fig. 105, 155, 168, 197, 253, 265 | Balken 2 m | frei lesbar | © Penn Museum |
| Q07 Karte Tozzer und Merwin 1910 | 1 Zoll = 160 Fuß | Archive.org | gemeinfrei (USA) |
| Q02 OpenStreetMap | Vektor | frei | ODbL |

Pläne liegen nicht im Repo, nur Messwerte. Wo Q02 benutzt ist, „© OpenStreetMap-Mitwirkende, ODbL“ nennen.

## Prüfung von `standort.json`

- **Nullpunkt:** Er liegt mitten auf der Großen Plaza zwischen Tempel I (x = 58) und Tempel II (x = −58). Sehr gut, so lassen.
- **Ausdehnung:** ± 1.500 m erfassen alle großen Tempel, alle Dämme und 82 % der kartierten Grundfläche.
- **Vorschlag, nicht ausgeführt:** ± 2.400 m, dann passt die ganze Karte von 4 × 4 km samt Drehung hinein.
- Der Eintrag in `viewer/config.json` nennt die Copernicus-Oberfläche; bei Umstieg auf Q01 dort anpassen.
