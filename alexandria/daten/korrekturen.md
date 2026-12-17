# Alexandria – Korrekturen und offene Punkte zur Datei v5

Stand: 17.12.2026. Ausgangsdatei: `alexandria_alles_komplett_v5.json` (unverändert übernommen).
Die Modellierung in Stufe A verwendet die unten genannten Entscheidungen.

## Korrigiert bzw. ersetzt in Stufe A

| # | Thema | Datei v5 | Umsetzung in Stufe A | Grund |
|---|---|---|---|---|
| 1 | Geländeausdehnung | ±2200 m | ±3500 m (x), ±3000 m (y) in `alexandria_10m_dem.asc` | Pharos (x −3180), Heptastadion-Westende (x −2876) und Mareotis (y −2786) lagen außerhalb |
| 2 | Pharos-Inselhöhe | `peak_elevation_m: 120` | Insel 6 m, Turm steht auf Sockel 12 m | 120 m entspricht der Turmhöhe (110 m) plus Sockel, nicht dem Gelände |
| 3 | Kanobos-Straße Länge | Struktur 1200 m, Wegpunkte ca. 3900 m | 1200 m (Strukturdatensatz) | Die Wegpunkte weichen ab; offen, siehe unten |
| 4 | Kanobos-Straße Breite | Struktur 30 m, Achse 24 m | 24 m Fahrbahn + 3 m Kolonnade je Seite (= 30 m) | Beides ist vereinbar, wenn die Kolonnaden zählen |
| 5 | Gittermaß Modell | 10 m | 20 m (Export) | Dateigröße glTF ca. 10 MB statt ca. 36 MB; 10-m-Raster bleibt in `daten/` |
| 6 | Theater Kom el-Dikka | „römisch“, Zeitfenster 3. Jh. v. – 2. Jh. n. Chr. | Modell gekennzeichnet als `SPAETANTIK` | Datierung spätantik (ca. 4.–5. Jh. n. Chr.), außerhalb des Zeitfensters |

## Offen (nicht geklärt, in Stufe A nur als Näherung)

- **Küstenlinie:** Die Küste ist eine Näherung (y ≈ 700 m). Realer Höhendatensatz fehlt (z. B. Copernicus GLO-30).
- **Heptastadion-Breite 180 m:** Aus der Datei übernommen, nicht belegt. Quelle prüfen.
- **Stadtmauer:** Im Namen von ALX_06 erwähnt, aber kein Datensatz. In Stufe A nicht gebaut.
- **Serapeion:** Lage und Podesthöhe nach Grabungsplänen prüfen. Obelisken sind Platzhalter (3 × 3 m, 18 m).
- **Königsviertel:** Vier Hallenblöcke sind Platzhalter, keine belegten Grundrisse.
- **Theater Kom el-Dikka:** Cavea als massiver Halbring, nicht gestuft. Für Stufe B mit Sitzstufen neu aufbauen.
- **Sonnenstände:** Die Werte der Lichtpresets sind übernommen, aber nicht gegen einen Sonnenstandsrechner geprüft.
- **Kameras:** Die Presets aus der Datei sind übernommen. Die Blickachse der Pharos-Kamera trifft den Turm nicht direkt (Ziel liegt bei x −1800 m, der Turm bei x −3180 m).

Quellen und Sicherheitsgrade werden mit der Recherche (siehe `00_auftrag`-Paket) nachgetragen.

## Stufe B (Details, Texturen, Viewer)

- Texturen sind prozedural erzeugt (`skripte/generate_textures.py`), keine externen Fotos. Damit entfallen Lizenzfragen, die Muster sind aber Platzhalter.
- Kulisse: rund 4000 Wohnhäuser und 220 Palmen als schematische Platzhalter. Ihre Lage ist eine Näherung auf Basis des Stadtrasters, nicht belegt.
- Theater: Sitzreihen sind als zehn Stufen modelliert, weiterhin spätantik gekennzeichnet.
- Serapeion-Treppe, Peristyl und Architrav sind Näherungen ohne Quelle.
- Stadtmauer bleibt ungebaut.
