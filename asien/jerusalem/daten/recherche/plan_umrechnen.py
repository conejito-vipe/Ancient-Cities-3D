#!/usr/bin/env python3
"""Converts pixel readings from public-domain plans into local metres (x east, y north).

    python3 plan_umrechnen.py      # needs numpy; run inside daten/recherche/

Reads   plan_abgriffe.json (readings and control points), ../jerusalem_dem_cop30.asc
Writes  hoehenpunkte.csv   rock levels after Warren (1884), compared with today's surface
        mauern_strassen.csv vertices of city walls and streets after Warren and Bliss/Dickie (1898)
Control points come from OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0)."""
import csv, json, math, os
import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))
LAT0, LON0 = 31.7781, 35.2358
J = json.load(open("plan_abgriffe.json"))


def ll(x, y):
    return round(LAT0 + y / 110860, 6), round(LON0 + x / (111320 * math.cos(math.radians(LAT0))), 6)


def similarity(g):
    m, r = [], []
    for (u, v), (x, y) in g:
        m += [[u, v, 1, 0], [-v, u, 0, 1]]
        r += [x, y]
    a, b, c, d = np.linalg.lstsq(np.array(m, float), np.array(r, float), rcond=None)[0]
    return np.array([[a, b], [b, -a], [c, d]])


def affine(g):
    p = np.array([[*q, 1] for q, _ in g], float)
    return np.linalg.lstsq(p, np.array([q for _, q in g], float), rcond=None)[0]


T = {}
for k, g in J["passpunkte"].items():
    T[k] = (affine if k.startswith("bliss") else similarity)(g)
    e = np.array([[*q, 1] for q, _ in g], float) @ T[k] - np.array([q for _, q in g], float)
    print(f"{k}: {len(g)} control points, rms {np.sqrt((e ** 2).sum(1).mean()):.1f} m")
rows = open("../jerusalem_dem_cop30.asc").read().split("\n")[6:]
Z = np.array([[float(a) for a in r.split()] for r in rows if r.strip()])


def dem(x, y):
    c, r = (x + 1500) / 15, (1500 - y) / 15
    i, j = min(int(r), 199), min(int(c), 199)
    f, g = r - i, c - j
    return Z[i, j] * (1 - f) * (1 - g) + Z[i, j + 1] * (1 - f) * g + Z[i + 1, j] * f * (1 - g) + Z[i + 1, j + 1] * f * g


with open("hoehenpunkte.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow("id,lage,lat,lon,x_m,y_m,fels_fuss,fels_m,heute_dhm_m,differenz_m,art,quelle,konfidenz".split(","))
    for n, (t, u, v, ft, a, name) in enumerate(J["fels"], 1):
        x, y = np.array([u, v, 1]) @ T[t]
        z, h = ft * .3048, dem(x, y)
        w.writerow([f"F{n:03d}", name, *ll(x, y), round(x), round(y), ft, f"{z:.1f}", f"{h:.1f}", f"{h - z:.1f}",
                    "Einzelpunkt" if a == "S" else "Hoehenlinie", f"Q02 Tafel {t}", "A" if a == "S" else "B"])
with open("mauern_strassen.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow("zug,abschnitt,punkt,lat,lon,x_m,y_m,quelle,konfidenz,bemerkung".split(","))
    for zug, ab, sys, p, q, k, b in J["linien"]:
        P = [tuple(c) if sys == "lokal" else tuple(np.array([*c, 1]) @ T[sys]) for c in p]
        print(f"{zug}, {ab}: {sum(math.dist(P[i], P[i + 1]) for i in range(len(P) - 1)):.0f} m")
        for n, (x, y) in enumerate(P, 1):
            w.writerow([zug, ab, n, *ll(x, y), round(x), round(y), q, k, b])
