"""Priene: houses. The excavated quarter uses the wall lines of the 1904 plates (daten/plan/hausmauern_1904.json);
all other insulae get prostas houses of the same type (marked as additions). Heights, roofs and furniture: see daten/annahmen_modell.md."""
import csv, json, math, os
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep
from kern import *
from pruefung import tuerfeld, fuss, lage

WEISS, CREME = (.95, .94, .9), (.9, .84, .72)
NEIG = math.tan(math.radians(15))


LOG = dict(wand=[], tuer=[], fenster=[], saeule=[], raum=[], moebel=[], dach=[], bemalt=[])        # what was built where, for pruefung.py (world metres)
_TYP = {}


def tuer(n, x0, x1, y0, y1, z, offen, rng, h=2.15, rahmen=True):
    """double door of boards with bronze nails in a marble frame; the opening lies in a wall running along its long side"""
    along = (x1 - x0) >= (y1 - y0)
    w = (x1 - x0) if along else (y1 - y0); t = (y1 - y0) if along else (x1 - x0)
    o, R, r0 = n.o.copy(), n.R.copy(), n.rot0
    c = n.welt((x0 + x1) / 2, (y0 + y1) / 2, z)
    n.frame(*c, r0 + (0 if along else 90))
    if rahmen:
        n.quader(-w / 2, w / 2, -t / 2, t / 2, 0, .05, "Marmor")
        for s in (-1, 1):
            n.quader(s * (w / 2 - .05) - .05, s * (w / 2 - .05) + .05, -t / 2 - .03, t / 2 + .03, .05, h, "Marmor", oben=False)
        n.quader(-w / 2 - .06, w / 2 + .06, -t / 2 - .05, t / 2 + .05, h, h + .16, "Marmor", unten=True)
    b = w / 2 - .1
    for s in (-1, 1):
        a = math.radians(offen * 80 * rng.uniform(.6, 1))
        px, py = s * (w / 2 - .1), 0
        dx, dy = -s * math.cos(a), math.sin(a)
        q0, q1 = np.array([px, py]), np.array([px + dx * b, py + dy * b])
        nn = np.array([-dy, dx]) * .03
        for sg in (1, -1):
            A, B = q0 + nn * sg, q1 + nn * sg
            if np.dot([B[1] - A[1], A[0] - B[0]], nn * sg) < 0: A, B = B, A
            n.flaeche([(*A, .06), (*B, .06), (*B, h), (*A, h)], "Holz", (.8, .62, .5))
    n.o, n.R, n.rot0 = o, R, r0


def fenster(n, x, y, z, nr, w=.79, h=.52, laden=False):
    """small high window: marble frame, clay grille (0.79 x 0.52 m, Q01) or shutters"""
    o, R, r0 = n.o.copy(), n.R.copy(), n.rot0
    c = n.welt(x, y, z)
    a = math.degrees(math.atan2(nr[1], nr[0])) + 90
    n.frame(*c, r0 + a)
    n.quader(-w / 2 - .09, w / 2 + .09, -.05, .02, -.1, h + .1, "Marmor", (.95, .95, .95), unten=True)
    n.flaeche([(-w / 2, -.052, 0), (w / 2, -.052, 0), (w / 2, -.052, h), (-w / 2, -.052, h)], "Farbe", F["schwarz"])
    if laden:
        for s in (-1, 1):
            n.quader(s * w * .75 - w * .24, s * w * .75 + w * .24, -.09, -.05, 0, h, "Holz", (.7, .55, .5), unten=True)
    else:
        for i in range(1, 5): x_ = -w / 2 + w * i / 5; n.flaeche([(x_ - .028, -.07, 0), (x_ + .028, -.07, 0), (x_ + .028, -.07, h), (x_ - .028, -.07, h)], "Farbe", F["ton"])
        for i in (1, 2): z_ = h * i / 3; n.flaeche([(-w / 2, -.071, z_ - .028), (w / 2, -.071, z_ - .028), (w / 2, -.071, z_ + .028), (-w / 2, -.071, z_ + .028)], "Farbe", F["ton"])
    n.o, n.R, n.rot0 = o, R, r0


def dach(n, x0, x1, y0, y1, h, tief=None, ueber=.38, neig=NEIG, giebelmat="Putz", giebelcol=WEISS, deck=.58, first=True, holz=True):
    """tiled roof over a rectangle. tief None = gable along the long side; 'n','s','o','w' = pent roof falling to that side"""
    lx, ly = x1 - x0, y1 - y0
    quer = (lx < ly) if tief is None else tief in "ow"      # True: slopes fall to east/west
    o, R, r0 = n.o.copy(), n.R.copy(), n.rot0
    c = n.welt((x0 + x1) / 2, (y0 + y1) / 2, h)
    rot = {None: 90 if quer else 0, "s": 0, "n": 180, "o": 90, "w": 270}[tief]
    n.frame(*c, r0 + rot)
    L, B = (ly, lx) if quer else (lx, ly)                    # L along eaves, B across
    e, L2 = ueber, L / 2 + ueber * .55
    def seite(sg, br):                                       # slope falling to -y (sg = 1) or +y (sg = -1), width br from ridge line
        yt = (0 if tief is None else B / 2 + (.12 if tief else 0)); zt = br * neig
        yb = -B / 2 - e; zb = -e * neig
        cs = math.sqrt(1 + neig * neig)
        ln = (yt - yb) * cs
        def p(x, y, dz=0.):
            z = (y + B / 2) * neig + dz
            return (x, y, z) if sg > 0 else (-x, -y, z)
        k = MAT["Ziegel"][1]
        n.flaeche([p(-L2, yb, .09), p(L2, yb, .09), p(L2, yt, .09), p(-L2, yt, .09)], "Ziegel", uv=np.array([(0, 0), (2 * L2 / k, 0), (2 * L2 / k, ln / k), (0, ln / k)]))
        if holz: n.flaeche([p(-L2, yt, 0), p(L2, yt, 0), p(L2, yb, 0), p(-L2, yb, 0)], "Holz", (.6, .5, .45))
        n.flaeche([p(-L2, yb, -.02), p(L2, yb, -.02), p(L2, yb, .1), p(-L2, yb, .1)], "Ziegel", (.8, .8, .8))
        for s in (-1, 1):                                    # verge
            q = [p(s * L2, yb, -.02), p(s * L2, yt, -.02), p(s * L2, yt, .12), p(s * L2, yb, .12)]
            n.flaeche(q if s * 1 > 0 else q[::-1], "Ziegel", (.8, .8, .8))
        m = max(1, int(round(2 * L2 / deck))); d = 2 * L2 / m
        uvd = np.array([(.02, 0), (.05, 0), (.05, ln / k), (.02, ln / k)])
        for i in range(m + 1):
            x = -L2 + i * d; x = min(max(x, -L2 + .09), L2 - .09)
            n.flaeche([p(x - .1, yb, .09), p(x, yb, .19), p(x, yt, .19), p(x - .1, yt, .09)], "Ziegel", (1, .97, .95), uv=uvd)
            n.flaeche([p(x, yb, .19), p(x + .1, yb, .09), p(x + .1, yt, .09), p(x, yt, .19)], "Ziegel", (1, .97, .95), uv=uvd)
            n.flaeche([p(x - .1, yb, .09), p(x + .1, yb, .09), p(x, yb, .19)], "Ziegel", (.75, .75, .75))
    if tief is None:
        seite(1, B / 2); seite(-1, B / 2)
        zt = B / 2 * neig
        for s in (-1, 1):                                    # gable walls
            q = [(s * L / 2, -B / 2 * s, 0), (s * L / 2, B / 2 * s, 0), (s * L / 2, 0, zt)]
            n.flaeche(q, giebelmat, giebelcol)
        if first:
            w = .17
            for a, b, za, zb in ((-w, 0, .1, .27), (0, w, .27, .1)):
                n.flaeche([(-L2, a, zt + za), (L2, a, zt + za), (L2, b, zt + zb), (-L2, b, zt + zb)], "Ziegel", (1, .97, .95))
            for s in (-1, 1):
                n.flaeche([(s * L2, -w * s, zt + .1), (s * L2, w * s, zt + .1), (s * L2, 0, zt + .27)], "Ziegel", (.8, .8, .8))
    else:
        seite(1, B)
        zt = B * neig
        n.flaeche([(L / 2, B / 2, 0), (-L / 2, B / 2, 0), (-L / 2, B / 2, zt), (L / 2, B / 2, zt)], giebelmat, giebelcol)
        n.quader(-L2, L2, B / 2 - .02, B / 2 + .14, zt - .05, zt + .16, "Ziegel", unten=True)
        for s in (-1, 1):
            q = [(s * L / 2, -B / 2, 0), (s * L / 2, B / 2, 0), (s * L / 2, B / 2, zt)]
            n.flaeche(q if s > 0 else q[::-1], giebelmat, giebelcol)
    n.o, n.R, n.rot0 = o, R, r0


