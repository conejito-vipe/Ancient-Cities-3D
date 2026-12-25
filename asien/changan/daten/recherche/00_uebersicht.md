# Chang'an der Han-Zeit: Recherche für das 3D-Modell, Übersicht

Stand: 25.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation, Ausgräber oder Behörde; B Fachliteratur, Presse mit Ausgräberangaben oder am Plan gemessen; C Lexikon, Wikipedia; D Annahme. Quellen-IDs (Q01 …) stehen mit Link in [`quellen.csv`](quellen.csv).

Der Auftrag lief als geplante Aufgabe ohne Rückfragen. Eigene Entscheidungen sind als Vorschlag oder Annahme gekennzeichnet.

## Zeitschnitt

**Vorschlag: um 5 n. Chr., Ende der Westlichen Han.**

- Alle Paläste sind gebaut: Changle und Weiyang ab 202/200 v. Chr., Palast Gui und Jianzhang 104 v. Chr. (Q03).
- Die ergrabenen Bauten im Palast Gui stammen aus der mittleren und späten Westlichen Han (Q01). Sie sind die am besten vermessenen Räume.
- Die Zhichengmen-Straße hat ihre späte Breite von 61,4 m (Q03).
- Die Volkszählung von 2 n. Chr. nennt rund 246.000 Einwohner in 88.000 Haushalten (Q05).
- Der Ritualbau Mingtang-Biyong steht seit 4 n. Chr. (Q18).
- Die Tore sind noch nicht abgebrannt. Das geschah erst am Ende der Wang-Mang-Zeit (Q03).

Wang Mangs „Neun Tempel“ (20 bis 22 n. Chr., Q18) gehören dann **nicht** ins Modell.

**Alternative: um 100 v. Chr. unter Kaiser Wu.** Das passt besser zur Seidenstraße. Dann fehlt der Mingtang-Biyong. Für die Vorderhalle und die Wohnviertel weiß man in beiden Fällen gleich wenig.

## Kerndaten

| Angabe | Wert | Quelle | Konf. |
|---|---|---|---|
| Stadtmauer | 25,7 km; Ost 6000, Süd 7600, West 4900, Nord 7200 m | Q03 | A |
| Mauerprofil | 12 m hoch, Basis 12 bis 16 m, Stampflehm | Q04, Q08 | B |
| Fläche | rund 36 km² | Q03 | A |
| Tore | 12, je drei Durchfahrten zu 8 m; Gesamtbreite 52 oder 32 m | Q03 | A |
| Hauptstraßen | 8; üblich rund 45 m, Zhichengmen-Straße 61,4 m | Q08, Q03 | B / A |
| Weiyang | 2250 × 2150 m | Q03 | A |
| Terrasse der Vorderhalle | rund 350 × 200 m, bis 15 m hoch | Q09, Q21 | B |
| Changle | rund 3000 × 2044 m | Q03 | A |
| Palast Gui | 1840 × 900 m | Q01 | A |
| Zeughaus | 710 × 322 m, sieben Magazine | Q03 | A |
| Jianzhang | Befunde auf 2150 × 1600 m | Q03 | A |

## Lagebestimmung

Der Übersichtsplan im Grabungsbericht (Q01) ließ sich am heutigen Gelände ausrichten: Stadtmauer, Graben und die Terrasse der Vorderhalle sind im Copernicus-Modell sichtbar. Prüfungen an Punkten, die nicht zur Einpassung dienten:

| Prüfung | Ergebnis |
|---|---|
| Mauerlänge am Plan gegen Angabe des Ausgräbers | 25,1 gegen 25,7 km (2 % kürzer) |
| Hügel G1 im Palast Gui (12 m hoch) | im Gelände rund 50 m neben der Planlage |
| Shiqu-Pavillon | im Gelände 54 m neben der Planlage |
| Wei-Brücke (Q23) zum Chuchengmen | 1067 m; Angabe rund 1200 m (Q03) |

Die Lagen aus dem Plan sind damit auf rund 50 bis 120 m genau. Der Maßstabsbalken der Abbildung stimmt nicht genau: Er ergibt 8,4 m je Pixel, das Gelände 7,8 bis 7,9.

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 56 Einträge: Mauer, Tore, Paläste, Bauten, Märkte, Ritualbauten, Brücken |
| [`raeume_masse.csv`](raeume_masse.csv) | 45 Räume, Höfe, Gänge und Brunnen mit Maßen |
| [`strassen.csv`](strassen.csv) | 16 Straßen mit Länge, Breite, Aufbau |
| [`plan_umrisse.csv`](plan_umrisse.csv) | Mauer, Paläste, Straßenachsen, Tore in WGS84 und lokalen Metern |
| [`plan_einpassung.csv`](plan_einpassung.csv) | Passpunkte und Restfehler |
| [`plan_umrechnen.py`](plan_umrechnen.py) | erzeugt die beiden Plan-Tabellen neu |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Pläne, Straßen, Fluss, Höhen, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Räume der Paläste, Wohnviertel |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Baustoffe, Farben, Texturen, Ausstattung, Licht, 3D-Modelle |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | was der Nutzer besorgen könnte |
| [`quellen.csv`](quellen.csv) | 27 Quellen mit Link, Lizenz, Konfidenz |

## Größte Lücken

1. **Aufbau aller Gebäude.** Von den Palästen sind nur Fundamente, Stützenspuren und Dachziegel übrig. Höhen, Geschosse und Dachformen sind nirgends belegt.
2. **Die drei Hallen der Vorderhalle.** Einzelmaße nicht gefunden.
3. **Wohnviertel.** Die 160 Viertel der Schriftquellen sind archäologisch nicht nachgewiesen (Q04). Kein Hausgrundriss aus der Stadt gefunden.
4. **Changle, Zeughaus, Ritualbauten:** Maße einzelner Bauten bekannt, ihre genaue Lage meist nicht.
5. **Lauf des Wei-Flusses** in der Han-Zeit: nur über die Brücken eingegrenzt.

Fortschritt der Recherche: rund 70 %. Es fehlen vor allem die Grabungsberichte zu Weiyang, Zeughaus und den Ritualbauten.
