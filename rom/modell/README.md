# rom/modell

- `rom_stufe_a.blend`: Blockout (Blender). Gelände, 8 Bauwerke als Volumen, Straßen, Tiber als Wasserband, Kameras, Sonne.
- `rom_stufe_a.glb`: gleicher Stand als glTF.

Erzeugt mit `rom/skripte/build_stufe_a.py` aus `rom/daten/rom_daten_v6.json` und `rom/daten/rom_dem_antik_stuetzpunkte_10m.asc`.

Bekannte Punkte im Blockout:
- Gebäude sitzen auf dem höchsten Punkt des Fußabdrucks (Gelände wird nicht abgetragen).
- Unbelegte Maße sind Richtwerte mit `_RW` im Objektnamen: Pantheon-Portikus, Basilica Ulpia, Trajansthermen (Höhe 12 m).
- Circus Maximus liegt im Stützpunkt-Tal und wird vom Gelände teilweise verdeckt. Geometrie ist geprüft (Bounding Box stimmt), Sichtprüfung offen.
- Keine Innenräume, keine Details, keine Texturen. Materialfarben sind Richtwerte.

## Stufe B
- `rom_stufe_b.blend` / `rom_stufe_b.glb`: Details auf Stufe A. Säulenhallen Trajansforum und Forum, Pantheon-Säulen (16, 14 m, MIT), Circus-Spina, Metae und Obelisk, Kolosseum-Pilaster (4 Geschosse, je 80), Aula Regia, Bäume.
- Erzeugt mit `rom/skripte/build_stufe_b.py`. Alle Richtwerte haben `_RW` im Namen. Platzierungen sind typologisch, nicht belegt.

## Stufe C
- `rom_stufe_c.blend` / `rom_stufe_c.glb`: Stufe B mit Texturen (CC0, ambientCG, 1K JPG, in `textures/`) und Pantheon-Rotunde als Hohlring mit Innenboden (`Pantheon_Innenboden_RW`).
- Erzeugt mit `rom/skripte/build_stufe_c.py`. Texturen mit `rom/skripte/texturen_holen.py` geladen. Fehlt eine Textur, greift die Richtwertfarbe.
- Materialzuordnung: Travertin (Trajansforum, Forum), Ziegel/Opus Latericium, Carrara-Marmor, Buntmarmor (Pantheon-Innenboden), Basalt-Pflaster (Via Sacra), Putz (Aula Regia).
- Lizenz: ambientCG, CC0, keine Namensnennung nötig. Quelle je Textur im Skript.
- Innenräume über das Pantheon hinaus sind nicht gebaut (Stufe D, offen).

## Stufe D
- `rom_stufe_d.blend` / `rom_stufe_d.glb`: Stufe C mit Innenräumen (Richtwerte, `_RW`).
- Pantheon: Rotunde korrigiert (Innen-Ø 43,3 m, Wand 6 m, Außen-Ø 55,3 m); Innenkuppel mit Oculus Ø 9,1 m (`Pantheon_Kuppel_Innen_RW`); Innenboden r 21,65 m.
- Kolosseum: Block ersetzt durch vier Ränge (je 12 m hoch, Innenkontur 8 m nach außen je Rang); Arena-Sand (`Kolosseum_Arena_RW`).
- Basilica Ulpia: Vollkörper ersetzt durch vier Wände (3 m), Boden und zwei Säulenreihen (je 9, Höhe 17 m). Kein Dach (Schnitt).
- Erzeugt mit `rom/skripte/build_stufe_d.py`. Die Innenkuppel hat nach innen zeigende Normalen und wird nicht neu berechnet.
- Viewer: `rom/viewer/` (Skript `rom/skripte/build_viewer.py`, Vorlage aus der Viewer-Vorlage der Projektfamilie). Texturen: ambientCG (CC0) als `tex/tex_<art>.jpg`.
