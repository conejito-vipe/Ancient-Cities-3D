# Stadtplan und Gelände

## Bester Plan

**Plan von Priene 1:1000**, G. Kummer und W. Wilberg, Beilage zu Q01 (zwei Blätter, im PDF bei archive.org auf den Seiten 556 und 557). Er zeigt Mauer, Straßen, ausgegrabene Bauten, Höhenlinien und Höhenzahlen. Der Plan liegt nicht im Repo; gespeichert sind nur Messwerte.

**Einpassung (eigene Messung, 23.12.2026):**

- Maßstab aus der Länge der Heiligen Halle (116,70 m, Q02): 5,95 Bildpunkte je Meter bei 150 dpi.
- Lage aus OSM (Westtor, Hallen, Tempelsäulen, Q04). Das Osttor fällt dabei auf 0,3 m in Ost-West-Richtung und 3 m in Nord-Süd-Richtung genau. Gesamtfehler rund ±3 m.
- Eine Knickfalte im Scan zwischen Theater- und Athenastraße staucht das Blatt um rund 4 m; dort wurde über das bekannte Insulamaß gestreckt.
- Die Akropolis ist auf dem oberen Blatt gezeichnet. Sie wurde um 6 m nach Westen und 14 m nach Norden an die OSM-Mauer angepasst; Restfehler im Mittel rund 2 m, Lage-Konfidenz C.
- Der Plan selbst hat laut Q03 (S. 184) Abweichungen von mehr als 1 m.

Koordinaten wie im Projekt: x = Ost, y = Nord, Nullpunkt 37.6597, 27.2978.

## Straßenraster

- Sechs Längsstraßen (Ost-West) und fünfzehn bis sechzehn Quergassen (Nord-Süd), nach den Himmelsrichtungen ausgerichtet (Q01 S. 46, A).
- Insula: 47,12 × 35,33 m, Längsseite Nord-Süd (Q03, A). Gemessene Beispiele: 35,40 m, 35,36 m, 47,22 m (Q01 S. 50, A).
- Achsabstand der Gassen auf dem Plan: 38 bis 42 m, je nach Gassenbreite.
- Breiten und Achsen: [`strassen.csv`](strassen.csv). Hauptachse ist die Westtorstraße mit 7,00–7,35 m. Gassen sind meist rund 3,50 m breit.
- Zählung der Gassen nach Q03 von Osten nach Westen: Gasse 9 ist die Mittelgasse durch die Agora, Gasse 12 läuft an der Westfront des Tempels vorbei. Gasse 1 im Osten ist auf dem Plan nicht gezeichnet.
- **Tempel im Raster (Q03, A):** Die Säulenachsen der Ost- und Westseite stehen auf den Außenkanten einer Insula.
- Steile Gassen sind Treppen. Vom Markt zum Athenaheiligtum führen etwa 70 Stufen (Q01 S. 48, A).
- **Pflaster:** unregelmäßige, meist gerillte Marmorplatten. Die Westtorstraße hat Brecciablöcke von etwa 40 × 50 cm. Gehsteige fehlen (Q01 S. 49, A).
- Die Westtorstraße ist unter dem Tempel bis zu 6 m tief in den Fels gehauen (Q03 S. 185, A).

## Viertel

| Viertel | Inhalt |
|---|---|
| Westen (Gasse 16 bis 12) | Wohnhäuser, Heiliges Haus, Kybeleheiligtum |
| Mitte | Agora, Buleuterion, Prytaneion, Heilige Halle, oberes Gymnasion |
| Felsrücken | Athenaheiligtum |
| Norden | Theater, Häuser der Theaterstraße, darüber Demeterheiligtum; oberhalb unbebaut (Q01 S. 51) |
| Osten | Heiligtum der ägyptischen Götter; sonst kaum ausgegraben, nur Straßen bekannt |
| Süden | unteres Gymnasion und Stadion |

Vor Ost- und Westtor liegen Nekropolen; die östliche ist über einen Kilometer lang (Q01 S. 54, A).

## Stadtmauer

Verlauf, Türme und Tore: [`stadtmauer.csv`](stadtmauer.csv) (Punkte in Laufrichtung).

- Länge rund 2.500 m, davon rund 600 m Akropolis (Q01 S. 37, A). Eigene Messung auf dem Plan: 1.800 m + 615 m.
- Dicke 2 m: zwei Quaderschalen, Kern aus Bruchstein und Lehm. Quader rund 0,5 m hoch und rund 1 m lang, bossiert (Q01 S. 40, A).
- Höhe: höchster Rest 8 m, dort noch ohne Wehrgang (Q01 S. 42, A). Mehr als 20 Ellen (rund 8,85 m) nach Philon vermutet. **Richtwert 9 m bis zum Wehrgang (D).**
- Türme: 16 an der Stadt, 10 an der Akropolis (Q01 S. 38). Auf dem Plan habe ich 15 und 13 Turmzeichen erkannt; einzelne sind nur als Umriss gezeichnet.
- Im Süden sägeförmige Versprünge statt Türmen.
- Treppen zum Wehrgang rund 1 m breit (Q01 S. 42, A).
- Zur Akropolis führt von Osten eine Felstreppe mit einem kleinen Heiligtum auf 280 m Höhe (Q01 S. 183, A). Über dem Südabsturz gab es keine Mauer.

