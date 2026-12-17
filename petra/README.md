# Petra (Petra)

Status: Stufe A fertig (Gelände aus Copernicus DEM, sechs Bauten als Massen mit Details, Kolonnadenstraße, prozedurale Texturen). Stufe B (Feindetails, Innenräume, Vegetation, Viewer) offen.

All development of this city's model lives in this folder and is edited only here:

| Folder / file | Content |
|---|---|
| `city.json` | Text for the overview page and the city page (English and German) |
| `daten/` | Input data (JSON, DEM), with sources |
| `modell/` | `.blend` and `.glb` files per stage |
| `skripte/` | Blender build scripts (`bpy`) |
| `viewer/` | Viewer sources (template, views, textures, model payload) |
| `renderings/` | Preview renderings |

Shared tools live outside city folders: `tools/` (site build) and `site/` (page order).

## Stufe A (17.12.2026)
- Skripte: `skripte/lade_dem_copernicus.py` (DEM), `skripte/texturen.py` (Texturen), `skripte/build_petra_stufe_a.py` (Modell und Render).
- Build: `python3 -I skripte/build_petra_stufe_a.py build modell` (erzeugt `modell/petra_stufe_a.blend` und `.glb`).
- Render: `python3 -I skripte/build_petra_stufe_a.py render renderings` (drei Vorschaubilder).
- Entscheidungen: Gebäude stehen auf dem Copernicus-DEM (v5-Höhen verworfen, siehe `daten/widersprueche.md` Nr. 1). Ad-Deir mit Höhe 47 m (Wikipedia) und Breite 47 m (Behörde). Theater mit 45 Reihen, dreistöckige Bühnenrückwand.
- Offen: Maße ohne Quelle (Königsgräber-Länge, Kolonnadenlänge, Qasr-Maße), Innenräume, Reliefs, Vegetation, Viewer.

## Entscheidungen (17.12.2026)
- Gelände: Copernicus DEM GLO-30 gilt, bestätigt vom Nutzer („wir halten uns an die Quellen“). v5-Höhen sind Referenz, siehe `daten/widersprueche.md` Nr. 1.
- Viewer öffentlich über GitHub Pages (Projektregel: Öffentlichkeit).

## Texturen (17.12.2026)
- Materialien jetzt CC0 von Poly Haven (`skripte/lade_polyhaven.py`, 512 px). Quellen: `daten/quellen.csv`, Q_PET_18 bis Q_PET_22.
- `skripte/texturen.py` (prozedural) bleibt als Ersatz, wird nicht mehr genutzt.

## Umgebung nach Fotos (17.12.2026)
- Felsrahmen nördlich von Qasr al-Bint (`PET_Felsrahmen_Nord`, 40 m über Gelände, Form und Höhe geschätzt). Quelle: Foto Commons "Qasr al-Bint 03" (CC BY-SA 3.0), siehe `daten/fotoquellen.csv`.
- Temenos-Tor steht westlich des Tempels, Höhe 17 m. Breite 14 m ist Platzhalter.
- Der Fels im Gelände ist nicht vermessen. Das Copernicus-Raster bildet Felswände nicht ab.
- Felsmasse hinter dem Theater (`PET_Felsrahmen_Theater`, 55 m, Südseite). Quelle: Foto Amphitheatre, Petra (CC BY-SA 3.0).
- Das Temenos-Tor ist auf den Fotos nicht belegt. Die Suche nach Tor-Fotos scheiterte an der Rate-Begrenzung von Wikimedia.

## Belegte Details und Rundgang (17.12.2026)
- Al-Khazneh mit Felsmasse und Innenräumen nach universes.art: Vorhalle 14 × 6 m, Hauptkammer 12 × 12,5 × 12,9 m, Rückkammer 3,4 × 3,3 m, Seitenkammern 7 × 8,6 × 6,5 m; 6 Säulen (Ø 1,45 m), Dioskuren mit Pferden zwischen den äußeren Säulen, Isis-Tyche, Amazonen und Victorien an der Tholos (Platzhalter-Figuren).
- Ad-Deir mit Kammer 11,5 × 11 × 10 m und Tür 4 × 8 m; Qasr al-Bint mit Nordfassade, Vorhalle 29 × 9 × 18 m, 4 Säulen Ø 2 m / 15 m, 27 Stufen, drei Rückräume, Altar 13,5 × 12 × 3 m.
- Temenos-Tor korrigiert: am westlichen Ende der Kolonnadenstraße, östlich des Tempelbezirks, 17 m breit und hoch, Seitentürme, vier Säulen und je sieben Reliefs an der Ostseite.
- Ausrichtungen: Khazneh zum Siq-Ende (63°), Ad-Deir zur Wintersonnenwende-Abendsonne (242,5°), Qasr nach Norden.
- Viewer: Rundgang (W A S D / Pfeiltasten / Tasten am Bildschirm), Boden folgt dem Gelände, Stufen begehbar, Wände blockieren.
- Alle Belege: `daten/belege_details.md`, Abweichungen: `daten/widersprueche.md` Nr. 26–37.

## Abschluss Stufe B (17.12.2026)
- Viewer: Ansichtenliste kompakter (kein Scrollen nötig, zweispaltig bei niedrigen Fenstern; behebt einen schwarzen Bereich über der Liste), Handy-Layout ohne Überdeckung durch die Koordinaten-HUD.
- Kameras „Talkessel“ und „Kolonnadenstraße“ lagen im Gelände und wurden anhand des DEM über das Gelände gelegt (Sichtlinie geprüft).
- Gelände: Sand/Fels-Material nach geglätteter Neigung (2 Nachbarschaftsdurchläufe), weiche Schattierung statt Facetten.
- Offen, weil ohne Quellen: Maße von Figuren/Reliefs, Abstände Tor–Tempel und Altar–Tempel, Kolonnadenlänge, Felsformen am Tor (siehe `daten/luecken.md`).
