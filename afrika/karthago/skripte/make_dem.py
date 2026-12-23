"""Erzeugt ein PLATZHALTER-Geländemodell (ESRI ASCII) aus den Gipfelpunkten der Quelldatei.
Aufruf: python3 make_dem.py  (ERSATZ: die Bauskripte nutzen seit 17.12.2026 dem_copernicus_glo30_16m.asc)
Die Datei ist KEIN gemessenes DEM. Gipfel (Byrsa, Jebel Khawi) und Küste (Höhe 0) werden
mit Gauß-Glocken interpoliert. Ersetzen, sobald ein echtes DEM (z. B. Copernicus) vorliegt."""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "daten")
J = json.load(open(os.path.join(DATA, "karthago_alles_komplett_v5.json")))["ephesus_3d_master"]

N, STEP = 201, 16.0                        # Quelle: "step_m 10" widerspricht x-/y-Range ±1600 bei 201 Punkten; hier 16 m (deckt ±1600 ab)
X0, Y1 = -1600.0, 1600.0                         # Westkante, Nordkante (lokal, m)
xs = X0 + STEP * np.arange(N)
ys = Y1 - STEP * np.arange(N)                    # Zeile 0 = Norden (1600 bis -1600)
GX, GY = np.meshgrid(xs, ys)

# Gipfel aus der Quelldatei (lokale Koordinaten, Höhe, Glockenbreite in m)
peaks = [
    (J["terrain_peaks"][0]["local_x_m"], J["terrain_peaks"][0]["local_y_m"], J["terrain_peaks"][0]["peak_elevation_m"], 320.0),
    (J["terrain_peaks"][1]["local_x_m"], J["terrain_peaks"][1]["local_y_m"], J["terrain_peaks"][1]["peak_elevation_m"], 380.0),
]
H = np.zeros((N, N))
for px, py, ph, sig in peaks:
    d2 = (GX - px) ** 2 + (GY - py) ** 2
    H = np.maximum(H, ph * np.exp(-d2 / (2 * sig * sig)))
H = np.round(np.clip(H, 0, 65), 2)
H[H < 0.5] = 0.0                                  # Meeresniveau

out = os.path.join(DATA, "dem_platzhalter_16m.asc")
with open(out, "w") as f:
    f.write(f"ncols {N}\nnrows {N}\nxllcorner {X0 - STEP/2}\nyllcorner {Y1 - (N-1)*STEP - STEP/2}\n"
            f"cellsize {STEP}\nNODATA_value -9999\n")
    for row in H:
        f.write(" ".join(f"{v:.2f}" for v in row) + "\n")
print("DEM geschrieben:", out, "max", H.max(), "Land-Anteil", round((H > 0).mean(), 3))
