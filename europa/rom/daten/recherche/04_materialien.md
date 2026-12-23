# 04 Materialien und Texturen

## Materialfarben (JSON, PBR)
Die Hex- und RGB-Werte der sieben JSON-Materialien sind in keiner Quelle belegt. Sie gelten als Richtwerte (niedrig). Vor dem Shader-Einsatz an Referenzfotos prüfen.

| ID | Material | Konfidenz Farbwert | Hinweis |
|---|---|---|---|
| MAT_TRAVERTINE_ROMAN | Travertin | niedrig | Herkunft Tivoli belegt (JSON), Farbe nicht |
| MAT_BRICK_OPUS_LATERICIUM | Ziegelmauerwerk | niedrig | Ziegelverblendung belegt (Opus latericium) |
| MAT_MARBLE_WHITE_CARRARA | Carrara-Marmor | niedrig | Material belegt, Farbe nicht |
| MAT_MARBLE_COLORED_IMPERIAL | Buntmarmor | niedrig | Porphyr, Giallo Antico, Pavonazzetto belegt (Opus sectile) |
| MAT_BASALT_SELCIO_PAVEMENT | Selce-Basalt | mittel | Belegt als dunkles Hartgestein der Via Sacra; Farbe nicht |
| MAT_TIBER_WATER | Tiber-Wasser | niedrig | keine Quelle |
| MAT_PLASTER_ROMAN | Kalkputz/Tectorium | niedrig | keine Quelle |

## Texturquellen (lizenzgeprüft)
- ambientCG: CC0, keine Nennung nötig. https://ambientcg.com/ (geprüft 16.12.2026)
- Poly Haven: CC0, keine Nennung nötig. https://polyhaven.com/license (geprüft 16.12.2026)
- Konkrete Assets (Name, Auflösung, URL je Material) noch nicht ausgewählt. Die Sandbox kann die Download-Seiten nicht laden; die bisherige Ephesos-Arbeit nutzt prozedurale Texturen.

## Vegetation (Literaturhinweise, nicht vollständig geprüft)
- Pinus pinea und Zypressen in römischen Gärten: Literatur vorhanden, z. B. Bartoli et al. 2024, Plants 13/77 (Villa Montalto) https://mdpi.com/2223-7747/13/1/77 (Inhalt nicht gelesen; Konfidenz mittel-niedrig).
- Quercus ilex und Laurus nobilis: nicht geprüft.

## Farbmessung, zweite Runde (17.12.2026)
Messwerte und Faktoren: `04_farbmessung.json`. Alle Werte sind Richtwerte (Licht, Verwitterung, Kamera).

| Material | Fotoquelle (Wikimedia Commons) | Ziel sRGB | Textur | Faktor linear |
|---|---|---|---|---|
| Travertin | Colosseo 2020.jpg (Grauwelt) | 181 / 149 / 125 | Travertine001 (165 / 153 / 130) | 1,22 / 0,94 / 0,92 |
| Carrara-Marmor | Trajan column (Rome) September 2015-1.jpg | 208 / 207 / 197 | Marble001 (224 / 221 / 215) | 0,85 / 0,86 / 0,82 |
| Buntmarmor/Granit (Pantheon-Säulen) | Pantheon Rome exterior 2015.JPG (Grauwelt Fassade) | 128 / 134 / 132 | Marble012 (173 / 173 / 182) | 0,51 / 0,57 / 0,49 |

- Fehler behoben: Die Carrara-Textur `Marble006` war fast schwarz (Mittel 25 / 25 / 25). Ersetzt durch `Marble001`.
- Ziegel, Putz und Basalt: keine passenden Fotos gemessen, Werte unverändert.
- Im Viewer gelten Faktoren im sRGB-Verhältnis (Travertin 1,10 / 0,97 / 0,96; Marmor 0,93 / 0,94 / 0,92; Granit 0,74 / 0,77 / 0,73), weil die Vorlage Texturen ohne sRGB-Umrechnung lädt.
