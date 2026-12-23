# Recherche-Auftrag: Petra 3D-Modell

Ziel: belegte Rohdaten für ein Blender-Modell des antiken Petra (ca. 2. Jh. v. Chr. bis 2. Jh. n. Chr.). Keine erfundenen Werte. Widersprüche werden dokumentiert.

## Eingangsdaten
Ausgangsdatei: `petra_alles_komplett_v5.json`. Jede Angabe ist zu verifizieren, zu korrigieren oder als unbestätigt zu kennzeichnen.
- Koordinatenursprung 30.3285 N, 35.4444 E, 810 m (Kolonnadenstraße / Qasr al-Bint). Lokal: +X Ost, +Y Nord.
- PET_01 Al-Khazneh 25 x 12 x 40 m; PET_02 Theater 85 x 65 x 25 m, ca. 45 Sitzreihen; PET_03 Ad-Deir 47 x 16 x 39 m; PET_04 Qasr al-Bint 32 x 32 x 23 m; PET_05 Kolonnadenstraße 360 x 24 m; PET_06 Königsgräber-Wand 190 x 18 x 28 m.
- Geländehöhen: Ad-Deir-Plateau 1065 m, Al-Khubtha 995 m, Siq-Sohle 785 m, Talboden 810 m.

## Aufgaben
A. **Gebäude** (eine Datei je Bau, Ablage: `daten/gebaeude/PET_0X_name.md`): Bauherr, Datierung je Bauphase, verifizierte Maße (mit Angabe gemessen / publiziert / abgeleitet), Architekturordnung, Fassadengliederung, Innenräume, Reliefs, Umgebung, Referenzbilder mit Lizenz.
B. **Stadtstruktur und Straßen**: Verlauf und Breite der Kolonnadenstraße, Siq-Profil, Wasserkanäle, Liste aller Bauten im Talkessel mit WGS84-Koordinaten (CSV).
C. **Gelände**: Quellen für echte DEM-Daten (Copernicus, ALOS, SRTM über OpenTopography), Auflösung, Lizenz, Abdeckung. Geologie der Sandsteinbänder. Wasserbauwerke.
D. **Materialien**: Sandsteinfarben aus Fachpublikationen (nicht nur Fotofarben), Kalkputz, Pflaster, passende CC0-Texturen mit Lizenz.
E. **Vegetation**: belegte Pflanzenarten im Talkessel, CC0-Modelle.
F. **Licht und Klima**: Sonnenstand für 30,33 N, 35,44 E (Datum, Uhrzeit, Elevation, Azimut, Methode), Monatsklima.
G. **Zeitschnitt**: Hochphase um ca. 2. Jh. n. Chr. getrennt vom heutigen Befund. Rekonstruktion und Befund kennzeichnen.

## Quellenregeln
1. Priorität: Ausgrabungsberichte und Vermessungen > Fachaufsätze > Fachbücher > Behörden und Museen > Websites > Wikipedia (nur als Einstieg).
2. Einstiegsquellen (zu prüfen): DAI (iDAI.objects, Arachne), UNESCO-Welterbeakte Petra, Petra National Trust, Brown University Petra Great Temple Project.
3. Jede Angabe: Autor, Jahr, Titel, Seite oder Abbildung, URL, Zugriffsdatum, Konfidenz (A = belegt, B = publizierte Schätzung, C = eigene Ableitung).
4. Keine Bilder oder Assets ohne geklärte Lizenz. Keine Fotos von Personen.
5. Nicht gefunden: „NICHT GEFUNDEN“ mit Suchweg festhalten.

## Ausgabe
- `daten/gebaeude/` (sechs Dateien), `daten/strassen.csv`, `daten/bauten_gesamtplan.csv`, `daten/gelaende_quellen.csv`, `daten/materialien.csv`, `daten/vegetation.csv`, `daten/sonnenstand.csv`, `daten/quellen.csv`.
- `daten/widersprueche.md`: jede Abweichung zur v5-JSON mit Quelle und Vorschlag.
- `daten/luecken.md`: nicht gefundene Angaben mit Suchweg.

## Nicht tun
Kein Blender-Skript, kein Rendering, keine Schätzung als Fakt.
