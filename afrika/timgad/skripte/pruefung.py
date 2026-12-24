"""Plausibility check of the finished scene (rule 7 in tools/DETAIL_STANDARD.md), as far as stage A has the elements."""
import math
from collections import defaultdict
import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box
from shapely.strtree import STRtree
from gelaende import ground, g1
def pruefe(K, blocks, S):
    F = defaultdict(list); T = STRtree(blocks)
    for i, a in enumerate(blocks):
        for j in T.query(a):
            if j > i and a.intersection(blocks[j]).area > 1.5: F["Blöcke überlappen"].append((round(a.centroid.x), round(a.centroid.y), round(a.intersection(blocks[j]).area)))
        q = a.intersection(S["all"]).area
        if q > 1: F["Block auf Straße"].append((round(a.centroid.x), round(a.centroid.y), round(q)))
    # doors: wooden leaves are thin vertical boxes, take their outer point and compare with the ground
    for (n, m, i, j), b in K.g.items():
        if m != "holz" or "Dach" in n or n.startswith("Spaet"): continue
    for k, n, x, y, z, rot, sc in K.nodes:
        if n.startswith(("Baum", "Busch")):
            p = Point(x, y); r = (1.6 if n.startswith("Baum") else .3) * sc
            if any(blocks[q].distance(p) < r for q in T.query(p.buffer(r))) and k != "strauch": F["Pflanze an Haus"].append((k, round(x), round(y)))
            if abs(z - g1(x, y)) > .3 and k != "strauch": F["Pflanze schwebt"].append((k, round(x), round(y)))
        if n.startswith("Baum") and S["all"].intersects(Point(x, y).buffer(.4)): F["Baum auf Straße"].append((round(x), round(y)))
    own = ('Kleine_Ostthermen', 'Unsicher_Nordostthermen', 'Spaet_Bibliothek')      # stand on their own block
    for d in TUEREN:
        x, y, z, w, nx, ny, n, stufen = d
        h = [g1(x + nx * t, y + ny * t) for t in (.5, .9)]; dz = [z - v for v in h]
        if not stufen and max(abs(v) for v in dz) > .75 or stufen and dz[1] < -.1: F["Türschwelle mit Absatz"].append((n, round(x, 1), round(y, 1), round(dz[0], 2)))
        p = Point(x + nx * .8, y + ny * .8).buffer(.35); 
        if n not in own and any(blocks[q].intersection(p).area > .1 for q in T.query(p)): F["Tür gegen Nachbar"].append((n, round(x, 1), round(y, 1)))
    import boden; from scipy.interpolate import RegularGridInterpolator; xs, ys, Z = boden.CITY; T5 = RegularGridInterpolator((ys, xs), Z)     # the terrain mesh must stay below streets and floors
    gx, gy = np.meshgrid(np.arange(-560, 440, 2.), np.arange(-560, 440, 2.)); m = shapely.contains_xy(S["all"], gx.ravel(), gy.ravel()); q = np.c_[gy.ravel()[m], gx.ravel()[m]]; d = T5(q) - ground(q[:, 1], q[:, 0]) - .05
    for (y, x), v in zip(q, d):
        if v > 0: F["Gelände über Straße"].append((round(x), round(y), round(float(v), 2)))
    print("Plausibilität:", len(TUEREN), "Türen,", len(FENSTER), "Fenster,", len(blocks), "Blöcke")
    for x, y, z, nx, ny, n in FENSTER:
        if g1(x + nx * .7, y + ny * .7) > z - .8: F["Fenster zu tief"].append((n, round(x, 1), round(y, 1)))
        p = Point(x + nx * .8, y + ny * .8)
        if n not in own and any(blocks[q].contains(p) for q in T.query(p)) and z < g1(x, y) + 3: F["Fenster vor Nachbarwand"].append((n, round(x, 1), round(y, 1)))
    for k in sorted(F): print(f"  {k:26s} {len(F[k]):4d}", F[k][:14])
    return F
TUEREN, FENSTER = [], []
