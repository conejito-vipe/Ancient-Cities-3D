# Hattuša: Stadtplan und Gelände

## Pläne

| Plan | Maßstab | Lizenz | Nutzung |
|---|---|---|---|
| Q01 OpenStreetMap | Vektordaten | ODbL 1.0 | Hauptquelle für Oberstadt, Büyükkale, Großen Tempel |
| Q02 „Karte Hattusa.svg“ | Maßstabsbalken 500 m; genutzt mit 1,19 m je Pixel | offen, vor Weitergabe prüfen | Mauerverlauf, Wohnviertel, Südareal; nur Messwerte im Repo |
| Q08, Abb. 2 | Balken falsch beschriftet („500 m“, passend sind 50 m) | keine | Buchstaben der Bauten auf Büyükkale, Stützenraster |

**Genauigkeit:** Q02 wurde rechnerisch auf die OSM-Mauern gelegt. Der mittlere Restabstand (Median) beträgt 0,25 m, 80 % der Punkte liegen unter 1,3 m. Das zeigt nur, dass beide Karten zusammenpassen; vermutlich gehen beide auf dieselben Pläne zurück. Eine Kontrolle im Gelände ist es nicht.

Kontrolle mit der Literatur: Großer Tempel 64,8 × 43,2 m (Literatur 65 × 42), Gebäude D 47,6 × 39,3 m (48 × 39), Gebäude E 26,5 × 22,3 m (26,6 × 22,2). Koordinaten: x = Ost, y = Nord, Meter um 40,0197 / 34,6153.

## Aufbau der Stadt

- **Unterstadt** im Norden mit Großem Tempel, Südareal und Wohnviertel.
- **Nordwesthang** mit Haus am Hang, zwischen Tempel und Burg.
- **Büyükkale**, die Königsburg, auf einem Felsplateau im Osten.
- **Oberstadt** im Süden mit Tempelviertel, Teichen, Felsbauten und den großen Toren.
- **Büyükkaya** im Nordosten jenseits der Schlucht, mit Getreidespeichern.

Es gibt keinen Hafen und kein durchgehendes Straßenraster. Nur die Häuser westlich von Sarıkale stehen an rechtwinkligen Gassen (Q11, C).

## Straßen

| Straße | Breite | Quelle | Konfidenz |
|---|---|---|---|
| Hauptstraße südlich am Tempelbezirk zum Stadttor | 8 m | Q03 | A |
| Straßen im Tempelbezirk | 7–8 m | Q04 | A |
| Straße vom Stadttor zum Tempelbezirk | 3,2–3,9 m | Q04 | A |
| Zweite Hauptgasse im Wohnviertel, rund 60 m weiter nördlich | 2,5 m | Q04 | A |
| Nebenstraße im Südareal | rund 4 m | Q03 | A |
| Sackgasse im Südareal | 3 m | Q03 | A |
| Zufahrtsrampen zum Tempelbezirk | 4 m | Q03 | A |
| Gänge zwischen Häusern | unter 1 m | Q04 | A |

- Unter den Hauptstraßen liegen bis 1,5 m tiefe Kanäle mit Kraggewölbe (Q03, A). Häuser sind angeschlossen (Q11, C).
- Pflaster: tonnenschwere, unregelmäßige Steine mit sauber angepassten Fugen, in einer bis 1,5 m dicken Lehmschicht (Q03, A).
- Hauptwege nach Q11 (C): von zwei Toren der Abschnittsmauer zum Platz südlich des Tempels, dann in einer Serpentine zum Tor unter Büyükkale. In der Oberstadt führt ein Weg vom Löwentor nach Osten, nördlich am Tempelviertel vorbei, dann nach Norden zur Burg. Eine Ringstraße folgt der Südmauer vom Königstor über Yerkapı bis Taanıkkaya.
- Lücke: Diese Wege sind nicht als Koordinaten erfasst. Die moderne Straße in Q02 ist nicht überall die antike.

## Mauern

| Teil | Angabe | Quelle | Konfidenz |
|---|---|---|---|
| Bauart | zwei Schalen mit Querwänden, Kästen mit Erde, Steinen und Ziegelbruch gefüllt | Q11 | C |
| Gesamtdicke Westhang der Oberstadt | 5 m; Kasten innen 1,3 m; Schalen 1,8 m | Q09 | A |
| Gesamtdicke allgemein | 8 m: zwei Lagen von rund 3 m, 2 m Abstand | Q12 | C |
| Poternenmauer vor Büyükkale | 7,5 m | Q14 | C |
| Steinsockel | vielleicht 3–4 m hoch, Lehmziegel etwa gleich hoch darüber | Q11 | C |
| Nachbau | Mauer 7–8 m, Türme 12–13 m hoch | Q11, Q13-10 | B |
| Türme | über 100; Westhang von Büyükkale 8–9 m breit, einer 11 m | Q11; Q07 | C; A |
| Poternen | alle 70–180 m, acht zwischen Kesikkaya und Büyükkale | Q11 | C |

