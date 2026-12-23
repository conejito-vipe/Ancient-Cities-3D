# 01 Gelände

## Gewählte Quelle: Copernicus DEM GLO-30 (real, 30 m)
- Kachel N41 E012, Quelle: AWS Open-Data-Bucket `copernicus-dem-30m` (Kachel `Copernicus_DSM_COG_10_N41_00_E012_00_DEM`).
- Quelle-Seite: https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
- Lizenz: frei (Copernicus). Nennung bei Weitergabe nötig: "DLR e.V. (2010–2014) und Airbus Defence and Space GmbH (2014–2018), bereitgestellt unter COPERNICUS durch die Europäische Union und ESA". Bei Bearbeitung: Hinweis "produced using Copernicus WorldDEM-30" mit denselben Angaben.
- Konfidenz: hoch für die Datenquelle, mittel für die Eignung als Antikes Gelände.

## Wichtig: Es ist eine Oberflächen-Höhe (DSM)
GLO-30 enthält Gebäude und Vegetation. Die Werte an Landmarken liegen deshalb über der antiken Bodenhöhe:

| Punkt | JSON (m ü. NN) | GLO-30 am Punkt (m) | Bewertung |
|---|---|---|---|
| Palatin | 51 | 48,4 | Quellenwert 51,20 m ü. NN (Platner/Ashby 1929) |
| Kapitol | 48 | 45,4 | Quelle für 48 nicht geprüft |
| Forum | 15 | 12,9 | Bodenhöhe mit Bebauung nicht vergleichbar |
| Kolosseum | 18 | 20,7 | DSM |
| Pantheon | 15 | 35,1 | DSM mit Bebauung |
| Tiber | 6–7 | 16,8 | DSM mit Ufermauern und Bebauung |

Ergebnis: Das Raster beschreibt die heutige Oberfläche. Für das antike Gelände sind die JSON-Werte oder eine Korrektur nötig.

## Raster
- Erzeugt mit `europa/rom/skripte/dem_aus_copernicus.py`, Gitter wie in der JSON: 261 × 211 Zellen, 10 m, x −1200…1400, y −1000…1100 m.
- Höhe: 5,5…78,5 m. Ausgabe: `rom_dem_copernicus_10m.asc`, `rom_dem_copernicus_10m_heightmap_16bit.png`, `rom_dem_copernicus_meta.json`.
- Der Aventin (y −1110) liegt außerhalb des Rasters. Die Kachel reicht aber über ihn hinaus; ein Erweitern des Rasters ist möglich.

## Tiber-Ufer (antik)
- Nicht gefunden. Die Wikipedia-Seite zum Tiber nennt nur die Flut von 1557 (19 m ü. NN). Die Angabe 6–7 m der JSON ist unbelegt (niedrig).
- Quelle für Vergleich: https://en.wikipedia.org/wiki/Tiber (Abruf 16.12.2026).

## Alternative
- TINITALY 1.1 (10 m, INGV): CC BY 4.0, Zitierpflicht: Tarquini S., Isola I., Favalli M., Battistini A., Dotta G. (2023), TINITALY v1.1, DOI 10.13127/tinitaly/1.1. Quelle: https://tinitaly.pi.ingv.it/Download_Area1_1.html. Abdeckung Rom nicht bestätigt (Kachelkarte prüfen). Mit einem echten 10-m-Datensatz wäre das Raster besser.
