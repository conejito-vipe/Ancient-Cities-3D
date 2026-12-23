# Stadtplan und Gelände

## 1. So wurden die Maße gewonnen

- **Pläne:** Umrisse aus den Geodiensten des Pompeii Bibliography and Mapping Project (PBMP, Q03–Q09). Sie beruhen auf der CAD-Datei der Soprintendenza und den RICA-Karten von 1984 (Angabe in den Diensten). Konfidenz B.
- **Länge, Breite, Ausrichtung** (`*_plan_m`, `azimut`): kleinstes umschließendes Rechteck je Umriss. Azimut = Richtung der Längsseite, 0 bis 180 Grad von Nord im Uhrzeigersinn. Bei unregelmäßigen Bauten ist das Rechteck größer als der Bau.
- **Fahrbahnbreite:** aus Fläche und Umfang des Straßenpolygons (Rechteckformel). **Fassadenabstand:** Fahrbahn plus Medianabstand zur nächsten Insula auf beiden Seiten.
- **Versatz:** Die PBMP-Lage liegt gegenüber OpenStreetMap im Median 0,8 m zu weit westlich und 4,4 m zu weit südlich (14 Bauten verglichen). Alle PBMP-Koordinaten in den CSV-Dateien sind um +0,8 m Ost und +4,4 m Nord korrigiert. Restfehler je Bau rund 2 m (eigene Schätzung).
- **Nullpunkt der x/y-Werte:** 40.7500 N, 14.4861 E wie in `standort.json`.
- **Umrechnung bei Mau (Q02):** 1 engl. Fuß = 0,3048 m, 1 röm. Fuß = 0,296 m, 1 oskischer Fuß = 0,275 m.

## 2. Ausdehnung und Gliederung

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Form | unregelmäßiges Oval auf einem Lavarücken | Q02, Q01 | B, A |
| Größte Maße | knapp 1.200 × gut 720 m | Q02 | B |
| Mauerumriss, umschließendes Rechteck | 1.139 × 748 m, Azimut 67° | Q10, gemessen | C |
| Stadtfläche | 63,5 ha; ohne Zusatz auch „66 ha“ | Q01 | A |
| Ausgegraben | 49 ha bzw. „rund 44 ha“ (derselbe Führer) | Q01 | A |
| Regionen | neun (Regiones I–IX, Fiorelli 1858) | Q01 | A |
| Insulae | 111 ganz oder teilweise ausgegraben, 46 vermutet | Q03 | B |

Umriss relativ zum Nullpunkt: x von −426 bis +849 m, y von −242 bis +462 m (Q03, korrigiert). Mitte bei 40.7510 N, 14.4886 E.

### Insulae (Auswahl, Länge × Breite, Q03, B)

| Bereich | Typische Maße | Azimut |
|---|---|---|
| Altstadt (Regio VII, VIII West) | unregelmäßig, z. B. VII.12: 103 × 40 m | wechselnd |
| Regio VI (Nordwest) | 92–144 × 33–37 m | 154–155° |
| Regio I (Südost) | 83–91 × 33–35 m | 149–150° |
| Regio II, normale Insulae | 81–90 × 35–36 m | 148–149° |
| Regio IX, Westteil | rund 70 × 55 m | 57° / 145° |

Median der Insulafläche ohne III und IV: rund 2.980 m² (Q03, gemessen).

## 3. Straßen

Alle Werte: [`strassen.csv`](strassen.csv). Mau nennt für die Mercurstraße am Forum fast 32 Fuß (9,8 m), für Abbondanza- und Nolanerstraße höchstens rund 28 Fuß (8,5 m), für die übrigen 10 bis 20 Fuß (3,0–6,1 m) (Q02, B). Die Messung bestätigt das:

| Straße | ausgegraben | Fahrbahn im Mittel | Fassade zu Fassade |
|---|---|---|---|
| Via del Foro | 64 m | 6,4 m | 11,6 m |
| Via dell'Abbondanza | 897 m | 4,0 m | 8,0 m |
| Via di Mercurio | 239 m | 3,8 m | 8,2 m |
| Via di Nola | 495 m | 3,6 m | 7,6 m |
| Via Stabiana | 526 m | 3,7 m | 7,1 m |
| Via della Fortuna | 196 m | 3,6 m | 7,2 m |
| Via Consolare | 247 m | 3,6 m | 6,1 m |
| Via di Nocera | 309 m | 3,1 m | 5,2 m |
| Vicoli | – | meist 1,4–2,9 m | meist 2,6–5 m |

