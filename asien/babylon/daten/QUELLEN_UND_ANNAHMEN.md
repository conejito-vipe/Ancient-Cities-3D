# Babylon: Quellen und Annahmen (Stufe A)

Stand: 17.12.2026

## Datengrundlage
- `babylon_alles_komplett_v5.json`: Projektdatensatz v5 (Bauwerke, Koordinaten, Materialien, Straßenachsen, Licht- und Kameravoreinstellungen). Maße und Koordinaten stammen aus dieser Datei und sind Rekonstruktionswerte, keine Vermessung.
- Die Quellenliste der Datei (PRIO 1–5) enthält keine verifizierten Pläne oder GeoTIFFs. Die Lizenzen dort sind teils unbestätigt.

## Gelände
- `babylon_10m_dem.asc` und `babylon_10m_heightmap_16bit.png` sind synthetisch (`skripte/dem_synthetisch.py`). Kein Original-Raster. Höhen: Schwemmebene 27,5 m, Flussbett 21 m (bei x = -563,1), Südburg-Terrasse ca. 32 m.
- Wasserspiegel 22 m.

## Annahmen und Abweichungen in der Datensatz-JSON
1. **Stadtmauer (BAB_05):** Die Koordinaten (-234,62 / 1221) liegen nördlich des Kerns, der Ring mit 1400 × 1100 m würde den Kern nicht umschließen. Im Modell liegt der Ring um (-250 / 65), Nordseite durch das Ischtar-Tor (y = 615). Verlauf außerhalb des Tores offen.
2. **Südburg (BAB_04):** Gelände-Angabe 44 m (Peak), die Terrasse im Modell liegt bei 32 m. Ursache offen.
3. **Etemenanki:** Datensatz-Angabe 119 m ist die Spitze (Basis 28 m + 91 m Höhe), nicht das Gelände.
4. **Metadaten-Schlüssel:** Die JSON trägt intern noch den Schlüssel `ephesus_3d_master` (aus der Ephesos-Vorlage). Inhalt ist Babylon.
5. **Achsen-Konvention:** `azimuth_deg` gilt als Richtung der Längsseite (L). Für Esagila und Südburg (Azimut 0) heißt das Nord-Süd.

## Stufe A: nicht enthalten
Glasurreliefs am Ischtar-Tor, Torbogen, Innenräume, Hofgliederung, Rampe am Etemenanki, Pflaster-Muster, Vegetation (Palmen, Pappeln), Mauertore, Viewer, Avatar.

## Stufe B: Texturen und Details
- Lehmziegel (Zikkurat, Palast, Stadtmauer): Poly Haven `clay_block_wall` (CC0), 1024 px, Farbe, Normal (GL), Rauheit.
- Glasur (Ischtar-Tor): Poly Haven `blue_floor_tiles_01` (CC0), 1024 px, als blaue Glasur-Näherung.
- Kalkputz, gebrannter Ziegel, Pflaster, Gelände, Boden: Textur-Sets aus dem Ephesos-Projekt (vom Nutzer als CC0 bestätigt), kopiert nach `viewer/tex/`.
- Rosetten- und Bandmuster am Ischtar-Tor: keine Tierdarstellungen. Quelle für die Muster: allgemeine Befunde zu neubabylonischen Glasurfriesen (noch nicht einzeln belegt, offen).
- Dattelpalmen und Pappeln: prozedurale Platzhalter, keine Vegetationsdaten aus Quellen.
- Zinnen: Höhe und Abstand (2 m breit, 5 m Raster, 1,6 m hoch) sind Annahmen.
- Pigmentband auf Esagila: rotocker, 0,5 m, Farbe Annahme aus dem Datensatz (MAT_PLASTER_LIME, Pigmentbänder).
- Konflikt im Datensatz: Ischtar-Tor (BAB_03) liegt im Umriss der Südburg (BAB_04). Modell übernimmt beide Koordinaten unverändert.

## Entscheidung Ischtar-Tor (Stand 17.12.2026)
- Datensatz: Ischtar-Tor (-347,24 / 699,3) liegt im Umriss der Südburg (Mitte -375,4 / 777, 280 × 190 m).
- Modell: Tor vor die Südburg an die Straßenachse verschoben, Mitte (-310 / 615), Südkante der Südburg bei y = 637 m.
- Die Datensatz-Koordinaten bleiben in diesem Dokument und in city.json erhalten. Verschiebung ist eine Annahme.

