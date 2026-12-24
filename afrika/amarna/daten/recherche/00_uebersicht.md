# Amarna (Achet-Aton): Recherche für das 3D-Modell, Übersicht

Stand: 24.12.2026, ergänzt um die drei Grabungsbände „The City of Akhenaten“ (Q47 bis Q50). Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Grabungsprojekt, B Fachliteratur, C Wikipedia, OSM, Reiseseite oder grobe Planmessung, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt

**Empfehlung: Endzustand der Königsstadt kurz nach Echnatons Tod, unter Semenchkare, um 1335 bis 1333 v. Chr.** Der Nutzer hat das noch nicht bestätigt.

- Die Stadt bestand nur rund 12 Jahre (Q18). Grabungspläne zeigen fast durchweg den letzten Zustand; er ist am besten belegt.
- Der Lange Tempel wurde erst in oder nach Echnatons Jahr 12 begonnen (Q11). Ein früherer Schnitt müsste die schlecht bekannten Vorgängerbauten zeigen.
- Die Krönungshalle kam erst am Ende der Amarnazeit dazu (Q02). Sie lässt sich einzeln ausblenden, dann zeigt das Modell das Jahr 17 Echnatons.
- Die Jahreszahlen folgen aus der Gründung um 1347 v. Chr. in Jahr 5 (Q18) und dem Tod im Jahr 17 (Q33). `city.json` rechnet mit 1346 bis 1332; der Unterschied liegt in der Chronologie, nicht im Bauzustand.

**Alternative: um Jahr 9 bis 11** mit dem ersten Tempelbau: Felder von Opfertischen aus Lehmziegeln, Baumgruben am Sanktuar, Podest mit Pfosten am Stelenplatz (Q02, Q08, Q12). Reizvoll, aber lückenhaft; die Jahre 9 bis 11 sind eine Annahme (D).

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 74 Einträge mit Lage, Achse, Maßen, Säulen, Dach, Zustand |
| [`raeume_masse.csv`](raeume_masse.csv) | Raummaße |
| [`haeuser_nordvorstadt.csv`](haeuser_nordvorstadt.csv) | 58 Häuser der Nordvorstadt mit Koordinaten |
| [`raster_200m.csv`](raster_200m.csv) | Borchardts 200-m-Raster in WGS84, zum Verorten von Hausnummern |
| [`strassen.csv`](strassen.csv) | Straßen und Wüstenwege mit Breiten |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Ausdehnung, Viertel, Pläne, Einpassung, Nil, Höhen, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Paläste, Haustypen, Dichte |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Baustoffe, Farben, Texturen, Statuen, Stelen, Pflanzen, Licht, Bilder, Rekonstruktionen |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Was der Nutzer beschaffen müsste |
| [`quellen.csv`](quellen.csv) | Quellen mit Link und Lizenz |

## Gut belegt

- Grundriss der Zentralstadt mit Maßstab, dazu Einzelpläne von Großem Palast, Königshaus, Kleinem Aton-Tempel, Nordpalast, Arbeiterdorf, Kom el-Nana und Wüstenaltären.
- Langer Tempel: Neugrabung seit 2012 mit Maßen auf Zentimeter.
- Farben: bemalte Böden, Säulen und Decken im Palast (Q15), ein vollständig beschriebener Speiseraum (Q17).
- Haushöhen: maßstäblicher Schnitt durch Haus V37.1 (Q48) und aus Treppen berechnete Raumhöhe im Arbeiterdorf (Q47).
- Nordvorstadt: Blockplan mit Hausnummern und Raster (Q48).
- Maru-Aton: Gesamtplan und Aufriss der Tempelgruppe (Q47).
- Haustyp mit Raumfolge (Q15) und ein maßstäblicher Villenplan (Q05-1).

## Wichtigste Lücken

1. **Höhen der Großbauten.** Belegt sind nur der Pylonrest am Kleinen Tempel (7,33 m um 1799) und einzelne Säulen. Die Ausgräber haben Schaubilder gezeichnet (Q50 Tafeln 2, 6, 9, 15), aber ohne Höhenmaße.
2. **Flussfront und Westteil des Großen Palasts** liegen unter Feldern; der antike Nillauf ist nicht vermessen gefunden.
3. **Einzelhäuser der Hauptstadt.** Nur das Rasterfeld ist bekannt, nicht die genaue Lage. Teilpläne gibt es bei Borchardt (Q17) und in Q47.
4. **Maru-Aton und Flusstempel:** Lage nur nach einer Skizzenkarte, ±300 bis 400 m.
5. **Lagegenauigkeit** rund ±17 m in der Zentralstadt und ±60 bis 100 m außerhalb.

## Vorschlag für den Ausbau

Stufe A: Zentralstadt (Zeilen A bis F). Danach Nordpalast und Arbeiterdorf mit genauen Plänen, zuletzt Wohnviertel nach Haustypen als gekennzeichnete Annahme.
