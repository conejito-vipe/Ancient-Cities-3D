# Pergamon: Recherche für das 3D-Modell, Übersicht

Stand: 24.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde, B Fachliteratur oder Museum, C Wikipedia oder Reiseseite, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt (Vorschlag, Entscheidung beim Nutzer)

**Empfehlung: um 170 n. Chr.** Gründe:

- Die Karte des Deutschen Archäologischen Instituts (DAI, Q01) zeigt überwiegend die Stadt der Kaiserzeit: Trajaneum, Rote Halle, Amphitheater, römisches Theater, Stadion, Thermen und das ausgebaute Asklepieion.
- Die hellenistischen Hauptwerke stehen noch: Großer Altar, Athenatempel mit Hallen, Theater, Gymnasion, Demeterheiligtum. Es ist also fast alles in einem Bild zu sehen.
- Die „Gotenmauer“ (nicht vor dem 3. Jh. n. Chr., Q11 § 13) steht noch nicht. Die Untere Agora ist um die Mitte des 2. Jh. renoviert (Q14).

**Alternative: um 150 v. Chr.**, Residenz der Attaliden, frisch gebauter Altar, bewohnte Paläste, intakte Eumenische Mauer. Das entspricht der Arbeitsannahme in `city.json` (281–133 v. Chr.). Nachteile: Unterstadt und Asklepieion wären fast leer; der Osthang war wohl erst im 1. Jh. v. Chr. dicht bebaut (Q07 S. 105, Q08 S. 113); viele kartierte Grundrisse sind römisch überbaut.

Beide Stände sind je Bau in `bauwerke.csv` markiert (Spalten `um_170`, `um_150_v`; „Annahme“ heißt: Datierung nicht belegt).

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 78 Einträge (Bauten und Teilbauten) mit Koordinaten, Achse, Maßen aus Plan und Literatur, Säulen, Dach, Bauzeit |
| [`orte_dai.csv`](orte_dai.csv) | alle 176 Beschriftungen der DAI-Karte mit Koordinaten und Links zu Arachne und Gazetteer |
| [`strassen.csv`](strassen.csv) | 27 Straßenstücke mit Richtung und gemessener Breite |
| [`stadtmauer.csv`](stadtmauer.csv) | Verlauf der Eumenischen Mauer, 55 Punkte |
| [`raeume_masse.csv`](raeume_masse.csv) | Raummaße zu 24 Bauten |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Stadtplan, Mauer, Tore, Wasser, Gelände, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Innenräume, Haustypen, Dichte |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Farben, Texturen, Statuen, Wasser, Pflanzen, Licht, Rekonstruktionen |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer selbst laden müsste |
| [`dai_karte_auslesen.py`](dai_karte_auslesen.py) | rechnet die DAI-Vektordaten in die Projektkoordinaten um |

## Wichtigster Fund

Das DAI hat 2025 die **archäologische Karte von Pergamon als Vektordaten** veröffentlicht ([Pergamon Digital Map 2](https://doi.org/10.34780/fkop9jry), CC BY 4.0). Sie enthält über 31.000 Linien: Mauern, Säulen, Straßen, Kanäle, Zisternen, Fels, dazu Höhenlinien mit bis zu 1 m Abstand. Damit lassen sich die Grundrisse direkt übernehmen statt nachzuzeichnen. Die Vektordaten selbst liegen nicht im Repo, nur Messwerte. Grund: Der DAI-Blog verlangt für Veröffentlichungen eine Genehmigung, der Datensatz nennt CC BY 4.0 (siehe `widersprueche_luecken.md`).

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Höchster Punkt des Burgbergs | rund 335 m ü. M. | Q14 | C |
| Ummauerte Fläche unter Eumenes II. | rund 90 ha, Mauer rund 4 km | Q15 | C |
| Mauerstärke, Türme (Osten) | 2,6 bis 2,8 m; Türme rund 8,5 bis 9,8 m im Quadrat | Q01, gemessen | A |
| Straßen am Osthang | bis 4,5 m (Q05); im Plan 3,3 bis 4,4 m | Q05 S. 91, Q01 | A |
| Straßen am Westhang | 1,60 bis 3,40 m | Q06 S. 121 | A |
| Wohnblöcke | rund 35 × 45 m, stark schwankend | Q14 | C |
| Einwohner, Mitte 2. Jh. n. Chr. | rund 200.000 | Q14 | C, umstritten |

## Größte Lücken

1. **Gesamthöhen** fast aller Bauten. Gut belegt sind Athenatempel (bis Gesims), Trajaneum (Säulen), Palästra des Gymnasions.
2. **Großer Altar:** Säulenzahl und -höhe fehlen; die Fachaufsätze von Hoepfner sind frei lizenziert, aber der Server verlangt eine Browserprüfung.
3. **Asklepieion:** Säulenordnung und Höhen der Hallen.
4. **Wohnbebauung der Unterstadt:** nur Bruchstücke ausgegraben, Straßennetz weitgehend unbekannt.
5. **Stadtmauer:** Höhe unbekannt; ihr Zustand um 170 n. Chr. ist offen.

## Vorschlag für die ersten Modellstufen (nicht umgesetzt)

- Stufe A: Gelände mit den 10-m-Höhenlinien der DAI-Karte verfeinern, Terrassen, Straßen, Mauer, Großbauten als Volumen.
- Stufe B: Trajaneum, Athenaheiligtum, Altar, Theater, Gymnasion, Rote Halle im Detail.
- Stufe C: Asklepieion mit Heiliger Straße, Attalos-Haus und Bau Z mit Innenräumen.

Fortschritt Pergamon: Rechercheauftrag bearbeitet, Lücken benannt (rund 90 %, der Rest hängt an den offenen Downloads); Gesamtprojekt rund 15 % (eigene Schätzung).
