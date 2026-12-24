# Timgad: Stadtplan und Gelände

## 1. Bester Plan und seine Einpassung

Grundlage ist der amtliche Plan der algerischen Denkmalbehörde OGEBC in der UNESCO-Akte (Q05): 1:2000, Vektorzeichnung mit 200-m-Gitter, 19.01.2011. Er zeigt alle freigelegten Mauern. Eine Lizenz ist nicht angegeben, daher liegt er nicht im Repo; hier stehen nur Messwerte.

**Der Plan passt nicht direkt auf WGS84.** So wurde umgerechnet:

1. Gitterkreuze gelesen: Rechtswert 269.800 bis 270.800, Hochwert 3.928.400 bis 3.930.000.
2. Die Werte liegen rund 35 bis 48 m östlich und 305 m südlich der WGS84-Lage. Das passt zum Datum Nord Sahara 1959, UTM-Zone 32N (pyproj: −48,1 / +306,3 m). Das Datum steht nicht auf dem Plan; es ist erschlossen.
3. Zusätzlich ist die Zeichnung um rund 1,55° verdreht. Das entspricht fast genau der Meridiankonvergenz (1,47°), die offenbar nicht berücksichtigt wurde.
4. Drehung und Verschiebung wurden an acht OSM-Umrissen eingepasst (Festung, Bogen, Kleine Nordthermen, Forum, Museum, Bibliothek, Große Nord- und Ostthermen). Median der Restabstände je Bau: 0,3 bis 1,6 m.

Umrechnung vom Plan (E, N) in UTM 32N WGS84, mit Drehpunkt P = (270350, 3929700):

```
u = E − 270350 − 34,4      v = N − 3929700 + 304,6      t = −1,55°
E' = 270350 + u·cos t + v·sin t
N' = 3929700 − u·sin t + v·cos t
```

Danach UTM → Breite/Länge und in lokale Meter wie `tools/new_city.py`: x = (Länge − 6,4686) · 111.320 · cos(35,4842°), y = (Breite − 35,4842) · 110.574.

Kontrollen: Kapitolbezirk im Plan 86 bis 89 × 66 m, Ballu 90 × 66 m. Sertiushof 25 × 15,5 m, Ballu 24,30 × 15,30 m. Latrine 9,1 × 6,3 m, Ballu 8,58 × 6,20 m. Decumanus-Azimut nach der Einpassung 85,2°, unabhängig aus Satellitenbildern 85° ± 1° (Q12).

Erwartete Lagegenauigkeit: ±2 m im Stadtkern (Konfidenz A für die Form, B für die absolute Lage). Der Faktor 110.574 verkürzt die Nord-Süd-Richtung um 0,3 %, das sind 1 m auf 350 m. Für Bauteile die Literaturmaße verwenden, nicht die Planmaße.

**Weitere Pläne:** Q01 Tafel mit Gesamtplan (Scanseite n493, nur halb gescannt), Einzelpläne Theater (Taf. XIV), Südthermen (XXVI, XXIX), Nordthermen (XXXIII); Q08 Kapitol; Q09 Festung mit Maßstab; Q30 Haverfield. Die Commons-Karte Q07 hat eine um rund 15 % falsche Maßstabsleiste und setzt die Latrine auf die falsche Straßenseite; sie dient nur für elf Randbauten.

## 2. Ausdehnung und Mauer

- Gründungsstadt fast quadratisch mit gerundeten Ecken: Nord 324,35 m, Süd 328 m, Ost 357 m, West 354,67 m (Q01 S. 343, A). Q29 nennt 355 × 324 m, Q13 367 × 324 m.
- Mauer 1,00 bis 1,10 m dick (Q03 S. 8 bis 11, A). Höhe: Lücke. Türme: keine Angabe gefunden.
- Zwischen Mauer und Häusern ein Ringboulevard: „12 m im Mittel“ (Q01 S. 346) oder 5 bis 10 m (Q03 S. 8).
- Der Mauerstreifen wurde später bebaut; er ist 22 m breit (Q14, C).
- Eckpunkte, aus Toren und Raster abgeleitet (±4 m, B), lokal x/y und heutige Bodenhöhe:

| Ecke | x | y | Höhe |
|---|---|---|---|
| Nordwest | −143 | 273 | 1.050 |
| Nordost | 178 | 300 | 1.040 |
| Südost | 208 | −49 | 1.053 |
| Südwest | −113 | −76 | 1.066 |

**Um 215:** Mauer spätestens in severischer Zeit abgetragen (Q11, B); die Tore stehen frei. Die Spätmauer auf der alten Linie im Norden (Q03 S. 11) gehört nicht in diesen Zeitschnitt. Die ganze Stadt misst dann höchstens 800 m, rund 60 ha (Q02 S. 96, A). Eine Mauer um die Vorstädte ist nicht belegt.

## 3. Raster und Straßen

- 12 Reihen (Nord → Süd) × 11 Spalten (West → Ost) = 132 Zellen, passend zur Angabe von 132 Insulae (Q14). Q20 und Q33 nennen 111. Der Decumanus läuft zwischen Reihe 6 und 7, der nördliche Cardo zwischen Spalte 5 und 6. Forum, Theater und Großbauten belegen mehrere Zellen.
- Insula 20 bis 21 m im Quadrat. Am Decumanus und Cardo kommen Portikus und Läden dazu: 24 oder 29 m (Q03 S. 109, A). Eckpunkte in `insulae.csv`.
- Zehn Nebenstraßen Ost-West und zehn Nord-Süd (Q01 S. 346). Mittlere Breite 5 m; Abstand der Hauswände im Plan 5,5 bis 6,3 m.
- Decumanus maximus: Fahrbahn 4,40 bis 5,10 m. Ostteil rund 350 m, Westteil 310 m, stumpfwinklig nach Norden geknickt (Q04 S. 27). Mit Portiken stehen die Hauswände rund 11,7 m auseinander.
- Cardo Nord: rund 170 m vom Nordtor zum Forum, 5,20 m zwischen den Gehwegen, diese je nur 0,40 m breit (Q03 S. 17; Portiken dahinter). Hauswände rund 12 m auseinander.
- Der südliche Cardo liegt 80 m weiter westlich, weil das Forum im Weg steht (Q02 S. 96). Im Raster ist das N-S 2.
- Theaterstraße 8 bis 10 m, an der engsten Stelle 2,50 m (Q01 S. 94). Basilikastraße 10 m (Q02 S. 138).
- Pflaster: Hauptstraßen und Plätze blauer Kalkstein, Platten schräg zur Fahrtrichtung verlegt, über dem Kanal quer; Nebenstraßen Sandstein (Q02 S. 98, Q04 S. 20).
- Wagenspuren 0,25 bis 0,30 m breit. Abstand: Ziffer in Q02 S. 100 unleserlich; Q21 nennt am Bogen rund 1,10 m zwischen den Innenkanten.
- Kanäle unter allen Straßen: 0,80 bis 1,00 m hoch, 0,40 m breit (Q03 S. 17); durchbrochene Steindeckel an den Kreuzungen.
- Portiken waren zum Teil mit Gittern zwischen den Säulen verschlossen (Q02 S. 100). Die Straßenportiken laufen nicht durch, sie gehören zum jeweiligen Block.

## 4. Tore

| Tor | Durchgang | Breite | Bauzeit | Quelle |
|---|---|---|---|---|
| Nord (Cirta) | 3,20 oder 3,50 m | 12,25 m | 100; 148/149 | Q01 S. 126; Q02 S. 109 |
| Ost (Mascula) | 4,20 m | Lücke | 100; um 146 | Q03; Q04 S. 31 |
| West (Trajansbogen) | 4,20 + 2 × 2,50 m | 15,10 m | Ende 2. Jh. bis 203 | Q01 S. 136; Q13 |
| Süd | nur späte Spuren, 27 m vor den Südthermen | – | spät | Q03 S. 13 |
| Westvorstadt (Lambaesis) | 4,12 m | 13,75 m | 167 bis 170 | Q01 S. 131; Q11 |
| Ostvorstadt | Lücke | 14,34 × 4,90 m | 171 oder 158/159 | Q04 S. 32; Q11 |

