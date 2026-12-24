# Gerasa: Stadtplan und Gelände

## Bester Plan

**„Jerash Maps“** (Stott, Raja, Lichtenberger 2019), [figshare](https://doi.org/10.6084/m9.figshare.7609859.v2), Begleitartikel in [Antiquity 93, e7](https://doi.org/10.15184/aqy.2019.9) (Q01, Q02).

- Drei Karten als SVG und TIFF. Karte 3 trägt 63 Nummern mit [Legende](https://ndownloader.figshare.com/files/14130908).
- Grundlage sind Laserscan und Orthofotos von 2016 und eingepasste historische Luftbilder (Q01).
- Farben: schwarz Befund, rosa rekonstruiert, violett Mauer nach Kraeling 1938, grau per Fernerkundung erkannt, blau Wasser.
- **Raster:** Die Karte nennt kein Bezugssystem. Lage und Zahlen passen zu UTM 36N (EPSG:32636). Prüfung: Die Ostthermen liegen laut Messung bei 32,2792 / 35,8945, laut Q20-ostthermen bei 32° 16′ 44″ / 35° 53′ 40″ (Abstand rund 35 m, Angabe dort auf Sekunden gerundet).
- **Genauigkeit:** 0,27 m je Pixel; Strichbreite 1 bis 2 m. Gemessene Außenmaße sind dadurch rund 1 bis 2 m zu groß. Beleg: Hadriansbogen 38,8 × 9,9 m im Plan gegen 37,45 × 9,25 m (Q14); Ostthermen 203,9 × 115,9 m gegen 204 × 116 m (Q07).
- **Lizenz:** Der Artikel spricht von einer Creative-Commons-Lizenz ohne Version; das Lizenzfeld bei figshare ist leer. Darum liegt nur unsere Messung im Repo, nicht die Karte.

Koordinaten in allen Tabellen: echte Meter um 32,2806 / 35,8972, x = Ost, y = Nord, dazu WGS84. Das Geländeskript des Repos rechnet mit 110.574 m je Breitengrad, also rund 0,3 % anders. Am Südrand der Stadt macht das unter 3 m aus. Q30 zeigt in Abb. 19 dasselbe Raster als „UTM Zone 36“; die Ostwerte sind dort mit 722… statt 772… beschriftet, wohl ein Druckfehler.

## Straßen

| Straße | Länge | Azimut | Weite zwischen den Säulenlinien (Plan) | Literatur |
|---|---|---|---|---|
| Cardo Süd, Ovalplatz bis Südtetrakionion | 171 m | 24° | 10,5 m | Fahrbahn 6,20–7,60 m (Q16-cardo) |
| Cardo Mitte bis Nordtetrapylon | 395 m | 26° | 10,3 m | wie oben |
| Cardo Nord bis Nordtor | 238 m | 25° | 6,4 m | Säulen gut 5 m hoch, ionisch (Q16-norden) |
| Süddecumanus West | 155 m sichtbar | 116° | 6,4 m | Fahrbahn 7 m, rund 620 m lang, Säulen rund 6 m, korinthisch (Q16-cardo) |
| Süddecumanus Ost | 77 m sichtbar | 115° | 6,3 m | wie oben |
| Norddecumanus | 98 m | 115° | 8,7 m | Fahrbahn 9,20 m mit Bordsteinen, Gehwege je 4,25 m (Q18) |

- Quelle der Messung: Q02, Tabelle `strassen.csv` mit Anfangs- und Endpunkten. Gemessen ist die lichte Weite zwischen den Strichen; sie liegt rund 1 bis 2 m unter dem Achsabstand.
- Der Cardo ist im Süden und in der Mitte deutlich weiter als im Norden. Das passt zu der Angabe, dass er im 2. Jh. verbreitert und von ionisch auf korinthisch umgestellt wurde (Q13, Q19). Der Nordteil blieb ionisch (Q16-norden).
- Pflaster: harte Kalksteinplatten, schräg verlegt, Reihen rund 0,50 m breit; Fahrbahn leicht gewölbt. Kanal in der Mitte mit runden Deckeln (0,60 m) etwa alle 14 m, Bordsteine 0,28 m dick mit Löchern zum Anbinden, Spurrillen 1,85 m (Q18).

### Säulenstraßen im Detail (Q18)

- **Cardo südlich des Nordtetrapylons:** im letzten Viertel des 2. Jh. verbreitert und korinthisch. Die alten ionischen Schäfte wurden wiederverwendet und bekamen Sockel, obere Trommeln und Kapitelle dazu. Keine zwei Säulen sind gleich; Basen schwanken bis 14 cm, Kapitelle bis 15 cm. Gehweg im Westen 4 m; neben den Westthermen fehlt der östliche Gehweg.
- **Cardo nördlich davon:** schmal und ionisch geblieben. Aus Abb. 11 gemessen: Säulenabstand 3,1 m, Reihen 8,0 m auseinander, Plinthen 1,0 m.
- **Norddecumanus:** frühestens 165 mit ionischen Säulen aus dem alten Cardo gebaut. Aus Abb. 15 und 16 gemessen (± 0,1 m): Säulenabstand 2,55–2,8 m, Reihen 10,3 m auseinander, Säule vom Gehweg bis Oberkante Kapitell rund 5,8 m, Architrav 0,65 m, Durchmesser rund 0,65 m. Vier Säulen auf der Nordseite (N9–N12) sind korinthisch, zwei davon monolithisch.
- **Südseite des Norddecumanus:** ursprünglich acht Türen, wohl Läden; um 300 noch offen (zugesetzt Anfang 5. Jh.). Nordseite: Mauer aus weichem Kalkstein mit einem einzigen, 3,20 m breiten Eingang.
- Östlich des Nordtetrapylons blieb der Decumanus ungepflastert und ohne Säulen.
- Der Süddecumanus lief über die Südbrücke wahrscheinlich bis zum Südosttor (Q30).
- Abstand der beiden Kreuzungen: 395 m. Eine einheitliche Insulagröße nennt keine gelesene Quelle; die Fernerkundung zeigt im Südwesten Gassen, die dem Hang folgen.
- Das Zeusheiligtum liegt schräg dazu: Tempelachse 55°, also rund 30° gegen den Cardo gedreht. Der Ovalplatz verbindet beide Richtungen. Q21 nennt 10°, was der Messung widerspricht.

## Viertel

- **Westseite:** Tempel, Theater, Markt und die meisten Häuser, Villen und Läden (Q07).
- **Ostseite:** Ostthermen, Quellbezirk und eine vornehme Residenz (Q30); auf der mittleren Terrasse gibt es Bauten erst ab dem 3. oder 4. Jh. (Q30). **Für 300 also dünn bebaut zeigen.** Heute von der modernen Stadt überbaut. Zwei gesicherte Brücken, eine dritte ist möglich (Q30).
- **Nordwesten:** in römischer Zeit wenig bebaut, vor allem Wasserbauten und Steinbrüche (Q04).
- **Süden vor der Mauer:** Hippodrom und Hadriansbogen, dazu Gräber an den Straßen (Q08, Q24).

## Mauer und Tore

- Rund 3.460 m lang, Türme alle 17 bis 20 m (Q13). Eigene Messung: 3.670 m Innenkante, 85,0 ha, 102 Türme oder Torpfeiler. Im Plan fehlen Türme an einigen Strecken im Norden, also ist die Zahl eine Untergrenze.
- Tore laut Plan: Nordtor, Südtor, Südwesttor, zugesetztes Südosttor, Wassertor am Wadi. Q30 führt zusätzlich ein Nordwesttor (Straße nach Pella) und ein nördliches Wassertor. Um 300 führten Straßen nach Abila (Nord), Pella (Nordwest), Kitti (Südwest), Philadelphia (Süd) und wahrscheinlich Mafraq (Südost).
- Dicke und Höhe: keine Zahl gefunden. Im Plan sind die Türme rund 6 bis 8 m breit gezeichnet.
- Die Datierung ist strittig, siehe `widersprueche_luecken.md`.

## Wasser

- Das Wadi Jerash (antik Chrysorrhoas) teilt die Stadt von Nord nach Süd. `wadi.csv` zeigt den heutigen Lauf: rund 577 m am Nordrand, 554 m an der Südbrücke, 532 m unterhalb der Südmauer (Geländemodell).
- Quellen: Ain Karawan am Ostufer in der Stadt (Q02 Nr. 47, Q07), Hauptquellen bei Suf rund 6 km nordwestlich (Q24).
- Aquädukte laut Plan von Nordwesten (Nr. 60) und möglicherweise von Südwesten (Nr. 19). Der auffällige Kanal Nr. 61 ist neuzeitlich und gehört nicht ins Modell.
- Eine Küste oder einen Hafen gibt es nicht.

## Schlucht und antikes Bachbett

- Die Stadt teilt eine bis 75 m breite und 20 m tiefe Felsschlucht mit Stufen (Q30). Sie ist heute durch Schutt und moderne Bauten verdeckt.
- Das Westufer steigt steil an. Im Osten folgen Terrassen: Ostthermen (bis 125 m breit), mittlere Terrasse (bis 500 m breit), darüber mehrere obere Stufen (Q30, Abb. 2).
- Bachbett nach Q30, Abb. 3: 537 m am südlichen Wassertor, 544 m an der Südbrücke, 555 m an der Nordbrücke, 560,5 m am Norddecumanus, 563,5 m an der Qairawan-Brücke, 567 m am nördlichen Wassertor. Gefälle im Mittel 3,3 %; direkt vor der Südmauer fällt ein Wasserfall rund 9 m ab.
- Das Copernicus-Gelände liegt dort 4 bis 11 m zu hoch. **Für das Modell das Tal nach `hoehenpunkte.csv` eintiefen.**
- In römischer Zeit war es feuchter als heute, mit starken Winterfluten (Q30). Der Bach darf also Wasser führen.

## Gelände

| Punkt | Copernicus-Höhe heute |
|---|---|
| Hadriansbogen | 562 m |
| Hippodrom | 563 m |
| Südtor | 568 m |
| Ovalplatz | 569 m |
| Zeustempel | 584 m |
| Südtheater | 588 m |
| Südtetrakionion | 578 m |
| Westpropyläen am Cardo | 588 m |
| Artemishof | 604 m |
| Nordtetrapylon | 581 m |
| Nordtor | 579 m |
| Mauer, tiefster und höchster Punkt | 540 m und 633 m |

- Am Norddecumanus passen Grabung und Geländemodell gut zusammen: Gehweg 580,9–581,4 m (Q18, Abb. 15), Modell 582–583 m. Einige Zahlen in Q18 beginnen mit 380 statt 580, das ist ein Druckfehler.
- Das sind Oberflächenhöhen im 30-m-Raster, keine Grabungshöhen. Bauten, Bäume und moderne Häuser heben sie an. Gerade um das Theater und am Wadi ist der Fehler groß.
- Belegt ist ein Unterschied: Der Artemishof liegt 20 m über dem Cardo (Q31, A), die untere Terrasse rund 14 m (Q31, Abb. 14). Das Geländemodell zeigt nur rund 16 m zwischen Hof und Propyläen. **Für das Modell hat die belegte Differenz Vorrang; der Punkt bleibt zu prüfen.**
- Q20-oval und Q13 setzen das heutige Pflaster des Ovalplatzes ins 4. Jh. oder später. Das ältere Platzniveau ist nicht als Zahl gefunden.
- Über den eingestürzten Gewölben am Nordeingang der Zeusterrasse lagen mehr als 1,20 m Erde (Q05). Das zeigt, dass das heutige Gelände örtlich höher liegt als das antike.
- Die Grabung maß dort lokale Höhen (Gelände +10,65 m, Oberkante der eingestürzten Gewölbe +9,20 m, Q05). Ihr Nullpunkt ist nicht genannt.
- Für die Mauer wurden Felsrücken eingeebnet (Q26).
- Die Karte enthält 5-m- und 10-m-Höhenlinien aus dem Laserscan, aber ohne Zahlen. Mit dem Geländemodell als Anker ließen sie sich beziffern. Das wäre der beste nächste Schritt für ein genaueres Gelände.

## Prüfung von `daten/standort.json`

- Der Nullpunkt 32,2806 / 35,8972 liegt **nicht im antiken Zentrum**, sondern rund 390 m östlich der Mitte des Mauerrings.
- Die Stadt reicht von x = −964 bis 180 und y = −527 bis 480; Hippodrom und Hadriansbogen reichen bis y = −930.
- Die Ausdehnung von ±1.500 m genügt für Stadt und Vorstadt. Birketein, rund 1,5 km nördlich der Stadt, liegt außerhalb.
- **Vorschlag, nicht umgesetzt:** Nullpunkt auf 32,2805 / 35,8931 legen, `extent_m` 1500 beibehalten, `step_m` 15 beibehalten. Danach `tools/new_city.py gerasa` und dieses Skript mit neuem `LAT0`/`LON0` neu laufen lassen. Die WGS84-Werte bleiben gültig.
