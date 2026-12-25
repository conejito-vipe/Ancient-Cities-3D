# Jerusalem: Recherche für das 3D-Modell, Übersicht

Stand: 25.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde, B Fachliteratur, Museum oder antike Quelle, C Wikipedia oder Reiseseite, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt

**Entscheidung des Nutzers (25.12.2026): 66 n. Chr.**, Vorschlag für den genauen Stand: Frühjahr, kurz vor dem Aufstand. Gründe: größte Ausdehnung vor der Zerstörung, alle großen Bauten stehen gleichzeitig, Josephus beschreibt diesen Stand (Q04), und die Häuser der Oberstadt liegen unter dem Brandschutt von 70 (Q10, Q21).

Folge: Von der Dritten Mauer liegen erst die Fundamente, denn sie wurde hastig im Aufstand vollendet (Q04 5.4.2, Q17). Ein Schalter könnte die fertige Mauer von 70 zeigen. Die verworfene Alternative (um 30 n. Chr.) bleibt in `bauwerke.csv` markiert.

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 62 Einträge mit Lage, Maßen, Höhen, Säulen, Bauzeit |
| [`tempel_masse.csv`](tempel_masse.csv) | 37 Einzelmaße des Tempels in Ellen, umgerechnet mit vier Ellenlängen |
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
| Tempelhaus | 100 × 100 × 100 Ellen, 52,5 m bei Ritmeyers Elle | Q05, Q51 | B |
| Dritte Mauer | rund 400 bis 450 m nördlich der heutigen Mauer; Stadtfläche damit 181 ha, Umfang 5,8 km | Q47, Q50; gerechnet | A (Norden), C und D (Rest) |
| Königliche Halle | rund 226 bis 281 × 33 bis 39 m, 162 Säulen, Trommeln 1,0 m dick | Q22, Q74, Q75 | B |
| Robinson-Bogen | 15,2 m breit, Spannweite rund 13 m | Q01 | A |
| Stufenstraße | rund 600 m lang, mindestens 8 m breit | Q19, Q20 | B |
| Türme des Palastes | rund 44, 39 und 24 m hoch | Q04 | B |
| Einwohner | rund 20.000 (Geva), andere bis über 100.000 | Q15 | B, umstritten |
| Auffüllung über dem Fels | im Mittel 11 m, im Stadttal bis 29 m | Q02, Q43 | B |

## Nachrecherche vom 25.12.2026: Was geschlossen ist

- **Dritte Mauer:** Koordinaten der acht ergrabenen Abschnitte (Q47). Die daraus gerechnete Stadtfläche von 181 ha trifft Spiezers 180 ha, der Umfang von 5,8 km liegt nahe an den 33 Stadien des Josephus (rund 6,1 km).
- **Bethesda:** Maße beider Becken und des Damms (Q62, Q63).
- **Gräber im Kidrontal:** Grundmaße, Säulen und Formen (Q65 bis Q68).
- **Oberstadt:** Empfangssaal 11 × 6,5 m, Aufbau des Palasthauses und des Verbrannten Hauses (Q57 bis Q60).
- **Königliche Halle:** Säulendicke und zwei ausgearbeitete Entwürfe (Q74, Q75).
- **Neu:** Ritualbäder und Reinigungsbau am Dreifachtor (Q71, Q72), Wilson-Bogen mit Höhen (Q61), großes Becken bei Siloah mit Höhe (Q69).
- **Berichtigt:** Birket Israil stand um 66 wahrscheinlich noch nicht (Q64).

## Verbleibende Lücken

1. **Lage des Tempelhauses:** nicht ergraben. Ritmeyers Modell (Allerheiligstes über dem Felsen) ist jetzt Grundlage, bleibt aber Annahme.
2. **Zweite Mauer:** kein gesicherter Rest; der Verlauf in `mauern_strassen.csv` ist ein freier Vorschlag.
3. **Vollständige Hausgrundrisse** mit allen Raummaßen (Avigads Bände).
4. **Grundriss der Antonia** und des Herodespalasts.
5. **Höhen** von Trommel und Kegel am Absalom-Grab, Höhe des Secharja-Grabs.
6. **Straßennetz** außerhalb des Stadttals und des Südhügels; einfache Häuser der Unterstadt.

Theater, Hippodrom, Xystos und Hasmonäerpalast sind bis heute nicht gefunden. Das kann keine Recherche schließen.

## Vorschlag für die ersten Modellstufen (nicht umgesetzt)

- Stufe A: Felsgelände aus Warrens Höhenlinien, Tempelberg, Tempel als Volumen, Erste Mauer, Stufenstraße, Häuser als Blöcke.
- Stufe B: Tempel mit Höfen und Hallen, Südmauer mit Toren und Treppe, Robinson- und Wilson-Bogen, Antonia, Palasttürme.
- Stufe C: Oberstadt mit Palasthaus, Teiche, Straßen mit Läden, Innenräume.

Hinweis: Tempelberg und Grabstätten sind heute heilige Orte dreier Religionen. Die Seite sollte den Bau als Rekonstruktion einer vergangenen Zeit kennzeichnen und heutige Ansprüche nicht bewerten.

Fortschritt Jerusalem: Rechercheauftrag rund 90 %, Gesamtprojekt rund 13 % (eigene Schätzung).