| Tor | Durchfahrt | Merkmale |
|---|---|---|
| Westtor | 2,69 m | Bogen, keine Türme, vorgezogenes Mauerstück von 14 m, Wächterhaus |
| Osttor | Lücke | Haupttor, Bogen, zwei Türme, Torhof, Rampe von 200 Schritt, Flankenmauer 70 m |
| Quellentor | 2,40 m | großer Turm, Bildnische mit Inschrift, Quelle davor |

2009 wurden auf der Ostseite der Teloneia zwei weitere Pforten gefunden (Q10 S. 64, A); ihre Lage ist nicht angegeben.

## Höhen

[`hoehenpunkte.csv`](hoehenpunkte.csv) enthält 65 Höhenzahlen des Plans von 1904, bezogen auf den damaligen Meeresspiegel (Konfidenz A, bei undeutlicher Ziffer B).

- **Gegenprobe:** Stylobat des Tempels 96,75 m (Q01). Q03 nennt für die Fundamentoberkante 95,67 m; mit drei Stufen (1,07 m) ergibt das 96,74 m.
- **Vergleich mit Copernicus:** Im Mittel liegt Copernicus 0,7 m höher, Streuung 2,9 m, Extreme −4,9 und +8,5 m. Die größten Fehler liegen an der Theaterstraße (5 bis 8,5 m zu hoch).
- **Empfehlung:** Innerhalb der Mauer das Gelände aus den Höhenpunkten und Terrassen aufbauen, nicht aus Copernicus. Außerhalb genügt Copernicus.

| Stufe | Höhe |
|---|---|
| Stadion | 31,2 m |
| Unteres Gymnasion | 36,3 m |
| Agora | rund 80 m; Heilige Halle 82,4 m |
| Oberes Gymnasion, Skene des Theaters | rund 88–92 m |
| Athenaheiligtum | 96–97 m |
| Demeterheiligtum | rund 130 m |
| Felskante der Akropolis, Mauer | rund 350–380 m |

Stützmauern: Athenaterrasse bis 10,5 m (Q03). Felsabarbeitung hinter dem unteren Gymnasion rund 10 m (Q01 S. 265).

## Küste, Fluss und Ebene

| Zeit | Zustand unter der Stadt | Quelle | Konfidenz |
|---|---|---|---|
| Mitte 4. Jh. v. Chr. | Ostbucht schon Süßwassersee; Westbucht Lagune, mehrere Meter tief, möglicher Hafen | Q15 S. 54 | B |
| 90er Jahre v. Chr. | Delta hat Priene vom offenen Meer abgeschnitten; Streit mit Milet um die Einfahrt | Q17 | B |
| Strabon (um Christi Geburt) | Priene 40 Stadien vom Meer (rund 7 km, Umrechnung D) | Q01 S. 16 | A |
| bis Beginn der Kaiserzeit | Westbucht weiter Lagune, Süßwasser erst ab 3. Jh. n. Chr. | Q15 S. 54 | B |
| 1. Jh. n. Chr. und später | Priene verliert den Hafencharakter | Q09 S. 9 | A |

- **Für beide Zeitschnitte (D):** im Westen flache Lagune mit Schilf, im Osten Süßwassersee oder Sumpf, dahinter Schwemmland mit Altarmen.
- Heutige Höhe der Ebene am Stadtfuß: 4 bis 6 m (Q01 S. 16 und 57, A; die „6“ ist im Scan undeutlich). Der antike Boden lag tiefer; ein Wert für Priene fehlt.
- Der Hafen Naulochos wird von Q01 (S. 16) westlich bei Akbogaz vermutet, nicht am Stadtfuß. Q15 sieht die Westbucht als möglichen Hafen. Offen.
- Der Mäander floss einst dicht am Stadthügel (heutiger Altarm „Eski Mendere“, Q01 S. 8, A). Wann er sich verlagerte, ist nicht überliefert.

## Wasserversorgung

Leitung vom Mykale-Gebirge, rund 2.000 m lang, Tonrohr 25 cm. Eintritt in die Mauer auf 158 m, drei Klärbecken auf 145 m. Tonrohre in fast allen Straßen, üblich 10–13 cm weit. Abwasserkanäle rund 60 × 60 cm, teils gedeckt (Q01 S. 69–75, A).

## Prüfung von `standort.json`

- Nullpunkt 37.6597, 27.2978 liegt am Bühnenhaus des Theaters und damit mitten in der Unterstadt. **Passt.**
- Die Mauer reicht (einschließlich Akropolis) von x −463 bis +316 m und y −334 bis +585 m. Die Ausdehnung von ±1.500 m genügt.
- **Vorschlag (nicht umgesetzt):** nichts ändern. Nur falls die Küstenlandschaft im Westen gezeigt werden soll, `extent_m` auf 3.000 erhöhen. Der Rasterabstand von 15 m ist feiner als die Quelle (30 m) und bringt keine zusätzliche Genauigkeit.
