"""Vergleicht das Platzhalter-Gelände mit Copernicus GLO-30 an den Punkten der Quelldatei.
Aufruf: python3 -I skripte/vergleich_dem.py   -> schreibt daten/vergleich_dem.md"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
D = os.path.join(ROOT, "daten")
J = json.load(open(os.path.join(D, "karthago_alles_komplett_v5.json")))["ephesus_3d_master"]
PH = np.loadtxt(os.path.join(D, "dem_platzhalter_16m.asc"), skiprows=6)
CO = np.loadtxt(os.path.join(D, "dem_copernicus_glo30_16m.asc"), skiprows=6)
N, STEP, X0, Y1 = 201, 16.0, -1600.0, 1600.0


def sample(G, x, y):
    fj = min(max((x - X0) / STEP, 0), N - 1.001); fi = min(max((Y1 - y) / STEP, 0), N - 1.001)
    i, j = int(fi), int(fj); a, b = fi - i, fj - j
    return float(G[i, j] * (1 - a) * (1 - b) + G[i + 1, j] * a * (1 - b) + G[i, j + 1] * (1 - a) * b + G[i + 1, j + 1] * a * b)


rows = []
for s in J["structures"]:
    x, y = s["local_x_m"], s["local_y_m"]
    rows.append((s["id"], s["name"][:38], s["elevation_m"], sample(PH, x, y), sample(CO, x, y)))
for p in J["terrain_peaks"]:
    x, y = p["local_x_m"], p["local_y_m"]
    rows.append(("Gipfel/Küste", p["name"][:38], p["peak_elevation_m"], sample(PH, x, y), sample(CO, x, y)))

out = ["# Vergleich Gelände: Platzhalter vs. Copernicus GLO-30", "",
       "Stand 17.12.2026. Werte in m ü. NN, lokal interpoliert. Quelle: `karthago_alles_komplett_v5.json` (Spalte JSON), "
       "`dem_platzhalter_16m.asc`, `dem_copernicus_glo30_16m.asc` (DSM, 30 m, Tile N36 E010).", "",
       "| ID | Punkt | JSON | Platzhalter | Copernicus | Diff. Copernicus − JSON |", "|---|---|---|---|---|---|"]
for r in rows:
    out.append(f"| {r[0]} | {r[1]} | {r[2]:.1f} | {r[3]:.1f} | {r[4]:.1f} | {r[4] - r[2]:+.1f} |")
out += ["", "## Flächenstatistik (Modellraster 201×201, 16 m)", "",
        "| | Platzhalter | Copernicus |", "|---|---|---|",
        f"| Minimum | {PH.min():.1f} | {CO.min():.1f} |",
        f"| Maximum | {PH.max():.1f} | {CO.max():.1f} |",
        f"| Mittel | {PH.mean():.1f} | {CO.mean():.1f} |",
        f"| Anteil Land (> 0 m) | {(PH > 0).mean() * 100:.0f} % | {(CO > 0).mean() * 100:.0f} % |",
        "", "Hinweise: Copernicus ist ein DSM (Gebäude und Vegetation sind enthalten), der Platzhalter ist glatt interpoliert.",
        "Negative Copernicus-Werte (Wasser) sind auf 0 m gesetzt.", ""]
open(os.path.join(D, "vergleich_dem.md"), "w").write("\n".join(out))
print("\n".join(out))
