# Pergamon: Stadtplan und Gelände

Koordinaten in Projektmetern (x = Ost, y = Nord, Nullpunkt 39.1325, 27.1842).

## Bester Plan

**Pergamon Digital Map 2 (2025)**, DAI, B. Ludwig, V. Stappmanns, F. Pirson, [doi 10.34780/fkop9jry](https://doi.org/10.34780/fkop9jry), CC BY 4.0 (Q01, A).

- ZIP mit 73 MB: Pläne 1:2.000 und 1:5.000 als PDF (Deutsch, Englisch, Türkisch) und GeoPackages in UTM 35N (EPSG:32635).
- Zeitraum der Reste: rund 3. Jh. v. Chr. bis 4. Jh. n. Chr. Die Karte trennt die Phasen nicht. Gesichertes und Rekonstruiertes sind getrennt (`…_verm…` = ergänzt).
- Nachantike Bauten fehlen in der Karte; das Tal unter dem heutigen Kestel-Stausee ist nach alten Karten ergänzt.
- Umrechnung: [`dai_karte_auslesen.py`](dai_karte_auslesen.py). Formel wie `tools/new_city.py`: x = (Länge − 27,1842) × 111.320 × cos(39,1325°), y = (Breite − 39,1325) × 110.574.

Kontrolle der Karte an gedruckten Maßen: römisches Theater 153,6 m (DAI-Bauaufnahme 154,32 m, Q11 § 47), Untere Agora 81,9 × 54,6 m (rund 80 × 55 m), Yığma Tepe 156,1 m (158,40 m, Q08 S. 135). Die Karte passt auf 1 bis 2 %.

## Aufbau der Stadt

| Teil | Lage | Inhalt |
|---|---|---|
| Oberburg | y −330 bis 230 | Paläste, Arsenale, Trajaneum, Athenaheiligtum, Theater, Altar, Obere Agora |
| Mittlerer Hang | y −730 bis −450 | Wohnstadt, Demeter- und Heraheiligtum, Gymnasion auf drei Terrassen |
| Unterer Hang | y −980 bis −730 | Attalos-Haus, Untere Agora, Südtor |
| Osthang | x 280 bis 560 | annäherndes Raster mit Wohnblöcken |
| Westhang | x −550 bis −150 | wenige Traversen, kein Raster, Felsheiligtümer |
| Unterstadt | y unter −1.000 | Rote Halle, Thermen; heute von Bergama überbaut |
| Musalla Mezarlığı | x −950 bis −700 | Amphitheater, römisches Theater, Villen |
| Asklepieion | um −1.619 / −1.511 | über Via Tecta und Säulenstraße angebunden, 820 m lang (Q14, C) |

## Straßen

- **Hauptstraße:** in Kehren vom Südtor über Untere Agora, Gymnasion und Wohnstadt zur Oberen Agora. Im Plan 3,4 bis 5,7 m breit (Q01, A). Am Südtor steigt sie auf 38 m um 3,47 m, rund 1:11 (Q04 S. 16, A). Pflaster: große Andesitplatten, darunter Abwasserkanal und Tonrohre (Q04, A; Q14, C).
- **Osthang:** Querstraßen mit Azimut 110 bis 120°, Längsstraßen 18 bis 32°. Gemessen 3,3 bis 4,4 m breit; dazwischen schmale Gassen, die nur als Linie kartiert sind.
- **Westhang:** Treppengassen und Fahrwege ohne Raster, 1,60 m (Gasse 2), 2,60 m (Straße 9), 2,80 m (Straße 6), 3,40 m (Straße 17) (Q06 S. 121, A).
- **Altstadt (vor Eumenes II.):** Gassen meist rund 1,80 m (Radt, zitiert in Q06 S. 121, A).
- **Unterstadt:** Eine Straße bei x −1.000 bis −890, y rund −1.040 ist 6,5 m breit, die Via Tecta 4,0 bis 4,2 m (Q01, A).
- Alle Messwerte: [`strassen.csv`](strassen.csv).

## Mauern und Tore

- **Eumenische Mauer** (frühes 2. Jh. v. Chr.): 55 Punkte in [`stadtmauer.csv`](stadtmauer.csv). Kartiert sind drei Züge: Nordwesten rund 856 m, Osten rund 1.103 m, Süden rund 214 m. Dazwischen fehlt der Verlauf, vor allem im Südwesten.
- **Stärke:** 2,6 bis 2,8 m an vier Stellen im Osten (Q01, gemessen, A). **Höhe: Lücke.**
- **Türme im Osten:** 9,5 × 9,5 m, 9,7 × 9 m, 9 × 9 m, 9 × 9 m (Q01, A).
- **Südtor:** Hof mit zwei Toren, Durchfahrten gut 4 m breit; Turm K 11,60 m im Quadrat, Turm E fast 14 × 13 m, Turm R rund 8 m breit (Q04, A).
- **Weitere Tore** (Q01): Nordosttor (195/−58), Nekropolentor (401/−235), Ketiostaltor (517/−310), Osttor (473/−611), Südosttor (371/−818), Selinostaltor (?) (−512/−198), Unteres (−485/130) und Oberes Nordwesttor (−315/187).
- **Philetairische Mauer:** älterer, engerer Ring, am ehesten spätklassisch (Q11 § 8, A).
- **Gotenmauer:** nicht vor dem 3. Jh. n. Chr. (Q11 § 13, A). Für 170 n. Chr. weglassen.
- **Zustand um 170 n. Chr.:** Das DAI vermutet, dass die Eumenische Mauer nach den Mithridatischen Kriegen geschleift wurde (Q07 S. 105, Q08 S. 118). Annahme fürs Modell (D): niedrige, teils abgetragene Mauer, Tore als Durchgänge.

## Wasser

- **Selinus** (Bergama Çayı) im Westen und durch die Unterstadt, **Ketios** (Kestel Çayı) im Osten. Die Flusslinien der Karte sind die heutigen (`fluesse_modern`).
- Unter dem Hof der Roten Halle fließt der Selinus in zwei Tunneln, im Plan rund 188 m lang; das DAI nennt über 200 m Kanalisierung (Q26, A). Drei weitere römische Brücken: (−504/−672), (−250/−1.016), (2/−1.345).
- **Hafen:** Pergamon hat keinen; Hafen war Elaia. Küste 26 km entfernt (Q14, C), daher im Modell nicht sichtbar.
- **Fernleitungen:** neun, zusammen rund 30.000 bis 35.000 m³ am Tag (Q14, C). Die Madradağ-Leitung drückte Wasser durch eine rund 200 m tiefe Senke auf den Burgberg. Aquädukte in der Karte bei (−142/786), (−744/2.227), (−606/2.850).

## Gelände

- Das Copernicus-Gelände im Repo hat 30 m Auflösung und glättet Terrassen: Theaterterrasse im DEM 265,5 m, vermessen 271,01 m ü. NN (Q13 S. 2); Arena des Amphitheaters 94,5 m gegen 88,4 m (Q10 § 60).
- **Die DAI-Höhenlinien sind viel besser**, tragen aber keine Höhenwerte. Ich habe den 82 langen 10-m-Linien im Ausschnitt mit dem DEM Höhen zugeordnet. Ergebnis eindeutig: Das DEM liegt im Median 1,9 m tiefer als das runde Zehnermaß; 90 % der Linien weichen weniger als 2,5 m davon ab. Die Zuordnung ist berechnet (B), nicht vom DAI bestätigt. Die 1-, 2- und 5-m-Linien lassen sich durch Abzählen dazwischen ergänzen.
- **Höhenstufen der Oberburg** (Q02 S. 1 f., A): Trajaneum 325 m ü. M., Athenabezirk 9 m tiefer, Altar weitere 24 m tiefer, Theaterterrasse 55 m unter dem Trajaneum (ergibt 270 m, passt zu 271,01 m).
- **Antike Bodenhöhe in der Unterstadt:** Das Peristylgebäude liegt nur 50 bis 70 cm unter dem heutigen Boden (Q11 § 24, A). Der Boden der Roten Halle wurde für die Kirche um 2 bis 2,47 m erhöht (Q16, Q17, C). Flächige antike Höhen: Lücke.
- Im Tal des Ketios liegt heute der Kestel-Stausee; im DEM kann er als Wasserfläche oder Damm erscheinen. Antik war dort offenes Tal (Q01, Beschreibung).

## Prüfung von `standort.json`

- Der Nullpunkt liegt auf der Oberburg, zwischen Trajaneum und Palast IV. Das passt als Ursprung, ist aber nicht die Mitte der römischen Stadt (die läge bei rund −400/−700).
- `extent_m` 1.500 reicht für Burgberg und Unterstadt, **nicht für das Asklepieion** (bis x −1.690, y −1.612).
- **Vorschlag:** Nullpunkt behalten, `extent_m` auf 2.000 setzen, `step_m` auf 10. Yığma Tepe (y −3.116) und Maltepe (y −2.595) bleiben dann außerhalb; als Fernkulisse genügt ein gröberes Umland wie bei Priene. Nicht geändert.
