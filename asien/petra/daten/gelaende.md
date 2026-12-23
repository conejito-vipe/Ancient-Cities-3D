# Gelände und Höhen

Stand: 17.12.2026.

## Quelle
- **Copernicus DEM GLO-30** (30 m, Oberflächenmodell), Kachel `Copernicus_DSM_COG_10_N30_00_E035_00_DEM.tif`.
  https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N30_00_E035_00_DEM/Copernicus_DSM_COG_10_N30_00_E035_00_DEM.tif
  Lizenz: Copernicus, freie Nutzung. Auflösung 30 m, hier auf 10 m umgerechnet (bilinear).
- Ergebnis: `petra_dem_cop30_10m.asc`, 281 × 281 Zellen, ±1400 m um 30,3285 N / 35,4444 E. Skript: `skripte/lade_dem_copernicus.py`.
- Das Oberflächenmodell enthält keine Bebauung, wohl aber Vegetation. Für Petra mit geringer Vegetation vertretbar.

## Abweichungen zur v5-Datei (wichtig)
| Stelle | v5 | Copernicus (Mittel um Position) | Differenz |
|---|---|---|---|
| Talboden Mitte (0, 0) | 810 m | 889 m | +79 m |
| Khazneh (682, −699) | 805 m | 1022 m | +217 m |
| Ad-Deir (−1143, 888) | 1030 m (Plateau 1065 m) | 1011 m | −19 m |
| Theater (365, −411) | 808 m | 915 m | +107 m |
| Qasr al-Bint (−250, 78) | 812 m | 875 m | +63 m |
| Königsgräber (394, 111) | 825 m | 914 m | +89 m |
| Gesamtbereich min/max | 785–1065 m | 830–1191 m | |

Die v5-Höhen sind nicht mit dem realen Gelände vereinbar. Die v5-Werte erkläre ich als Platzhalter. Die Modellierung nutzt die Copernicus-Höhen am Bauplatz (bodenfolgend), damit Bauten am Hang sitzen.

**Offene Entscheidung:** Ob die Höhen des Auftraggebers oder die DEM-Werte gelten sollen. Empfehlung: DEM-Werte, da gemessene Daten. v5 bleibt als Referenz.

## Weitere Gelände-Befunde
- Siq: Schlucht östlich, Sohle nach Copernicus um 1000 m am Ostzugang (Sample Siq-Ost: 1008 m).
- Wasserkanäle, Zisternen, Staudämme: nicht im DEM als Detail erfassbar, nur grob.
- Geologie: Sandstein, Bänderung. Rosa bis rot, mit Eisenoxid- und Manganbändern (Quelle siehe `materialien.md`).

## Offen
1. Höhen und Basis bestätigen (siehe Entscheidung oben).
2. Siq-Profil in Breite und Tiefe (nur aus Vermessung oder Foto ableitbar).
3. Ob die Kolonnadenstraße (ca. 6 m Fahrbahn, mit Gehwegen) auf dem DEM-Niveau liegt, prüfen.
