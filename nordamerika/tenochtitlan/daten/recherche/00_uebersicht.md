# Tenochtitlan: Recherche für das 3D-Modell, Übersicht

Stand: 24.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde, B Fachliteratur oder Museum, C Wikipedia, OpenStreetMap oder nur als Zusammenfassung gelesen, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt (Vorschlag, Entscheidung beim Nutzer)

**Empfehlung: November 1519**, Ankunft der Spanier, Phase VII des Templo Mayor (1502 bis 1520). Gründe:

- Größte Ausdehnung der Stadt, beide Paläste und alle großen Tempel in Betrieb.
- Augenzeugenberichte (Cortés, Díaz del Castillo) beschreiben genau diesen Zustand.
- Maße der letzten Phase sind für Templo Mayor, Ehécatl-Tempel, Ballspielplatz, Tzompantli und Tezcatlipoca veröffentlicht.
- Vergleichsbilder von Thomas Kole (1518) sind unter CC BY 4.0 nutzbar.

Nachteil: Von der letzten Phase stehen fast nur Plattformen. Aufbauten sind Rekonstruktion.

**Alternative: um 1480** (Phase IVb, Axayácatl). Hier sind Coyolxauhqui, Schlangen, Cuauhxicalco und die Räume der Casa de las Águilas erhalten. Dafür fehlen der Palast des Moctezuma, die Roten Tempel und jeder Augenzeugenbericht.

Beide Stände sind in `bauwerke.csv` markiert (Spalten `um_1519`, `um_1480`).

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 30 Einträge mit Koordinaten, Maßen, Höhen, Treppen, Bauzeit |
| [`raeume_masse.csv`](raeume_masse.csv) | 23 Raum- und Hausmaße |
| [`strassen.csv`](strassen.csv) | 16 Dämme, Straßen, Kanäle und Bezugslinien |
| [`tlatelolco_ruinen.csv`](tlatelolco_ruinen.csv) | 31 Ruinenumrisse in Tlatelolco (© OpenStreetMap-Mitwirkende, ODbL) |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Ausdehnung, Bezirk, Dämme, See, Höhen, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Innenräume, Haustypen, Dichte |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Farben, Skulpturen, Pflanzen, Licht, Rekonstruktionen |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien zum Selbstladen |

## Kerndaten für 1519

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Heiliger Bezirk | 340 × 360 m | Q02 S. 44 | A |
| Templo Mayor | rund 82 × 80 m, 45 m hoch, zwei Kapellen, Front nach Westen | Q15, Q22 | A |
| Achse der Tempel | rund 95,6° | Q11 | B |
| Pyramide des Tezcatlipoca | 44 × 28 m, rund 30 m hoch, 80 Stufen | Q03 S. 28 | A |
| Ehécatl-Tempel | 34 m breit, Rundbau 18 m, Front nach Osten | Q13 | A |
| Ballspielplatz | rund 50 × 34 m | Q12 | A |
| Huei Tzompantli | 36 bis 40 × 12 bis 14 m, geschätzt | Q14 | A |
| Damm nach Tlacopan | 13,50 m breit | Q19 S. 56 | A |
| Stadtfläche | 13,5 km² mit Tlatelolco | Q15 | A |
| Einwohner | rund 200.000 | Q03 S. 23 | A (Schätzung) |

## Wichtigste Funde

1. Der verbreitete Wert für den Bezirk (460 × 430 m) ist überholt. Die Grabung rechnet heute mit 340 × 360 m.
2. Der Grabungsplan von 2017 ließ sich auf Koordinaten einpassen. Damit liegen die Bauten rund um den Templo Mayor auf wenige Meter genau.
3. Das heutige Höhenmodell taugt nicht als Boden. Nötig ist ein eigenes, ebenes Gelände mit See.

## Größte Lücken

1. Uferlinie, Kanalnetz und Straßenbreiten.
2. Wohnhäuser: kein maßstäblicher Grundriss.
3. Paläste: kein Grundriss.
4. Höhen fast aller Bauten und die Kapellen der letzten Phase.
5. Seespiegel und Bodenhöhen um 1519.

## Vorschlag für die ersten Modellstufen (nicht umgesetzt)

- Stufe A: See, Insel, Dämme, Bezirk als Volumen, Tlatelolco, Berge am Horizont.
- Stufe B: Templo Mayor, Casa de las Águilas, Rote Tempel, Tezcatlipoca, Ehécatl, Ballspielplatz, Tzompantli mit Farben.
- Stufe C: Wohnviertel mit Chinampas und Kanälen als Typ, Paläste als Annahme.

Fortschritt: Rechercheauftrag rund 80 % (eigene Schätzung); der Rest hängt vor allem an Calnek, González Aparicio und dem Laserscan. Gesamtprojekt rund 10 %.
