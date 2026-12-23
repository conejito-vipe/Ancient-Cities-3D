# Petra: Eingangsdaten und Quellen

Stand: 17.12.2026. Status: Planung, kein Modell.

| Datei | Inhalt | Quelle |
|---|---|---|
| `petra_alles_komplett_v5.json` | Gesamtdatensatz v5: Bauten PET_01 bis PET_06, Straßenachsen, PBR-Materialien, Licht, Kameras, DEM-Metadaten, Prio-1–5-Quellen | Vom Nutzer bereitgestellt (Upload), Stand 05.12.2026. Nicht aus einer Vermessung. |

## Bekannte Lücken (laut Datensatz selbst)
- Kein verifiziertes GeoTIFF für das Gelände (PRIO 1).
- Keine vollständigen Bauaufnahmen oder Einzelmaße mit CC-Lizenz (PRIO 2/3).
- Das 10-m-DEM ist synthetisch approximiert. Die Höhenzuordnung (Basis 785 m, Displacement 280 m) ist zu prüfen.

## Nächste Schritte
1. Recherche nach `recherche_auftrag.md` (Gebäude, Gelände, Materialien, Licht, Quellen).
2. Echte Höhendaten für den Talkessel beschaffen und gegen die Bauten prüfen.
3. Erst danach Blender-Skripte in `skripte/` anlegen.

## Stand der Recherche (17.12.2026)
- Gebäude PET_01 bis PET_06: erste Stufe fertig (`gebaeude/`).
- Gelände: `gelaende.md`, DEM `petra_dem_cop30_10m.asc` (Copernicus).
- Materialien: `materialien.md`. Vegetation: `vegetation.md`. Sonnenstand: `sonnenstand.csv`.
- Quellen: `quellen.csv`. Widersprüche: `widersprueche.md`. Lücken: `luecken.md`.
