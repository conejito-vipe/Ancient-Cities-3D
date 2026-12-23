"""Ancient ground model for Rome as interpolation between elevation anchors.

Anchors: JSON elevations at landmarks and road axes (only Palatine is source-verified, 51.20 m;
the rest are the data set's own values, unverified). Interpolation: thin-plate spline, smoothing 1.0.
Limit: no ancient DEM exists in the sources. This is a coarse model, not a survey.
Output: europa/rom/daten/rom_dem_antik_stuetzpunkte_10m.asc, _heightmap_16bit.png, _meta.json
"""
import json
import os

import numpy as np
from PIL import Image
from scipy.interpolate import RBFInterpolator

X0, X1, Y0, Y1, STEP = -1200.0, 1400.0, -1000.0, 1100.0, 10.0
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "daten"))

# (name, x, y, z, status)
ANCHORS = [
    ("Palatin", 182.31, -377.4, 51.20, "quelle"),
    ("Kapitol", -174.02, 66.6, 45.5, "abgeleitet"),  # 39 m above mean Tiber (Platner/Ashby) + 6.5 m
    ("Forum Romanum", 0.0, 0.0, 14.0, "quelle"),  # Augustan travertine pavement, 14 m a.s.l. (Platner/Ashby)
    ("Kolosseum", 571.78, -255.3, 18.0, "json"),
    ("Titusbogen", 265.17, -199.8, 18.0, "json"),
    ("Trajansforum", -91.15, 366.3, 22.0, "json"),
    ("Circus Maximus", 33.15, -710.4, 12.0, "json"),
    ("Pantheon", -696.08, 677.1, 15.0, "quelle-bereich"),  # Campus Martius 10-15 m a.s.l. (Platner/Ashby)
    ("Tiber Achse N", -621.5, 111.0, 7.0, "quelle-bereich"),  # Tiber floodplain 6-8 m a.s.l.
    ("Tiber Achse M", -563.49, -144.3, 7.0, "quelle-bereich"),
    ("Tiber Achse S", -505.49, -444.0, 7.0, "quelle-bereich"),
    ("Via Sacra W", -99.44, 44.4, 18.0, "json"),
    ("Via Sacra M", 248.6, -133.2, 15.5, "json"),
]


def main():
    pts = np.array([[a[1], a[2]] for a in ANCHORS])
    vals = np.array([a[3] for a in ANCHORS])
    rbf = RBFInterpolator(pts, vals, kernel="thin_plate_spline", smoothing=1.0)
    xs = np.arange(X0, X1 + STEP / 2, STEP)
    ys = np.arange(Y1, Y0 - STEP / 2, -STEP)
    gx, gy = np.meshgrid(xs, ys)
    z = rbf(np.column_stack([gx.ravel(), gy.ravel()])).reshape(gx.shape)
    z = np.maximum(z, 5.0)  # no value below the Tiber level
    asc = os.path.join(DATA, "rom_dem_antik_stuetzpunkte_10m.asc")
    with open(asc, "w", encoding="ascii") as f:
        f.write(f"ncols {z.shape[1]}\nnrows {z.shape[0]}\nxllcorner {X0}\nyllcorner {Y0}\n"
                f"cellsize {STEP}\nNODATA_value -9999\n")
        for row in z:
            f.write(" ".join(f"{v:.2f}" for v in row) + "\n")
    zmin, zmax = float(z.min()), float(z.max())
    zn = (z - zmin) / max(zmax - zmin, 1e-6)
    Image.fromarray((zn * 65535).round().astype(np.uint16)).save(
        os.path.join(DATA, "rom_dem_antik_stuetzpunkte_10m_heightmap_16bit.png"))
    meta = {
        "method": "Thin-plate spline through elevation anchors, 10 m grid, minimum 5 m",
        "anchors": [{"name": n, "xy_m": [x, y], "elev_m": z_, "status": s} for n, x, y, z_, s in ANCHORS],
        "status_legend": {"quelle": "source-verified", "quelle-bereich": "source range, mid value used", "abgeleitet": "derived from a source", "json": "data-set value, not verified"},
        "elevation_range_m": [round(zmin, 2), round(zmax, 2)],
        "caveat": "Coarse model. Anchors: Palatine, Forum, Kapitol (derived), Pantheon and Tiber from sources; others from the data set. Hill slopes are interpolated, not measured.",
        "tool": "europa/rom/skripte/dem_antik_stuetzpunkte.py",
    }
    with open(os.path.join(DATA, "rom_dem_antik_stuetzpunkte_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps({"range": [round(zmin, 2), round(zmax, 2)]}))


if __name__ == "__main__":
    main()