`stadtmauer.csv` enthält 30 Abschnitte: rund 3,5 km freigelegt, 1,9 km im Gelände sichtbar, 3,3 km vermutet. Die Punkte sind von Hand abgelesen, rund ±4 m. Turmgrundrisse stehen für Yerkapı, Büyükkale, Büyükkaya und die Unterstadt in `mauerzuege_osm.csv`. Zwischen Yerkapı und den beiden Toren zeigt nur Q02 die Türme.

**Tore:** fünf in der Oberstadt (Unteres und Oberes Westtor, Löwentor, Sphinxtor, Königstor), mindestens zwei in der Poternenmauer, mindestens zwei in der Abschnittsmauer (Q11, C). Das Tor der Abschnittsmauer am Weg zum Tempel hat eine Kammer von 4,5 × 5,5 m und knapp 3 m breite Durchgänge (Q06, A).

## Wasser

- Zwei Bäche: Büyükkaya Deresi im Osten durch die Schlucht, Yazır Deresi im Westen. Sie vereinen sich unterhalb zum Budaközü (Q11, C). Der heutige Lauf steht in `gewaesser_felsen.csv`.
- An der Schlucht setzte die Stadtmauer aus; vermutet wird ein Gitter am Bach (Q11, C).
- Südteiche: fünf schmale Becken, bis 8 m tief. Ostteiche: zwei Becken von rund 60 × 90 m, 2 m tief. Beide füllten sich aus dem Grundwasser (Q11, C).
- Das kleine Becken bei (-142 | 424) in den Daten liegt außerhalb der Grabung und ist wohl modern (Annahme, D). Nicht bauen.

## Höhen

Das Gelände im Repo zeigt heutige Oberflächen (Q28).

| Punkt | Copernicus heute | Angabe der Literatur | Unterschied |
|---|---|---|---|
| Büyükkale, höchster Punkt | 1.178 m | 1.128 m (Q11, Q14) | rund 50 m |
| Tempel 32 am Westhang | 1.133 m | 1.075–1.081 m im Schnitt (Q09) | rund 55 m |
| Großer Tempel | 1.056 m | | |
| Bach bei Mihraplıkaya | 1.016 m | | |
| Löwentor | 1.204 m | | |
| Königstor | 1.224 m | | |
| Sphinxtor | 1.287 m | | |

**Wichtig:** Höhenangaben der Grabung liegen durchweg etwa 50 m tiefer als das Geländemodell. Vermutlich nutzt die Grabung einen eigenen Bezugspunkt (Annahme, D). Höhen aus Grabungsplänen deshalb nur als Unterschiede übernehmen.

Das 30-m-Raster glättet Felsen und Steilkanten. Kızlarkayası, Yenicekale, Sarıkale, Nişantepe und der Yerkapı-Wall müssen als eigene Körper gebaut werden; die Umrisse stehen in `gewaesser_felsen.csv`.

### Antike Oberfläche

| Ort | Angabe | Quelle | Konfidenz |
|---|---|---|---|
| Tempelterrasse | künstlich, bis 8 m über dem Wohnviertel; Kern aus Felskuppen und großen Steinpackungen | Q03 | A |
| Westlich Sarıkale | Originalmauern 2–3 m unter dem heutigen Nachbau | Q11 | C |
| Südareal | im Norden 50–100 cm Schutt über den Ruinen, dazu phrygische Schichten | Q03 | A |
| Stadt insgesamt | keine Bodenhöhen in Meter über Meer gefunden | | Lücke |

## Prüfung von `standort.json`

Heute: Nullpunkt 40,0197 / 34,6153 am Großen Tempel, Ausdehnung ±1.500 m.

- Der Nullpunkt liegt am Nordrand der Grabung, nicht im Stadtzentrum. Die Stadt reicht von x = −480 bis 720 und y = −1.565 bis 680.
- **Der Fuß des Yerkapı-Walls (y rund −1.550) liegt außerhalb des Geländes.** Yazılıkaya (1.484 | 636) liegt genau am Ostrand.
- **Vorschlag, nicht umgesetzt:** Nullpunkt 40,0157 / 34,6167, Ausdehnung 1.500 m unverändert. Dann passen Yerkapı und Yazılıkaya hinein. Alle Tabellen hier gelten für den alten Nullpunkt; Umrechnung: x − 118, y + 444.
- `tools/new_city.py` rechnet mit 110.574 m je Breitengrad, richtig sind bei 40° rund 111.035 m. Am Südrand macht das rund 6 m aus. Die Höhen in den Tabellen sind über Breite und Länge abgefragt und davon nicht betroffen. Beim Bau entweder die Bauten gleich umrechnen oder das Gelände neu erzeugen.
