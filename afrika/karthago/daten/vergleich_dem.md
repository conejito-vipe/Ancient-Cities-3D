# Vergleich Gelände: Platzhalter vs. Copernicus GLO-30

Stand 17.12.2026. Werte in m ü. NN, lokal interpoliert. Quelle: `karthago_alles_komplett_v5.json` (Spalte JSON), `dem_platzhalter_16m.asc`, `dem_copernicus_glo30_16m.asc` (DSM, 30 m, Tile N36 E010).

| ID | Punkt | JSON | Platzhalter | Copernicus | Diff. Copernicus − JSON |
|---|---|---|---|---|---|
| CAR_01 | Byrsa-Zitadelle, Tempel des Eshmun & R | 55.0 | 58.0 | 48.2 | -6.8 |
| CAR_02 | Punische Häfen (Kriegshafen Cothon & H | 1.5 | 3.0 | 5.7 | +4.2 |
| CAR_03 | Antoninus-Pius-Thermen (Römische Großt | 6.0 | 1.5 | 18.1 | +12.1 |
| CAR_04 | Römisches Theater & Amphitheater von K | 34.0 | 19.9 | 12.7 | -21.3 |
| CAR_05 | Tophet & Punisches Wohn- / Handwerkerv | 16.0 | 24.5 | 12.6 | -3.4 |
| CAR_06 | Stadtbefestigung, Decumanus/Cardo-Stra | 28.0 | 55.4 | 58.9 | +30.9 |
| Gipfel/Küste | Byrsa-Hügel / Zitadellen- & Tempelplat | 58.0 | 58.0 | 48.2 | -9.8 |
| Gipfel/Küste | Jebel Khawi / Nordwestliches Höhenplat | 62.0 | 62.0 | 8.2 | -53.8 |
| Gipfel/Küste | Punische Häfen (Kriegshafen & Handelsh | 0.0 | 3.0 | 5.7 | +5.7 |
| Gipfel/Küste | Golf von Tunis / Küstenlinie (Osten) | 0.0 | 0.1 | 10.1 | +10.1 |

## Flächenstatistik (Modellraster 201×201, 16 m)

| | Platzhalter | Copernicus |
|---|---|---|
| Minimum | 0.0 | 0.0 |
| Maximum | 62.0 | 67.8 |
| Mittel | 8.2 | 14.8 |
| Anteil Land (> 0 m) | 50 % | 82 % |

Hinweise: Copernicus ist ein DSM (Gebäude und Vegetation sind enthalten), der Platzhalter ist glatt interpoliert.
Negative Copernicus-Werte (Wasser) sind auf 0 m gesetzt.