Das Lambaesistor liegt rund 350 m vor dem Westtor (Q11), im eingepassten Plan 328 m Luftlinie.

## 5. Wasser

- Quelle Aïn Morris 3 km südlich, zwei Leitungen 0,27 × 0,40 m in einen Sammelkanal 0,40 × 0,40 m (Q02 S. 93, A). Außerhalb des Modellgeländes.
- Heilige Quelle Aqua Septimiana Felix 300 m südlich der Stadt.
- Tiefer Ravin im Westen, vor dem Lambaesistor von der Weststraße gekreuzt, 12 m neben dem Liberalis-Brunnen (Q01 S. 317, Q04 S. 7). Q02 S. 98 führt ihn auf das Wasser des Aurès zurück. Er hat antike Mauern zerstört, ist also mindestens teilweise jünger. **Annahme:** um 215 flacher Bachlauf mit Brücke oder Durchlass; Beleg fehlt.
- Kein Hafen, kein größerer Fluss im Ausschnitt.

## 6. Gelände

- Heutige Oberfläche (Q26, aus dem Raster interpoliert): Forum 1.060 m, Theater 1.064 m, Kapitol 1.067 m, Nordtor 1.047 m, Große Nordthermen 1.047 m, Lambaesistor 1.049 m, Festung 1.071 m, Südnekropole rund 1.100 m. Die Stadt fällt von Süden nach Norden auf 350 m um rund 20 m.
- Ballu nennt 1.071 m für die Ruinen (Q02 S. 93). Das passt zum Südteil und zur Festung.
- Die Schuttdecke war rund 1 m dick (Q33, C), an der Hauptstraße rund 2,5 m (Q01 S. 135, A), im Theater bis 7 m (Q01 S. 95). Sie ist abgetragen; im Grabungsgebiet entspricht die heutige Höhe der antiken Pflasterhöhe auf etwa ±1 m, mehr löst das 30-m-Raster nicht auf. Spätere Veränderungen: Ausgrabung, Museum im Norden, moderner Ort (neue Stadt ab 1957 im Norden, Q14), neue Freilichtbühne.
- Das Raster glättet Stufen. Belegte Höhenunterschiede einbauen:
  - Forum 2 m über dem Decumanus; Haupttreppe elf Stufen, Platz zwei Stufen unter den Portiken (Q02 S. 117 f.)
  - Theaterstraße 1,67 m über dem Forumsplatz (Mitte), 1,25 m an der Südwestecke (Q02 S. 118)
  - Basilikastraße steigt steil zum Theaterhügel; die Cavea liegt im Hang (Q04 S. 57)
  - Decumanus fällt westlich des Bogens steil zum Ravin und östlich nach rund 200 m (Q01)
  - Kleidermarkt sechs Stufen über dem Decumanus, Ostmarkt acht + drei Stufen
  - Podium des Kapitols knapp 6 m (Q03) bis 6,70 m (Q20)
- Die lokale Bodenhöhe steht je Bau in `bauwerke.csv` (`bodenhoehe_heute_m`).

## 7. Prüfung von `daten/standort.json`

- Nullpunkt 35,4842 / 6,4686 liegt im Theaterviertel, rund 70 m südlich der Forumsmitte und mitten in der Stadt. **Passt.**
- Ausdehnung ±1.500 m: Der entfernteste Bau (Südnekropole) liegt bei y ≈ −880 m, das Welterbegebiet ganz im Ausschnitt. **Reicht.**
- Kein Änderungsvorschlag. Hinweis für das Modell: Das 15-m-Raster ist aus 30-m-Daten umgerechnet; für den Stadtkern (rund 400 × 400 m) sollte das Gelände beim Bauen mit den oben genannten Stufen von Hand verfeinert werden.
