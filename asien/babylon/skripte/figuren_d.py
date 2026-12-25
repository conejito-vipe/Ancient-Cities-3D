"""Stage D: people in Neo-Babylonian dress (tools/figures/babylon.py) -> viewer/szene.json
Places and routes are assumptions: passers-by on the processional way, the lion street and the lanes between the houses,
groups at the gate and in the Etemenanki precinct, workers at the bridge, women and children in the courtyards.
Run after build_stufe_d.py (reads daten/stufe_d_bericht.json)."""
import json
import math
import os
import sys

import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_stufe_d as D  # noqa: E402
import teile_d as T  # noqa: E402

rng = np.random.default_rng(1195)
VIEWER = os.path.join(D.CITY, "viewer")
STAND = ["buerger_stab", "buerger_spricht", "priester", "alter", "arbeiter", "arbeiter_traegt", "haendler_sitzt", "frau_schal", "frau_steht", "frau_kniet", "kind"]


def frei():
    """open ground in the city frame: inside the wall, without houses, buildings and river"""
    inner, sperr = D.sperrflaechen()
    rep = json.load(open(os.path.join(D.CITY, "daten", "stufe_d_bericht.json")))
    lots = rep["haeuser"]["lots"]
    haus = unary_union([D.sbox(x, y, x + T.HAUS_W[k], y + T.HAUS_D) for x, y, k, _ in lots])
    x0, y0, x1, y1 = D.SUEDBURG; cx, cy = D.ETEMEN; ex, ey = D.ESAGILA
    bau = unary_union([D.sbox(x0, y0, x1, y1).buffer(2), D.sbox(*D.NINMAH).buffer(2), D.sbox(*D.NABU).buffer(2), D.sbox(ex - 45, ey - 42, ex + 125, ey + 42).buffer(2),
                       D.sbox(cx - 50, cy - 50, cx + 50, cy + 50), D.RIVER_LINE.buffer(D.RIVER_W / 2 + 6), D.sbox(-24, -14, 24, 14)])
    ring = D.sbox(cx - D.TEMENOS[0] / 2, cy - D.TEMENOS[1] / 2, cx + D.TEMENOS[0] / 2, cy + D.TEMENOS[1] / 2)
    bau = bau.union(ring.difference(ring.buffer(-34)))                  # rooms along the precinct wall
    return inner.difference(haus.buffer(1.2)).difference(bau), lots


def welt3(x, y, dz=.06):
    wx, wy = D.welt(x, y); return [round(wx, 1), round(wy, 1), round(D.hoehe_stadt(x, y) + dz, 2)]


