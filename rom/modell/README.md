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
