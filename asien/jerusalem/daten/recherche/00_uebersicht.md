# Jerusalem: Recherche für das 3D-Modell, Übersicht

Stand: 25.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde, B Fachliteratur, Museum oder antike Quelle, C Wikipedia oder Reiseseite, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt (Vorschlag, Entscheidung beim Nutzer)

**Empfehlung: Frühjahr 66 n. Chr., kurz vor dem Aufstand.** Gründe:

- Die Stadt hat ihre größte Ausdehnung, bevor sie 70 n. Chr. zerstört wurde.
- Alle großen Bauten stehen gleichzeitig: Tempel, Hallen, Antonia, Palast des Herodes mit drei Türmen.
- Die Stufenstraße ist fertig (jüngste Münze unter dem Pflaster 30/31 n. Chr., Q20), ebenso die auf doppelte Breite gebrachte Brücke am Wilson-Bogen (30 bis 60 n. Chr., Q24).
- Josephus beschreibt genau diesen Stand (Q04).
- Die Häuser der Oberstadt liegen unter Brandschutt aus dem Jahr 70, zeigen also diese letzte Zeit (Q10, Q21).

Folge: Von der Dritten Mauer liegen erst die Fundamente, denn sie wurde hastig im Aufstand vollendet (Q04 5.4.2, Q17). Ein Schalter könnte die fertige Mauer von 70 zeigen.

**Alternative: um 30 n. Chr.** Damit wäre es das Jerusalem zur Zeit des Pontius Pilatus. Es entfallen: die Dritte Mauer ganz, der Palast und das Grab der Helena, die volle Brückenbreite. Die Stufenstraße wäre noch im Bau. Golgota läge außerhalb der Mauer. Die Belege für den Tempel sind dieselben. Beide Stände sind je Bau in `bauwerke.csv` markiert (`steht_um_30`, `steht_um_66`).

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 60 Einträge mit Lage, Maßen, Höhen, Säulen, Bauzeit |
| [`tempel_masse.csv`](tempel_masse.csv) | 37 Einzelmaße des Tempels in Ellen, umgerechnet mit drei Ellenlängen |
| [`hoehenpunkte.csv`](hoehenpunkte.csv) | 186 Höhen des Felsens, verglichen mit dem heutigen Gelände |
| [`mauern_strassen.csv`](mauern_strassen.csv) | Eckpunkte von Stadtmauern und Straßen |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Pläne, Mauern, Tore, Straßen, Gelände, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Innenräume, Häuser, Dichte |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Farben, Texturen, Ausstattung, Pflanzen, Licht, Rekonstruktionen |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | was der Nutzer selbst besorgen müsste |
| [`plan_umrechnen.py`](plan_umrechnen.py), [`plan_abgriffe.json`](plan_abgriffe.json) | erzeugen `hoehenpunkte.csv` und `mauern_strassen.csv` |

## Wichtigster Fund

Der **antike Untergrund lässt sich rekonstruieren**. Charles Warren hat 1884 Höhenlinien des gewachsenen Felsens unter der ganzen Altstadt veröffentlicht, 1:2500 mit Linien alle 10 Fuß. Der [Tafelband](https://archive.org/details/planselevationss00warr) liegt mit 600 dpi frei im Internet Archive. Dazu kommen die Pläne 1:1000 von [Bliss und Dickie 1898](https://archive.org/details/excavationsatjer00blis) mit Südmauer, Türmen und Straßen.

Die Blätter wurden an heutigen Festpunkten ausgerichtet: mittlere Abweichung 3 bis 4 m bei Warren, 4 bis 8 m bei Bliss. Probe: Die Südmauer des Tempelbergs misst in OpenStreetMap 281,3 m, Warren nennt 281,0 m. Der heutige Tempelplatz liegt im Geländemodell bei 738 m, Warren nennt 737,6 m.

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Tempelberg, Seiten | Süd 281, West 488, Ost 466, Nord rund 313 m; rund 14 ha | Q01, Q08, Q06 | A |
| Hof des Tempelbergs | 737,6 m ü. M., heute gleich hoch | Q07, Q01 | A |
| Straße an der Südwestecke | 714,8 bis 716,3 m ü. M., rund 22 m unter dem Hof | Q01 S. 177 f. | A |
| Tempelhaus | 100 × 100 × 100 Ellen, rund 49 m | Q05, Q04 | B |
| Königliche Halle | rund 240 × 33 m, vier Reihen zu 40 Säulen, korinthisch | Q22 | C |
| Robinson-Bogen | 15,2 m breit, Spannweite rund 13 m | Q01 | A |
| Stufenstraße | rund 600 m lang, mindestens 8 m breit | Q19, Q20 | B |
| Türme des Palastes | rund 44, 39 und 24 m hoch | Q04 | B |
| Einwohner | rund 20.000 (Geva), andere bis über 100.000 | Q15 | B, umstritten |
| Auffüllung über dem Fels | im Mittel 11 m, im Stadttal bis 29 m | Q02, Q43 | B |

## Größte Lücken

1. **Lage und Achse des Tempelhauses** auf dem Platz: nicht ergraben, hier Annahme (Allerheiligstes über dem Felsen).
2. **Zweite Mauer**: kein Verlauf. **Dritte Mauer**: zwei Varianten, für die nördliche fehlt ein Plan mit Koordinaten.
3. **Häuser**: Raummaße des Palasthauses und der übrigen Häuser stehen nur in Avigads Grabungsberichten.
4. **Palast des Herodes**: nur Stützmauern und Beschreibung. Theater, Hippodrom, Xystos, Hasmonäerpalast sind nicht gefunden.
5. **Straßennetz** außerhalb der Stufenstraße und zweier Straßen auf dem Zionsberg.
6. **Bethesda, Verbranntes Haus, Gräber im Kidrontal**: Maße fehlen noch.

## Vorschlag für die ersten Modellstufen (nicht umgesetzt)

- Stufe A: Felsgelände aus Warrens Höhenlinien, Tempelberg, Tempel als Volumen, Erste Mauer, Stufenstraße, Häuser als Blöcke.
- Stufe B: Tempel mit Höfen und Hallen, Südmauer mit Toren und Treppe, Robinson- und Wilson-Bogen, Antonia, Palasttürme.
- Stufe C: Oberstadt mit Palasthaus, Teiche, Straßen mit Läden, Innenräume.

Hinweis: Tempelberg und Grabstätten sind heute heilige Orte dreier Religionen. Die Seite sollte den Bau als Rekonstruktion einer vergangenen Zeit kennzeichnen und heutige Ansprüche nicht bewerten.

Fortschritt Jerusalem: Rechercheauftrag rund 80 %, Gesamtprojekt rund 12 % (eigene Schätzung).