def weg(pts, step=4.0):
    L = LineString(pts); n = max(2, int(L.length / step)); return [welt3(*L.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]


def strassen(ok):
    """centre lines of the lanes between the blocks (same grid as build_stufe_d.haeuser), clipped to open ground"""
    bx, by, st, stH = 112.0, 2 * T.HAUS_D, 8.0, 12.0; gx0, gy0 = D.WALL_W + 20, D.WALL_N - 20; lines = []
    y, j = gy0, 0
    while y - by > D.WALL_S + 20:
        py = by + (stH if j % 4 == 3 else st); lines.append(LineString([(gx0, y - by - (py - by) / 2), (D.WALL_E - 20, y - by - (py - by) / 2)])); y -= py; j += 1
    x, i = gx0, 0
    while x + bx < D.WALL_E - 20:
        px = bx + (stH if i % 4 == 3 else st); lines.append(LineString([(x + bx + (px - bx) / 2, gy0), (x + bx + (px - bx) / 2, D.WALL_S + 20)])); x += px; i += 1
    out = []
    for L in lines:
        g = L.intersection(ok.buffer(-1.5))
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "LineString" and p.length > 70: out.append(list(p.coords))
    return out


def main():
    ok, lots = frei(); ways = {"geht_mann": [], "geht_frau": [], "geht_arbeiter": []}; inst = {f"Fig_{n}": [] for n in STAND}
    def gang(pts, n, lane=1.6, v=(1.0, 1.4)):
        for k in range(n):
            w = weg(pts if k % 2 == 0 else pts[::-1]); name = rng.choice(list(ways), p=[.45, .35, .20])
            ways[name].append(dict(w=w, v=round(float(rng.uniform(*v)), 2), t=round(float(rng.random()), 3), o=round(float(rng.uniform(-lane, lane)), 2)))
    proz = [D.LOEWEN[1]] + D.PROZ[1:5]
    gang(proz, 26, lane=4.0)                                             # processional way with the lion street and the gate
    lanes = strassen(ok); kern = Point(*D.stadt(200, -80))                # lanes nearest to the gate quarter first (the views look there)
    lanes.sort(key=lambda l: LineString(l).distance(kern))
    east = [l for l in lanes if np.mean([p[0] for p in l]) > D.river_x(np.mean([p[1] for p in l]))]
    for l in east[:30]: gang(l, 2, lane=1.8)
    gang([(D.river_x(D.BRUECKE_Y) + D.RIVER_W / 2 + 8, D.BRUECKE_Y), (-125, D.BRUECKE_Y)], 4, lane=3)
    def setze(name, x, y, rot=None, dz=.06):
        if not ok.buffer(-.4).contains(Point(x, y)): return False
        wx, wy, z = welt3(x, y, dz); r = float(rng.uniform(-math.pi, math.pi)) if rot is None else rot - math.radians(D.TH)
        inst[f"Fig_{name}"].append([wx, wy, z, round(r, 3), round(float(rng.uniform(.95, 1.05)), 3)]); return True
    def gruppe(x, y, names):
        n = len(names)
        for i, nm in enumerate(names):
            a = 2 * math.pi * i / n + rng.uniform(-.3, .3); px, py = x + 1.0 * math.cos(a), y + 1.0 * math.sin(a); setze(nm, px, py, math.atan2(x - px, -(y - py)))
    L = LineString(proz)
    for d in np.arange(20, L.length - 20, 34):                           # groups and traders at the edge of the processional way
        p = np.array(L.interpolate(d).coords[0]); q = np.array(L.interpolate(d + 1).coords[0]); t = (q - p) / np.linalg.norm(q - p); o = np.array([-t[1], t[0]]) * rng.choice([-1, 1])
        if rng.random() < .55: gruppe(*(p + o * 4.6), list(rng.choice(["buerger_stab", "buerger_spricht", "frau_schal", "alter", "frau_steht"], 3)))
        else: s = p + o * 5.2; setze("haendler_sitzt", *s, math.atan2(-o[0], o[1]))
    for x, y in ((6, 32), (-5, 60), (4, 120), (-6, 170), (0, -30)): gruppe(x, y, list(rng.choice(["buerger_stab", "buerger_spricht", "frau_schal", "kind"], 3)))
    cx, cy = D.ETEMEN
    for k in range(26):                                                  # Etemenanki precinct: priests and visitors
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(62, 150); x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if rng.random() < .5: setze("priester", x, y, math.atan2(cx - x, -(cy - y)))
        else: gruppe(x, y, list(rng.choice(["priester", "buerger_stab", "buerger_spricht", "alter"], 2)))
    bx = D.river_x(D.BRUECKE_Y) + D.RIVER_W / 2 + 12
    for k in range(18): setze(rng.choice(["arbeiter", "arbeiter_traegt"]), bx + rng.uniform(0, 60), D.BRUECKE_Y + rng.choice([-1, 1]) * rng.uniform(9, 22))
    for l in east[:40]:                                                  # people at the doors along the lanes
        Ll = LineString(l)
        for d in np.arange(rng.uniform(5, 30), Ll.length, 45):
            p = np.array(Ll.interpolate(d).coords[0]); q = np.array(Ll.interpolate(min(Ll.length, d + 1)).coords[0]); t = (q - p) / max(1e-6, np.linalg.norm(q - p)); o = np.array([-t[1], t[0]]) * rng.choice([-1, 1])
            setze(rng.choice(["frau_steht", "kind", "alter", "arbeiter", "buerger_spricht"], p=[.3, .25, .15, .15, .15]), *(p + o * 2.4))
    typen = {}
    for i, W in enumerate(T.HAUS_W):
        for side in "sn": typen[(i, side)] = T.hofhaus(W, strasse=side, seed=i * 2 + (side == "n"))[2]
    for xx, yy, k, side in [lots[i] for i in rng.choice(len(lots), 160, replace=False)]:   # courtyards: women grinding grain, children
        h = typen[(k, side)]["hof"]; z = D.boden_haus(xx, yy, T.HAUS_W[k]); hx, hy = (h[0] + h[2]) / 2, (h[1] + h[3]) / 2
        for nm, dx in (("frau_kniet", -.8), ("kind", 1.2)) if rng.random() < .5 else (("frau_kniet", 0.0),):
            wx, wy = D.welt(xx + hx + dx, yy + hy); inst[f"Fig_{nm}"].append([round(wx, 2), round(wy, 2), round(z, 2), round(float(rng.uniform(-math.pi, math.pi)), 3), 1.0])
    inst = {k: v for k, v in inst.items() if v}
    json.dump(dict(inst=inst, ways=ways), open(os.path.join(VIEWER, "szene.json"), "w"), separators=(",", ":"))
    print({k: len(v) for k, v in inst.items()}, {k: len(v) for k, v in ways.items()}, os.path.getsize(os.path.join(VIEWER, "szene.json")))


if __name__ == "__main__":
    main()
