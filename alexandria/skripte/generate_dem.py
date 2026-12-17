#!/usr/bin/env python3
"""Erzeugt das 10-m-Geländemodell für Alexandria (synthetische Näherung).

Ausgabe: ../daten/alexandria_10m_dem.asc und ../daten/alexandria_dem_meta.json

Ausdehnung: x −3500 … +3500 m, y −3000 … +3000 m (Knoten, 10 m Schritt).
Der v5-Datensatz hatte nur ±2200 m; Pharos, westliches Heptastadion und
Mareotis-See lagen außerhalb. Die Höhen sind aus den Punkten der Projektdatei
abgeleitet, kein realer Höhendatensatz.

Aufruf:  python3 generate_dem.py
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "daten")

X0, X1, Y0, Y1, STEP = -3500.0, 3500.0, -3000.0, 3000.0, 10.0
xs = np.arange(X0, X1 + STEP / 2, STEP)
ys = np.arange(Y0, Y1 + STEP / 2, STEP)
GX, GY = np.meshgrid(xs, ys)  # Zeile 0 = Süden

COAST_Y = 700.0       # Küste (Östlicher Hafen liegt bei y 710 m, 0 m ü. NN)
LAKE_Y = -2650.0      # Südufer Mareotis-See
ISLAND = (-3180.0, 1520.0, 260.0)            # Pharos-Insel: Mitte, Radius
CAUSEWAY = [(-1923.42, -11.1), (-2351.91, 599.4), (-2875.62, 1265.4)]  # Heptastadion
CAUSEWAY_HALF_W = 90.0


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def gauss(cx, cy, s):
    return np.exp(-((GX - cx) ** 2 + (GY - cy) ** 2) / (2 * s * s))


def seg_dist(px, py, a, b):
    ax, ay = a
    bx, by = b
    vx, vy = bx - ax, by - ay
    t = np.clip(((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy), 0, 1)
    return np.hypot(px - (ax + t * vx), py - (ay + t * vy))


def flatten(z, cx, cy, L, W, az, zt, margin=40.0, blend=60.0):
    """Gelände um ein Rechteck auf die Höhe zt ziehen, weich auslaufend."""
    r = np.radians(az)
    u = np.array([np.sin(r), np.cos(r)])
    v = np.array([-u[1], u[0]])
    dx, dy = GX - cx, GY - cy
    a = dx * u[0] + dy * u[1]
    b = dx * v[0] + dy * v[1]
    ex = np.maximum(np.abs(a) - L / 2 - margin, 0)
    ey = np.maximum(np.abs(b) - W / 2 - margin, 0)
    w = 1 - smooth(np.hypot(ex, ey) / blend)
    return z * (1 - w) + zt * w


def build():
    # Festland: Grundhöhe mit sanfter Welligkeit und den Erhebungen aus den Projektdaten
    land = (4.0 + 1.5 * np.sin(GX / 700.0) * np.cos(GY / 500.0)
            + 11.5 * gauss(-1114.06, -399.6, 220.0)     # Kom el-Dikka (Peak 16,5 m)
            + 14.0 * gauss(-2209.08, -2009.1, 280.0))   # Serapeion-Hügel (Peak 18 m)

    t_coast = smooth((COAST_Y - GY) / 60.0)          # 1 = Land, 0 = Meer
    t_lake = smooth((GY - LAKE_Y) / 60.0)            # 0 = See, 1 = Land
    z = t_coast * (t_lake * land + (1 - t_lake) * -0.8) + (1 - t_coast) * -2.0

    # Pharos-Insel
    d_isl = np.hypot(GX - ISLAND[0], GY - ISLAND[1])
    z = np.where(d_isl < ISLAND[2], 6.0, z)

    # Heptastadion-Damm (überschreibt das Meer)
    d_cw = np.min([seg_dist(GX, GY, CAUSEWAY[i], CAUSEWAY[i + 1]) for i in range(len(CAUSEWAY) - 1)], axis=0)
    z = np.where(d_cw < CAUSEWAY_HALF_W, 3.0, z)

    # Bauflächen einebnen (Höhen aus structures in der Projektdatei)
    z = flatten(z, -2209.08, -2009.1, 150, 120, 0, 18.0)                 # ALX_04 Serapeion
    z = flatten(z, -1114.06, -399.6, 65, 55, 0, 11.0)                    # ALX_05 Theater
    z = flatten(z, -399.92, 488.4, 260, 190, 290, 7.0)                   # ALX_03 Königsviertel
    z = flatten(z, ISLAND[0], ISLAND[1], 60, 60, 0, 12.0, 0, 60)         # ALX_01 Pharos-Sockel
    z = flatten(z, 0.0, 0.0, 1200, 30, 285, 6.0, margin=20, blend=20)    # ALX_06 Kanobos-Straße

    return z


def write_asc(z, path):
    header = (
        f"ncols {len(xs)}\nnrows {len(ys)}\n"
        f"xllcenter {X0:.1f}\nyllcenter {Y0:.1f}\n"
        f"cellsize {STEP:.1f}\nNODATA_value -9999\n"
    )
    rows = np.flipud(z)  # ESRI-ASCII: erste Zeile = Norden
    with open(path, "w", encoding="ascii") as f:
        f.write(header)
        for row in rows:
            f.write(" ".join(f"{v:.2f}" for v in row) + "\n")


def main():
    os.makedirs(DATA, exist_ok=True)
    z = build()
    asc = os.path.join(DATA, "alexandria_10m_dem.asc")
    write_asc(z, asc)
    meta = {
        "description": "Synthetisches 10-m-Geländemodell für Alexandria (Näherung aus den Punkthöhen der Projektdatei, kein realer Höhendatensatz).",
        "generator": "alexandria/skripte/generate_dem.py",
        "grid_shape_ny_nx": [len(ys), len(xs)],
        "step_m": STEP,
        "x_range_m": [X0, X1],
        "y_range_m": [Y0, Y1],
        "anchor": "Knoten (Zellmitte), lokales Koordinatensystem wie in der Projektdatei",
        "elevation_range_m": [round(float(z.min()), 2), round(float(z.max()), 2)],
        "water_level_reference_m": 0.5,
        "sea_floor_m": -2.0,
        "lake_floor_m": -0.8,
        "note": "Erweitert gegenüber v5 (±2200 m) auf ±3500 m x und ±3000 m y, damit Pharos, Heptastadion-Westende und Mareotis-See im Gelände liegen.",
        "open_points": [
            "Realer Höhendatensatz (z. B. Copernicus GLO-30) fehlt; Küstenlinie und Hafen sind Näherungen.",
            "Pharos-Insel: Die Projektdatei nennt 120 m als Inselhöhe; hier 6 m, da 110 m der Turmhöhe entsprechen (siehe daten/korrekturen.md).",
        ],
    }
    with open(os.path.join(DATA, "alexandria_dem_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print("DEM geschrieben:", asc, z.shape, meta["elevation_range_m"])


if __name__ == "__main__":
    main()
