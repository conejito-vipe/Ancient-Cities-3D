---
Thema: Widersprüchliche Daten zwischen Quellen und Ausgangsdatei
Stand: 2026-12-05
Gesamtkonfidenz: B/C
Anzahl Quellen: 4
---

# Widersprüchliche Daten

1. **Gipfelhöhe des Byrsa-Hügels (`carthage_alles_komplett_v5.json`):**
   - Angabe A in Ausgangsdatei: **58 m** ü. NN.
   - Angabe B in Ausgangsdatei: **62 m** ü. NN.
   - Status: Mangels lokalem DEM-Ausschnitt in dieser Sitzung nicht gegen Copernicus DEM / SRTM verifiziert (`unbestätigt`).
2. **Anzahl der Kammern der Zisternen von La Malga:**
   - Angabe A (historische Aufnahme nach Falbe): **15** parallele Zisternenkammern (zzgl. 4 weiteren westlich).
   - Angabe B (weitere Literaturangabe): **24** nebeneinanderliegende Zisternenkammern.
   - Quelle: Wikipedia *Cisterns of La Malga* (`https://en.wikipedia.org/wiki/Cisterns_of_La_Malga`, Zugriff: 2026-12-05).
3. **DEM-Auflösung SRTM für Tunesien:**
   - Globale SRTM-Mission: **1 Bogensekunde (~30 m)** bzw. **3 Bogensekunden (~90 m)** (`https://offnadir-delta.com/blog/digital-elevation-models-dem-comparison`, Zugriff: 2026-12-05).
   - HDX-Datensatz *Tunisia Elevation Model*: **250 m** (`https://data.humdata.org/dataset/tunisia-elevation-model`, Zugriff: 2026-12-05).
4. **Lichtpresets vs. einheitliches Zieldatum (F7):**
   - Die drei Presets aus der Ausgangsdatei (`07:45 / 23°`, `12:30 / 62°`, `17:00 / 19°`) passen unter einheitlicher Zeitzone (UTC+1) nicht zum selben Datum, sondern zu unterschiedlichen Terminen zwischen Ende März und Mitte September (siehe `07_licht/presets_bewertung.md`).
