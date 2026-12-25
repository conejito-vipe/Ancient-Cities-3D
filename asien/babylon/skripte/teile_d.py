"""Babylon, stage D: building parts and plants (small meshes, mostly placed as instances).

Sources for the houses: Pedersén 2021, ch. 6 and p. 276; Koldewey 1914, ch. XLII and XLVI (see daten/stufe_d.md).
Leaf cards (karten) and tubes (roehre) are taken over from asien/priene/skripte/ausstattung.py.
Local frame: x east, y north, z up, metres; the lot of a house runs from (0, 0) to (W, D).
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from kern_d import Netz, W1, lin

PUTZ = [tuple(lin(c)) for c in ((.93, .91, .86), (.90, .86, .78), (.88, .84, .76), (.94, .92, .88), (.86, .80, .70))]   # gypsum wash, varied (assumption)
LEHM = tuple(lin((.74, .66, .54)))


# ------------------------------------------------------------------ basics
def roehre(n, P, R, mat, col, seg=6, kappe=True):
    """tube along a polyline with radii R (Priene ausstattung.py)"""
    P = np.asarray(P, float); m = len(P)
    for i in range(m - 1):
        a, b = P[i], P[i + 1]; d = b - a; L = np.linalg.norm(d)
        if L < 1e-6: continue
        d /= L; e = np.cross(d, (0, 0, 1)) if abs(d[2]) < .95 else np.cross(d, (1, 0, 0)); e /= np.linalg.norm(e); f = np.cross(d, e)
        an = np.linspace(0, 2 * math.pi, seg + 1)
        ring = lambda c, r: np.array([c + r * (math.cos(t) * e + math.sin(t) * f) for t in an])
        A, B = ring(a, R[i]), ring(b, R[i + 1])
        V = np.concatenate([A, B]); N = np.concatenate([(A - a) / max(R[i], 1e-6), (B - b) / max(R[i + 1], 1e-6)])
        U = np.array([(k / seg, 0) for k in range(seg + 1)] + [(k / seg, L) for k in range(seg + 1)])
        I = [(k, k + 1, k + seg + 2) for k in range(seg)] + [(k, k + seg + 2, k + seg + 1) for k in range(seg)]
        n.roh(mat, V, N, U, col, I)
    if kappe:
        n.flaeche([P[-1] + R[-1] * .01 * np.array((math.cos(t), math.sin(t), 0)) for t in np.linspace(0, 2 * math.pi, 5)[:-1]], mat, col)


def karten(n, P, groesse, zelle, rng, kreuz=1, col=(1, 1, 1), stehend=False):
    """leaf cards: random oriented quads with the atlas cell (Priene ausstattung.py)"""
    ix, iy = zelle; u0, u1 = ix / 4 + .003, (ix + 1) / 4 - .003; v1, v0 = 1 - iy / 2 - .004, 1 - (iy + 1) / 2 + .004
    P = np.asarray(P, float); c = P.mean(0) - (0, 0, .4)
    for p in P:
        g = groesse * rng.uniform(.75, 1.25)
        for _ in range(kreuz):
            a = rng.uniform(0, 2 * math.pi)
            if stehend:
                u, v = np.array([math.cos(a), math.sin(a), 0]) * g / 2, np.array([0, 0, g]); q = [p - u, p + u, p + u + v, p - u + v]; N = np.array([0, 0, 1.])
            else:
                e = rng.normal(size=3); e /= np.linalg.norm(e); u = np.cross(e, rng.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(e, u)
                q = [p - (u + v) * g / 2, p + (u - v) * g / 2, p + (u + v) * g / 2, p - (u - v) * g / 2]; N = p - c; N = N / (np.linalg.norm(N) + 1e-6)
            k = rng.uniform(.75, 1.08)
            n.roh("Laub", q, np.tile(N, (4, 1)), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], np.array(col) * k, [(0, 1, 2), (0, 2, 3)])


def stufenzinnen(n, P, z, t, mat, col=W1, breite=1.1, abstand=1.9, h=1.0):
    """Neo-Babylonian stepped merlons along a closed or open path P (list of 2D points), three steps each (assumption on size)"""
    P = np.asarray(P, float)
    for a, b in zip(P[:-1], P[1:]):
        d = b - a; L = float(np.linalg.norm(d))
        if L < breite: continue
        d /= L; e = np.array([-d[1], d[0]])
        k = int(L // abstand)
        for i in range(k):
            c = a + d * ((i + .5) * L / k)
            for s, (w, z0, z1) in enumerate(((breite, 0, h * .45), (breite * .66, h * .45, h * .75), (breite * .33, h * .75, h))):
                q = [c - d * w / 2 - e * t / 2, c + d * w / 2 - e * t / 2, c + d * w / 2 + e * t / 2, c - d * w / 2 + e * t / 2]
                n.prisma(Polygon(q), z + z0, z + z1, mat, col=col)


def vorlagen(n, P, z0, z1, mat, col=W1, breite=1.0, tief=.35, abstand=2.2, ausser=()):
    """projections on the outside of a counter-clockwise outline (toothed walls, Koldewey ch. XLII); ausser: [(centre, half width)] kept free"""
    P = np.asarray(P, float)
    for a, b in zip(P, np.roll(P, -1, 0)):
        d = b - a; L = float(np.linalg.norm(d))
        if L < breite * 2: continue
        d /= L; o = np.array([d[1], -d[0]])                     # outward = right of the walking direction
        k = int(L // abstand)
        for i in range(k):
            c = a + d * ((i + .5) * L / k)
            if any(np.linalg.norm(c - np.asarray(m)) < hw for m, hw in ausser): continue
            q = [c - d * breite / 2, c + d * breite / 2, c + d * breite / 2 + o * tief, c - d * breite / 2 + o * tief]
            n.prisma(Polygon(q), z0, z1, mat, col=col)


def relieftafel(n, c, normal, w, h, z0, mat, spiegel=False):
    """flat photo panel in front of a wall (UV 0..1, mirrored if the walking direction needs it)"""
    nn = np.array([normal[0], normal[1], 0.]); nn /= np.linalg.norm(nn); r = np.array([-nn[1], nn[0], 0.])
    c = np.array([c[0], c[1], 0.]) + nn * .03
    a, b = c - r * w / 2, c + r * w / 2
    P = [a + (0, 0, z0), b + (0, 0, z0), b + (0, 0, z0 + h), a + (0, 0, z0 + h)]
    uv = [(1, 0), (0, 0), (0, 1), (1, 1)] if spiegel else [(0, 0), (1, 0), (1, 1), (0, 1)]
    n.flaeche(P, mat, W1, uv, nn)


# ------------------------------------------------------------------ houses (Merkes type)
HAUS_W = (12.0, 16.0, 22.0, 30.0, 38.0, 46.0)     # lot widths; with a depth of 28 m: 336 to 1,288 m² (Merkes houses 330-1,900 m², Pedersén 2021)
HAUS_D = 28.0
WAND, INNEN, H_RAUM, DACH, BRUEST = 1.0, .7, 3.0, .35, .7   # outer wall 1.0 m (Pedersén p. 276), height 3.0 m below the roof; inner walls, roof, parapet: assumption


def hofhaus(W, D=HAUS_D, strasse="s", seed=0):
    """courtyard house on a lot W x D, street on side 's' (south, y=0) or 'n' (north, y=D).
    Principal room on the south side of the court (Koldewey ch. XLVI). Returns (walls+floors mesh, roof mesh, info)."""
    rng = np.random.default_rng(seed)
    hm, dm = Netz(), Netz()
    putz = PUTZ[seed % len(PUTZ)]
    t, ti = WAND, INNEN
    x0, x1, y0, y1 = 0., W, 0., D
    k = (W - HAUS_W[0]) / (HAUS_W[-1] - HAUS_W[0])
    cw = 6.5 + k * 9.5; cd = 6.5 + k * 7.3                    # court 6.5 x 6.5 (House VI) to 16 x 13.8 m (House III)
    pd = 3.3 + k * 3.7                                        # principal room depth 3.3 to 7.0 m
    fr = 4.5                                                  # row of rooms on the street side (vestibule, entrance room)
    sw = 0. if W < 15 else min(5.0, (W - 2 * t - cw - 2 * ti) / 2)   # side rooms
    cx0 = x0 + t + sw + (ti if sw else 0) if sw else x0 + t + 1.6     # narrow house: passage on the west side
    cx0 = cx0 if sw else x0 + t + 1.6
    cx1 = min(x1 - t - (sw + ti if sw else 0), cx0 + cw)
    if strasse == "s":                                        # street south: front row, principal room, court, back rooms
        yp0 = y0 + t + fr + ti; yp1 = yp0 + pd; cy0 = yp1 + ti; cy1 = min(y1 - t - 3.5 - ti, cy0 + cd)
    else:                                                     # street north: front row at the north, court, principal room south of it
        cy1 = y1 - t - fr - ti; cy0 = max(y0 + t + pd + ti + 3.0, cy1 - cd); yp1 = cy0 - ti; yp0 = yp1 - pd
    court = sbox(cx0, cy0, cx1, cy1)
    inner = sbox(x0 + t, y0 + t, x1 - t, y1 - t)
    walls = [sbox(x0, y0, x1, y1).difference(inner)]
    # inner walls: ring around the court and the principal room, cross walls dividing the rooms (assumption on the room order)
    walls.append(court.buffer(ti, join_style=2).difference(court).intersection(inner))
    walls.append(sbox(x0 + t, yp0 - ti, x1 - t, yp0) if strasse == "s" else sbox(x0 + t, yp0 - ti, x1 - t, yp0))
    walls.append(sbox(x0 + t, yp1, x1 - t, yp1 + ti))
    if strasse == "s":
        walls.append(sbox(x0 + t, y0 + t + fr, x1 - t, y0 + t + fr + ti))
    else:
        walls.append(sbox(x0 + t, y1 - t - fr - ti, x1 - t, y1 - t - fr))
    for xx in np.arange(x0 + t + 4.5, x1 - t - 3.5, 4.8 + rng.uniform(0, 1.5)):   # cross walls in the street row and the back row
        for (ya, yb) in (((y0 + t, y0 + t + fr) if strasse == "s" else (y1 - t - fr, y1 - t)), ((cy1 + ti, y1 - t) if strasse == "s" else (y0 + t, yp0 - ti))):
            if yb - ya > 1.5: walls.append(sbox(xx, ya, xx + ti, yb))
    if sw:
        for xs in (cx0 - ti, cx1):
            walls.append(sbox(xs, min(cy0, yp0), xs + ti, max(cy1, yp1)))
    wall = unary_union(walls).intersection(sbox(x0, y0, x1, y1))
    # doors: street door in an advanced flat wall part (Koldewey ch. XLII), inner doors into court and rooms
    tuer = []                                                 # (gap polygon, centre, normal into the house, width)
    def door(cx, cy, horiz, w, depth):
        g = sbox(cx - w / 2, cy - depth / 2, cx + w / 2, cy + depth / 2) if horiz else sbox(cx - depth / 2, cy - w / 2, cx + depth / 2, cy + w / 2)
        tuer.append((g, (cx, cy), horiz, w))
    dx = x0 + t + 1.6 + rng.uniform(0, max(.1, min(3, W - 6)))
    if strasse == "s":
        door(dx, y0 + t / 2, True, 1.3, t + .1); door(dx, y0 + t + fr + ti / 2, True, 1.1, ti + .1)
        door(cx0 - (ti / 2 if sw else .8), (yp0 + yp1) / 2, False, 1.1, ti + .1) if sw else door(x0 + t + .8, yp0 - ti / 2, True, 1.1, ti + .1)
        door((cx0 + cx1) / 2, yp1 + ti / 2, True, 1.6, ti + .1)                  # principal room -> court
        door((cx0 + cx1) / 2, cy1 + ti / 2, True, 1.1, ti + .1)                  # court -> back rooms
        if not sw: door(x0 + t + .8, yp1 + ti / 2, True, 1.1, ti + .1)            # passage -> court
    else:
        door(dx, y1 - t / 2, True, 1.3, t + .1); door(dx, y1 - t - fr - ti / 2, True, 1.1, ti + .1)
        door((cx0 + cx1) / 2, yp1 + ti / 2, True, 1.6, ti + .1)                  # court -> principal room
    if sw:
        for xs in (cx0 - ti / 2, cx1 + ti / 2):
            door(xs, (cy0 + cy1) / 2, False, 1.1, ti + .1)
    gaps = unary_union([g for g, *_ in tuer])
    hm.prisma(wall.difference(gaps), -.6, H_RAUM + DACH, "Putz", col=putz)
    hm.prisma(wall.intersection(gaps), 2.2, H_RAUM + DACH, "Putz", col=putz, unten=True)      # lintels
    # projections on the street wall, door part advanced (flat); stair, floors
    sp = [(x0, y0), (x1, y0)] if strasse == "s" else [(x1, y1), (x0, y1)]
    d_ = np.array(sp[1]) - np.array(sp[0]); L = np.linalg.norm(d_); d_ /= L; o = np.array([d_[1], -d_[0]])
    for s_ in np.arange(1.5, L - .8, 3.0):
        c = np.array(sp[0]) + d_ * s_
        if abs((c[0]) - dx) < 2.2: continue
        q = [c - d_ * .5, c + d_ * .5, c + d_ * .5 + o * .35, c - d_ * .5 + o * .35]
        hm.prisma(Polygon(q), -.6, H_RAUM + DACH + BRUEST, "Putz", col=putz)
    yy = sp[0][1]; q = [(dx - 1.6, yy), (dx + 1.6, yy), (dx + 1.6, yy - .35 if strasse == "s" else yy + .35), (dx - 1.6, yy - .35 if strasse == "s" else yy + .35)]
    hm.prisma(Polygon(q).buffer(0).difference(sbox(dx - .65, yy - 1, dx + .65, yy + 1)), -.6, H_RAUM + DACH + BRUEST, "Putz", col=putz)   # advanced door part
    hm.prisma(Polygon(q).buffer(0).intersection(sbox(dx - .65, yy - 1, dx + .65, yy + 1)), 2.2, H_RAUM + DACH + BRUEST, "Putz", col=putz, unten=True)
    hm.polygon(inner.difference(court).difference(wall), .02, "Lehm", LEHM)
    hm.polygon(court, .03, "Brannt")
    for g, (gx, gy), horiz, w in tuer:                         # thresholds: floor through the door gaps
        hm.polygon(g.intersection(wall), .02, "Lehm", LEHM)
    # wooden stair to the roof against the court wall (Koldewey ch. XLVI), 9 steps
    sx = cx1 - 1.0; n_st = 9; rise = (H_RAUM + DACH) / n_st
    for i in range(n_st):
        ya = cy0 + .3 + i * .36 if strasse == "s" else cy1 - .3 - (i + 1) * .36
        hm.quader(sx, sx + .9, ya, ya + .36, 0, (i + 1) * rise, "Holz", (.8, .7, .6))
    # furniture: bench in the principal room, storage jars, hearth in the court (assumption)
    hm.quader(cx0 + .5, cx0 + 2.5, yp0 + .1, yp0 + .55, 0, .45, "Brannt")
    for j in range(2):
        hm.drehkoerper([(0, 0), (.3, .35), (.22, .78), (.15, .9)], "Lehm", (.8, .55, .4), 7, x=x1 - t - .5 - j * .7, y=(y0 + t + .5) if strasse == "s" else (y1 - t - .5))
    hm.quader(cx0 + .5, cx0 + 1.3, cy1 - 1.3, cy1 - .5, .03, .3, "Brannt", (.55, .45, .4))
    # flat roof over the rooms with parapet; court open, parapet with a gap at the stair (assumption on details)
    roofp = inner.difference(court).difference(wall)        # slab between the walls; walls carry the parapet
    dm.prisma(roofp, H_RAUM, H_RAUM + DACH, "Lehm", col=LEHM, unten=True)
    brust = sbox(x0, y0, x1, y1).difference(sbox(x0 + .3, y0 + .3, x1 - .3, y1 - .3))
    dm.prisma(brust, H_RAUM + DACH, H_RAUM + DACH + BRUEST, "Putz", col=putz)
    cr = court.buffer(.25, join_style=2).difference(court).difference(sbox(sx - .2, cy0 - .5, sx + 1.3, cy1 + .5))
    dm.prisma(cr, H_RAUM + DACH, H_RAUM + DACH + .5, "Putz", col=putz)
    info = dict(W=W, D=D, strasse=strasse, tueren=[((gx, gy), horiz, w) for g, (gx, gy), horiz, w in tuer], hof=court.bounds, haupt=(cx0, yp0, cx1, yp1), wand=wall)
    return hm, dm, info


# ------------------------------------------------------------------ plants
def palme(seed):
    """date palm (Phoenix dactylifera), 9-15 m: trunk with leaf-base rings, crown of arching fronds (shape: assumption)"""
    r = np.random.default_rng(seed); n = Netz()
    H = r.uniform(9, 15); lean = r.normal(0, .5, 2)
    pts = [(0, 0, -.4), (lean[0] * .2, lean[1] * .2, H * .35), (lean[0] * .6, lean[1] * .6, H * .7), (lean[0], lean[1], H)]
    roehre(n, pts, [.30, .24, .22, .20], "Palmstamm", W1, 6)
    top = np.array(pts[-1], float)
    u0, u1, v0, v1 = .75 + .003, 1 - .003, .5 + .004, 1 - .004
    nf = int(r.integers(12, 16))
    for i in range(nf):
        a = i / nf * 2 * math.pi + r.uniform(-.15, .15); el = math.radians(r.uniform(-35, 55)); L = r.uniform(3.4, 4.6); w = L * .30
        dirv = np.array([math.cos(a), math.sin(a), 0.]); side = np.array([-math.sin(a), math.cos(a), 0.])
        P = [top]
        for s in (1, 2, 3):                                  # arch: rising, then drooping
            e = el - .45 * s; P.append(P[-1] + (dirv * math.cos(e) + np.array([0, 0, math.sin(e)])) * L / 3)
        col = np.array((1, 1, 1)) * r.uniform(.8, 1.05)
        for s in range(3):
            A, B = P[s], P[s + 1]; wa, wb = w * (.55 + .45 * s / 3), w * (.55 + .45 * (s + 1) / 3)
            q = [A - side * wa / 2, A + side * wa / 2, B + side * wb / 2, B - side * wb / 2]
            va, vb = v0 + (v1 - v0) * s / 3, v0 + (v1 - v0) * (s + 1) / 3
            N = np.cross(side, B - A); N = N / (np.linalg.norm(N) + 1e-6)     # winding q0-q1-q2 faces N
            I = [(0, 1, 2), (0, 2, 3)]
            if N[2] < 0: N = -N; I = [(0, 2, 1), (0, 3, 2)]                       # keep the upper side lit
            n.roh("Laub", q, np.tile(N, (4, 1)), [(u0, va), (u1, va), (u1, vb), (u0, vb)], col, I)
    return n


def pappel(seed):
    """Euphrates poplar (Populus euphratica), 10-14 m, narrow crown (assumption on shape)"""
    r = np.random.default_rng(seed); n = Netz(); H = r.uniform(10, 14); st = H * .25
    roehre(n, [(0, 0, -.4), (0, 0, st), (r.normal(0, .2), r.normal(0, .2), H * .8)], [.32, .24, .08], "Holz", (.62, .6, .52), 7)
    P = []
    while len(P) < 42:
        v = r.normal(size=3); v /= np.linalg.norm(v); v *= r.uniform(.55, 1) ** .5
        P.append(np.array([0, 0, st + (H - st) * .5]) + v * np.array((2.0, 2.0, (H - st) * .5)))
    karten(n, P, 1.7, (2, 0), r); return n


def tamariske(seed):
    """tamarisk shrub, 2-4 m (Tamarix, assumption on shape)"""
    r = np.random.default_rng(seed); n = Netz(); H = r.uniform(2, 4)
    for i in range(4):
        a = r.uniform(0, 2 * math.pi); roehre(n, [(0, 0, -.2), (math.cos(a) * .6, math.sin(a) * .6, H * .6)], [.08, .04], "Holz", (.5, .44, .36), 5, False)
    karten(n, [(r.normal(0, .9), r.normal(0, .9), r.uniform(H * .35, H)) for _ in range(20)], 1.3, (1, 0), r); return n


def busch(seed, zelle=(2, 1), g=.9, k=7, breit=.5):
    r = np.random.default_rng(seed); n = Netz(); karten(n, [(r.normal(0, breit), r.normal(0, breit), r.uniform(.2, .75)) for _ in range(k)], g, zelle, r); return n


def halme(seed, zelle=(0, 1), g=.55, k=3, breit=.22):
    r = np.random.default_rng(seed); n = Netz(); karten(n, [(r.normal(0, breit), r.normal(0, breit), -.04) for _ in range(k)], g, zelle, r, stehend=True); return n
