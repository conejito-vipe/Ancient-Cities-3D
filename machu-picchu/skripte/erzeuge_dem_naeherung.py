"""Builds an APPROXIMATE 10 m elevation grid for Machu Picchu from the anchor points in the data file.

This is NOT a real DEM. The referenced heightmap files were not delivered, so the terrain is
interpolated (inverse-distance weighting, power 2) from: the four terrain peaks, the seven
structure base elevations, the road waypoints and four 2020 m edge anchors.

Run:  python3 -I erzeuge_dem_naeherung.py
Out:  daten/machu_picchu_dem_naeherung_10m.asc  (ESRI ASCII grid, row 0 = north)
Input: daten/machu_picchu_alles_komplett_v5.json
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "daten")
J = json.load(open(os.path.join(DATA, "machu_picchu_alles_komplett_v5.json")))["ephesus_3d_master"]

pts = []
for p in J["terrain_peaks"]:
    pts.append((p["local_x_m"], p["local_y_m"], p["peak_elevation_m"]))
for s in J["structures"]:
    pts.append((s["local_x_m"], s["local_y_m"], s["elevation_m"]))
for r in J["road_axes"]:
    for w in r["waypoints_local"]:
        pts.append((w["x"], w["y"], w["z"]))
for x in (-800.0, 800.0):
    for y in (-900.0, 900.0):
        pts.append((x, y, 2020.0))

STEP, X0, X1, Y0, Y1 = 10.0, -800.0, 800.0, -900.0, 900.0
xs = np.arange(X0, X1 + STEP / 2, STEP)            # 161 columns
ys = np.arange(Y1, Y0 - STEP / 2, -STEP)           # 181 rows, north first
X, Y = np.meshgrid(xs, ys)

num = np.zeros_like(X)
den = np.zeros_like(X)
for px, py, pz in pts:
    w = 1.0 / ((X - px) ** 2 + (Y - py) ** 2 + 1.0)   # +1 m² avoids division by zero at anchors
    num += w * pz
    den += w
Z = num / den

out = os.path.join(DATA, "machu_picchu_dem_naeherung_10m.asc")
header = (f"ncols {len(xs)}\nnrows {len(ys)}\nxllcorner {X0}\nyllcorner {Y0}\n"
          f"cellsize {STEP}\nNODATA_value -9999\n")
with open(out, "w") as f:
    f.write(header)
    np.savetxt(f, Z, fmt="%.2f")
print("geschrieben:", out, "min", round(Z.min(), 1), "max", round(Z.max(), 1), "anker", len(pts))
