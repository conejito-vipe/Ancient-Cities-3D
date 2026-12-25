# Mohenjo-Daro: Recherche für das 3D-Modell, Übersicht

Stand: 25.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde; B Fachliteratur oder am Plan gemessen; C Presse, Wikipedia, automatischer Auszug oder Hypothese; D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

Der Auftrag lief als geplante Aufgabe ohne Rückfragen. Entscheidungen, die eigentlich der Nutzer trifft, stehen als Vorschlag da.

## Zeitschnitt

**Vorschlag: um 2300 v. Chr.** Das entspricht grob den Phasen „Intermediate II“ und „Intermediate I“ der Ausgräber.

- Das Große Bad entstand nach Jansen um 2300 v. Chr. (Q08 S. 63).
- Mackay hält Intermediate II für die Blütezeit (Q04). Für Intermediate III, II und I gibt es vom Viertel DK-G Süd je einen eigenen Plan (Q05 Pl. XVI bis XVIII).
- Pfeilerhalle, Haus VIII, Haus V in HR-B und Haus I in VS gehören ebenfalls zu „Intermediate“ (Q01).
- Mauerwerk und Hausgrößen sind besser als in der Spätzeit.

Die Zuordnung der Phasen zu Jahreszahlen ist unsicher: Jansen hält Mackays Schichtenfolge für nicht belastbar (Q08 S. 67 f.). Das Modell sollte deshalb „um 2300 v. Chr.“ sagen, nicht genauer.

**Alternative: um 2000 v. Chr. (Late).** Der Nordteil von DK-G und das „College“ sind vor allem in diesem Zustand bekannt. Dagegen spricht: Das Große Bad ist umgebaut, in der Stadt stehen Töpferöfen, viele Häuser sind geteilt.

**Nicht bauen:** die Stupa mit Kloster auf der Zitadelle. Sie ist nach den Münzen etwa 2000 Jahre jünger (Q01 S. 122 bis 129). An ihrer Stelle standen harappische Gebäude auf einer Lehmziegelplattform, deren Grundriss niemand kennt.

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 40 Einträge mit Lage, Maßen, Bodenhöhe und Bauzeit; X01 ist eine andere Epoche |
| [`haeuser.csv`](haeuser.csv) | 199 Häuser und Blöcke aus HR, VS, DK, L und SD |
| [`raeume_masse.csv`](raeume_masse.csv) | 457 Räume, Höfe, Brunnen und Treppen mit Maßen |
| [`strassen.csv`](strassen.csv) | 61 Einträge zu Straßen und Gassen: Breite, Belag, Kanal |
| [`hoehenpunkte.csv`](hoehenpunkte.csv) | 89 Bodenhöhen über dem Meer, nach Phasen |
| [`plan_umrisse.csv`](plan_umrisse.csv) | Eckpunkte von Bauten, Hügeln und Straßenachsen in WGS84 und lokalen Metern |
| [`plan_einpassung.csv`](plan_einpassung.csv) | Umrechnung von sieben Grabungsplänen in Koordinaten |
| [`fakten_aachen_ismeo.csv`](fakten_aachen_ismeo.csv) | 120 Angaben aus der Neuvermessung 1979 bis 1987 |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Pläne, Straßennetz, Mauer, Fluss, Höhen, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Großes Bad, Pfeilerhalle, Haustypen |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Ziegel, Farben, Texturen, Fundorte, Pflanzen, Licht, 3D-Modelle |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | was der Nutzer besorgen könnte |
| [`plan_umrechnen.py`](plan_umrechnen.py) | erzeugt die beiden Plan-Tabellen neu |

## Kerndaten

| Angabe | Wert | Quelle | Konf. |
|---|---|---|---|
| Sichtbare Hügel | rund 100 ha; davon rund 10 ha ausgegraben | Q08 S. 52 | B |
| Gesamte Stadt | über 250 ha, mit Verschüttetem bis 300 ha geschätzt | Q18, Q08 S. 58 | B |
| Plattform der Zitadelle | rund 200 × 400 m | Q07 S. 13, 21 | A |
| Großes Bad, Gebäude | 54,9 × 32,9 m | Q01 S. 25 | A |
| Becken | 12,0 × 7,0 m, 2,4 m tief | Q01 S. 131, Q08 S. 61 | A |
| Pfeilerhalle | rund 26,7 × 25,9 m, 20 Ziegelpfeiler | Q01 S. 160 bis 165 | A |
| First Street | rund 9 bis 10,7 m breit | Q01, Q04 | A |
| Gassen | rund 0,6 bis 3 m | Q01, Q04 | A |
| Ziegel der Häuser | rund 7 × 14 × 28 cm | Q06 S. 202, Q10 S. 724 | A |
| Brunnen | 73 ausgegraben, rund 700 geschätzt | Q08 S. 55, 58 | B |
| Ebene heute / um 2300 v. Chr. | rund 48 m / rund 41 m über dem Meer | Q07 S. 10 | A / C |

**Probe:** Die alten Grabungspläne decken sich mit den Mauern im heutigen Luftbild. Der Restfehler an den Passpunkten liegt bei HR, L und den Südbauten unter 1,5 m, beim Gesamtplan bei rund 3 m.

## Größte Lücken

1. **Höhen der Gebäude.** Kein Obergeschoss steht noch. Belegt sind nur Deckenhöhen einzelner Erdgeschosse (3,05 bis 3,65 m) und Treppen.
2. **Stadtmauer.** Westlich des Bades 2025/26 bestätigt, aber Verlauf, Höhe und Tore sind unbekannt.
3. **Rund 90 % der sichtbaren Hügel** sind nicht ausgegraben. Dort lässt sich nur nach dem Muster der bekannten Viertel ergänzen.
4. **Flusslauf** um 2300 v. Chr. unbekannt.
5. **Fassaden:** Farbe, Dachrand und Holzbauteile sind nicht erhalten.

Fortschritt der Recherche: rund 85 %. Es fehlen vor allem das Buch von Wheeler, der Aufsatz über die Hausgrößen und freie Fotos für die Farbmessung.
