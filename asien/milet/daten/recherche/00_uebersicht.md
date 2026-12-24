# Milet: Recherche für das 3D-Modell, Übersicht

Stand: 24.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde, B Fachliteratur oder Museum, C Wikipedia oder Reiseseite, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv). Unterseiten haben Zusätze, zum Beispiel `Q06-theater`.

## Zeitschnitt (Vorschlag, Entscheidung beim Nutzer)

**Empfehlung: um 245 n. Chr.** Gründe:

- Alle großen Bauten der Kaiserzeit stehen zugleich: Theater mit dreigeschossiger Bühne, Faustinathermen (nach 164), Markttor (um 100), Serapeion mit Vorhalle (193 bis 235), Stadiontor und Heroon III (frühes 3. Jh.).
- Das Nymphäum trägt erst seit Gordian III. (241 bis 244) seinen Statuenschmuck. So datiert es der Ausgräber (Q09 S. 71).
- Die Notmauer gegen die Goten kam erst Mitte des 3. Jh. (Q11 S. 4 nennt „um 260“). Vorher war das Hafentor offen und der Südmarkt unversehrt.
- Beide Häfen waren noch nutzbar: Funde aus dem Löwenhafen reichen mindestens bis ins 3. Jh. (Q14 S. 102). Die Verlandung setzte ab dem 3./4. Jh. stark ein (Q06-landschaft).

**Alternative: um 150 v. Chr.** mit neuem Bouleuterion, Westmarkt, Stadion, Gymnasion und Südmarkt. Nachteile: kein Markttor, keine Thermen, kein Nymphäum, kleineres Theater, und viele Aufbauten sind schlechter belegt.

Beide Stände sind je Bau in `bauwerke.csv` markiert (Spalten `um_245`, `um_150_v`).

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 62 Einträge mit Koordinaten, Achse, Maßen aus Plan und Literatur, Säulen, Dach, Bauzeit |
| [`raeume_masse_plan.csv`](raeume_masse_plan.csv) | 516 Räume und Höfe mit Lage und Maßen, aus der Grabungskarte gemessen |
| [`strassen.csv`](strassen.csv) | alle 89 Straßenachsen mit Endpunkten und Richtung |
| [`stadtmauer.csv`](stadtmauer.csv) | Umrisse der Mauerzüge und Tore, 372 Punkte |
| [`kueste_kaiserzeit.csv`](kueste_kaiserzeit.csv) | Küstenlinie der Kaiserzeit im Umkreis von 1,5 km |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Stadtplan, Straßen, Mauern, Häfen, Gelände, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Innenräume, Haustypen, Dichte |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Farben, Texturen, Statuen, Pflanzen, Licht, Rekonstruktionen |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer selbst laden oder anfragen müsste |
| [`karte_auslesen.py`](karte_auslesen.py) | erzeugt die vier Tabellen aus den Geodiensten der Grabung |

## Wichtigster Fund

Die Miletgrabung stellt ihre Karte als **offene Vektordaten** bereit ([Map of Miletus](https://geoserver.dainst.org/catalogue/#/map/5764), Q01): Grundrisse nach Epochen, Straßenraster und Küstenlinien, dazu ein **Höhenmodell mit 2 m Raster und eingearbeiteter antiker Küste** (Q05). Damit müssen Grundrisse und Gelände nicht nachgezeichnet werden.

Lizenz: CC BY-NC-SA 4.0, also nur nicht kommerziell, mit Namensnennung und gleicher Lizenz für Abgeleitetes. Die Grabung bittet um Nachricht bei Veröffentlichung. Die Originaldaten liegen deshalb nicht im Repo, nur Messwerte.

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Fläche innerhalb von Mauer und Küste, Kaiserzeit | rund 105 ha | aus Q01 und Q04 berechnet | B |
| Insula Nordstadt | 28,60 × 50,27 m | Q23 | A |
| Rasterabstand Nord (Straßenmitte zu Straßenmitte) | rund 32,3 × 54 m | Q03, gemessen | A |
| Rasterabstand Süd | rund 39,7 × 97 m | Q03, gemessen | A |
| Raster gegen Nord gedreht | Nordstadt 22°, Südstadt 25° (im Uhrzeigersinn) | Q03; Q07 S. 2 nennt 22° | A |
| Prachtstraße | 30 m breit, Gehsteige je 5,75 m | Q13 S. 7 f. | A |
| Theater | 139,8 m breit, 28 m hoch, 15.000 Plätze | Q25; Q02 | B; A |
| Markttor | rund 29 m breit, 16 bis 17 m hoch | Q28; Q29 | B |

## Größte Lücken

1. **Aufrisse und Höhen** von Hallen, Thermen, Südmarkt, Serapeion und Ionischer Halle. Die Maße stehen in den Bänden Milet I 6, I 7, I 9 und II 1; die Digitalisate verlangen eine Browserprüfung.
2. **Theater im Detail:** Krauss 1973 gibt es nur gedruckt, den 3D-Scan der Universität Hamburg nur auf Antrag.
3. **Wohnhäuser der Kaiserzeit:** kein vollständiger Grundriss zugänglich, dazu keine Geschosszahl.
4. **Römische Gehhöhen** sind nur an wenigen Stellen gemessen; das heutige Gelände liegt im Süden durch Flusssediment höher.
5. **Farben** der Fassaden: nur Einzelspuren belegt.

## Vorschlag für die ersten Modellstufen (nicht umgesetzt)

- Stufe A: Gelände aus Q05 mit Meer, Raster, Mauern, Großbauten als Volumen.
- Stufe B: Prachtstraße mit Bouleuterion, Nymphäum, Markttor, Ionischer Halle, Delphinion und Hafentor. Hier sind die Belege am dichtesten.
- Stufe C: Theater, Faustinathermen, Stadion, Häfen.

Fortschritt Milet: Rechercheauftrag bearbeitet, Lücken benannt (rund 90 %, der Rest hängt an den offenen Downloads); Gesamtprojekt rund 15 % (eigene Schätzung).
