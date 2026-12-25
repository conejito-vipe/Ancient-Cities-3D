# Ur: Recherche für das 3D-Modell, Übersicht

Stand: 25.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde; B Fachliteratur oder am Plan gemessen; C Wikipedia, Presse, OpenStreetMap; D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

Der Auftrag lief als geplante Aufgabe ohne Rückfragen. Entscheidungen, die eigentlich der Nutzer trifft, stehen als Vorschlag da.

## Zeitschnitt

**Vorschlag: um 1800 v. Chr., unter Rīm-Sîn von Larsa** (1822 bis 1763, Q07).

- Nur für diese Zeit gibt es Wohnviertel mit Raumplänen: Woolleys Pläne gelten ausdrücklich für 1820 bis 1763 (Q03 S. 15).
- Die Zikkurat Ur-Nammus steht, von den Larsa-Königen ausgebessert.
- Giparku, Warad-Sîns Bastion, Enki-Tempel und vier Straßenkapellen sind mit Grundriss belegt und gleichzeitig in Benutzung.
- Schule, Kupferhändler, Garküche und Werkstätten sind einzelnen Häusern zugeordnet.

**Alternative: um 2030 v. Chr., Ur III unter Amar-Suena.** So steht es bisher in `city.json`. Dafür sprechen die Hauptstadt des Reiches und die Königsmausoleen. Dagegen: Kein Wohnviertel ist mit Plan veröffentlicht, und viele Bauten sind nur als Fundament bekannt.

**Nicht bauen:** Der Königsfriedhof (um 2600) lag um 1800 unter der Erde. Die Mausoleen waren abgetragen und überbaut. Kassitenfort, Dublalmah in heutiger Form und Nebukadnezars Temenosmauer sind jünger.

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 44 Einträge mit Lage, Maßen, Bodenhöhe, Bauzeit; X01 bis X04 sind andere Epochen |
| [`plan_umrisse.csv`](plan_umrisse.csv) | Ecken von 15 Bauten und Vierteln, 17 Einzelpunkte |
| [`stadtmauer_haefen.csv`](stadtmauer_haefen.csv) | Rampe, Molen, Hafenbecken, Kanalachse |
| [`raeume_masse_plan.csv`](raeume_masse_plan.csv) | 50 Räume mit Maßen und Einrichtung |
| [`strassen.csv`](strassen.csv) | Breiten und Belag |
| [`hoehenpunkte.csv`](hoehenpunkte.csv) | Bodenhöhen der Larsa-Zeit über dem Meer |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Pläne, Einpassung, Wasser, Höhen, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Hofhaus, Haustypen, Läden, Tempel |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Ziegel, Farben, Texturen, Inventar, Pflanzen, Licht, 3D-Modelle |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | was der Nutzer besorgen könnte |
| [`plan_umrechnen.py`](plan_umrechnen.py) | erzeugt die beiden Koordinatentabellen neu |

Die Einpassung nutzt zwei OSM-Umrisse: © OpenStreetMap-Mitwirkende, ODbL 1.0.

## Kerndaten

| Angabe | Wert | Quelle | Konf. |
|---|---|---|---|
| Ummauerte Stadt | rund 1200 × 800 m, Oval | Q04 S. 61 | A |
| Rampe | 17 bis 29 m breit, einst rund 10 m hoch | Q04 S. 62, 65 | A |
| Zikkurat | 62,50 × 43,00 m; Stufen 11,00, 16,70 und rund 19,6 m | Q02 S. 98 bis 117 | A, oberste Stufe C |
| Haupttreppe | 28 m lang, 12 m Anstieg | Q02 S. 116 | A |
| Giparku | rund 80 × 76,50 m | Q03 S. 5, 40 | A |
| Westhafen | rund 105 × 105 m, Einfahrt 9 m | Q04 S. 63 | A |
| Bodenhöhe des Heiligen Bezirks | 13,60 bis 15,10 m, Ebene 4,00 m | Q03 Taf. 117, Q05 | A |
| Häuser | im Mittel 40 bis 75 m², groß 236 m² | Q07, Q11 | B, A |
| Gassen | 1,3 bis 3 m | Q03 Taf. 122, 124 | B |

**Probe:** Woolleys Plan des Heiligen Bezirks passt auf das heutige Satellitenbild mit höchstens 3 m Fehler. Die gemessene Fläche des AH-Viertels (0,73 ha) stimmt mit seinem Text (knapp 7.000 m²) überein.

## Größte Lücken

1. **Der größte Teil der Wohnstadt** ist nicht ausgegraben. Häuser zwischen EM und AH sind Annahme nach deren Muster.
2. **Stadttore und Hauptstraßen** wurden nie gefunden.
3. **Höhen** sind nur bei der Zikkurat gemessen.
4. **Fluss und Kanal:** Lage bekannt, Breite und Wasserstand nicht.
5. **Hammer 2019** (Drohnenplan der ganzen Stadt) ist nicht frei zugänglich.

## Vorschlag für die ersten Stufen (nicht umgesetzt)

- **Stufe A:** Gelände bereinigen, Rampe, Häfen, Fluss und Kanal, Zikkurat, Terrasse, Nanna-Hof, Giparku, E-nun-mah, E-hursag als Grobformen; AH und EM mit den echten Hausgrundrissen.
- **Stufe B:** Zikkurat mit Pfeilern, Wandneigung und Löchern; Warad-Sîns Halbsäulen; Ziegelverband; restliche Stadt als gekennzeichnete Annahme.
- **Stufe C:** Gay Street 3, Hendursag-Kapelle, Schule, Ea-nāṣirs Haus und Giparku begehbar; Menschen, Esel, Boote.

Fortschritt Ur: Rechercheauftrag rund 85 %, Gesamtprojekt rund 9 % (eigene Schätzung).
