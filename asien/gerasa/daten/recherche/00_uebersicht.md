# Gerasa: Recherche für das 3D-Modell, Übersicht

Stand: 24.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungsbericht, Behörde oder Messung im Fachplan; B Fachliteratur, Dissertation oder rekonstruierte Teile des Plans; C Wikipedia, Kultur- und Reiseseiten; D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt

**Entschieden (Nutzer, 24.12.2026): um 300 n. Chr.**

| | um 215 n. Chr. (Alternative) | um 300 n. Chr. (gewählt) |
|---|---|---|
| Große Bauten des 2. Jh. | stehen | stehen |
| Südliches Tetrakionion mit Rundplatz | fehlt | neu, 293–305 (Q16-cardo) |
| Nordtheater | kleine Fassung, rund 800 Plätze | erweitert, rund 1.600 Plätze (Q10) |
| Stadtmauer | nur bei früher Datierung vorhanden | bei früher Datierung sicher, bei später gerade entstanden (Q04) |
| Kirchen | keine | keine; die Artemis-Anlage ist noch heidnisch |

- Der Grund: Um 300 sind fast alle gut vermessenen römischen Bauten gleichzeitig zu sehen, und der Streit um die Mauer stört kaum.
- Q30 zeigt den Straßenplan genau für „300 CE“ (Abb. 19), mit Toren, Brücken und Landstraßen.
- Der Artemiskult endete erst im späten 4. Jh.; um 300 ist das Heiligtum in Betrieb und noch mit Marmor verkleidet (Q31).
- Nicht geprüft ist, ob Hippodrom und Nordforum um 300 noch voll genutzt wurden.
- Eine zweite Alternative ist das 8. Jh. vor dem Erdbeben von 749. Dafür gibt es die meisten ergrabenen Häuser, Kirchen und die Moschee, aber viele römische Bauten waren umgebaut oder beraubt.

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 39 Einträge mit Lage, Achse, Maßen, Säulen, Dach, Bauzeit und Zustand um 300 und um 215 |
| [`bauwerke_plan.csv`](bauwerke_plan.csv) | 25 Messungen aus dem offenen Stadtplan |
| [`raeume_masse_plan.csv`](raeume_masse_plan.csv) | 152 Räume: Hippodromkammern, Macellum, Ostthermen, Läden |
| [`strassen.csv`](strassen.csv) | Achsen und Weiten der drei Säulenstraßen |
| [`stadtmauer.csv`](stadtmauer.csv) | Mauerverlauf (62 Punkte) und 102 Türme oder Torpfeiler |
| [`wadi.csv`](wadi.csv) | heutiger Lauf des Wadi Jerash in 36 Punkten |
| [`hoehenpunkte.csv`](hoehenpunkte.csv) | 11 Höhen in m ü. M.: Pflaster, Brücken, Bachbett, mit Vergleich zum Copernicus-Gelände |
| [`karte_auslesen.py`](karte_auslesen.py) | erzeugt die fünf Messtabellen neu |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Plan, Straßen, Mauer, Höhen, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Innenräume und Wohnbebauung |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Farben, Texturen, Statuen, Pflanzen, Licht, 3D-Modelle |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer selbst laden müsste |

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Fläche in der Mauer | rund 84 ha; eigene Messung 85,0 ha | Q24, Q02 | B |
| Mauerlänge | rund 3.460 m; eigene Messung 3.670 m mit allen Vorsprüngen | Q13, Q02 | B |
| Cardo | rund 800 m; eigene Messung 804 m vom Ovalplatz bis zum Nordtor | Q16-cardo, Q02 | A |
| Richtung des Rasters | Cardo rund 25° östlich von Nord, Querstraßen rund 115° | Q02, eigene Messung | A |
| Artemishof | 161 × 121 m | Q07 | A |
| Große Ostthermen | 204 × 116 m | Q07 | A |
| Hippodrom | 264,5 × 78,6 m im Plan | Q02 | A |
| Höhen heute | Südtor rund 568 m, Artemishof rund 604 m, Wadi an der Südbrücke rund 554 m | Copernicus-Gelände (Q28) | A für heute |
| Bachbett in der Schlucht | 537 m am Südrand, 544 m an der Südbrücke, 555 m an der Nordbrücke, 567 m am Nordrand | Q30 | B |
| Norddecumanus | Gehweg 580,9 bis 581,4 m; Gesamtbreite knapp 20 m | Q18 | A |

## Wichtigste Lücken

1. Säulenmaße am Ovalplatz und am verbreiterten Cardo. Für die ionischen Säulen im Norden liegen jetzt Maße vor.
2. Gesamthöhen und Dächer der meisten Bauten.
3. Römische Wohnhäuser: kein Grundriss mit Maßen gefunden.
4. Antike Bodenhöhen außerhalb der Schlucht und des Norddecumanus.
5. Das Standardwerk (Kraeling 1938) war nicht frei lesbar.

## Vorschlag für die Modellstufen (nicht umgesetzt)

- **Stufe A:** Gelände, Mauer, Wadi, Straßenachsen und Bauten als Volumen aus `bauwerke_plan.csv`.
- **Stufe B:** Zeusheiligtum, Ovalplatz, Cardo, Artemisheiligtum, Theater und Hadriansbogen im Detail.
- **Stufe C:** Macellum, Ostthermen, Hippodromkammern innen; Wohnviertel als gekennzeichnete Annahme.

Fortschritt Gerasa: Alle zehn Punkte des Rechercheauftrags sind bearbeitet, Lücken sind benannt. Rechercheauftrag 90 %, Gesamtprojekt rund 13 % (beides eigene Schätzung). Es fehlt vor allem Kraeling 1938.