## Stufe B nachgezogen (17.12.2026)
- Ischtar-Tor: Torspanne (45 m) quer zur Straße, Durchgang in Straßenrichtung. Azimut des Datensatzes (350) ist so als Längsachse der Torspanne nicht übernommen (Annahme).
- Torbogen: Spitzbogen-Profil über 10 m lichte Weite, Scheitel 15 m. Form ist eine Annahme, kein Befund.
- Südburg: zwei Innenmauern (je 5 m dick, 12 m hoch) teilen den Hof. Lage und Höhe sind Annahmen.
- Rundgang im Viewer geprüft (headless, Chromium): Start, Gehen, keine JavaScript-Fehler.

## Stufe C (Prozessionsstraße und Reliefs)

- Prozessionsstraße: Verlauf vom Ischtar-Tor (-298, 587) bis zum Etemenanki-Bereich (-19.6, 34.8), Zwischenpunkt (-187.7, 333). Annahme: schematische Achse, keine Vermessung.
- Mauerhöhe der Prozessionsmauern 9 m, Abstand zur Straßenachse 10.5 m, Mauerstärke 2.5 m. Annahme, keine Quelle.
- Tierreliefs (Löwe, Stier, Mušḫuššu): schematische Polygon-Silhouetten, ca. 1.6 m hoch, Abstand 7 m. Keine Nachbildung authentischer Darstellungen. Ersetzbar, sobald eine belegte Vorlage vorliegt.
- Kamera-Ansichten "Prozession" und "Prozession oben" sind Viewer- und Renderansichten, keine Quelle.

- Stadtmauer-Lage (Stufe B/C): Nordseite des Rings läuft durch das Ischtar-Tor. Begründung: Das Tor ist ein Durchgang in der Stadtmauer, die Prozessionsstraße führt hindurch. Ring-Mitte (-250 / 65) ist eine Annahme. Wandstücke im Torbereich (±23 m) entfallen.
- Detailpass Prozessionsmauer: Kranzleiste (rote Pigmentlinie), Pilaster alle 14 m (2,2 × 1,0 m), zwei Rosettenreihen über jedem Relief. Alle Maße und Muster sind Annahmen (typologisch, keine Vermessung).
- Reliefbilder aus Fotos: geprüft, aber nicht eingebaut. Die Berliner Relieffotos sind urheberrechtlich geschützt (bpk / Staatliche Museen zu Berlin). Ein Commons-Foto (AO 21118) hat keine verifizierte Lizenz. Solange keine freie Lizenz belegt ist, bleiben die Reliefs schematisch.

## Relieffotos (Stufe C, 17.12.2026)

- Löwen an der Prozessionsstraße, Stiere und Mušḫuššu am Ischtar-Tor sind Fototafeln aus Wikimedia Commons (Löwe: Mary Harrsch, CC BY 2.0; Stier und Mušḫuššu: Osama Shukir Muhammed Amin, CC BY-SA 4.0). Nachweise in `daten/relieffotos/LIZENZ.md`.
- Die Fotos zeigen die Rekonstruktion im Pergamonmuseum Berlin, nicht den Befund vor Ort.
- Zuordnung: Löwen an die Prozessionsstraße, Stiere und Mušḫuššu an das Tor (wie im Pergamonmuseum). Die schematischen Silhouetten sind ersetzt.
- Annahmen: Laufrichtung der Löwen zum Ischtar-Tor, der Tiere am Tor zum Durchgang; Tafelgrößen (Löwe 3,0 × 2,0 m, Tor 3,6 × 2,6–2,7 m), Abstand 7 m, Höhe über Boden.
- Fehler behoben: Die zweite Prozessionsmauer jedes Abschnitts stand 6 m statt 10,5 m von der Achse (überschriebene Variable in der Rosetten-Schleife).

## Stadtmauer nach Koldewey und Oberflächenmuster (17.12.2026)

