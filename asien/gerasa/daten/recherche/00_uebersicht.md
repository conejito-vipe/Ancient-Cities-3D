# Gerasa: Recherche für das 3D-Modell, Übersicht

Stand: 24.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungsbericht, Behörde oder Messung im Fachplan; B Fachliteratur, Dissertation oder rekonstruierte Teile des Plans; C Wikipedia, Kultur- und Reiseseiten; D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt

**Vorschlag: um 300 n. Chr.** Das ist eine Annahme dieser Recherche; der Nutzer konnte nicht gefragt werden.

| | um 215 n. Chr. (Alternative) | um 300 n. Chr. (Vorschlag) |
|---|---|---|
| Große Bauten des 2. Jh. | stehen | stehen |
| Südliches Tetrakionion mit Rundplatz | fehlt | neu, 293–305 (Q16-cardo) |
| Nordtheater | kleine Fassung, rund 800 Plätze | erweitert, rund 1.600 Plätze (Q10) |
| Stadtmauer | nur bei früher Datierung vorhanden | bei früher Datierung sicher, bei später gerade entstanden (Q04) |
| Kirchen | keine | keine; die Artemis-Anlage ist noch heidnisch |

- Der Grund: Um 300 sind fast alle gut vermessenen römischen Bauten gleichzeitig zu sehen, und der Streit um die Mauer stört kaum.
- Nicht geprüft ist, ob Hippodrom und Nordforum um 300 noch voll genutzt wurden.
- Eine zweite Alternative ist das 8. Jh. vor dem Erdbeben von 749. Dafür gibt es die meisten ergrabenen Häuser, Kirchen und die Moschee, aber viele römische Bauten waren umgebaut oder beraubt.

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 34 Einträge mit Lage, Achse, Maßen, Säulen, Dach, Bauzeit und Zustand um 300 und um 215 |
| [`bauwerke_plan.csv`](bauwerke_plan.csv) | 25 Messungen aus dem offenen Stadtplan |
| [`raeume_masse_plan.csv`](raeume_masse_plan.csv) | 152 Räume: Hippodromkammern, Macellum, Ostthermen, Läden |
| [`strassen.csv`](strassen.csv) | Achsen und Weiten der drei Säulenstraßen |
| [`stadtmauer.csv`](stadtmauer.csv) | Mauerverlauf (62 Punkte) und 102 Türme oder Torpfeiler |
| [`wadi.csv`](wadi.csv) | heutiger Lauf des Wadi Jerash in 36 Punkten |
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

## Wichtigste Lücken

1. Säulenhöhen und -durchmesser am Ovalplatz und an den Straßen; für den Cardo gibt es nur „gut 5 m“ im Nordteil.
2. Gesamthöhen und Dächer der meisten Bauten.
3. Römische Wohnhäuser: kein Grundriss mit Maßen gefunden.
4. Antike Bodenhöhen als Zahlen, vor allem im Osten unter der modernen Stadt.
5. Das Standardwerk (Kraeling 1938) war nicht frei lesbar.

## Vorschlag für die Modellstufen (nicht umgesetzt)

- **Stufe A:** Gelände, Mauer, Wadi, Straßenachsen und Bauten als Volumen aus `bauwerke_plan.csv`.
- **Stufe B:** Zeusheiligtum, Ovalplatz, Cardo, Artemisheiligtum, Theater und Hadriansbogen im Detail.
- **Stufe C:** Macellum, Ostthermen, Hippodromkammern innen; Wohnviertel als gekennzeichnete Annahme.

Fortschritt Gerasa: Alle zehn Punkte des Rechercheauftrags sind bearbeitet, Lücken sind benannt. Rechercheauftrag 80 %, Gesamtprojekt rund 12 % (beides eigene Schätzung). Es fehlen vor allem Kraeling 1938 und die gesperrten Fachartikel.