SCHEMA = [  # first-style wall painting (Q01 pp. 308-326); colours chosen, order attested
    [(0, .22, F["schwarz"]), (.22, 1.08, F["rot"]), (1.08, 1.24, F["gelb"]), (1.24, 1.62, F["weiss"]), (1.62, 2.0, F["hellblau"]), (2.0, 2.12, F["rot"])],
    [(0, .22, F["weiss"]), (.22, 1.08, F["gelb"]), (1.08, 1.24, F["rot"]), (1.24, 1.62, F["schwarz"]), (1.62, 2.0, F["weiss"]), (2.0, 2.12, F["blau"])],
    [(0, .22, F["schwarz"]), (.22, 1.08, F["weiss"]), (1.08, 1.24, F["rot"]), (1.24, 1.62, F["gelb"]), (1.62, 2.0, F["rot"]), (2.0, 2.12, F["gelb"])],
]


def wandflaeche(n, a, b, z0, z1, art, stil, k=0):
    """one wall face from a to b (outside to the right), divided into bands by its position"""
    def f(u, v, mat, col): 
        if v > u + .01: n.flaeche([(*a, u), (*b, u), (*b, v), (*a, v)], mat, col)
    if art == "aussen":
        m, plinthe = stil
        if m == "Putz":
            f(z0, min(z1, z0 + plinthe), "Quader", W1); f(z0 + plinthe, z1, "Putz", WEISS)
        else:
            q = min(z1, z0 + 3.0)
            f(z0, q, m, W1); f(q, z1, "Putz", WEISS)
    elif art == "hof":
        f(z0, z0 + .7, "Marmorfugen", W1); f(z0 + .7, z1, "Putz", WEISS)
    elif art == "schmuck":
        s = SCHEMA[k % 3]
        for u, v, c in s: f(z0 + u, min(z0 + v, z1), "Putz", c)
        f(z0 + 2.12, z1, "Putz", WEISS)
    else:
        f(z0, z0 + .9, "Putz", (.78, .72, .6) if k % 2 else (.62, .36, .28)); f(z0 + .9, z1, "Putz", CREME)


