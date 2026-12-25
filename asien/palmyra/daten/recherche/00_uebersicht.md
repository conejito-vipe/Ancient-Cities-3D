# Palmyra: Recherche für das 3D-Modell, Übersicht

Stand: 25.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation, Vermessung oder Behörde, B Fachliteratur, Museum oder ältere Bauaufnahme, C Wikipedia oder Reiseseite, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

Der Auftrag lief als geplante Aufgabe ohne Rückfragen. Entscheidungen, die eigentlich der Nutzer trifft, stehen als Vorschlag da.

## Zeitschnitt

**Vorschlag: um 270 n. Chr., unter Zenobia, vor dem Fall der Stadt im Sommer 272** (Datum: Q13).

- Alle großen Bauten außer dem Lager stehen: Bel, Baalschamin, Nabu, Allat, Agora, Theater, Säulenstraße mit Bogentor.
- Es ist der letzte Stand vor Eroberung und Plünderung von 272/273 (Q13).
- Häuser, Gräber, Ausstattung und Kleidung sind für das 2. und 3. Jh. am besten belegt.
- Die Geschichte ist bekannt und passt zum Text der Seite.

**Folgen für das Modell:** Um 270 gibt es **keine Stadtmauer** und **kein Diokletianslager**. Das französische Kulturministerium schreibt, die Stadt habe 272 keine Wälle gehabt; Juchniewicz datiert die Mauer auf 272/273 (Q13, Q29). Denker setzt den Mauerring dagegen unter Zenobia an (Q10). Der Große Tetrapylon ist fraglich, denn manche datieren ihn ans Ende des 3. Jh. (Q11).

**Alternative: um 300 n. Chr.** mit Mauer, Lager, Tetrapylon und umgebauten Thermen. Das entspricht am ehesten den Ruinen, die Reisende kennen. Ein Schalter „nach 273“ könnte beide Zustände zeigen; die Daten für beide liegen vor.

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 44 Bauten mit Lage, Maßen, Säulen, Bauzeit, Zustand um 270 |
| [`plan_umrisse.csv`](plan_umrisse.csv) | gemessene Ecken von 12 Umrissen |
| [`mauern_strassen.csv`](mauern_strassen.csv) | Säulenstraßen, 13 Querstraßen, Wadi, späte Mauer |
| [`graeber.csv`](graeber.csv) | 129 Gräber mit Lage, Größe, Ausrichtung |
| [`wood_masse.csv`](wood_masse.csv) | Einzelmaße aus Woods Tafeln von 1753, umgerechnet |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Plan, Straßen, Mauern, Wasser, Gelände, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Innenräume, Häuser, Dichte |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Farben, Texturen, Ausstattung, Pflanzen, Licht, 3D-Modelle |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | was der Nutzer selbst besorgen müsste |
| [`plan_messen.py`](plan_messen.py) | misst die Umrisse und Gräber aus dem Plan nach |

## Wichtigster Fund

Die Übersichtskarte der **Topographia Palmyrena** (Schnädelbach 2010) liegt als Vektorzeichnung mit UTM-Gitter offen auf dem [Server der TU München](https://www.asg.ed.tum.de/fileadmin/w00cip/gds/content_images/forschung/projekte/palmyra/TopographiaPalmyra.pdf). Damit lassen sich Lage und Grundriss fast aller Bauten auf etwa 2 m messen, samt Querstraßen, Säulenreihen und Gräbern. Der Plan ist geschützt und liegt nicht im Repo.

Dazu kommen die gemeinfreien Maßtafeln von [Robert Wood, 1753](https://archive.org/details/ruinsPalmyraoth00Wood). Sie zeigen Bel-Tempel, Bogentor, Baalschamin-Tempel und Grab 86 aufrecht. Die Tempel sind heute gesprengt, vom Bogentor stehen nur noch die seitlichen Pfeiler (Q09).

**Probe:** Beide Quellen stimmen unabhängig überein. Der Tetrapylon misst im Plan 19,7 m, bei Wood 19,4 m. Das Grab 86 misst 17,9 × 14,3 m, bei Wood 18,1 × 14,4 m. Die Fahrbahn im Osten ergibt 23,7 m Achsabstand der Säulen; die Literatur nennt 22,7 m lichte Weite.

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Säulenstraße | rund 1200 m lang, zwei Knicke; Fahrbahn 11,7 m (West), 10 bis 14 m (Mitte), 22,7 m (Ost) | Q14, Q01 | A (gemessen) |
| Säulen der Straße | rund 9,5 m hoch, 1 m dick, Joch 3,3 m | Q17, Q04, Q01 | C (Höhe), A (Joch) |
| Bel-Hof | rund 202 bis 207 m je Seite | Q01 | A |
| Bel-Tempel | Stylobat 55 × 30 m, 8 × 15 Säulen, 15,81 m hoch | Q08 | B |
| Querstraßen im Norden | 4 bis 5,5 m breit, Blöcke meist rund 25 m | Q01, Q25 | A |
| Haus N | rund 1500 m², Säulen 0,50 m dick, Architrav-Oberkante 5,67 m | Q25 | A |
| Stadtfläche | 120 bis 140 ha; innerhalb der späten Mauer 117 ha | Q31; gerechnet | B |
| Einwohner | rund 11.000 bis 200.000, je nach Rechenweg | Q31 | B, umstritten |

## Größte Lücken

1. **Höhen** von Nabu-Tempel, Theater-Bühnenwand, Agora-Säulen und Thermen. Sie stehen in gedruckten Bänden.
2. **Farben** an Bauten: belegt sind nur Decken und Gräber, keine Außenfarben.
3. **Tetrapylon:** Datum und Höhe widersprechen sich (15,1 oder 16,4 m).
4. **Viertel südlich des Wadis:** Mauern nur im Plan, ohne Beschreibung.
5. **Antike Bodenhöhen:** einzelne Punkte, keine Karte.
6. **Dächer** der Straßenhallen und der Agora.

## Vorschlag für die ersten Stufen (nicht umgesetzt)

- Stufe A: Gelände auf 4 × 4 km, Säulenstraße, Bel-Hof mit Tempel, Tetrapylon, Bogentor, Agora, Theater und Blöcke im Raster.
- Stufe B: Baalschamin, Nabu, Allat, Thermen, Grab 86, Grabtürme, Oase und Wadi.
- Stufe C: Innenräume von Bel, Haus N, Grab 86 und einem Grabturm; Läden; Menschen in palmyrenischer Tracht.

Hinweis: Der IS hat 2015 bis 2017 mehrere dieser Bauten zerstört. Das Bogentor wird zurzeit nicht weiter aufgebaut (Q37). Die Seite sollte Rekonstruktion und heutigen Zustand klar trennen.

Fortschritt Palmyra: Rechercheauftrag rund 80 %, Gesamtprojekt rund 11 % (eigene Schätzung).
