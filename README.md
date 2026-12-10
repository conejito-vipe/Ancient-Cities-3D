# Ancient-Cities-3D

3D-Modelle antiker Städte, erstellt prozedural mit Blender (Python, `bpy`).

## Ephesos (römische Kaiserzeit, ca. 130–160 n. Chr.)

Stand: Stufe C (Gelände, 27 Bauwerke als Volumen, 10 Monumente im Detail, schematische Wohnhäuser).

| Ordner | Inhalt |
|---|---|
| `ephesos/daten/` | Gesamtdatensatz (JSON, Koordinaten WGS84, lokal in Metern ab Celsus-Bibliothek), synthetisches 10-m-Höhenraster (.asc, 16-bit PNG) |
| `ephesos/modell/` | `ephesos_stufe_a/b/c.blend` (aufeinander aufbauend), `ephesos_stufe_c.glb` (Web/Viewer, 11 MB) |
| `ephesos/skripte/` | `build_stufe_a.py`, `build_stufe_b.py`, `build_stufe_c.py`, `kit_b.py` (Bauteil-Kit: Säule, Gebälk, Giebel, Stufen) |
| `ephesos/renderings/` | Cycles-Renderings je Stufe |

### Monumente im Detail
Celsus-Bibliothek, Großes Theater, Hadrianstempel, Trajansbrunnen, Arkadiane mit Tetrakionion (Stufe B); Domitianstempel, Hafenthermen, Odeon, Tetragonos-Agora, Hanghäuser (Stufe C).

### Bekannte Grenzen
- Das Höhenraster ist synthetisch (kein SRTM/Copernicus), die Gebäudehöhen sind an die Daten angepasst.
- Die Stadtmauer fehlt (Verlauf nicht bekannt).
- Wohnhäuser sind schematische Platzhalter (eigene Sammlung `Stadtgefuege_schematisch`).
- Die Ausrichtung (Azimut) einiger Bauten ist geschätzt.
- Materialien sind prozedural, keine Fototexturen. Details wie Kapitelle und Statuen sind vereinfacht.

### Neu erzeugen
Die Skripte erwarten `bpy` (`pip install bpy`) und die Pfade am Skriptanfang (`DATA`, `JSON`, `KIT`). Reihenfolge: `build_stufe_a.py build <Ordner>` → `build_stufe_b.py build <Ordner>` → `build_stufe_c.py build <Ordner>`; Renderings mit `render` statt `build`.

## Stand (Etappe 5/6)
- `ephesos/modell/ephesos_stufe_e.blend|glb`: aktuelles Gesamtmodell (Detailbauten, Säulenstraßen, angenommene Stadtmauer).
- `ephesos/viewer/`: Web-Viewer (three.js) mit Rundgang in 1./3. Person; `index.template.html` + `views.json` + `model.b64.txt` (gzip+base64 der GLB).
- Stadtmauer-Verlauf ist **angenommen** (Kammlinien des synthetischen Geländes), nicht belegt.

- Texturen: prozedural erzeugt (nahtlos, 512 px), im Viewer triplanar projiziert (Schalter "Texturen"). Quellen für echte CC0-Fotos siehe Projektdokument "ephesos-texturquellen".