def baue(wand, dachn, W, daecher, fuss, tueren, stil, rng, zone=None, z=0., hofmauer=2.7, saeulen=None, hoefe=None, fensterdichte=.55, log=None):
    """W wall area, daecher [(x0,x1,y0,y1,h,tief)] disjoint, fuss footprint, tueren [(x0,x1,y0,y1)]"""
    W = unary_union([g for g in (W.geoms if hasattr(W, "geoms") else [W]) if g.geom_type in ("Polygon", "MultiPolygon")])
    rand = W.boundary
    if log is not None and "dach" in log: log["dach"] += [sbox(q[0], q[2], q[1], q[3]) for q in daecher]
    if log is not None: log["wand"].append((W, z)); log["tuer"] += [(*t, z) for t in tueren]
    prW, prF = prep(W.buffer(.02)), prep(fuss.buffer(-.02))
    HF = unary_union([sbox(*h_) for h_ in hoefe]) if hoefe else Polygon()
    rest = W
    teile = []
    for x0, x1, y0, y1, h, tief in daecher:
        R = sbox(x0, y0, x1, y1)
        teile.append((W.intersection(R), h, (x0, x1, y0, y1))); rest = rest.difference(R)
    teile.append((rest, None, None))

    def art(q):
        p = Point(q)
        if not prF.contains(p): return "aussen", 0
        for i, (x0, x1, y0, y1, h, tief) in enumerate(daecher):
            if x0 <= q[0] <= x1 and y0 <= q[1] <= y1:
                if HF.contains(p): return "hof", 0
                s = zone(q) if zone else None
                return (s if s else ("raum", i))
        return "hof", 0

    for g, h, R in teile:
        hh = h if h is not None else hofmauer
        for p in (g.geoms if hasattr(g, "geoms") else [g]):
            if p.geom_type != "Polygon" or p.area < .02: continue
            p = orient(p)
            for r in [p.exterior, *p.interiors]:
                c = list(r.coords)
                for a, b in zip(c, c[1:]):
                    L = math.dist(a, b)
                    if L < .03: continue
                    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    nr = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L)
                    echt = rand.distance(Point(m)) < .015
                    if not echt:
                        if hh > 3.95: n_ = wand.flaeche([(*a, z + 2.6), (*b, z + 2.6), (*b, z + hh), (*a, z + hh)], "Putz", WEISS)
                        continue
                    ar, k = art((m[0] + nr[0] * .3, m[1] + nr[1] * .3)) if prF.contains(Point(m[0] + nr[0] * 1.15, m[1] + nr[1] * 1.15)) else ("aussen", 0)
                    if L < .6 and ar != "aussen" and fuss.exterior.distance(Point(m)) < .6: ar = "aussen"       # reveals of small steps in the street front
                    if log is not None and "bemalt" in log and ar in ("raum", "schmuck"): log["bemalt"].append((m[0] + nr[0] * .3, m[1] + nr[1] * .3, nr, z))
                    wandflaeche(wand, a[:2], b[:2], z, z + hh, ar, stil, k)
                    if ar == "aussen" and L > 2.2 and hh > 3.2:
                        for i in range(int(L // 4.2) + 1):
                            if rng.random() < fensterdichte:
                                t = (i + .5) / (int(L // 4.2) + 1)
                                q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                                if any(x0 - .7 < q[0] < x1 + .7 and y0 - .7 < q[1] < y1 + .7 for x0, x1, y0, y1 in tueren): continue
                                log["fenster"].append((*q, z + (4.4 if hh > 5.5 else min(2.35, hh - .95)), nr, hh > 5.5))
            if h is None:
                wand.polygon(p.buffer(.05, join_style=2), z + hh, "Ziegel", (.95, .95, .95))
                for r in [orient(p.buffer(.05, join_style=2)).exterior]:
                    c = list(r.coords)
                    for a, b in zip(c, c[1:]):
                        if math.dist(a, b) > .2: wand.flaeche([(*a, z + hh - .07), (*b, z + hh - .07), (*b, z + hh), (*a, z + hh)], "Ziegel", (.85, .85, .85))
    for i, (x0, x1, y0, y1) in enumerate(tueren):
        m = ((x0 + x1) / 2, (y0 + y1) / 2); hh = hofmauer
        for a0, a1, b0, b1, h, tief in daecher:
            if a0 <= m[0] <= a1 and b0 <= m[1] <= b1: hh = h
        along = (x1 - x0) >= (y1 - y0)
        e = .06
        X = (x0 - e, x1 + e, y0, y1) if along else (x0, x1, y0 - e, y1 + e)
        d = .5
        aus = any(not prF.contains(Point(m[0] + dx, m[1] + dy)) for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)))
        hs = 2.15 if hh > 2.5 else 2.0
        wand.quader(*X, z + hs, z + hh, "Putz", WEISS, unten=True, oben=hh == hofmauer)
        tuer(wand, x0, x1, y0, y1, z, 0 if aus and rng.random() < .8 else rng.random(), rng, hs - .16)
    for x0, x1, y0, y1, h, tief in daecher:
        dach(dachn, x0, x1, y0, y1, z + h, tief)
        lo = 3.05 if h > 3.95 else h - .32
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            L = math.dist(a, b); nr = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L)
            ls = LineString([(a[0] - nr[0] * .25, a[1] - nr[1] * .25), (b[0] - nr[0] * .25, b[1] - nr[1] * .25)]).difference(W.buffer(.05))
            for s in (ls.geoms if hasattr(ls, "geoms") else [ls]):
                if s.is_empty or s.length < .5: continue
                (u0, v0), (u1, v1) = s.coords[0], s.coords[-1]
                if (u1 - u0) * (b[0] - a[0]) + (v1 - v0) * (b[1] - a[1]) < 0: (u0, v0), (u1, v1) = (u1, v1), (u0, v0)
                wand.flaeche([(u0, v0, z + lo), (u1, v1, z + lo), (u1, v1, z + h), (u0, v0, z + h)], "Putz", WEISS)
                i0, i1 = (u0 - nr[0] * .3, v0 - nr[1] * .3), (u1 - nr[0] * .3, v1 - nr[1] * .3)
                wand.flaeche([(*i1, z + lo), (*i0, z + lo), (*i0, z + h), (*i1, z + h)], "Putz", CREME)
                wand.flaeche([(*i0, z + lo), (*i1, z + lo), (u1, v1, z + lo), (u0, v0, z + lo)], "Holz", (.7, .6, .5))
                mid = ((u0 + u1) / 2 + nr[0] * .9, (v0 + v1) / 2 + nr[1] * .9)
                if saeulen is not None and s.length > 2.6 and HF.contains(Point(mid)):
                    k = max(1, int(round(s.length / 2.3)) - 1)
                    for i in range(1, k + 1):
                        t = i / (k + 1); q = (u0 + (u1 - u0) * t - nr[0] * .15, v0 + (v1 - v0) * t - nr[1] * .15)
                        if not any(tuerfeld(d_, .75).buffer(.24).contains(Point(q)) for d_ in tueren): saeulen.append((*q, z, lo))


# ------------------------------------------------------------------ house types for unexcavated insulae
T_ = .55
LX, LY = 17.6, 23.5


def r_(x0, x1, y0, y1): return (x0, x1, y0, y1)


def typen():
    """rooms / courts / doors / roofs; entrance on the west side. Proportions from the measured houses XXIV, XXVI, XXX, XXXI, XXXIII (raeume_haeuser.csv)"""
    a = T_; X, Y = LX - T_, LY - T_
    H = []
    # 1 large prostas house (after XXIV and XXXIII)
    H.append(dict(raum=[r_(9.6, X, 16.0, Y), r_(9.6, X, 10.7, 15.5), r_(5.3, 9.1, 16.6, Y), r_(5.3, 9.1, 10.7, 16.1), r_(a, 4.8, 17.4, Y), r_(a, 4.8, 11.4, 16.9), r_(a, 4.8, 8.6, 10.9), r_(a, 6.6, a, 3.6), r_(7.1, 11.6, a, 3.6), r_(12.1, X, a, 3.6)],
        hof=[r_(5.3, X, 4.1, 10.7)], gang=[r_(a, 5.3, 6.2, 8.1)], tuer=[r_(0, a, 6.5, 7.8), r_(12.4, 14.2, 15.5, 16), r_(9.1, 9.6, 12.4, 13.4), r_(6.6, 7.6, 16.1, 16.6), r_(4.8, 5.3, 9.3, 10.2), r_(2.2, 3.2, 16.9, 17.4), r_(2.2, 3.2, 10.9, 11.4), r_(5.45, 6.45, 3.6, 4.1), r_(8.4, 9.4, 3.6, 4.1), r_(14, 15, 3.6, 4.1)],
        dach=[(9.35, LX, 10.7, LY, 4.9, None), (0, 9.35, 10.95, LY, 3.6, None), (0, 5.05, 5.6, 10.95, 3.3, "o"), (0, LX, 0, 3.85, 3.3, "n")]))
    # 2 house with two wings and an upper floor in the north (after XXXI, IV)
    H.append(dict(raum=[r_(6.4, 12.1, 16.9, Y), r_(12.6, X, 16.9, Y), r_(6.4, 12.1, 12.9, 16.4), r_(12.6, X, 11.4, 16.4), r_(a, 5.9, 17.6, Y), r_(a, 5.9, 12.2, 17.1), r_(a, 5.9, a, 5.2), r_(12.6, X, a, 5.2), r_(12.6, X, 5.7, 10.9)],
        hof=[r_(6.4, 12.1, 3.0, 12.9), r_(a, 6.4, 7.6, 11.7)], gang=[r_(6.4, 12.1, a, 3.0)], tuer=[r_(0, a, 9, 10.3), r_(8.6, 9.8, 16.4, 16.9), r_(12.1, 12.6, 13.2, 14.2), r_(5.9, 6.4, 13.6, 14.6), r_(2.6, 3.6, 17.1, 17.6), r_(5.9, 6.4, 3.4, 4.4), r_(12.1, 12.6, 3.4, 4.4), r_(12.1, 12.6, 7.7, 8.7), r_(14.4, 15.4, 16.4, 16.9)],
        dach=[(0, LX, 16.65, LY, 6.2, None), (6.15, 12.35, 12.9, 16.65, 3.6, "s"), (0, 6.15, 11.95, 16.65, 3.4, None), (12.35, LX, 0, 16.65, 3.6, None), (0, 6.15, 0, 5.45, 3.4, None), (6.15, 12.35, 0, 3.0, 3.1, "n")]))
    # 3 house with shops on the south street (after the houses at shops 1-11)
    H.append(dict(raum=[r_(8.8, 14.0, 17.4, Y), r_(8.8, 14.0, 13.3, 16.9), r_(14.5, X, 17.4, Y), r_(14.5, X, 12.4, 16.9), r_(a, 8.3, 18.6, Y), r_(a, 4.6, 13.4, 18.1), r_(5.1, 8.3, 13.4, 18.1), r_(a, 4.6, 5.8, 9.6), r_(a, 4.5, a, 5.3), r_(5.0, 8.9, a, 5.3), r_(9.4, 13.0, a, 5.3), r_(13.5, X, a, 5.3)],
        hof=[r_(5.1, 14.0, 6.6, 13.3), r_(14.5, X, 5.8, 11.9)], gang=[r_(a, 5.1, 10.1, 12.9)], tuer=[r_(0, a, 10.9, 12.2), r_(10.8, 12.0, 16.9, 17.4), r_(14, 14.5, 14.2, 15.2), r_(6.2, 7.2, 12.9, 13.4), r_(2.2, 3.2, 12.9, 13.4), r_(1.7, 3.5, 0, a), r_(6, 7.8, 0, a), r_(10.3, 12.1, 0, a), r_(14.4, 16.2, 0, a), r_(14, 14.5, 9, 10)],
        dach=[(0, LX, 0, 5.55, 3.6, None), (0, 8.55, 13.15, LY, 3.5, None), (8.55, 14.25, 13.3, LY, 4.8, None), (14.25, LX, 12.15, LY, 3.5, "w"), (0, 4.85, 5.55, 13.15, 3.2, "o")]))
    # 4 smaller double house: two plots of 8.8 m (after XXVI with two oeci)
    H.append(dict(raum=[r_(a, 5.2, 17.2, Y), r_(5.7, 8.5, 17.2, Y), r_(a, 5.2, 13.3, 16.7), r_(5.7, 8.5, 9.6, 16.7), r_(9.0, 13.9, 17.2, Y), r_(14.4, X, 17.2, Y), r_(9.0, 13.9, 13.3, 16.7), r_(14.4, X, 9.6, 16.7), r_(a, 4.4, a, 4.6), r_(4.9, 8.5, a, 4.6), r_(9.0, 13.2, a, 4.6), r_(13.7, X, a, 4.6)],
        hof=[r_(a, 5.7, 5.1, 13.3), r_(9.0, 14.4, 5.1, 13.3)], gang=[r_(5.6, 8.5, 5.1, 9.1), r_(14.3, X, 5.1, 9.1)], tuer=[r_(0, a, 7.4, 8.7), r_(2.3, 3.4, 16.7, 17.2), r_(5.2, 5.7, 14.4, 15.4), r_(10.9, 12, 16.7, 17.2), r_(13.9, 14.4, 14.4, 15.4), r_(8.5, 9.0, 6.6, 7.7), r_(1.9, 2.9, 4.6, 5.1), r_(6.2, 7.2, 4.6, 5.1), r_(10.5, 11.5, 4.6, 5.1), r_(14.9, 15.9, 4.6, 5.1)],
        dach=[(0, LX, 13.3, LY, 4.5, None), (5.45, 8.75, 5.1, 13.3, 3.3, "w"), (14.15, LX, 5.1, 13.3, 3.3, "w"), (0, LX, 0, 5.1, 3.4, None)]))
    # 5 peristyle-like house, columns on three sides of the court (after XXXIII, late 2nd century)
    H.append(dict(raum=[r_(5.4, 12.3, 17.0, Y), r_(12.8, X, 16.6, Y), r_(a, 4.9, 16.6, Y), r_(a, 4.0, 10.4, 16.1), r_(a, 4.0, 5.1, 9.9), r_(14.4, X, 10.4, 16.1), r_(14.4, X, 5.1, 9.9), r_(a, 4.9, a, 3.4), r_(8.2, 12.3, a, 3.4), r_(12.8, X, a, 3.4)],
        hof=[r_(6.2, 12.2, 5.9, 13.4)], gang=[r_(4.5, 13.9, 13.4, 16.5), r_(4.5, 6.2, 3.9, 13.4), r_(12.2, 13.9, 3.9, 13.4), r_(6.2, 12.2, 3.9, 5.9), r_(5.4, 7.7, 0, 3.9)], tuer=[r_(5.9, 7.2, 0, a), r_(8.1, 9.6, 16.5, 17), r_(4.0, 4.5, 12.4, 13.4), r_(4, 4.5, 7, 8), r_(13.9, 14.4, 12.4, 13.4), r_(13.9, 14.4, 7, 8), r_(9.7, 10.7, 3.4, 3.9), r_(13.0, 13.9, 3.4, 3.9), r_(2.4, 3.4, 16.1, 16.6), r_(15, 16, 16.1, 16.6)],
        dach=[(0, LX, 16.3, LY, 4.9, None), (4.25, 14.15, 13.4, 16.3, 3.9, "s"), (0, 6.2, 3.65, 13.4, 3.5, None), (12.2, LX, 3.65, 13.4, 3.5, None), (6.2, 12.2, 3.65, 5.9, 3.3, "n"), (0, 4.25, 13.4, 16.3, 3.5, None), (14.15, LX, 13.4, 16.3, 3.5, None), (0, LX, 0, 3.65, 3.3, None)]))
    # 6 house with garden court, one wing with upper floor
    H.append(dict(raum=[r_(7.2, 12.3, 17.3, Y), r_(7.2, 12.3, 13.8, 16.8), r_(12.8, X, 17.3, Y), r_(12.8, X, 12.2, 16.8), r_(a, 6.7, 16.2, Y), r_(a, 6.7, 11.0, 15.7), r_(12.8, X, 6.2, 11.7), r_(12.8, X, a, 5.7)],
        hof=[r_(7.2, 12.3, a, 13.8), r_(a, 7.2, a, 10.5)], gang=[], tuer=[r_(0, a, 8, 9.3), r_(9.1, 10.3, 16.8, 17.3), r_(6.7, 7.2, 12.3, 13.3), r_(12.3, 12.8, 14.6, 15.6), r_(12.3, 12.8, 8.6, 9.6), r_(12.3, 12.8, 2.6, 3.6), r_(2.8, 3.8, 15.7, 16.2)],
        dach=[(0, 6.95, 10.75, LY, 6.1, None), (6.95, 12.55, 13.8, LY, 4.7, None), (12.55, LX, 0, LY, 3.5, None)]))
    for i, h in enumerate(H):                                              # every room gets a door, every door a free space on both sides
        for _ in range(20):
            W = sbox(0, 0, LX, LY).difference(unary_union([sbox(r[0], r[2], r[1], r[3]).buffer(.002) for r in h["raum"] + h["hof"] + h["gang"] + h["tuer"]]))
            fr = _teile(sbox(.3, .3, LX - .3, LY - .3).difference(W)); hof = h["hof"][0]; m = Point((hof[0] + hof[1]) / 2, (hof[2] + hof[3]) / 2)
            ziel = next(p for p in fr if p.contains(m)); rest = [p for p in fr if p is not ziel and p.area > 1]
            if not rest: break
            k = next((k for k in (durchbruch(W, p, ziel, .9) for p in sorted(rest, key=lambda p: p.distance(ziel))) if k), None)
            if k is None: print("Haustyp", i + 1, "Raum ohne Tür"); break
            h["tuer"].append(k)
    return H


def spiegel(h):
    m = lambda r: (LX - r[1], LX - r[0], r[2], r[3])
    return dict(raum=[m(r) for r in h["raum"]], hof=[m(r) for r in h["hof"]], gang=[m(r) for r in h["gang"]], tuer=[m(r) for r in h["tuer"]],
                dach=[(*m(r[:4]), r[4], {"o": "w", "w": "o"}.get(r[5], r[5])) for r in h["dach"]])


class Einrichter:
    """finds places for furniture: back to a wall, free of walls, doorways (0.9 m on both sides), columns and other pieces"""
    def __init__(self, W, tueren, saeulen):
        from shapely.strtree import STRtree
        self.W = W; self.hart = [tuerfeld(d, .95) for d in tueren] + [Point(p).buffer(.3) for p in saeulen]; self.tr = STRtree(self.hart) if self.hart else None
        self.pw = prep(W.buffer(.03)); self.belegt, self.mitte = [], []

    def frei(self, g):
        if self.pw.intersects(g): return False
        if self.tr is not None and any(self.hart[j].intersects(g) for j in self.tr.query(g)): return False
        return not any(b.distance(g) < .06 for b, m in zip(self.belegt, self.mitte) if abs(m[0] - g.bounds[0]) < 4 and abs(m[1] - g.bounds[1]) < 4)

    def stelle(self, netz, r, wo, rng, bei=None):
        """r = room (x0, x1, y0, y1); wo = 'wand' | 'mitte' | 'ecke' | 'n' (north wall first); bei = preferred point"""
        x0, x1, y0, y1 = r; f = fuss(netz); a, c, b, d = f.bounds[0], f.bounds[1], f.bounds[2], f.bounds[3]; K = []
        if wo == "mitte":
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            for dx in np.arange(-1.6, 1.7, .4):
                for dy in np.arange(-1.6, 1.7, .4): K.append((abs(dx) + abs(dy), mx + dx, my + dy, 0 if x1 - x0 >= y1 - y0 else 90))
        else:
            for rot, (px, py), L in ((0, (0, y1), x1 - x0), (90, (x0, 0), y1 - y0), (180, (0, y0), x1 - x0), (270, (x1, 0), y1 - y0)):
                for t in np.arange(min(-a, b) + .05, L - min(-a, b), .22):
                    for luft in (.06, .2, .4, .6):
                        if rot in (0, 180): p = (x0 + t, py - (d + luft) * (1 if rot == 0 else -1))
                        else: p = (px + (d + luft) * (1 if rot == 90 else -1), y0 + t)
                        rand = min(t + a, L - t - b); v = luft * 3 + (0 if wo == "wand" and bei is None else 0)
                        v += rand * .5 if wo == "ecke" else abs(t - L / 2) * .15
                        if wo == "n" and rot: v += 1 + rot / 180
                        if bei: v += math.dist(p, bei)
                        K.append((v + rng.uniform(0, .25), *p, rot))
        R = sbox(x0 - .15, y0 - .15, x1 + .15, y1 + .15)
        for v, x, y, rot in sorted(K):
            g = lage(f, x, y, rot, 1)
            if R.contains(g) and self.frei(g): self.belegt.append(g); self.mitte.append(g.bounds[:2]); return x, y, rot
        return None


def melde(log, ox, oy, z, s):
    """registers a placed house type in world coordinates"""
    from shapely.affinity import affine_transform
    for W, z0 in log["wand"]: LOG["wand"].append((affine_transform(W, [s, 0, 0, s, ox, oy]), z + z0 * s))
    for a, b, c, d, z0 in log["tuer"]: LOG["tuer"].append((ox + a * s, ox + b * s, oy + c * s, oy + d * s, z))
    for x, y, h, nr, o in log["fenster"]: LOG["fenster"].append((ox + x * s, oy + y * s, z + h * s, nr, o))
    for p, z0 in log["moebel"]: LOG["moebel"].append((affine_transform(p, [s, 0, 0, s, ox, oy]), z, "Hof"))
    for x, y, z0, h in log["saeule"]: LOG["saeule"].append((ox + x * s, oy + y * s, z, h))
    for a, b, c, d in log["raum"]: LOG["raum"].append((ox + (a + b) / 2 * s, oy + (c + d) / 2 * s, z, "ergaenzt"))


def typnetz(h, stil, seed, ausst):
    rng = np.random.default_rng(seed)
    fuss = sbox(0, 0, LX, LY)
    frei = unary_union([sbox(r[0], r[2], r[1], r[3]).buffer(.001) for r in h["raum"] + h["hof"] + h["gang"] + h["tuer"]])
    W = fuss.difference(frei)
    w, d, sl = Netz(), Netz(), []
    gross = max(h["raum"], key=lambda r: (r[1] - r[0]) * (r[3] - r[2]))
    zone = lambda q: ("schmuck", seed) if gross[0] < q[0] < gross[1] and gross[2] < q[1] < gross[3] else None
    log = dict(wand=[], tuer=[], fenster=[], saeule=sl, raum=h["raum"], moebel=[])
    _TYP[seed, h["tuer"][0]] = log
    baue(w, d, W, h["dach"], fuss, h["tuer"], stil, rng, zone, log=log, saeulen=sl, hoefe=[(r[0], r[2], r[1], r[3]) for r in h["hof"]])
    for r in h["hof"]: w.polygon(sbox(r[0], r[2], r[1], r[3]), .03, "Platten", (.95, .95, .95))
    for x, y, z, hs in sl: w.netz(ausst["saeule"](hs), x, y, z)
    r = max(h["hof"], key=lambda r: (r[1] - r[0]) * (r[3] - r[2]))
    E = Einrichter(W, h["tuer"], [(x, y) for x, y, _, _ in sl])
    for q in h["dach"]:                                                    # upper floor: needs a stair inside
        if q[4] < 5.5: continue
        for m in sorted([m for m in h["raum"] if q[0] <= m[0] and m[1] <= q[1] and q[2] <= m[2] and m[3] <= q[3]], key=lambda m: m is gross):
            p = E.stelle(ausst["treppe"], m, "wand", rng)
            if p: w.netz(ausst["treppe"], p[0], p[1], 0, p[2]); log["moebel"].append((E.belegt[-1], 0)); break
        else: print("Haustyp", seed + 1, "Obergeschoss ohne Treppe")
    for k_, n_, wo in (("altar", 1, "mitte"), ("pithos", 3, "wand"), ("bank", 1, "wand")):
        for _ in range(n_):
            p = E.stelle(ausst[k_], r, wo, rng)
            if p: w.netz(ausst[k_], p[0], p[1], .03, p[2]); log["moebel"].append((E.belegt[-1], 0))
    return w, d, log


# ------------------------------------------------------------------ excavated quarter
PLAN = json.load(open(os.path.join(HERE, "..", "daten", "plan", "hausmauern_1904.json")))
MAUERN = unary_union([Polygon(w["a"], w["l"]).buffer(0) for w in PLAN["waende"]])
RAEUME = list(csv.DictReader(open(os.path.join(HERE, "..", "daten", "recherche", "raeume_haeuser.csv"), encoding="utf-8")))
# cells of one floor level: x0, x1, y0, y1, facade style, level reference point (x, y) or None = centre
Q, B, Pz = ("Quader", 1), ("Bruchstein", 1), ("Putz", 1.)
ZELLEN = [
    (-324.9, -310.9, -100.5, -76.8, Pz, None), (-310.9, -302.7, -100.5, -76.8, Q, None), (-324.6, -302.9, -76.8, -55.5, B, (-320, -68)),
    (-299.6, -290.7, -101, -77.0, Q, None), (-290.7, -281.4, -101, -77.0, Pz, None), (-281.4, -263.9, -101, -77.0, Q, None), (-302.9, -294.7, -77.0, -62.6, Pz, None), (-294.7, -263.9, -77.0, -62.6, B, (-272, -70)),
    (-261.4, -251.2, -101.2, -76.6, Pz, None), (-251.2, -243.0, -101.2, -76.6, Q, None), (-243.0, -234.4, -101.2, -76.6, B, None), (-234.4, -225.3, -101.2, -76.6, Q, None), (-261.2, -250.8, -76.6, -64.6, Pz, None), (-250.8, -225.0, -76.6, -65.0, B, None),
    (-222.2, -209.0, -101.2, -96.0, Q, (-215, -101)), (-209.0, -195.6, -101.2, -95.6, Q, (-202, -101)), (-195.6, -186.5, -101.2, -96.0, Q, (-191, -101)),
    (-222.0, -209.0, -96.0, -71.8, Pz, None), (-209.0, -186.5, -95.8, -73.2, Q, (-191, -84)),
    (-183.2, -175.3, -100.9, -95.3, Q, (-179, -101)), (-175.3, -165.0, -100.9, -95.2, Q, (-170, -101)), (-165.0, -156.2, -100.9, -95.0, Q, (-160.5, -101)), (-156.2, -146.8, -100.6, -95.0, Q, (-151.5, -101)),
    (-183.0, -165.0, -95.2, -75.8, Pz, None), (-165.0, -146.8, -95.0, -75.2, B, None), (-158.8, -147.6, -71, -53.8, Q, None),
    (-299.9, -281.6, -126, -107.0, Pz, (-290, -110)), (-281.6, -272.6, -126, -107.0, Q, (-277, -110)), (-302.6, -290, -132, -126.0, B, None), (-281.8, -272.6, -138.2, -133.4, B, None),
    (-270.2, -249.6, -132.6, -107.0, Q, (-262, -109)), (-249.6, -237.0, -132.6, -107.0, Pz, (-243, -112)), (-237.0, -224.0, -125.6, -107.0, Q, (-230, -112)), (-232.9, -224.0, -145, -125.6, B, None),
    (-270.3, -252.6, -143.4, -132.6, B, (-262, -134)), (-252.6, -232.9, -143.4, -132.6, B, None),
    (-219.9, -204.7, -122.2, -107.0, Pz, (-212, -110)), (-222.4, -204.7, -143.5, -122.2, B, None), (-204.7, -186.1, -122.9, -107.0, Q, (-196, -111)), (-204.7, -186.1, -143.6, -122.9, Pz, None),
    (-182.9, -165.0, -131.0, -107.6, Q, (-174, -112)), (-165.0, -146.6, -131.0, -107.6, Pz, (-156, -112)), (-182.9, -165.0, -154.6, -131.0, Q, (-174, -150)), (-165.0, -146.8, -155.0, -131.0, B, (-156, -150)),
    (-144.2, -124.6, -131.6, -107.6, Pz, (-135, -112)), (-124.6, -115.0, -129.7, -107.6, Q, (-120, -112)), (-144.2, -124.6, -154.9, -131.6, Q, (-135, -150)),
    (-124.6, -103.1, -154.9, -129.7, Pz, (-114, -150)), (-103.1, -75.0, -154.4, -129.7, Q, (-89, -150)), (-103.7, -75.1, -127.2, -122.9, Q, (-90, -126)),
    (-336.8, -319.0, 4.7, 27.8, Pz, (-328, 6)), (-319.0, -301.0, 4.7, 27.8, Q, (-310, 6)), (-297.7, -280.2, 4.9, 27.8, B, (-289, 6)), (-280.2, -262.5, 4.9, 27.4, Pz, (-271, 6)),
    (-259.0, -241.2, 4.3, 26.9, Q, (-250, 6)), (-241.2, -223.4, 4.0, 26.0, Pz, (-232, 6)), (-219.5, -209.6, 3.9, 25.4, B, (-214, 6)), (-207.9, -184.0, 3.9, 24.4, Q, (-196, 6)), (-180.4, -166.1, 3.4, 33.4, Q, (-173, 6)), (-163.8, -145.1, 3.3, 30.5, Pz, (-154, 6)),
]
OFFEN = [(-115.0, -72.6, -123.0, -107.9)]                 # fish and meat market


def groesstes(m):
    """largest rectangle of True cells"""
    best, H = (0,), np.zeros(m.shape[1], int)
    for i in range(m.shape[0]):
        H = np.where(m[i], H + 1, 0); st = []
        for j in range(len(H) + 1):
            h = H[j] if j < len(H) else 0
            s = j
            while st and st[-1][1] >= h:
                s, hh = st.pop()
                if hh * (j - s) > best[0]: best = (hh * (j - s), i - hh + 1, i + 1, s, j)
            st.append((s, h))
    return best


def daecher_fuer(cell, hoefe, rng, oeci):
    x0, x1, y0, y1 = cell; D = .5
    nx, ny = int(round((x1 - x0) / D)), int(round((y1 - y0) / D))
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    m = np.ones((ny, nx), bool)
    X, Y = np.meshgrid(x0 + (np.arange(nx) + .5) * dx, y0 + (np.arange(ny) + .5) * dy)
    for a, b, c, d in hoefe: m &= ~((X > a) & (X < b) & (Y > c) & (Y < d))
    out = []; frei = [h for h in hoefe if h[1] > x0 and h[0] < x1 and h[3] > y0 and h[2] < y1]
    for _ in range(34):
        b = groesstes(m)
        if b[0] * dx * dy < 2.2: break
        _, i0, i1, j0, j1 = b
        w, t = (j1 - j0) * dx, (i1 - i0) * dy
        if min(w, t) < .95: m[i0:i1, j0:j1] = False; continue
        if min(w, t) > 9:                                # too wide for one roof: take half
            if w < t: j1 = j0 + (j1 - j0) // 2
            else: i0 = i1 - (i1 - i0) // 2
        elif max(w, t) > 13 and rng.random() < .75:
            if w > t: j1 = j0 + int((j1 - j0) * rng.uniform(.4, .6))
            else: i0 = i1 - int((i1 - i0) * rng.uniform(.4, .6))
        m[i0:i1, j0:j1] = False
        r = (x0 + j0 * dx, x0 + j1 * dx, y0 + i0 * dy, y0 + i1 * dy)
        h = rng.uniform(3.3, 3.75)
        if any(r[0] < ox < r[1] and r[2] < oy < r[3] for ox, oy in oeci): h = rng.uniform(4.6, 5.0)
        elif rng.random() < .16 and min(r[1] - r[0], r[3] - r[2]) > 4: h = rng.uniform(5.9, 6.4)
        w, t = r[1] - r[0], r[3] - r[2]; tief = None
        if min(w, t) < 4.3:
            c = ((r[0] + r[1]) / 2, (r[2] + r[3]) / 2)
            z = min(frei, key=lambda q: math.dist(c, ((q[0] + q[1]) / 2, (q[2] + q[3]) / 2))) if frei else (c[0] - 1, c[0] + 1, c[1] - 9, c[1] - 7)
            q = ((z[0] + z[1]) / 2, (z[2] + z[3]) / 2)
            tief = ("o" if q[0] > c[0] else "w") if w < t else ("n" if q[1] > c[1] else "s")
        out.append((*r, h, tief))
    return out


def randmauern(cell, W, tueren, rng):
    """close gaps of the excavated plan along the plot edge (additions), leaving one entrance"""
    x0, x1, y0, y1 = cell; t = .55; neu, neut = [], []
    ein = any(abs(((d[0] + d[1]) / 2) - e) < .6 for d in tueren for e in (x0, x1)) or any(abs(((d[2] + d[3]) / 2) - e) < .6 for d in tueren for e in (y0, y1))
    for a, b, R in (((x0, y0), (x1, y0), (0, .3)), ((x1, y0), (x1, y1), (-.3, 0)), ((x1, y1), (x0, y1), (0, -.3)), ((x0, y1), (x0, y0), (.3, 0))):
        ls = LineString([(a[0] + R[0], a[1] + R[1]), (b[0] + R[0], b[1] + R[1])])
        fr = ls.difference(W.buffer(.35)).difference(unary_union([sbox(d[0], d[2], d[1], d[3]).buffer(.6) for d in tueren]) if tueren else Polygon())
        for s in (fr.geoms if hasattr(fr, "geoms") else [fr]):
            if s.is_empty or s.length < .3: continue
            c = s.buffer(t / 2, cap_style=2)
            s2 = LineString([s.interpolate(-0.0), s.interpolate(s.length)])
            (u0, v0), (u1, v1) = s.coords[0], s.coords[-1]
            L = s.length; ex = ((u1 - u0) / L * .8, (v1 - v0) / L * .8)
            m = LineString([(u0 - ex[0], v0 - ex[1]), (u1 + ex[0], v1 + ex[1])]).buffer(t / 2, cap_style=2).intersection(sbox(x0, y0, x1, y1))
            if not ein and L > 2.5:
                q = s.interpolate(L / 2); hw = .65
                d = (q.x - hw, q.x + hw, q.y - t / 2, q.y + t / 2) if abs(ex[0]) > abs(ex[1]) else (q.x - t / 2, q.x + t / 2, q.y - hw, q.y + hw)
                m = m.difference(sbox(d[0], d[2], d[1], d[3])); neut.append(d); ein = True
            neu.append(m)
    return unary_union([W, *neu]), tueren + neut


def _boxen(d, t=.0): return sbox(d[0] - (0 if d[1] - d[0] >= d[3] - d[2] else t), d[2] - (t if d[1] - d[0] >= d[3] - d[2] else 0), d[1] + (0 if d[1] - d[0] >= d[3] - d[2] else t), d[3] + (t if d[1] - d[0] >= d[3] - d[2] else 0))


def _aussen(d, C):
    """point 0.7 m in front of a door on the side outside the cell, or None"""
    from pruefung import seiten
    p = [q for q in seiten(d, .7) if not C.contains(Point(q))]
    return p[0] if len(p) == 1 else None


def zellen_vorbereiten(strasse, natur):
    """floor levels: from the street in front of the attested entrance; shops get one level each"""
    out = []; laden = [r for r in RAEUME if r["raum"] == "Laden"]
    for x0, x1, y0, y1, stil, ref in ZELLEN:
        ls = sorted((float(r["mitte_x_m"]), float(r["laenge_m"]) if 45 <= float(r["laengsachse_azimut_grad"]) <= 135 else float(r["breite_m"])) for r in laden if x0 < float(r["mitte_x_m"]) < x1 and y0 < float(r["mitte_y_m"]) < y1)
        teil = [x0]
        if y1 - y0 < 7:
            for (a, w), (b, v) in zip(ls, ls[1:]): teil.append((a + w / 2 + b - v / 2) / 2)
        teil.append(x1)
        for a, b in zip(teil, teil[1:]): out.append([a, b, y0, y1, stil, ref if len(teil) == 2 else ((a + b) / 2, ref[1])])
    for c in out:
        x0, x1, y0, y1, stil, ref = c; C = sbox(x0, y0, x1, y1); h = []
        for d in PLAN["tueren"]:
            if not C.buffer(.3).intersects(sbox(d[0], d[2], d[1], d[3])): continue
            p = _aussen(d, C)
            if p and not any(k is not c and k[0] < p[0] < k[1] and k[2] < p[1] < k[3] for k in out):
                v = strasse(*p)
                if v is not None: h.append(v)
        z = float(natur(np.array([ref[0] if ref else (x0 + x1) / 2]), np.array([ref[1] if ref else y0 + (y1 - y0) * .45]), False)[0])
        if not h:                                                              # no attested street door: level of the best fitting point of the street
            U = C.buffer(1.0, join_style=2).exterior
            for s in np.arange(0, U.length, .5):
                p = U.interpolate(s)
                if any(k[0] < p.x < k[1] and k[2] < p.y < k[3] for k in out): continue
                v = strasse(p.x, p.y)
                if v is not None: h.append(v)
            if h: h = [min(h, key=lambda v: abs(v - z))]
        if h: z = float(np.median(h)) if y1 - y0 < 7 else min(h, key=lambda v: abs(v - z))
        c.append(z)
    return out


def _teile(g): return [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon"]


SPERR = set()                                                              # places where a door would open against a wall or a drop (filled by trial runs)


def durchbruch(W, von, ziel, breite=1.0, tmax=1.3, wert=lambda p, q: 0, klar=.8):
    """finds a place for a door through the wall between region 'von' and region 'ziel'; returns the door rectangle"""
    best = None; pz = prep(ziel); pv = prep(von)
    for r in [von.exterior, *von.interiors]:
        c = list(r.coords)
        for a, b in zip(c, c[1:]):
            L = math.dist(a, b)
            if L < breite + .1: continue
            u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            if min(abs(u[0]), abs(u[1])) > .3: continue
            for s in np.arange(breite / 2 + .05, L - breite / 2 - .04, .2):
                m = (a[0] + u[0] * s, a[1] + u[1] * s)
                for n in ((u[1], -u[0]), (-u[1], u[0])):
                    if pv.contains(Point(m[0] + n[0] * .1, m[1] + n[1] * .1)): continue
                    t = next((t for t in np.arange(.2, tmax, .05) if pz.contains(Point(m[0] + n[0] * t, m[1] + n[1] * t))), None)
                    if t is None: continue
                    t += .02; h = breite / 2
                    if abs(u[0]) > .9: d = (m[0] - h, m[0] + h, min(m[1], m[1] + n[1] * t), max(m[1], m[1] + n[1] * t))
                    else: d = (min(m[0], m[0] + n[0] * t), max(m[0], m[0] + n[0] * t), m[1] - h, m[1] + h)
                    if any(abs((d[0] + d[1]) / 2 - s_[0]) + abs((d[2] + d[3]) / 2 - s_[1]) < .3 for s_ in SPERR): continue
                    f = tuerfeld(d, klar).difference(_boxen(d, .04))
                    if W.intersection(f).area > .02: continue
                    v = abs(s - L / 2) * .1 + t + wert(m, (m[0] + n[0] * (t + .6), m[1] + n[1] * (t + .6)))
                    if best is None or v < best[0]: best = (v, d)
    return best and best[1]


def hof_frei(h):
    """a court read by hand from the plate must not cover measured rooms: largest free rectangle"""
    D = .5; nx, ny = int((h[1] - h[0]) / D), int((h[3] - h[2]) / D); m = np.ones((ny, nx), bool)
    X, Y = np.meshgrid(h[0] + (np.arange(nx) + .5) * D, h[2] + (np.arange(ny) + .5) * D)
    for r in RAEUME:
        if r["raum"].startswith(("Hof", "Gang")): continue
        x, y, L, b = (float(r[k]) for k in ("mitte_x_m", "mitte_y_m", "laenge_m", "breite_m"))
        if not 45 <= float(r["laengsachse_azimut_grad"] or 90) <= 135: L, b = b, L
        m &= ~((abs(X - x) < L / 2 + .3) & (abs(Y - y) < b / 2 + .3))
    if m.all(): return h
    q = groesstes(m)
    if q[0] * D * D < 6: return None
    return (h[0] + q[3] * D, h[0] + q[4] * D, h[2] + q[1] * D, h[2] + q[2] * D)


def westviertel(szene, boden, zellen, ausst, seed=11, sperr=()):
    """walls after the plates; every room gets an entrance. Returns columns and the room list for the furniture"""
    rng = np.random.default_rng(seed); STUFE = 1.0
    hoefe = [h for h in (hof_frei(tuple(h)) for h in PLAN["hoefe"]) if h]
    oeci = [(float(r["mitte_x_m"]), float(r["mitte_y_m"])) for r in RAEUME if r["raum"].startswith("Oecus")]
    schm = [(float(r["mitte_x_m"]), float(r["mitte_y_m"]), max(float(r["laenge_m"]), 1), float(r["flaeche_m2"])) for r in RAEUME if float(r["flaeche_m2"]) > 11.5 and r["raum"] != "Laden" and r["raum"] != "Hof"]
    gem = [sbox(float(r['mitte_x_m']) - 2, float(r['mitte_y_m']) - 2, float(r['mitte_x_m']) + 2, float(r['mitte_y_m']) + 2) for r in RAEUME]
    alle, raeume, neu, zu = [], [], 0, 0
    from pruefung import seiten
    # doors of the plates: keep them where both sides can be reached with at most a few steps, otherwise walled up
    gut = []
    for d in PLAN["tueren"]:
        d = tuple(d)
        if any(math.dist(((d[0] + d[1]) / 2, (d[2] + d[3]) / 2), s_) < .3 for s_ in sperr): zu += 1; continue
        p, q = seiten(d, .75); a, b = boden.hoehe(*p), boden.hoehe(*q)
        if abs(a - b) <= STUFE and boden.belegt(*p) and boden.belegt(*q) and not any(MAUERN.intersects(Point(s_).buffer(.14)) for s_ in seiten(d, .62)): gut.append(d)
        else: zu += 1
    alleC = unary_union([sbox(c[0], c[2], c[1], c[3]) for c in zellen])
    for i, (x0, x1, y0, y1, stil, ref, z) in enumerate(zellen):
        cell = (x0, x1, y0, y1); C = sbox(x0, y0, x1, y1)
        W = MAUERN.intersection(C)
        W = unary_union([W] + [_boxen(d, .02).intersection(C) for d in map(tuple, PLAN["tueren"]) if d not in gut])       # walled up
        nahe = [d for d in gut if C.intersects(_boxen(d, .3))]
        W, T = randmauern(cell, W, nahe, rng)
        for d in [d for d in T if d not in nahe]:                              # added entrance only where the ground outside fits
            p = _aussen(d, C)
            if p and (not boden.belegt(*p) or abs(boden.hoehe(*p) - z) > STUFE or alleC.contains(Point(p))) or any(math.dist(((d[0] + d[1]) / 2, (d[2] + d[3]) / 2), s_) < .5 for s_ in SPERR): T.remove(d); W = unary_union([W, _boxen(d, .02).intersection(C)])
        W = unary_union(_teile(W))
        for d in T: W = W.difference(_boxen(d, .3) if d in nahe else _boxen(d, .05))
        W = unary_union([p for p in _teile(W) if p.area > .06])
        # every room needs a way in: break doors where the plates show none (additions)
        wild = False                                                            # wild: no street beside the plot, entrance from the open ground
        for _ in range(26):
            fr = [p for p in _teile(C.buffer(-.35, join_style=2).difference(W)) if p.area > 1.4 and not p.buffer(-.36).is_empty]
            ein = []
            for d in T:
                p = _aussen(d, C)
                if p and (boden.belegt(*p) and abs(boden.hoehe(*p) - z) <= STUFE or wild and not boden.belegt(*p)) and not alleC.contains(Point(p)): ein.append(d)
            if not ein:                                          # no street entrance yet
                aus = C.buffer(1.5, join_style=2).difference(alleC)
                k = None
                for p in sorted(fr, key=lambda p: -p.area)[:6]:
                    if aus.is_empty: break
                    k = durchbruch(W, p, aus, 1.2, wert=lambda m, q: 20 if wild and boden.belegt(*q) else 0 if wild else 9 if not boden.belegt(*q) or abs(boden.hoehe(*q) - z) > STUFE else 2 * abs(boden.hoehe(*q) - z))
                    if k and wild and _aussen(k, C) and not boden.belegt(*_aussen(k, C)): break
                    if k and boden.belegt(*(_aussen(k, C) or (0, 0))) and abs(boden.hoehe(*(_aussen(k, C) or (0, 0))) - z) <= STUFE: break
                    k = None
                if k is None and not wild: wild = True; continue
                if k is None: ein = None
                else: T.append(k); W = W.difference(_boxen(k, .03)); neu += 1; continue
            if ein is None: print('  ohne Straßeneingang:', [round(v, 1) for v in cell], round(z, 1))
            innen = lambda d: next((j for j, p in enumerate(fr) if p.intersects(_boxen(d, .45))), None)
            start = {innen(d) for d in ein} if ein else {max(range(len(fr)), key=lambda j: fr[j].area)} if fr else set()
            offen = [j for j in range(len(fr)) if j not in start]
            if not offen: break
            ziel = unary_union([fr[j] for j in start if j is not None]); getan = False
            for j in sorted(offen, key=lambda j: fr[j].distance(ziel)):
                k = durchbruch(W, fr[j], ziel, .9) or durchbruch(W, fr[j], ziel, .75) or durchbruch(W, fr[j], ziel, .75, 2.3, klar=.68) or durchbruch(W, fr[j], ziel, .7, 2.6, klar=.4)
                if k: T.append(k); W = W.difference(_boxen(k, .03)); neu += 1; getan = True; break
            if not getan: break
        for d in [d for d in T if d not in gut]:                               # nothing that opens against a wall or a drop
            q = _aussen(d, C)
            if q and (abs(boden.hoehe(*q) - z) > STUFE + .05 and boden.belegt(*q)) or any(math.dist(((d[0] + d[1]) / 2, (d[2] + d[3]) / 2), s_) < .3 for s_ in sperr): SPERR.add((float(d[0] + d[1]) / 2, float(d[2] + d[3]) / 2)); T.remove(d); W = unary_union([W, _boxen(d, .02).intersection(C)])
        hh = [h for h in hoefe if h[1] > x0 + .4 and h[0] < x1 - .4 and h[3] > y0 + .4 and h[2] < y1 - .4]
        frei_ = [(x0 + (x1 - x0) * a, x0 + (x1 - x0) * (a + .35), y0 + (y1 - y0) * b, y0 + (y1 - y0) * (b + .33)) for a in (.35, .5, .15) for b in (.15, .3, .5)]
        frei_ = [q for q in frei_ if not any(g.intersects(sbox(q[0], q[2], q[1], q[3])) for g in gem)]
        if not hh and frei_ and (x1 - x0) * (y1 - y0) > 190: hh = frei_[:1]
        D = daecher_fuer(cell, hh, rng, oeci)
        w, d, sl = Netz(), Netz(), []
        E = Einrichter(W, T, [])                                               # upper floors only where an inner stair fits
        for j, q in enumerate(D):
            if q[4] < 5.5: continue
            ok = None
            for r in RAEUME:
                mx, my, lx, ly = float(r["mitte_x_m"]), float(r["mitte_y_m"]), float(r["laenge_m"]), float(r["breite_m"])
                if not 45 <= float(r["laengsachse_azimut_grad"] or 90) <= 135: lx, ly = ly, lx
                if not (q[0] < mx < q[1] and q[2] < my < q[3]) or r["raum"] in ("Laden", "Hof"): continue
                ok = E.stelle(ausst["treppe"], (mx - lx / 2, mx + lx / 2, my - ly / 2, my + ly / 2), "wand", rng)
                if ok: w.netz(ausst["treppe"], ok[0], ok[1], z, ok[2]); LOG["moebel"].append((E.belegt[-1], z, "treppe")); break
            if not ok: D[j] = (*q[:4], 3.6, q[5])
        sc = [s for s in schm if x0 < s[0] < x1 and y0 < s[1] < y1]
        raumteile = _teile(C.difference(W).difference(unary_union([_boxen(d, .02) for d in T]) if T else Polygon()))
        schema = []                                                            # one painting scheme per room: that of its largest measured part
        for p in raumteile:
            k = [s_ for s_ in sc if p.contains(Point(s_[0], s_[1]))]
            schema.append(int(max(k, key=lambda s_: s_[3])[0] * 7) % 3 if k else None)
        zone = lambda q: next((("schmuck", c_) for p, c_ in zip(raumteile, schema) if c_ is not None and p.contains(Point(q))), None)
        eigen = [t for t in T if x0 <= (t[0] + t[1]) / 2 < x1 and y0 <= (t[2] + t[3]) / 2 < y1]
        baue(w, d, W, D, C, eigen, stil, rng, zone, z, 2.7, sl, [(max(h[0], x0), max(h[2], y0), min(h[1], x1), min(h[3], y1)) for h in hh], .5, log=LOG)
        sl[:] = [c_ for c_ in sl if not any(m_[0].buffer(.25).contains(Point(c_[:2])) for m_ in LOG["moebel"])]
        for t in eigen: schwelle(w, t, z, boden)
        for h in hh:
            g = sbox(max(h[0], x0), max(h[2], y0), min(h[1], x1), min(h[3], y1)).difference(W)
            w.polygon(g, z + .03, "Platten", (.95, .95, .95))
        nr = f"{i + 1:02d}"
        szene.teil("Haus_West_" + nr, w); szene.teil("Dach_West_" + nr, d)
        alle += sl; LOG["saeule"] += sl
    print("Westviertel:", len(zellen), "Bodenflächen;", neu, "Türen ergänzt,", zu, "Türlücken wegen Höhensprung geschlossen")
    for r in RAEUME:
        x, y = float(r["mitte_x_m"]), float(r["mitte_y_m"])
        az = float(r["laengsachse_azimut_grad"] or 90); L, Bb = float(r["laenge_m"]), float(r["breite_m"])
        ns = az < 45 or az > 135
        raeume.append((x, y, Bb if ns else L, L if ns else Bb, r["raum"]))
    return alle, raeume


def schwelle(n, d, z, boden):
    """steps on the lower side of a door whose two sides differ in level"""
    from pruefung import seiten
    along = d[1] - d[0] >= d[3] - d[2]
    for k, q in enumerate(seiten(d, .7)):
        dz = z - boden.hoehe(*q)
        if dz > .12: lo, hi, s, basis_ = boden.hoehe(*q), z, -1 if k == 0 else 1, 0
        elif dz < -.12: lo, hi, s, basis_ = z, boden.hoehe(*q), 1 if k == 0 else -1, 1
        else: continue
        m = max(1, math.ceil((hi - lo) / .2 - .01)); st = (hi - lo) / m
        for i in range(1, m):
            t = .28 * (m - i)
            if along:
                e = (d[2] if s < 0 else d[3]); y = sorted((e, e + s * t)); n.quader(d[0] - .12, d[1] + .12, *y, lo - .3, lo + st * i, "Marmor", (.9, .9, .9))
            else:
                e = (d[0] if s < 0 else d[1]); x = sorted((e, e + s * t)); n.quader(*x, d[2] - .12, d[3] + .12, lo - .3, lo + st * i, "Marmor", (.9, .9, .9))


def saum(Z, zellen):
    """paving between the house fronts and the street strip (the excavated fronts stand up to 2 m back from the straight street edge)"""
    for x0, x1, y0, y1, *_ in zellen:
        for ax, k, s in (("x", y0, -1), ("x", y1, 1), ("y", x0, -1), ("y", x1, 1)):
            a, b = (x0, x1) if ax == "x" else (y0, y1); P = []
            for t in np.arange(a + .3, b - .2, .8):
                for g in np.arange(.3, 2.6, .25):
                    q = (t, k + s * g) if ax == "x" else (k + s * g, t)
                    if any(c[0] < q[0] < c[1] and c[2] < q[1] < c[3] for c in zellen): break
                    if Z.belegt(*q): P.append((t, g, Z.hoehe(*q))); break
            if len(P) < 4 or np.median([p[1] for p in P]) < .4 or len(P) < .4 * (b - a) / .8: continue
            g = float(np.median([p[1] for p in P])) + .1; pr = [(p[0], p[2]) for p in P]; pr = [(a, pr[0][1])] + pr + [(b, pr[-1][1])]
            u, v = sorted((k, k + s * g))
            if ax == "x": Z.schraeg(a, b, u, v, "x", pr, "Platten", W1, "Bruchstein", "Strasse_Saum")
            else: Z.schraeg(u, v, a, b, "y", pr, "Platten", W1, "Bruchstein", "Strasse_Saum")