- **Pflaster:** vieleckige Basaltplatten (Lava), beidseitig erhöhte Gehwege mit Bordsteinen aus Basalt oder Tuff (Q02, B). Gehwegbelag wechselt von Haus zu Haus.
- **Trittsteine:** 318 kartiert, im Median 1,23 × 0,79 m, Oberkante auf Gehweghöhe, bis zu fünf nebeneinander (Q05, Q02, B).
- Weitere Elemente: 567 Bordsteinstücke, 360 Prellsteine, 51 Rampen (Q05, B).
- **Karrenspuren** in der Fahrbahn; das Pflaster lag schon vor 44 v. Chr. (Q02, B).
- **Entwässerung:** Regenwasser floss offen auf der Straße, Kanäle nur am Forum und nahe der Mauer (Q02, B).

## 4. Mauern, Türme, Tore

Einzelheiten und Zustand 79: [`mauer_tuerme_tore.md`](mauer_tuerme_tore.md).

| Teil | Angabe | Quelle | Konfidenz |
|---|---|---|---|
| Mauerlänge | über 3.200 m | Q01 | A |
| Aufbau | zwei Schalen, rund 15 Fuß (4,6 m) auseinander, je 28 Zoll (0,71 m) dick, Erdkern, innen Erdwall | Q02 | B |
| Schalenabstand (früh) | rund 4 m bei der Orthostatenmauer | Q21 | C |
| Gesamthöhe, Nordseite | 11 m | Q43 | B |
| Wehrgang | 26–28 Fuß (7,9–8,5 m) hoch; innere Schale rund 16 Fuß (4,9 m) höher, 79 weitgehend verschwunden | Q02; Q43 | B |
| Erhaltene Höhe | 7 m vor der Porta Ercolano | Q01 | A |
| Material | Tuff- und Kalksteinquader, Ausbesserung in Lava-Bruchstein, verputzt | Q02 | B |
| Türme | zwölf aus opus incertum, kurz vor 89 v. Chr. | Q29 | A |
| Turmgrundfläche | rund 31 × 25 Fuß (9,4 × 7,6 m); im Plan 8,8–10,8 × 7,4–8,0 m | Q02; Q03 | B |
| Turmaufbau | drei Geschosse, 18,10 m bis zum First, Satteldach (Q43); nach Mau zwei Geschosse und Zinnenterrasse | Q43; Q02 | B |
| Südwestseite | Mauer durch Häuser überbaut | Q02, Q01 | B, A |

Kartiert sind die Türme II, III, V bis XII (Q03). Turm IV steht nur in OSM (Q10, C: 40.750460 N, 14.495249 E). Turm I ist nicht ausgegraben; Q43 vermutet ihn an der Westspitze des Forum Triangulare.

**Tore:** Marina, Ercolano, Vesuvio, Nola, Sarno, Nocera, Stabia. Eine „Porta di Capua“ führt OSM; amtlich ist nur ein archaisches Tor an der Stelle von Turm IX (Q29, A). Koordinaten in `bauwerke.csv` (M01–M08). Beispiel Porta Stabia: äußerer Durchgang rund 12 Fuß (3,7 m) breit, dann offener Hof, dann zweites Gewölbe mit Torflügeln (Q02, B).

## 5. Wasserversorgung

- Castellum aquae an der Porta Vesuvio, 42 m ü. M., Anschluss an den Serino-Aquädukt, drei Abgänge (Q01, A).
- Rund 40 Straßenbrunnen (Q01, A), davon 35 Umrisse im Plan, meist rund 2,0 × 1,7 m (Q03, B).
- 14 Wassertürme im Plan (Q03, B), Höhe gewöhnlich 20 Fuß (6,1 m) (Q02, B).
- Nach dem Beben von 62 war das Castellum beim Ausbruch wohl außer Betrieb (Q01, A).

## 6. Antike Bodenhöhe

Grundlage: 842 Höhenpunkte auf ausgegrabenem Niveau, 803 davon aus den RICA-Karten (Q06, B). Spanne 6,2 bis 49,8 m, Median 25,9 m. `bauwerke.csv` nennt je Bau den Median aller Punkte im Umkreis von 12 m und die Spanne.