Quelle: Robert Koldewey, *The Excavations at Babylon* (1914), Project Gutenberg Nr. 71398 (https://gutenberg.org/ebooks/71398), Kap. VI und XXV.

- Kap. VI: Das Ischtar-Tor war mit der inneren Stadtmauer verbunden (Homera, Nimitti-Bel). Bestätigt die Lage der Nordseite durch das Tor.
- Kap. XXV: Doppelmauer, Zwischenraum 7,2 m. Westliche (stadtseitige) Mauer 6,5 m dick, Türme 9,4–9,7 m breit, Abstand 18,1 m, abwechselnd 11,4 m und 8,06 m tief. Östliche Mauer 3,72 m dick, Türme 5,1 m breit, Abstand 20,5 m, 5,8 m tief. Länge der Ostmauer rund 1,5–1,7 km.
- Umsetzung: Hauptmauer 6,5 m, Türme 9,5 m breit alle 18,1 m; zweite Mauer 3,72 m in 7,2 m Abstand, Türme 5,1 m alle 20,5 m. Nord-Süd-Länge 1600 m (Mitte -250 / -185), Ost-West 1400 m aus dem Datensatz.
- Annahmen: Türme springen nach außen vor; Mauerhöhen 16 m (Datensatz) und 10 m; Ost-West-Länge; Rechteckform. Koldewey beschreibt nur die Ostmauer.
- Offener Widerspruch: Die Südburg (Datensatz -375 / 777) liegt nördlich des Tors und damit außerhalb der Mauer. Nach Koldewey lag sie innerhalb, südwestlich des Tors.
- Stufe A nutzt dieselbe Mauerlage und dieselben Dicken (ohne Türme).
- Oberflächenmuster: Wandvorlagen alle 6 m (Esagila, 2,0 × 0,8 m) und alle 8 m (Südburg, 3,0 × 1,2 m), Annahme nach typischer neubabylonischer Nischengliederung. Ziegelverband in den Renderings prozedural: Ziegel 0,33 m (Koldewey: 32–33 cm), Lage 0,11 m (Annahme).
- Fehler behoben: Die Torlücke wurde in beiden langen Mauerseiten ausgeschnitten, also auch in der Südmauer. Jetzt nur noch auf der Torseite.

## Südburg und Euphrat verschoben (17.12.2026, Entscheidung des Nutzers)

- Problem: Die Südburg (Datensatz -375 / 777) lag nördlich des Ischtar-Tors und damit außerhalb der Stadtmauer. Nach Koldewey (1914, Kap. VI) lag sie innerhalb, südwestlich des Tors, am Euphrat.
- Zwischen dem Euphrat (Datensatz x = -563) und dem Westturm des Tors war für die 190 m breite Burg zu wenig Platz.
- Lösung (gewählt vom Nutzer): Euphrat und Brücke 60 m nach Westen (x = -623,1), Südburg-Mitte auf (-435 / 465). Ausdehnung x -530 bis -340, y 325 bis 605. Gelände (DEM) mit Terrasse an der neuen Stelle neu erzeugt. Alle Werte in `skripte/lage.py`.
- Annahmen: genaue Lage und Abstände; Palmen im Umkreis der Burg.
- Fehler behoben: Die Wasserfläche des Euphrat lag seit Stufe A Ost-West quer durch die Stadt (Länge und Breite vertauscht). Sie folgt jetzt dem Flussbett Nord-Süd.
- Stufe B am 17.12.2026 mit denselben Lagen neu gebaut (Mauer nach Koldewey ohne Türme, Südburg, Euphrat, Brücke, Wasserfläche Nord-Süd).

## Löwenstraße, Pflaster, Etemenanki, Stadtmauer Ost-West (17.12.2026)

Quellen: Koldewey, *The Excavations at Babylon* (1914), Kap. V (https://gutenberg.org/ebooks/71398); A. R. George, „The Tower of Babel: archaeology, history and cuneiform texts“, *Archiv für Orientforschung* 51 (2005/2006), SOAS-Repository (https://soas-repository.worktribe.com/output/421527); Wikipedia „Etemenanki“ und „Babylon“.

- Löwenstraße: Nach Koldewey Kap. V säumen die Löwenfriese die Prozessionsstraße **nördlich** des Ischtar-Tors: zwei Friese von 180 m, Löwen ca. 2 m lang, Mauern 7 m dick. Umgesetzt auf der Datensatz-Achse ab der Torfront nach Norden, 60 Löwen je Seite (Abstand 3 m), Laufrichtung zum Tor (Annahme).
- Korrektur: Bis 17.12.2026 standen Löwenmauern, Pilaster, Rosetten und Kranzleiste südlich des Tors. Dafür gibt es keine Quelle; entfernt.
- Pflaster (Koldewey Kap. V): Mitte Kalksteinplatten 1,05 × 1,05 m, Ränder rote, weiß geäderte Brekzie 0,66 × 0,66 m, Fugen mit Asphalt. Breite der Brekzie-Streifen (je 2 m) ist Annahme. Plattenmuster im Rendering prozedural.
- Mauerhöhe der Löwenstraße 9 m: Annahme (Koldewey nennt keine).
- Etemenanki: Esagila-Tafel – sieben Stufen, Höhe und Basis je ca. 91 m. George: Hochtempel 30 neubabylonische Ellen (ca. 15 m); die Tafel sei eher ideell als baulich zu lesen. Umgesetzt: sechs Terrassen zu je 12,7 m und Hochtempel 15 m. Terrassenhöhen und Tempelgrundfläche (24 m) sind Annahmen. Stufenmaße nach Schmid (1995, Baghdader Forschungen 17) nicht eingesehen.
- Stadtmauer Ost-West: Keine Quelle für die Länge der Innenstadtmauer gefunden. Wikipedia „Babylon“ nennt nur das Ruinenfeld (ca. 2 × 1 km, Längsachse Nord-Süd). Die 1400 m aus dem Datensatz bleiben Annahme.

## Mauer am Ischtar-Tor geschlossen (18.12.2026)

- Fehler behoben: An der Torseite fielen ganze 40-m-Mauerstücke weg, sodass das Tor bis zu 40 m frei stand. Jetzt werden die Stücke an der Toröffnung abgeschnitten; Haupt- und Vormauer schließen direkt an die Tortürme an (Torbreite 45 m, 0,5 m Überlappung). Gilt für Stufe B und C.

## Etemenanki-Stufen und Größe der Innenstadt (23.12.2026)

Quellen: O. Pedersén, „The Tower of Babylon Stele found in Babylon“, *Iraq* (2024), https://www.diva-portal.org/smash/get/diva2:1844445/FULLTEXT01.pdf; O. Pedersén, *Babylon: The Great City* (Zaphon 2021), https://www.zaphon.de/WebRoot/Store28/Shops/83179382/MediaGallery/Pedersen-Babylon-Zaphon-2021-100dpi.pdf (S. 12, 19, 41).

- Etemenanki (Pedersén 2024, aus der Stele maßstäblich abgeleitet): Terrassenbreiten 91,5 / 80,5 / 71,0 / 61,5 / 51,2 / 40,3 m; Höhen 27,1–29,3 (umgesetzt 28,2) / 9,5 / 8,8 / 8,8 / 8,8 / 8,1 m; Hochtempel 28,5 m breit, 20,4 m hoch. Basis 91,5 m wie Wetzel 1938 und Schmid 1995. Pedersén: Projektionen, keine Baumaße. Umgesetzt in Stufe C. Annahme: Südtreppe 58 m lang, 12 m breit.
- Innenstadt (Pedersén 2021, S. 41): Imgur-Enlil nach Esarhaddon 30 ašlu (ca. 1.800 m), nach Nabonidus 20 UŠ (ca. 7.200 m) Umfang. Pedersén: Die Zahlen passen eher zu Ost-Babylon mit 1.700 × 1.500 m als zur ganzen Stadt mit 1.700 × 2.700 m. Die Stadt ist durch den Euphrat (Araḫtu) etwa in der Mitte geteilt (S. 19).
- Umgesetzt (Entscheidung des Nutzers, 23.12.2026): Mauerring 1.700 × 2.700 m, Nordseite durch das Ischtar-Tor (y = 615), Ostteil 1.500 m ab Flussmitte (x = -623,1), Westteil 1.200 m. Mitte (-473,1 / -235). Annahmen: Teilung an der Flussmitte, Rechteckform. Gelände vergrößert auf x -2100 bis 1100, y -1300 bis 1000 (synthetisch, 10 m). Werte in `skripte/lage.py`; Stufen A, B und C neu gebaut.
