# Alexandria – Eingabedaten

| Datei | Inhalt | Quelle / Status |
|---|---|---|
| `alexandria_alles_komplett_v5.json` | Projektdatensatz (Bauwerke, Koordinaten, PBR-Materialien, Licht, Kameras) | Projektdatei v5, unverändert. Quellen darin meist „unbestätigt“. |
| `alexandria_10m_dem.asc` | Geländemodell, 10 m, ±3500 m × ±3000 m | Synthetisch, erzeugt mit `skripte/generate_dem.py`. Kein realer Höhendatensatz. |
| `alexandria_dem_meta.json` | Metadaten zum DEM | Erzeugt mit dem Skript |
| `korrekturen.md` | Korrekturen, Entscheidungen und offene Punkte zur Datei v5 | Projektarbeit |

Das DEM wird beim Bau in Stufe A auf 20 m vergröbert (`DEC=2`). Die Datei selbst bleibt bei 10 m.