| Ort | Höhe ü. M. |
|---|---|
| Nordwestrand, Turm XII bis Porta Vesuvio | 42–50 m |
| Kreuzung Via di Nola / Via del Vesuvio | rund 33 m |
| Forum | 33–35 m |
| Kreuzung Via Stabiana / Via dell'Abbondanza | rund 24,6–25,1 m |
| Forum Triangulare | rund 23,5 m |
| Quadriportikus | rund 14 m |
| Große Palästra | rund 19 m |
| Amphitheater | Arena 12,7 m, oberer Rand rund 28 m |
| Porta Nocera | rund 14–16 m |
| Porta Stabia | rund 8–10 m |

**Vergleich mit dem Copernicus-Raster im Repo:** Das Raster liegt im Median 0,8 m und im Mittel 1,3 m über den Höhenpunkten; Standardabweichung 2,6 m, 90 % der Werte zwischen −2,4 und +6,0 m (eigene Rechnung). Im ausgegrabenen Bereich taugt es also grob, an Stadtrand, Theatern und Toren nicht.

**Vorschlag für das Gelände (Annahme):**
1. Innerhalb der Mauer eine Fläche aus den 842 Höhenpunkten interpolieren.
2. Außerhalb das Raster absenken. Die Ablagerungen von 79 sind in der Sarno-Ebene im Mittel 5,8 m dick, Median 5,3 m, Spanne 0–19 m (Q12, B); vor der Stadt 4–6 m (Q13, B).
3. In der Stadt lagen rund 2,8–2,9 m Bims, darüber Asche; in einer Gasse der Insula der keuschen Liebenden zusammen rund 5 m (Q15, B).

## 7. Küste, Fluss und Hafen um 79 n. Chr.

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Küste vor 79 | rund 1.100–1.300 m landeinwärts der heutigen Küste (Mitte der Ebene) | Q12 | B |
| Abstand Stadt–Küste | weniger als eine Drittelmeile (unter 540 m); heute rund 2 km | Q02 | B, Stand 1902 |
| Sarno, Verlauf | zwischen dem Hügel Sant'Abbondio und dem Dünenrücken Messigno, nahe dem Lauf von 1860 | Q13 | B |
| Sarno, Mündung | rund 1,5 km östlich der heutigen | Q12 | B |
| Flussarm direkt an der Südmauer | ausgeschlossen | Q13, Q14 | B |
| Dünenrücken Bottaro | rund 12 m ü. M. | Q13 | B |
| Senke Masseria Curati | rund 5 m ü. M., heute verfüllt | Q13 | B |
| Hafen | geschäftiger Hafen an der Flussmündung; Flusshafen rund 600 m von der Stadt (Moregine) | Q01 | A |

Eine Karte mit genauer Küstenlinie ist damit nicht belegt. Q14 schreibt ausdrücklich, dass kein Konsens besteht.

## 8. Beste Pläne

| Plan | Maßstab / Genauigkeit | Lizenz |
|---|---|---|
| PBMP Navigation Map 2 (Q03–Q09) | Vektordaten, beruht auf RICA 1984 | keine offene Lizenz genannt |
| OpenStreetMap (Q10) | Vektordaten, rund 1.000 benannte Objekte im Ausschnitt | ODbL 1.0, frei mit Namensnennung und Share-Alike |
| Pläne in Mau/Kelsey 1902 (Q02) | gedruckt, Plan I–VI | gemeinfrei |
| Corpus Topographicum Pompeianum, RICA-Karten | im Handel/Bibliothek | geschützt, siehe `offene_downloads.md` |

**Empfehlung:** Für frei veröffentlichte Geometrie OpenStreetMap verwenden und © OpenStreetMap contributors nennen. PBMP nur zum Nachmessen, bis die Lizenz geklärt ist.

## 9. Prüfung von `daten/standort.json`

- **Nullpunkt 40.7500 / 14.4861:** Er liegt in der Stadt, rund 105 m östlich und 60 m südlich der Forumsmitte, aber 212 m westlich und 110 m südlich der Mitte des Mauerrings.
- **Ausdehnung 1.500 m (Raster ±1.500 m):** Stadt, Nekropolen, Mysterienvilla und Diomedes-Villa liegen vollständig darin.
- **Änderungsvorschlag (nur notiert, nicht umgesetzt):**
  1. Nullpunkt lassen. Alle Werte in diesem Paket beziehen sich darauf. Wer die Stadt mittig haben will, nimmt 40.7510 / 14.4886 und verschiebt x um −212 m, y um −110 m, bevor Stufe A beginnt.
  2. Soll das antike Ufer sichtbar sein, `extent_m` auf 3.000 erhöhen: Die heutige Küste liegt rund 2 km entfernt (Q02) und damit außerhalb des Rasters.
