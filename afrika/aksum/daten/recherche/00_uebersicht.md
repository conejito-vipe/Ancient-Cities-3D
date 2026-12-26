# Aksum: Recherche für das 3D-Modell, Übersicht

Stand: 26.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde; B Fachliteratur oder an Plan und Karte gemessen; C Wikipedia, Webseite, grobe Messung; D Annahme. Die Quellen Q01 bis Q25 (Q10 nicht vergeben) stehen mit Link in [`quellen.csv`](quellen.csv).

Der Auftrag lief als geplante Aufgabe ohne Rückfragen. Entscheidungen, die der Nutzer trifft, stehen hier als Vorschlag.

## Wichtigster Befund: Der Nullpunkt liegt falsch

`standort.json` zeigt auf 14,1208 / 38,7278. Das ist die heutige Neustadt. Die antike Stadt liegt rund 1 km nordwestlich; Kathedrale bei x = −924, y = 962. Dungur, das Gudit-Stelenfeld und die Königsgräber im Norden fehlen im jetzigen Gelände.

**Vorschlag:** Nullpunkt 14,1328 / 38,7178, `extent_m` bleibt 1500. Damit liegen alle Orte mit Koordinaten aus `bauwerke.csv` im Gelände. Nicht geändert. Bei der Umstellung verschieben sich die lokalen x- und y-Werte um rund +1080 und −1327 m; Breite und Länge bleiben gültig.

## Zeitschnitt

**Vorschlag: um 540 n. Chr.**, kurz nach König Kaleb

- Die meisten Bauten stehen gleichzeitig: Paläste im Westen, Kathedrale, Gräber des Kaleb und Gabra Masqal, das dicht bebaute Viertel K (Q03, Abb. 415).
- Die Stelen 2 und 3 stehen. Die Riesenstele liegt zerbrochen da, so wie heute zu sehen (Q03 S. 478 f.).
- Um 500 war die Stadt am größten: rund 75 ha, 10.000 bis 20.000 Einwohner (Q08).
- Nur für diese Zeit sind Wohnhäuser ausgegraben (Viertel K und D, Q03).

**Alternative: um 350 n. Chr.**, Zeit des Ezana: Mausoleum und Nefas Mawcha im Bau, die Riesenstele kurz vor dem Aufrichten. Dagegen spricht: Für diese Zeit fehlen Wohnhäuser, und Kathedrale und Paläste sind zeitlich unsicher.

Unsicher bleibt Dungur: Anfray datiert ins 7. Jh. (Q14), Phillipson eher ins 5. bis 6. Jh. (Q03, Abb. 415). Vorschlag: bauen und im Viewer als unsicher kennzeichnen.

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 38 Bauten und Orte mit Lage, Maßen, Bauzeit, Quelle, Konfidenz |
| [`stelen.csv`](stelen.csv) | 27 Stelen mit Lage, Länge, Querschnitt, Zustand um 540 |
| [`raeume_masse.csv`](raeume_masse.csv) | 56 Räume, Höfe und Bauteile mit Maßen und Stützen |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Pläne, Straßen, Bach, Höhen, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Paläste, Kirche, Gräber, Wohnhäuser, Bauweise |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Holz, Putz, Texturen, Throne, Pflanzen, Licht, 3D-Daten |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer besorgen könnte |
| [`plan_umrechnen.py`](plan_umrechnen.py) | rechnet zwei Pläne in lokale Meter um |
| [`quellen.csv`](quellen.csv) | 24 Quellen mit Lizenz |

## Kerndaten

| Angabe | Wert | Quelle | Konf. |
|---|---|---|---|
| Stadtfläche um 500 | rund 75 ha; jüngere Angabe rund 100 ha | Q08; Q17 | A; B |
| Stadtmauer | keine | Q02, Q03 | A |
| Stele 1 | 33,30 m lang (Q01), 32,6 m (Q04); 517 t | Q01, Q04 | A |
| Stele 2 | 24,6 m lang, rund 170 t | Q04 | A |
| Stele 3 | 20,57 m über der Scheintürkante | Q04 | A |
| Ta'akha Maryam | 80 × 120 m, Mittelbau 24 × 24 m | Q01 | A |
| Enda Mika'el / Enda Sem'on | 27 × 27 m / 35 × 35,5 m | Q01 | A |
| Dungur | rund 57 × 57 m, 3.250 m² | Q14 | C |
| Alte Kathedrale | 60 × 42,5 m; Podium 66 × 41 m, 3,4 m hoch | Q01; Q11, Q12 | B; C |
| Gräber Kaleb / Gabra Masqal | 13 × 32,5 m / 14 × 35 m | Q01 | A |

## Größte Lücken

1. **Höhen und Obergeschosse der Paläste.** Erhalten sind nur Podien und Fundamente. Vorbild für die Fassade sind die Stelen.
2. **Straßen.** Kein antiker Straßenverlauf und keine Breite ist ausgegraben.
3. **Dungur.** Der Raumplan (Anfray 1972) ist nicht frei zugänglich.
4. **Kathedrale.** Grundriss und Datierung der antiken Kirche sind unsicher; unter der Kirche ist nie gegraben worden.
5. **Lage der drei Paläste** im Westviertel nur auf rund 30 m genau.

Fortschritt der Recherche: rund 85 % (eigene Schätzung).
