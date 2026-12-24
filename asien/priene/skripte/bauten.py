"""Priene: public buildings, c. 100 BC. Sizes from daten/recherche/bauwerke.csv; what is assumed is listed in daten/annahmen_modell.md."""
import math
import numpy as np
from shapely.geometry import Polygon, box as sbox, Point
from kern import *
from ausstattung import *
from haeuser import dach, tuer, fenster, wandflaeche, WEISS, CREME

M, MF = "Marmor", "Marmorfugen"


class Lokal:
    """temporary local frame"""
    def __init__(self, n, x=0, y=0, z=0, rot=0): self.n, self.a = n, (x, y, z, rot)
    def __enter__(self):
        n = self.n; self.alt = (n.o.copy(), n.R.copy(), n.rot0); x, y, z, r = self.a
        c = n.welt(x, y, z); n.frame(*c, n.rot0 + r); return n
    def __exit__(self, *a): self.n.o, self.n.R, self.n.rot0 = self.alt


def wand(n, a, b, t, z0, z1, mat=MF, oeff=(), col=W1, innen=None, oben=True, sockel=None):
    """straight wall from a to b (centre line), openings [(s0, s1, h0, h1)] measured from a"""
    L = math.dist(a, b); w = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    with Lokal(n, a[0], a[1], 0, w):
        def stueck(s0, s1, u, v):
            if s1 - s0 < .01 or v - u < .01: return
            for y, m in ((-t / 2, mat), (t / 2, innen or mat)):
                P = [(s0, y, u), (s1, y, u), (s1, y, v), (s0, y, v)]
                n.flaeche(P if y < 0 else P[::-1], m, col)
            n.flaeche([(s0, t / 2, u), (s0, -t / 2, u), (s0, -t / 2, v), (s0, t / 2, v)], mat, col)
            n.flaeche([(s1, -t / 2, u), (s1, t / 2, u), (s1, t / 2, v), (s1, -t / 2, v)], mat, col)
            if v < z1 - .001 or oben: n.flaeche([(s0, -t / 2, v), (s1, -t / 2, v), (s1, t / 2, v), (s0, t / 2, v)], mat, col)
            if u > z0 + .001: n.flaeche([(s0, t / 2, u), (s1, t / 2, u), (s1, -t / 2, u), (s0, -t / 2, u)], mat, col)
        s = 0
        for s0, s1, h0, h1 in sorted(oeff):
            stueck(s, s0, z0, z1); stueck(s0, s1, z0, h0); stueck(s0, s1, h1, z1); s = s1
        stueck(s, L, z0, z1)


def stufen_um(n, x0, x1, y0, y1, z1, hs, ts, mat=M, z0=None):
    """stepped platform (crepis): from the stylobate outwards; hs heights, ts treads"""
    z, e = z1, 0
    n.polygon(sbox(x0, y0, x1, y1), z1, MF)
    for i, h in enumerate(hs):
        u = z - h if not (i == len(hs) - 1 and z0 is not None) else z0
        P = [(x0 - e, y0 - e), (x1 + e, y0 - e), (x1 + e, y1 + e), (x0 - e, y1 + e)]
        for k in range(4): n.flaeche([(*P[k], u), (*P[(k + 1) % 4], u), (*P[(k + 1) % 4], z), (*P[k], z)], mat)
        z -= h
        if i < len(hs) - 1:
            e2 = e + ts[i]; Q = sbox(x0 - e2, y0 - e2, x1 + e2, y1 + e2).difference(sbox(x0 - e, y0 - e, x1 + e, y1 + e)); n.polygon(Q, z, mat); e = e2


def freitreppe(n, x0, x1, y0, tr, st, k, z0, mat=M):
    """flight of k steps rising towards +y, starting at y0 / z0; closed at the sides"""
    for i in range(k):
        n.quader(x0, x1, y0 + i * tr, y0 + k * tr + .01, z0 + i * st, z0 + (i + 1) * st, mat)


def bogen(n, w, hk, t, ring=.55, mat="Quader", seg=11, schluss=.12):
    """round arch in the x-z plane, centred at x = 0, impost height hk, thickness t (along y): wedge stones"""
    r = w / 2; a = np.linspace(math.pi, 0, seg + 1)
    for i in range(seg):
        a0, a1 = a[i], a[i + 1]; R = r + ring + (schluss if i == seg // 2 else 0); sh = .82 + .18 * ((i * 37) % 7) / 6
        P = [(r * math.cos(a0), hk + r * math.sin(a0)), (R * math.cos(a0), hk + R * math.sin(a0)), (R * math.cos(a1), hk + R * math.sin(a1)), (r * math.cos(a1), hk + r * math.sin(a1))]
        c = (sh,) * 3; e = .03 if i % 2 else .0
        n.flaeche([(x, -t / 2 - e, z) for x, z in P[::-1]][::-1] if False else [(x, -t / 2 - e, z) for x, z in (P[0], P[3], P[2], P[1])], M, c)
        n.flaeche([(x, t / 2 + e, z) for x, z in (P[0], P[1], P[2], P[3])], M, c)
        n.flaeche([(P[3][0], -t / 2 - e, P[3][1]), (P[0][0], -t / 2 - e, P[0][1]), (P[0][0], t / 2 + e, P[0][1]), (P[3][0], t / 2 + e, P[3][1])], M, c)
        n.flaeche([(P[1][0], -t / 2 - e, P[1][1]), (P[2][0], -t / 2 - e, P[2][1]), (P[2][0], t / 2 + e, P[2][1]), (P[1][0], t / 2 + e, P[1][1])], M, c)


def bogenwand(n, w, hk, t, x0, x1, z0, z1, mat="Quader"):
    """wall with an arched passage at x = 0"""
    r = w / 2 + .55
    n.quader(x0, -w / 2, -t / 2, t / 2, z0, hk, mat, oben=False); n.quader(w / 2, x1, -t / 2, t / 2, z0, hk, mat, oben=False)
    a = np.linspace(math.pi, 0, 13); B = [(r * math.cos(u), hk + r * math.sin(u)) for u in a]
    poly = Polygon([(x0, hk), (-w / 2, hk), (-w / 2 - .55, hk)] + B + [(w / 2 + .55, hk), (x1, hk), (x1, z1), (x0, z1)]).buffer(0)
    for s in (-1, 1):
        m = Netz(); m.polygon(poly, 0, mat)
        for V, N, U, C, I in m.p.get(mat, []):
            VV = np.stack([V[:, 0], np.full(len(V), s * t / 2), V[:, 1]], 1); n.roh(mat, VV, np.tile([0, s, 0.], (len(V), 1)), U, C, I[:, ::-1] if s > 0 else I)
    n.flaeche([(x0, -t / 2, z1), (x1, -t / 2, z1), (x1, t / 2, z1), (x0, t / 2, z1)], mat)
    for x, s in ((x0, -1), (x1, 1)):
        P = [(x, -t / 2, hk), (x, t / 2, hk), (x, t / 2, z1), (x, -t / 2, z1)]; n.flaeche(P if s > 0 else P[::-1], mat)
    bogen(n, w, hk, t)


def gebaelk_dorisch(n, L, z, achse, x0, tb=.62, ha=.5, hf=.52, hg=.3, metopen=3, sima=True, farbig=False, seite=False):
    """Doric entablature along x from 0 to L, front at y = 0 facing -y; depth tb behind"""
    F_ = 0.
    n.quader(0, L, F_, F_ + tb, z, z + ha - .06, M, oben=False, unten=True)
    n.quader(-.03, L + .03, F_ - .04, F_ + tb, z + ha - .06, z + ha, M, farbe("rot", 1.4) if farbig else W1, unten=True)
    n.quader(0, L, F_, F_ + tb, z + ha, z + ha + hf, M, (.93, .93, .93))
    d = achse / metopen; bt = d * .4; k = int(round((L) / d))
    c = farbe("blau", 1.5) if farbig else (.86, .87, .9)
    for i in range(k + 1):
        x = x0 + (i - math.ceil(x0 / d)) * d
        if x - bt / 2 < -.05 or x + bt / 2 > L + .05: continue
        for j in (-1, 0, 1): n.quader(x + j * bt / 3 - bt * .125, x + j * bt / 3 + bt * .125, F_ - .06, F_, z + ha, z + ha + hf - .05, M, c)
        n.quader(x - bt / 2, x + bt / 2, F_ - .07, F_, z + ha + hf - .05, z + ha + hf, M, c, unten=True)
        n.quader(x - bt / 2, x + bt / 2, F_ - .07, F_ - .04, z + ha - .11, z + ha - .06, M, W1, unten=True)
    zg = z + ha + hf
    pr = [(0, zg), (.05, zg), (.05, zg + .06), (.32, zg + .1), (.32, zg + .24), (.36, zg + hg)] + ([(.42, zg + hg + .1), (.44, zg + hg + .2), (.3, zg + hg + .2)] if sima else [(0, zg + hg)])
    n.zug([(-.0, 0), (L + .0, 0)], pr, M, zu=False)
    n.quader(0, L, 0, tb, zg, zg + hg, M)
    return zg + hg


def loewenkoepfe(n, L, z, d, y=-.44):
    k = max(1, int(L / d))
    for i in range(k + 1): ellipsoid(n, i * L / k, y, z, .11, .08, .12, M, (.9, .9, .9), 7, 4)


def halle(S, name, x, y, z, rot, L, T, ns, hs, d0, d1, x0, achse, saeule, stufen=3, innen=None, kammern=None, dachart="sattel", giebel=True, tk=0., wandmat="Quader", oeffn=(), enden=(True, True), neig=.142, bild=True):
    """stoa: front along local x, open to -y; T depth of the portico, tk depth of the chambers behind"""
    n, d = Netz(), Netz(); n.frame(x, y, z, rot); d.frame(x, y, z, rot)
    for i in range(stufen):
        n.quader(0 if not enden[0] else -.0, L, -.35 * (i + 1) - .3, T, -.24 * (i + 1) - (0 if i < stufen - 1 else .5), -.24 * i, M, matoben=MF)
    if not stufen: n.polygon(sbox(0, 0, L, T), .01, MF)
    n.polygon(sbox(.3, .6, L - .3, T + tk), .015, "Platten")
    for i in range(ns):
        px, py, pz = n.welt(x0 + i * achse, .33, 0); S.setze(f"Saeule_{name}", saeule, px, py, pz, rot)
    zo = gebaelk_dorisch(n, L, hs, achse, x0)
    for e, s in ((0, 1), (L, -1)):
        if enden[0 if e == 0 else 1]:
            wand(n, (e + s * .3, T), (e + s * .3, .75), .6, 0, hs, wandmat, innen="Putz")
            n.quader(e if s > 0 else e - .62, e + .62 if s > 0 else e, 0, .75, 0, hs, M)       # anta
        n.quader(e if s > 0 else e - .6, e + .6 if s > 0 else e, .62, T, hs, zo, "Putz", WEISS)
    wand(n, (0, T - .3), (L, T - .3), .6, 0, zo, wandmat, [(a, b, 0, h) for a, b, h in oeffn], innen="Putz" if tk else None)
    # painted band and panel pictures on the back wall (panel pictures attested in the halls, Q01 p. 206)
    k = 0; s0 = .65
    for a, b, h in sorted(oeffn) + [(L - .65, L, 0)]:
        if a - s0 > .3:
            n.quader(s0, a - .05, T - .64, T - .59, 0, 1.0, MF, W1); n.flaeche([(s0, T - .61, 1.0), (a - .05, T - .61, 1.0), (a - .05, T - .61, 1.15), (s0, T - .61, 1.15)], "Putz", farbe("rot"))
            n.flaeche([(s0, T - .605, 1.15), (a - .05, T - .605, 1.15), (a - .05, T - .605, zo), (s0, T - .605, zo)], "Putz", WEISS)
            if bild and a - s0 > 2.2:
                for q in np.arange(s0 + 1.2, a - 1.1, 4.8):
                    n.quader(q - .55, q + .55, T - .69, T - .62, 1.7, 2.5, "Holz", (.6, .5, .4), unten=True); n.flaeche([(q - .47, T - .695, 1.78), (q + .47, T - .695, 1.78), (q + .47, T - .695, 2.42), (q - .47, T - .695, 2.42)], "Farbe", F[("gelb", "hellblau", "rot", "creme")[k % 4]])
                    for w_, c_ in ((-.18, "schwarz"), (.16, "weiss")): n.flaeche([(q + w_ - .08, T - .7, 1.8), (q + w_ + .08, T - .7, 1.8), (q + w_ + .05, T - .7, 2.2), (q + w_ - .05, T - .7, 2.2)], "Farbe", F[c_])
                    k += 1
        s0 = b + .05
    if innen:
        ni, hi, xi, ai, ti, key = innen
        for i in range(ni):
            px, py, pz = n.welt(xi + i * ai, ti, 0); S.setze(f"Saeule_{name}_innen", key, px, py, pz, rot + 90)
        n.quader(.3, L - .3, ti - .25, ti + .25, hi, hi + .5, "Holz", (.7, .6, .5), unten=True)
    if kammern:
        c = [0] + list(kammern) + [L]
        for i in kammern: wand(n, (i, T), (i, T + tk - .3), .55, 0, hs, "Bruchstein", innen="Bruchstein")
        wand(n, (0, T + tk - .3), (L, T + tk - .3), .6, 0, zo, wandmat, innen="Putz")
        for e, s in ((0, 1), (L, -1)): wand(n, (e + s * .3, T + tk), (e + s * .3, T), .6, 0, zo, wandmat, innen="Putz")
    B = T + tk
    if dachart == "sattel": dach(d, 0, L, 0, B, zo, None, .42, neig, "Marmorfugen", W1, deck=.62)
    elif dachart == "pult": dach(d, 0, L, 0, B, zo, "s", .42, neig, "Marmorfugen", W1, deck=.62)
    for i in range(int(L / 2.4) + 1):                          # ceiling beams
        q = min(L - .3, .3 + i * 2.4); d.quader(q - .11, q + .11, .5, B - .3, zo - .34, zo - .06, "Holz", (.6, .5, .42), unten=True)
    S.teil(name, n); S.teil("Dach_" + name, d)
    return zo


def kassettendecke(n, x0, x1, y0, y1, z, dx):
    k = int((x1 - x0) / dx)
    n.flaeche([(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], M, farbe("blau", 1.1))
    for i in range(k + 1):
        q = x0 + (x1 - x0) * i / k; n.quader(q - .12, q + .12, y0, y1, z - .22, z, M, unten=True, oben=False)


# ================================================================== temple of Athena
def athenatempel(S):
    cx, cy, zE = -123.6, -47.0, 95.67
    n, d = Netz(), Netz(); n.frame(cx, cy, zE); d.frame(cx, cy, zE)
    Lx, Ly = 37.20 / 2, 19.55 / 2; hs = 11.62; zs = 1.07
    stufen_um(n, -Lx + .8, Lx - .8, -Ly + .8, Ly - .8, zs, [.34, .37, .36], [.4, .4], z0=-1.0)
    S.vorlage("Saeule_Athena", ionisch(hs, 1.27, 1.115, True))
    ax, ay = 3.53 * 5, 3.53 * 2.5
    pos = [(-ax + 3.53 * i, s * ay) for i in range(11) for s in (-1, 1)] + [(s * ax, -ay + 3.53 * j) for j in range(1, 5) for s in (-1, 1)]
    offen = {(-ax, y) for x, y in pos} | {(-ax + 3.53, s * ay) for s in (-1, 1)}      # west part still unfinished c. 100 BC (Q03)
    Hh = {(round(-ax, 2), round(-ay, 2)): 1.0}
    n_w = 0
    for x, y in pos:
        w = n.welt(x, y, zs)
        if x < -ax + 3.53 * 1.5:                                  # west: drums set up to different heights
            n_w += 1
            h = [5.4, 3.7, 2.2, 7.1, 4.4, 1.5, 6.3, 3.0][n_w % 8]
            b = ionisch(hs, 1.27, 1.115, True)
            m = Netz(); p = .9
            m.quader(-p, p, -p, p, 0, .24, M); m.drehkoerper([(.86, .24), (.88, .3), (.77, .37), (.77, .4), (.86, .48), (.72, .53), (.78, .6), (.76, .68), (.66, .71)], M, W1, 24)
            z = .71
            while z < h: m.drehkoerper([(.66, z), (.66, z + .02), (.67, z + .02), (.67, z + 1.35), (.66, z + 1.37), (0, z + 1.37)], M, (.93, .92, .9), 20); z += 1.37
            n.netz(m, x, y, zs)
        else: S.setze("Saeule_Athena", "Saeule_Athena", *w, 0 if abs(y) > ay - .1 and abs(x) < ax - .1 else 90)
    # entablature on the finished east part (from the 3rd column of the long sides)
    xw = -ax + 3.53 * 2 - .55; xe = ax + .55; yy = ay + .55; z = zs + hs
    pfad = [(xw, -yy), (xe, -yy), (xe, yy), (xw, yy)]
    prof = [(0, z), (0, z + .25), (.04, z + .25), (.04, z + .5), (.08, z + .5), (.08, z + .74), (.14, z + .81), (.16, z + .85), (.3, z + 1.036), (.3, z + 1.06), (.12, z + 1.06), (.12, z + 1.5), (.45, z + 1.5), (.55, z + 1.63), (.95, z + 1.65), (.95, z + 1.87), (1.0, z + 1.9), (1.08, z + 2.05), (1.18, z + 2.27), (1.0, z + 2.27)]
    n.zug(pfad, prof, M, zu=False, mats={6: ("Ornament", (1, 1, 1, 3)), 8: ("Ornament", (1, 1, 1, 0)), 12: ("Ornament", (1, 1, 1, 0)), 17: ("Ornament", (1, 1, 1, 1))}, enden=False)
    n.zug([(xe - 1.1, -yy + 1.1), (xw, -yy + 1.1)][::-1][::-1], [(0, z), (0, z + 1.5)], M, zu=False, enden=False)
    n.zug([(xw, yy - 1.1), (xe - 1.1, yy - 1.1)], [(0, z), (0, z + 1.5)], M, zu=False, enden=False)
    n.zug([(xe - 1.1, yy - 1.1), (xe - 1.1, -yy + 1.1)], [(0, z), (0, z + 1.5)], M, zu=False, enden=False)
    U = sbox(xw, -yy, xe, yy).difference(sbox(xw - 1, -yy + 1.1, xe - 1.1, yy - 1.1)); n.polygon(U, z, M, unten=True); n.polygon(U, z + 2.2, M)
    for s in (-1, 1): n.quader(xw - .01, xw, min(s * (yy - 1.1), s * yy), max(s * (yy - 1.1), s * yy), z, z + 2.2, M)
    # dentils
    def zaehne(a, b, nr):
        L = math.dist(a, b); k = int(L / .42)
        for i in range(k):
            t = (i + .5) / k; q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            w = (.13, .17) if nr[0] == 0 else (.17, .13)
            c = (q[0] + nr[0] * .28, q[1] + nr[1] * .28); n.quader(c[0] - w[0], c[0] + w[0], c[1] - w[1], c[1] + w[1], z + 1.1, z + 1.5, M, unten=True, oben=False)
    zaehne((xw, -yy), (xe, -yy), (0, -1)); zaehne((xe, yy), (xw, yy), (0, 1)); zaehne((xe, -yy), (xe, yy), (1, 0))
    for s in (-1, 1):
        k = 20
        for i in range(k):
            x = xw + (xe - xw) * (i + .5) / k; ellipsoid(n, x, s * (yy + 1.14), z + 2.12, .14, .13, .16, M, (.92, .92, .92), 8, 5)
    # cella: walls with cassette ceiling, doors, cult statue
    hx, hy = 29.48 / 2, 11.84 / 2; tw = .98; zw = z - .02
    for s in (-1, 1): wand(n, (-hx, s * (hy - tw / 2)), (hx, s * (hy - tw / 2)), tw, zs, zw, MF, col=(.72, .72, .73))
    x_t = hx - 8.84; x_w = -hx + 3.54
    wand(n, (x_t - .6, -hy + tw), (x_t - .6, hy - tw), 1.2, zs, zw, MF, [((2 * hy - 2 * tw) / 2 - 2.1, (2 * hy - 2 * tw) / 2 + 2.1, zs + .3, zs + 8.8)], (.72, .72, .73))
    wand(n, (x_w + .5, -hy + tw), (x_w + .5, hy - tw), 1.0, zs, zw, MF)
    with Lokal(n, x_t - .1, 0, zs + .3, 90):                      # door frame, open leaves
        n.zug([(-2.1, 0), (2.1, 0)], [(0, 8.5), (.12, 8.6), (.3, 9.1), (.42, 9.2), (.42, 9.35), (0, 9.35)], M, zu=False)
        for s in (-1, 1):
            n.quader(s * 2.25 - .25, s * 2.25 + .25, -.12, 0, 0, 8.5, M)
            with Lokal(n, s * 2.05, .9, 0, 90 - s * 8):
                n.quader(0, 1.95, -.05, .05, .02, 8.4, "Bronze", farbe("bronze", 1.6))
                for a in range(5): n.quader(.15, 1.8, -.09, .09, .3 + a * 1.62, 1.7 + a * 1.62, "Bronze", farbe("bronze", 1.25))
    n.polygon(sbox(x_w + 1, -hy + tw, x_t - 1.2, hy - tw), zs + .31, "Platten", (1.1, 1.1, 1.1))
    for i in (-1, 1):                                              # columns in antis
        S.setze("Saeule_Athena", "Saeule_Athena", *n.welt(hx - .6, i * 1.765, zs), 90); S.setze("Saeule_Athena", "Saeule_Athena", *n.welt(-hx + .6, i * 1.765, zs), 90)
    for e in (-1, 1): n.quader(e * hx - .55 - (.0 if e > 0 else -.0), e * hx + .55, -hy, hy, zw, z + 1.2, M, unten=True)
    zc = z + .55
    n.quader(-hx, hx, -hy, -hy + tw, zw, zc, M); n.quader(-hx, hx, hy - tw, hy, zw, zc, M)
    n.netz(athena(6.2), -8.0, 0, zs + 1.55, 90); n.quader(-9.7, -6.2, -2.05, 2.05, zs + .3, zs + 1.5, M); n.zug([(-9.7, -2.05), (-6.2, -2.05), (-6.2, 2.05), (-9.7, 2.05)], [(0, zs + 1.38), (.1, zs + 1.45), (.1, zs + 1.55), (-.3, zs + 1.55)], M)
    n.polygon(sbox(-9.7, -2.05, -6.2, 2.05), zs + 1.55, M)
    # cassettes over the finished pteron, roof, east pediment (no pediment figures)
    kassettendecke(d, xw + .1, xe - 1.1, -yy + 1.1, -hy, zc, 1.77); kassettendecke(d, xw + .1, xe - 1.1, hy, yy - 1.1, zc, 1.77); kassettendecke(d, hx + .5, xe - 1.1, -hy, hy, zc, 1.77)
    d.flaeche([(-hx + 8, hy - tw, zc), (hx, hy - tw, zc), (hx, -hy + tw, zc), (-hx + 8, -hy + tw, zc)], "Holz", (.7, .55, .45))
    ng, zr = .25, z + 2.2; yo = yy + 1.05; xr = xw + 3.2
    p = lambda x, y: (x, y, zr + (yo - abs(y)) * ng)
    kk = MAT[M][1]
    for s in (-1, 1):
        q = [p(xr, s * yo), p(xe + .95, s * yo), p(xe + .95, 0), p(xr, 0)]; d.flaeche(q if s < 0 else q[::-1], "Ziegel", (.98, .95, .92), uv=(lambda a: a if s < 0 else a[::-1])(np.array([(0, 0), ((xe + .95 - xr) / 2.32, 0), ((xe + .95 - xr) / 2.32, yo * 1.03 / 2.32), (0, yo * 1.03 / 2.32)])))
        q = [p(xr, s * yo), p(xe + .95, s * yo), p(xe + .95, 0), p(xr, 0)]; q = [(a, b, c - .12) for a, b, c in q]; d.flaeche(q if s > 0 else q[::-1], "Holz", (.6, .5, .45))
        m = int((xe + .95 - xr) / .62)
        for i in range(m + 1):
            x = xr + i * (xe + .85 - xr) / m
            for a, b, za, zb in ((-.11, 0, 0, .12), (0, .11, .12, 0)):
                q = [(x + a, s * yo, p(0, yo)[2] + za), (x + b, s * yo, p(0, yo)[2] + zb), (x + b, 0, p(0, 0)[2] + zb), (x + a, 0, p(0, 0)[2] + za)]; d.flaeche(q if s < 0 else q[::-1], "Ziegel", (1, .97, .95), uv=np.array([(.02, 0), (.05, 0), (.05, 4), (.02, 4)]))
            d.flaeche([(x - .13, s * (yo + .02), p(0, yo)[2] - .05), (x + .13, s * (yo + .02), p(0, yo)[2] - .05), (x, s * (yo + .02), p(0, yo)[2] + .34)][::-s], M)
    for yb in np.linspace(-yy, yy, 9)[1:-1]: d.quader(xw, xr, yb - .13, yb + .13, p(0, yb)[2] - .45, p(0, yb)[2] - .12, "Holz", (.7, .55, .45), unten=True)      # open rafters in the west
    for x in np.arange(xw + .5, xr, 1.2):
        for s in (-1, 1):
            q0, q1 = p(x, s * yo), p(x, 0); d.flaeche([(x - .1, *q0[1:]), (x + .1, *q0[1:]), (x + .1, *q1[1:]), (x - .1, *q1[1:])][::-s], "Holz", (.7, .55, .45))
    xf = xe + .1
    d.flaeche([(xf, -yy - .1, zr - .05), (xf, yy + .1, zr - .05), (xf, 0, zr + yy * ng)], MF)
    for s in (-1, 1):                                              # raking geison and sima
        for (o0, h0), (o1, h1), mm in (((0, -.1), (.7, .0), M), ((.7, .0), (.7, .24), M), ((.7, .24), (.85, .32), M), ((.85, .32), (.98, .62), "Ornament")):
            a0, a1 = (xf + o0, s * yo, p(0, yo)[2] - .3 + h0), (xf + o0, 0, p(0, 0)[2] - .3 + h0); b0, b1 = (xf + o1, s * yo, p(0, yo)[2] - .3 + h1), (xf + o1, 0, p(0, 0)[2] - .3 + h1)
            uv = np.array([(0, .505), (yo / 2, .505), (yo / 2, .745), (0, .745)]) if mm == "Ornament" else None
            q = [a0, a1, b1, b0]; d.flaeche(q if s < 0 else q[::-1], mm, uv=uv if uv is None or s < 0 else uv[::-1])
    S.teil("Athenatempel", n); S.teil("Dach_Athenatempel", d)
    # building site in the west: scaffold, crane, blocks
    b = Netz(); b.frame(cx - 23.5, cy, 95.7)
    for x in (0, 2.2):
        for y in np.arange(-9, 9.1, 3): roehre(b, [(x, y, 0), (x, y, 9.5)], [.09, .07], "Holz", (.8, .65, .5), 6)
    for h in (3, 6, 9): b.quader(-.3, 2.5, -9.4, 9.4, h, h + .06, "Holz", (.85, .7, .55), unten=True)
    for x in (0, 2.2):
        for h in (2.9, 5.9, 8.9): roehre(b, [(x, -9.4, h), (x, 9.4, h)], [.06, .06], "Holz", (.75, .6, .45), 5)
    for y0 in (-9, -3, 3): roehre(b, [(0, y0, 0), (0, y0 + 6, 6)], [.05, .05], "Holz", (.75, .6, .45), 5)
    b.frame(cx - 8, cy + 14.5, 95.7)
    for s in (-1, 1): roehre(b, [(s * 1.4, 0, 0), (0, -3.2, 11)], [.15, .1], "Holz", (.75, .6, .45), 7)
    roehre(b, [(0, 6, 0), (0, -3.2, 11)], [.025, .025], "Farbe", farbe("stroh"), 4); roehre(b, [(0, -3.2, 10.9), (0, -3.2, 5)], [.025, .025], "Farbe", farbe("stroh"), 4); b.quader(-.7, .7, -3.7, -2.7, 4.2, 5.0, M, unten=True)
    roehre(b, [(-1.2, -.35, 1.2), (1.2, -.35, 1.2)], [.14, .14], "Holz", (.6, .5, .4), 8)
    r = np.random.default_rng(5)
    for i in range(16):
        x, y = r.uniform(-9, 10), r.uniform(3, 9); w, t, h = r.uniform(.7, 1.6), r.uniform(.5, .8), r.uniform(.4, .8); b.quader(x - w, x + w, y - t, y + t, 0, h, M, (r.uniform(.85, 1),) * 3)
    for i in range(7): b.drehkoerper([(.66, 0), (.66, 1.2), (0, 1.2)], M, (.95, .94, .92), 18, -10 + i * 1.7, 11 + (i % 2) * .4)
    S.teil("Tempel_Baustelle", b)


def athena_altar(S):
    n = Netz(); n.frame(-88.6, -44.1, 95.7)
    X, Y, h = 7.12 / 2, 13.12 / 2, 3.0
    stufen_um(n, -X, X, -Y, Y, .3, [.3], [], z0=-.6)
    n.quader(-X + .5, X - .5, -Y + .5, Y - .5, .3, h - .25, MF)
    n.zug([(-X + .5, -Y + .5), (X - .5, -Y + .5), (X - .5, Y - .5), (-X + .5, Y - .5)], [(0, h - .5), (.12, h - .42), (.12, h - .2), (.3, h - .1), (.34, h + .12), (.1, h + .12)], M, mats={1: ("Ornament", (1, 1, 1, 3))}); n.polygon(sbox(-X + .4, -Y + .4, X - .4, Y - .4), h + .12, MF)
    S.vorlage("Saeule_Altar", ionisch(2.6, .30, .26, bemalt=True))
    for i in range(11):
        y = -5.975 + i * 1.195
        for s in (-1, 1):
            if s < 0 and abs(y) < 3.0: continue                    # stair on the west side
            S.setze("Saeule_Altar", "Saeule_Altar", *n.welt(s * (X - .42), y, .3), 90)
            if i < 10 and not (s < 0 and abs(y + .6) < 3.4): n.netz(person((.86, .86, .87), (.8, .8, .82), True, 1.66, (.86, .86, .87), (.7, .7, .72), arm=i % 4, mat=M), s * (X - .42), y + .6, .55, 90 if s > 0 else -90); n.quader(s * (X - .42) - .25, s * (X - .42) + .25, y + .3, y + .9, .3, .55, M)
    for i in range(1, 5):
        for s in (-1, 1): S.setze("Saeule_Altar", "Saeule_Altar", *n.welt(-X + .42 + i * 1.24, s * (Y - .42), .3), 0)
    freitr = 10
    with Lokal(n, -X + .5, 0, .3, -90): freitreppe(n, -2.6, 2.6, -1.6, .28, (h - .18) / freitr, freitr, 0)
    n.quader(-X + 2.3, X - 1.2, -3.2, 3.2, h + .12, h + .95, M); n.quader(-X + 2.6, X - 1.5, -2.6, 2.6, h + .95, h + 1.02, "Farbe", F["kohle"])
    for i in range(9): roehre(n, [(-.2 + (i % 3) * .3, -.8 + i * .2, h + 1.02), (.1, .1 * (i % 3), h + 1.35)], [.05, .04], "Holz", (.6, .5, .4), 5)
    S.teil("Athenaaltar", n)


# ================================================================== agora and stoas
def agora(S):
    S.vorlage("Saeule_Agora", dorisch(4.24, .68, .56)); S.vorlage("Saeule_HeiligeHalle", dorisch(5.20, .70, .59, glatt=False, nk=20, glatt_bis=1.5))
    S.vorlage("Saeule_HH_innen", ionisch(5.515, .776, .68)); S.vorlage("Saeule_Suedhalle_innen", dorisch(5.3, .81, .68))
    z = 79.98
    tueren = lambda L, k, w=1.3, h=2.4, a=0.: [(a + (i + .5) * L / k - w / 2, a + (i + .5) * L / k + w / 2, h) for i in range(k)]
    halle(S, "Westhalle", -61.5, -154.2, z, 90, 47.5, 6.3, 18, 4.24, .68, .56, 1.9, 2.52, "Saeule_Agora", 2, tk=5.1, kammern=[6.2, 12, 18.6, 25.2, 32, 37, 42], oeffn=[(a - .65, a + .65, 2.4) for a in (3, 9, 15.2, 21.8, 28.6, 34.5, 39.5, 44.8)])
    halle(S, "Osthalle", 14.3, -107.4, z, 270, 46.4, 5.8, 18, 4.24, .68, .56, 1.9, 2.45, "Saeule_Agora", 2, tk=5.7, kammern=[7.5, 14, 25.4, 31, 39], oeffn=[(a - .65, a + .65, 2.4) for a in (3.8, 10.8, 20, 28, 35, 43)])
    halle(S, "Suedhalle", 14.3, -154.2, z, 180, 75.6, 12.6, 30, 4.24, .68, .56, 2.4, 2.44, "Saeule_Agora", 2, innen=(9, 5.3, 18, 4.875, 6.6, "Saeule_Suedhalle_innen"), oeffn=[(37, 38.5, 2.6)], enden=(True, True), wandmat="Quader")
    n = Netz(); n.frame(14.3, -154.2, z, 180)                      # rooms at both ends of the south stoa, screen walls 2.46 m
    for a, b in ((.6, 17), (59.5, 75)):
        wand(n, (a, 5.9), (b, 5.9), .55, 0, 4.9, "Quader", [((b - a) * .25 - .7, (b - a) * .25 + .7, 0, 2.4), ((b - a) * .75 - .7, (b - a) * .75 + .7, 0, 2.4)], innen="Putz")
        wand(n, (b if a < 5 else a, 6), (b if a < 5 else a, 12), .55, 0, 4.9, "Quader", innen="Putz"); wand(n, ((a + b) / 2, 6), ((a + b) / 2, 12), .5, 0, 4.9, "Bruchstein")
    for i in range(3, 26):
        if i in (13, 14): continue
        x = 2.4 + i * 2.44; n.quader(x + .3, x + 2.14, .24, .42, 0, 2.46, MF)
    S.teil("Suedhalle_Raeume", n)
    for x0, x1 in ((-73.0, -61.6), (14.4, 25.9)):                   # shops at the corners
        q = Netz(); d = Netz(); q.frame(0, 0, z); d.frame(0, 0, z); W = 5.4
        for a, b, o in (((x0, -166.8), (x1, -166.8), [(1.6, 3.4, 0, 2.4), (7.4, 9.2, 0, 2.4)]), ((x1, -154.8), (x0, -154.8), [(5, 6.4, 0, 2.4)]), ((x0 + .3, -154.8), (x0 + .3, -166.8), []), ((x1 - .3, -166.8), (x1 - .3, -154.8), []), (((x0 + x1) / 2, -166.8), ((x0 + x1) / 2, -154.8), [(5, 6, 0, 2.2)])): wand(q, a, b, .6, 0, W, "Quader", o, innen="Putz")
        q.polygon(sbox(x0, -167, x1, -154.6), .01, "Lehm"); dach(d, x0, x1, -167.1, -154.5, W, None, .42, .142, "Marmorfugen", W1, .62); S.teil("Suedhalle_Ecke" + ("W" if x0 < 0 else "O"), q); S.teil("Dach_Suedhalle_Ecke" + ("W" if x0 < 0 else "O"), d)
    halle(S, "Strassenhalle", 55.9, -107.4, z, 180, 29.8, 4.9, 12, 4.24, .68, .56, 1.5, 2.434, "Saeule_Agora", 2, tk=5.2, kammern=[4.9, 9.8, 14.7, 19.6, 24.5], oeffn=tueren(29.6, 6))
    # Sacred stoa
    L = 116.7; ka = [4.95 * i + .3 for i in range(1, 16)]
    halle(S, "HeiligeHalle", -61.2, -88.9, 82.41, 0, L, 12.6, 49, 5.20, .70, .59, 2.55, 2.325, "Saeule_HeiligeHalle", 4, innen=(24, 5.515, 5.3, 4.615, 6.1, "Saeule_HH_innen"), oeffn=[(a - .75, a + .75, 2.7) for a in [2.6 + 4.95 * i for i in range(15)] + [84.3, 96.1, 109.3]], neig=.2)
    n, d = Netz(), Netz(); n.frame(-61.2, -76.3, 82.41); d.frame(-61.2, -76.3, 82.41); w = 15 * 4.95 + .3
    wand(n, (w, 4.2), (0, 4.2), .6, 0, 5.4, "Quader", innen="Putz")
    for i in range(16): wand(n, (i * 4.95 + .15, 0), (i * 4.95 + .15, 4), .5, 0, 5.4, "Quader", innen="Putz")
    for i in range(15):
        a, b = i * 4.95 + .4, (i + 1) * 4.95 - .1
        n.flaeche([(a, 3.88, 0), (b, 3.88, 0), (b, 3.88, 1.1), (a, 3.88, 1.1)], "Putz", WEISS); n.flaeche([(a, 3.88, 1.1), (b, 3.88, 1.1), (b, 3.88, 5), (a, 3.88, 5)], "Putz", tuple(lin((.55, .3, .2))))
        if i % 3 == 1:
            n.quader(a, b, 3.1, 3.85, 0, .42, M)
    n.polygon(sbox(0, 0, w, 4.4), .01, "Platten"); dach(d, 0, w, 0, 4.4, 5.4, "n", .3, .14, "Putz", WEISS, .62)
    S.teil("HeiligeHalle_Kammern", n); S.teil("Dach_HeiligeHalle_Kammern", d)
    t = Netz()                                                       # six steps in front, walkway behind
    k, zz = 6, 80.06
    for i in range(k): t.quader(-61.2, 55.5, -98.4 + i * .465, -95.6, zz + i * .235 - (.8 if i == 0 else 0), zz + (i + 1) * .235, M, (1, 1, 1) if i % 2 else (.96, .96, .96))
    t.polygon(sbox(-61.2, -95.62, 55.5, -89.9), zz + k * .235, MF); S.teil("Freitreppe", t)
    # arch of the agora
    b = Netz(); b.frame(56.3, -101.8, 79.3, 90); bogenwand(b, 6.15, 3.2, .61, -3.9, 3.9, 0, 3.3, M); b.quader(3.9, 8.0, -.3, .3, 0, 4.5, "Quader"); b.quader(-5.5, -3.9, -.3, .3, 0, 4.5, "Quader")
    for s in (-1, 1): b.quader(s * 3.45 - .42, s * 3.45 + .42, -.36, .36, 2.95, 3.2, M, unten=True)
    S.teil("Marktbogen", b)


def basis(n, w, t, h):
    n.quader(-w / 2 - .12, w / 2 + .12, -t / 2 - .12, t / 2 + .12, 0, .18, M); n.quader(-w / 2, w / 2, -t / 2, t / 2, .18, h - .16, MF, oben=False)
    n.zug([(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)], [(0, h - .2), (.03, h - .16), (.1, h - .1), (.1, h), (0, h)], M); n.polygon(sbox(-w / 2, -t / 2, w / 2, t / 2), h, M)


def exedra(n, R, statuen=3, S=None):
    """semicircular bench open to -y, with statues on the back"""
    a = np.linspace(0, math.pi, 13)
    for (r0, r1, h0, h1) in ((R - .55, R, 0, .45), (R, R + .35, 0, 1.0), (R - .8, R + .5, 0, .12)):
        for t0, t1 in zip(a, a[1:]):
            P = [(r0 * math.cos(t0), r0 * math.sin(t0)), (r1 * math.cos(t0), r1 * math.sin(t0)), (r1 * math.cos(t1), r1 * math.sin(t1)), (r0 * math.cos(t1), r0 * math.sin(t1))]
            n.flaeche([(*p, h1) for p in P], M); n.flaeche([(*P[3], h0), (*P[0], h0), (*P[0], h1), (*P[3], h1)], M); n.flaeche([(*P[1], h0), (*P[2], h0), (*P[2], h1), (*P[1], h1)], M)
        for s in (1, -1):
            q = [(s * r0, 0, h0), (s * r1, 0, h0), (s * r1, 0, h1), (s * r0, 0, h1)]; n.flaeche(q if s > 0 else q[::-1], M)


def denkmaeler(S):
    z = 79.98
    S.vorlage("Statue_Mann", statue("Bronze", 0)); S.vorlage("Statue_Frau", statue("Marmor", 1)); S.vorlage("Statue_Athlet", statue("Bronze", 2)); S.vorlage("Statue_Reiter", pferd("Bronze", True)); S.vorlage("Statue_Pferd", pferd("Bronze", False))
    n = Netz(); f = ["Statue_Mann", "Statue_Frau", "Statue_Athlet"]; c = 0
    def st(x, y, h, rot, art=None):
        nonlocal c
        S.setze("Statue", art or f[c % 3], x, y, h, rot); c += 1
    # local y of the plan: row of monuments south of the main street (y about -113), values read from plate XIII
    for x, w in ((-58.5, 1.4), (-55.9, 1.2), (-30.4, 1.6), (-26.0, 1.6), (-4.8, 1.8), (-1.2, 1.3), (2.6, 1.1), (6, 2.6)):
        with Lokal(n, x, -118.2, z): basis(n, w, 1.2, 1.35)
        st(x, -118.2, z + 1.35, 0)
        if w > 1.7: st(x + .7, -118.2, z + 1.35, 0); 
    for x, R in ((-51.8, 1.8), (-38.8, 1.7), (-28.0 + 4, 1.5), (-8.9, 2.0)):        # exedrae 7-10, open to the south? -> open to the street (north)
        with Lokal(n, x, -118.6, z, 180): exedra(n, R)
        for t in (-.8, 0, .8): st(x + math.sin(t) * (R + .17), -118.6 - math.cos(t) * (R + .17), z + 1.0, 180 - math.degrees(t))
    for x, y, w, t, h in ((-45, -122.6, 3.2, 3.1, 1.3), (-47.8, -119.2, 3.25, 3.2, 1.3), (-41, -129, 3.4, 2.6, 1.1), (-5.8, -124.7, 6.5, 4.0, 1.2), (-5.8, -132.9, 6.5, 4.0, 1.2), (-32.2, -124.6, 1.6, 1.6, 1.5)):
        with Lokal(n, x, y, z): basis(n, w, t, h)
        for i in range(int(w // 1.5)): st(x - w / 2 + .75 + i * 1.5, y, z + h, 0)
    for x, y, r in ((-57.6, -124.0, 90), (-57.4, -127.6, 90)):
        with Lokal(n, x, y, z, r): basis(n, 1.3, 2.3, 1.5)
        S.setze("Statue", "Statue_Reiter", x, y, z + 1.5, r)
    with Lokal(n, -57.2, -134.8, z, 90): basis(n, 2.7, 3.2, 1.4)
    for i in range(4): S.setze("Statue", "Statue_Pferd", -56.9, -135.9 + i * .72, z + 1.4, 90, .8)
    st(-58.6, -134.8, z + 1.4, 90, "Statue_Mann")
    # altar in the middle
    with Lokal(n, -23.3, -131.2, z): stufen_um(n, -2.6, 2.6, -1.9, 1.9, .6, [.3, .3], [.4]); n.quader(-2.0, 2.0, -1.1, 1.1, .6, 1.8, M); n.zug([(-2, -1.1), (2, -1.1), (2, 1.1), (-2, 1.1)], [(0, 1.6), (.15, 1.7), (.15, 1.85), (0, 1.85)], M); n.polygon(sbox(-1.7, -.8, 1.7, .8), 1.86, "Farbe", F["kohle"])
    for y, w in ((-111.5, 1.0), (-113.4, 1.6), (-117, 1.4), (-121.4, 2.6), (-126, 1), (-128, 1), (-136, 1.2), (-143, 1.2)):         # along the east and west fronts
        with Lokal(n, 12.0, y, z, -90): basis(n, w, 1.0, 1.3)
        st(12.0, y, z + 1.3, -90)
    for x in (-50.5, -41, -17, 4): 
        with Lokal(n, x, -152.0, z): basis(n, 1.2, 1.0, 1.3)
        st(x, -152.0, z + 1.3, 180)
    # on the steps: bench of Thrasybulos, bench with portraits, two round bases of Apollodoros
    zz = 80.06
    with Lokal(n, -47.5, -97.4, zz + .45): exedra(n, 1.0)
    for t in (-.7, .7): st(-47.5 + math.sin(t) * 1.15, -97.4 + math.cos(t) * 1.15, zz + 1.45, 0)
    with Lokal(n, -52.8, -96.9, zz + .47): n.quader(-1.4, 1.4, -.4, .1, 0, .45, M); n.quader(-1.4, 1.4, .1, .6, 0, 1.0, M)
    for q in (-.9, 0, .9): st(-52.8 + q, -96.55, zz + 1.47, 0)
    for x in (-57.2, -59.4):
        n.drehkoerper([(.75, 0), (.75, .15), (.62, .2), (.6, 1.2), (.72, 1.3), (.72, 1.42), (0, 1.42)], M, W1, 20, x, -97.2, zz + .2); st(x, -97.2, zz + 1.62, 0, "Statue_Mann")
    w = zz + 1.41
    with Lokal(n, 53.2, -92.2, w): exedra(n, 1.3)
    with Lokal(n, -58.0, -92.2, w): n.quader(-1.9, 1.9, .7, 1.2, 0, .95, M); n.quader(-1.17, 1.17, .2, .7, 0, .45, M); n.quader(-1.9, -1.4, -1, .7, 0, .7, M); n.quader(1.4, 1.9, -1, .7, 0, .7, M)
    for x in range(-50, 50, 11):
        with Lokal(n, x, -90.6, w): basis(n, .9, .7, 1.2)
        st(x, -90.6, w + 1.2, 0)
    S.teil("Agora_Denkmaeler", n)
    a = Netz(); zz = 95.72                                             # votive bases south of the temple
    for i, x in enumerate((-128, -122.5, -116, -112, -108.6, -104, -99.5, -95.5, -91, -84, -79.5, -75)):
        with Lokal(a, x, -59.0, zz): basis(a, 1.5 + (i % 3) * .5, 1.1, 1.3)
        st(x, -59.0, zz + 1.3, 180, "Statue_Reiter" if i in (4, 8) else None)
    for x, y in ((-103.2, -14), (-103.2, -18), (-103.2, -22), (-96, -21), (-92, -24), (-86, -24.5)):
        with Lokal(a, x, y, zz + .7 if y > -20 else zz): basis(a, 1.5, 1.2, 1.2)
        st(x, y, zz + (1.9 if y > -20 else 1.2), 90 if x < -100 else 0)
    S.teil("Athena_Weihgeschenke", a)


def athenahalle(S):
    S.vorlage("Saeule_Athenahalle", dorisch(4.24, .63, .52, glatt=False, glatt_bis=1.24))
    halle(S, "Athenahalle", -143.8, -67.6, 95.6, 0, 77.6, 6.8, 32, 4.24, .63, .52, 2.9, 2.315, "Saeule_Athenahalle", 1, dachart="pult", neig=.08, wandmat="Quader")
    n = Netz()                                                        # parapet of the terrace edge and stairs beside it
    n.quader(-143.8, -66.2, -72.9, -72.6, 95.2, 96.1, "Quader", matoben=M); S.teil("Athenaterrasse_Bruestung", n)
    p = Netz()                                                        # steps in front of the later propylon (six steps to the east, Q01)
    for i in range(6): p.quader(-66.7, -66.6 + (6 - i) * .33, -55.0 + i * .33, -46.2 - i * .33, 92.5, 95.7 - (5 - i) * .3, M)
    S.teil("Athena_Aufgang", p)
    t = Netz(); t.frame(-94.9, -8.7, 96.45)                          # small temple in antis north of the altar
    antentempel(S, "Antentempel_Nord", -94.9, -8.7, 95.72, 0, 7.7, 11.4, 4.6)


def antentempel(S, name, x, y, z, rot, B, L, hs, ion=True, stufen=3):
    """temple in antis; front to local -y"""
    n, d = Netz(), Netz(); n.frame(x, y, z, rot); d.frame(x, y, z, rot); key = f"Saeule_{name}"
    S.vorlage(key, ionisch(hs, hs / 8.4, hs / 9.9) if ion else dorisch(hs, .635, .47))
    bx, ly = B / 2 - .75, L / 2 - .75; zs = .26 * stufen
    stufen_um(n, -bx - .1, bx + .1, -ly - .1, ly + .1, zs, [.26] * stufen, [.32] * (stufen - 1), z0=-.8)
    t = .55; yq = -ly + (2 * ly) * .3
    for s in (-1, 1): wand(n, (s * (bx - t / 2), -ly), (s * (bx - t / 2), ly), t, zs, zs + hs, MF)
    wand(n, (-bx + t, ly - t / 2), (bx - t, ly - t / 2), t, zs, zs + hs, MF); wand(n, (-bx + t, yq), (bx - t, yq), t, zs, zs + hs, MF, [(bx - t - .85, bx - t + .85, zs, zs + 3.1)])
    for s in (-1, 1): S.setze(key, key, *n.welt(s * bx * .36, -ly + .35, zs), rot)
    h = zs + hs; P = [(-bx, -ly), (bx, -ly), (bx, ly), (-bx, ly)]
    n.zug(P, [(0, h), (0, h + .25), (.05, h + .25), (.05, h + .5), (.12, h + .56), (.2, h + .7), (.42, h + .74), (.42, h + .92), (.52, h + 1.04)], M, mats={4: ("Ornament", (1, 1, 1, 0))}); n.polygon(sbox(-bx, -ly, bx, ly), h, "Holz", (.6, .5, .45), True)
    dach(d, -bx, bx, -ly, ly, h + 1.0, None, .5, .2, MF, W1, .58)
    n.quader(-.8, .8, ly - 2.4, ly - 1.2, zs, zs + .9, M); n.netz(statue(M, 0, 2.2), 0, ly - 1.8, zs + .9)
    tuer(n, -.85, .85, yq - .28, yq + .28, zs, .9, np.random.default_rng(1), 3.0)
    S.teil(name, n); S.teil("Dach_" + name, d)


def asklepieion(S):
    antentempel(S, "Asklepiostempel", 34.5, -131.0, 79.55, 90, 8.5, 13.5, 5.2)
    S.vorlage("Saeule_Asklepios", dorisch(3.7, .5, .42))
    halle(S, "Asklepioshalle", 27.0, -122.6, 79.5, 0, 28.6, 4.6, 13, 3.7, .5, .42, 1.7, 2.11, "Saeule_Asklepios", 1, dachart="pult", neig=.06, wandmat="Quader")
    n = Netz(); n.frame(0, 0, 79.5)
    wand(n, (56.3, -152.4), (56.3, -118), .6, 0, 3.6, "Quader", [(14.5, 16.8, 0, 2.8)]); wand(n, (26.2, -152.4), (56.3, -152.4), .6, -3.0, 3.6, "Quader")
    n.quader(46, 48.6, -132.4, -129.8, 0, 1.1, M); n.zug([(46, -132.4), (48.6, -132.4), (48.6, -129.8), (46, -129.8)], [(0, .95), (.12, 1.05), (.12, 1.2), (0, 1.2)], M); n.polygon(sbox(46.2, -132.2, 48.4, -130), 1.21, "Farbe", F["kohle"])
    S.teil("Asklepieion", n)


# ================================================================== bouleuterion, prytaneion, theatre
def buleuterion(S):
    cx, cy, z = 29.0, -63.4, 82.4; n, d = Netz(), Netz(); n.frame(cx, cy, z); d.frame(cx, cy, z)
    X, Y, H = 20.25 / 2, 21.18 / 2, 8.9; t = .6
    r = 2.2                                                          # south wall with the arched window 4.40 m
    wand(n, (-X, -Y + .3), (X, -Y + .3), t, 0, H, "Quader", [(X - 6.6, X - 5.2, 0, 2.5), (X + 5.2, X + 6.6, 0, 2.5), (X - r, X + r, 4.0, 6.75)])
    with Lokal(n, 0, -Y + .3, 0):
        bogen(n, 4.4, 4.45, t + .04, .5, M, 13)
        for q in (-1.1, 0, 1.1): n.quader(q - .05, q + .05, -.06, .06, 4.0, 6.5, "Holz", (.7, .55, .45))
        n.quader(-2.2, 2.2, -.06, .06, 5.2, 5.3, "Holz", (.7, .55, .45), unten=True); n.quader(-2.6, 2.6, -.42, .42, 3.86, 4.0, M, unten=True)
    wand(n, (X - .3, -Y), (X - .3, Y), t, 0, H, "Quader"); wand(n, (-X + .3, Y), (-X + .3, -Y), t, 0, H, "Quader")
    wand(n, (X, Y - .3), (-X, Y - .3), t, 0, H, "Quader", [(X - .7, X + .7, 6.4, 8.6)])
    # seats: U-shaped rows of 0.62 m tread and 0.40 m rise; walkway behind; stairs along the diagonals
    a0, y0, ys, tr, st = 2.3, .4, -Y + 3.6, .62, .4
    prev = sbox(-a0, ys, a0, y0); zz = 0
    n.polygon(sbox(-X + .6, -Y + .6, X - .6, Y - .6), .01, "Platten")
    for i in range(14):
        zz = (i + 1) * st; ax = min(a0 + i * tr, 7.3); ay = y0 + i * tr
        inn = sbox(-ax, ys - 9, ax, ay)
        U = sbox(-7.3 if ax < 7.3 else -7.3, ys, 7.3, y0 + 14 * tr).difference(inn)
        nx = min(a0 + (i + 1) * tr, 7.3); nay = y0 + (i + 1) * tr
        ring = sbox(-nx, ys, nx, nay).difference(inn)
        n.polygon(ring, zz, M)
        if ax < 7.29:
            for s in (-1, 1):
                q = [(s * ax, ys, zz - st), (s * ax, ay, zz - st), (s * ax, ay, zz - .08), (s * ax, ys, zz - .08)]; n.flaeche(q if s < 0 else q[::-1], M, (.9, .9, .9)); 
                q = [(s * ax, ys, zz - .08), (s * ax, ay, zz - .08), (s * ax, ay, zz), (s * ax, ys, zz)]; n.flaeche(q if s < 0 else q[::-1], M)
        n.flaeche([(-ax, ay, zz - st), (ax, ay, zz - st), (ax, ay, zz), (-ax, ay, zz)], M, (.92, .92, .92))
        for s in (-1, 1):                                            # stair along the diagonal
            if ax < 7.2:
                for k in (0, 1): n.quader(s * (ax + tr * .5) - .35, s * (ax + tr * .5) + .35, ay - .1 + k * tr / 2, ay + tr, zz - st + k * st / 2, zz - st + (k + 1) * st / 2 + .002, M, (.97, .97, .97))
    zt = zz
    for i in range(9):                                               # parodos walls of the side seats
        ax = a0 + i * tr
        for s in (-1, 1):
            q = [(s * ax, ys, 0), (s * min(ax + tr, 7.3), ys, 0), (s * min(ax + tr, 7.3), ys, (i + 1) * st), (s * ax, ys, (i + 1) * st)]; n.flaeche(q if s > 0 else q[::-1], "Quader")
    zs = 9 * st
    for s in (-1, 1): n.quader(min(s * 7.3, s * (X - .6)), max(s * 7.3, s * (X - .6)), ys, Y - .6, 0, zs, "Quader", matoben="Platten")
    n.quader(-7.3, 7.3, y0 + 14 * tr, Y - .6, 0, zt, "Quader", matoben="Platten")
    n.quader(-.65, .65, -3.1, -1.8, 0, .2, M); n.quader(-.5, .5, -2.95, -1.95, .2, 1.1, M); n.zug([(-.5, -2.95), (.5, -2.95), (.5, -1.95), (-.5, -1.95)], [(0, .95), (.12, 1.05), (.12, 1.18), (0, 1.18)], M, mats={1: ("Ornament", (1, 1, 1, 0))}); n.polygon(sbox(-.5, -2.95, .5, -1.95), 1.18, "Farbe", F["kohle"])
    n.quader(-2.0, 2.0, -Y + .6, -Y + 1.2, 0, .45, M); n.quader(-2.0, 2.0, -Y + .6, -Y + .72, .45, 1.0, M)
    for i in range(6):
        y = -6.4 + i * 3.06
        for s in (-1, 1):
            hb = zs if y > ys else 0; n.quader(s * 7.55 - .27, s * 7.55 + .27, y - .34, y + .34, hb, H - .5, M); n.quader(s * 7.55 - .36, s * 7.55 + .36, y - .43, y + .43, H - .72, H - .5, M, unten=True)
        d.quader(-X + .4, X - .4, y - .2, y + .2, H - .5, H - .05, "Holz", (.75, .6, .5), unten=True)
        for s in (-1, 1): roehre(d, [(s * 7.2, y, H - .05), (0, y, H + min(1.7, (Y - abs(y)) * .22 - .15))], [.16, .16], "Holz", (.75, .6, .5), 6)
        roehre(d, [(0, y, H - .05), (0, y, H + min(1.7, (Y - abs(y)) * .22 - .15))], [.13, .13], "Holz", (.75, .6, .5), 6)
    n.zug([(-X, -Y), (X, -Y), (X, Y), (-X, Y)], [(0, H - .3), (.08, H - .25), (.22, H - .1), (.22, H), (0, H)], M)
    walmdach(d, -X, X, -Y, Y, H, .24)
    S.teil("Buleuterion", n); S.teil("Dach_Buleuterion", d)


def walmdach(d, x0, x1, y0, y1, z, ng, e=.45):
    """hipped roof"""
    x0, x1, y0, y1 = x0 - e, x1 + e, y0 - e, y1 + e; w, t = x1 - x0, y1 - y0; h = min(w, t) / 2; k = 2.32
    if w >= t: A, B = (x0 + h, (y0 + y1) / 2), (x1 - h, (y0 + y1) / 2)
    else: A, B = ((x0 + x1) / 2, y0 + h), ((x0 + x1) / 2, y1 - h)
    zz, zt = z - e * ng + .1, z - e * ng + .1 + h * ng; C = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    seiten = [([C[0], C[1]], [B, A] if w >= t else [A]), ([C[1], C[2]], [B] if w >= t else [B, A]), ([C[2], C[3]], [A, B] if w >= t else [B]), ([C[3], C[0]], [A] if w >= t else [A, B])]
    for (p, q), g in seiten:
        P = [(*p, zz), (*q, zz)] + [(*a, zt) for a in g]; u = np.subtract(q, p) / math.dist(p, q); v = np.array([-u[1], u[0]]); cs = math.sqrt(1 + ng * ng)
        uv = np.array([(np.dot(np.subtract(a[:2], p), u) / k, np.dot(np.subtract(a[:2], p), v) * cs / k) for a in P]); d.flaeche(P, "Ziegel", uv=uv); d.flaeche([(a, b, c - .1) for a, b, c in P[::-1]], "Holz", (.6, .5, .45)); d.flaeche([(*p, zz - .1), (*q, zz - .1), (*q, zz), (*p, zz)], "Ziegel", (.8, .8, .8))
        L = math.dist(p, q); m = int(L / .6); g2 = [np.dot(np.subtract(a, p), u) for a in g]; lo, hi = min(g2), max(g2)
        for i in range(m + 1):
            s = min(max(i * L / m, .1), L - .1); ln = h * (s / lo if s < lo else (L - s) / (L - hi) if s > hi else 1)
            if ln < .2: continue
            for a, b, za, zb in ((-.1, 0, 0, .1), (0, .1, .1, 0)):
                f = lambda o, l, c: (p[0] + u[0] * (s + o) + v[0] * l, p[1] + u[1] * (s + o) + v[1] * l, zz + l * ng + c); d.flaeche([f(a, 0, za), f(b, 0, zb), f(b, ln, zb), f(a, ln, za)], "Ziegel", (1, .97, .95), uv=np.array([(.02, 0), (.05, 0), (.05, ln / k), (.02, ln / k)]))


def theater(S):
    ox, oy, z = 5.6, 16.0, 91.4                                      # orchestra centre from the plan 1904
    n = Netz(); n.frame(ox, oy, z)
    R0 = 18.65 / 2; tr, st = .70, .40; w0, w1 = math.radians(-12), math.radians(192); keile = 5
    HB = 28.4                                                        # half width between the side walls (57 m, Q08; side walls on the plan 1904)
    def ringstueck(r0, r1, z0, z1, a0, a1, k, mat=M, col=W1, vorn=True, hinten=False):
        if r1 > HB: q = math.acos(HB / r1); a0, a1 = max(a0, q), min(a1, math.pi - q)
        a = np.linspace(a0, a1, k + 1); c, s = np.cos(a), np.sin(a)
        for i in range(k):
            n.flaeche([(r0 * c[i], r0 * s[i], z1), (r1 * c[i], r1 * s[i], z1), (r1 * c[i + 1], r1 * s[i + 1], z1), (r0 * c[i + 1], r0 * s[i + 1], z1)], mat, col)
            if vorn: n.flaeche([(r0 * c[i + 1], r0 * s[i + 1], z0), (r0 * c[i], r0 * s[i], z0), (r0 * c[i], r0 * s[i], z1), (r0 * c[i + 1], r0 * s[i + 1], z1)], mat, tuple(np.array(col) * .93))
            if hinten: n.flaeche([(r1 * c[i], r1 * s[i], z0), (r1 * c[i + 1], r1 * s[i + 1], z0), (r1 * c[i + 1], r1 * s[i + 1], z1), (r1 * c[i], r1 * s[i], z1)], mat, col)
    ringstueck(0.01, R0 + 1.85, -.3, .02, w0, w1, 40, "Erde", tuple(lin((.72, .66, .54))), False)
    n.polygon(sbox(-16, -12.6, 16, .2), .01, "Platten")
    ringstueck(R0 + 1.85, R0 + 2.0, 0, .02, w0, w1, 40)
    r = R0 + 1.9; zz = 0; reihen = []
    for i in range(48):
        if i == 22: ringstueck(r, r + 1.7, zz, zz + .05, w0, w1, 30, "Platten"); r += 1.7; reihen.append(None)   # diazoma
        k = 24 if i < 22 else 30
        ringstueck(r, r + .33, zz, zz + st, w0, w1, k); ringstueck(r + .33, r + tr, zz + st - .06, zz + st - .06, w0, w1, k, col=(.9, .9, .9), vorn=False)
        reihen.append((r, zz + st)); zz += st; r += tr
        if r > 41.5: break
    ra, za = r, zz
    for j in range(keile + 1):                                       # six stairs, two steps per row
        a = w0 + (w1 - w0) * j / keile
        a = min(max(a, w0 + .035), w1 - .035); c, s = math.cos(a), math.sin(a); rr, zq = R0 + 1.9, 0
        for i, q in enumerate(reihen):
            if abs(rr * c) > HB - .9: break
            if q is None: rr += 1.7; continue
            for k in (0, 1):
                e = .36; p0, p1 = rr + k * tr / 2, rr + (k + 1) * tr / 2; h = zq + (k + 1) * st / 2 + .012
                P = [(p0 * c - e * -s, p0 * s - e * c), (p0 * c + e * -s, p0 * s + e * c), (p1 * c + e * -s, p1 * s + e * c), (p1 * c - e * -s, p1 * s - e * c)]
                n.flaeche([(*P[0], h), (*P[3], h), (*P[2], h), (*P[1], h)], M, (1, 1, 1)); n.flaeche([(*P[1], h - .21), (*P[0], h - .21), (*P[0], h), (*P[1], h)], M, (.85, .85, .85))
            zq += st; rr += tr
    ringstueck(ra, ra + .8, -12, za + 1.3, w0, w1, 40, "Quader", hinten=True)
    for a, s in ((w0, 1), (w1, -1)):                                  # analemma walls, sloping with the seats
        c, q = math.cos(a), math.sin(a); rr, zq = R0 + 1.9, 0
        for x in reihen:
            if x is None: d_, h_ = 1.7, 0
            else: d_, h_ = tr, st
            if rr > HB - .3:                                          # side wall running north, stepping up with the rows
                ya, yb = (math.sqrt(max(rr * rr - HB * HB, 0)) if rr > HB + .5 else HB * q), math.sqrt((rr + d_) ** 2 - HB * HB)
                X = sorted((s * HB, s * (HB + .7))); n.quader(*X, ya, yb, -9, zq + h_ + .5, "Quader", matoben=M); zq += h_; rr += d_; continue
            P = [(rr * c, rr * q, -9), ((rr + d_) * c, (rr + d_) * q, -9), ((rr + d_) * c, (rr + d_) * q, zq + h_ + .45), (rr * c, rr * q, zq + h_ + .1)]
            n.flaeche(P if s > 0 else P[::-1], "Quader"); 
            nrm = np.array([q, -c]) * s * -.45; Q_ = [(x_ + nrm[0], y_ + nrm[1], z_) for x_, y_, z_ in P]; n.flaeche(P[3:1:-1] + Q_[2:4] if s > 0 else (P[3:1:-1] + Q_[2:4])[::-1], M); n.flaeche(Q_[::-1] if s > 0 else Q_, "Quader")
            zq += h_; rr += d_
    for i in range(5):                                                # five marble thrones, altar between them
        a = math.pi * (.5 + (i - 2) * .17); c, s = math.cos(a), math.sin(a)
        with Lokal(n, (R0 + .8) * c, (R0 + .8) * s, .02, math.degrees(a) - 90): n.netz(thron())
    with Lokal(n, 0, R0 + .75, .02): n.quader(-.83, .83, -.45, .45, 0, 0, M)
    with Lokal(n, 1.95, R0 + .3, .02, -14): n.quader(-.83, .83, -.4, .4, 0, .15, M); n.quader(-.7, .7, -.32, .32, .15, 1.2, M); n.zug([(-.7, -.32), (.7, -.32), (.7, .32), (-.7, .32)], [(0, 1.15), (.12, 1.25), (.12, 1.38), (0, 1.38)], M, mats={1: ("Ornament", (1, 1, 1, 3))}); n.polygon(sbox(-.7, -.32, .7, .32), 1.38, M)
    S.teil("Theater", n)
    # proskenion 2.70 m with painted Doric half columns, stage house 18.41 m
    p, d = Netz(), Netz(); p.frame(ox, 8.6, z); d.frame(ox, 8.6, z); L = 21.0; h = 2.7
    S.vorlage("Saeule_Proskenion", dorisch(2.057, .34, .29, "Putz", farbe("purpur", 1.6), glatt=False, nk=14))
    ax = L / 11.4
    for i in range(12):
        x = (i - 5.5) * ax; S.setze("Saeule_Proskenion", "Saeule_Proskenion", *p.welt(x, .16, .03)); p.quader(x - .16, x + .16, -.32, .02, 0, 2.06, "Putz", farbe("purpur", 1.3))
        if i < 11:
            if i in (2, 5, 8): 
                tuer(p, x + .2, x + ax - .2, -.25, -.12, 0, 0, np.random.default_rng(i), 2.0, False)
            else:
                p.flaeche([(x + ax - .16, -.12, 0), (x + .16, -.12, 0), (x + .16, -.12, 2.05), (x + ax - .16, -.12, 2.05)], "Farbe", F[("creme", "hellblau", "gelb")[i % 3]])       # painted panels (pinakes); motifs assumed
                p.flaeche([(x + ax - .3, -.115, .3), (x + .3, -.115, .3), (x + .3, -.115, 1.8), (x + ax - .3, -.115, 1.8)], "Farbe", F[("rot", "creme", "blau")[i % 3]]); p.quader(x + ax / 2 - .12, x + ax / 2 + .12, -.115, -.1, .4, 1.45, "Farbe", F["weiss"])
    with Lokal(p, L / 2 - .1, .34, 0, 180): gebaelk_dorisch(p, L - .2, 2.06, ax, L / 2 - .1 - 5.5 * ax + 5 * ax - 5 * ax, .5, .2, .24, .16, 3, False, True)
    p.quader(-L / 2, L / 2, -2.74, .25, h - .08, h + .02, "Holz", (.95, .8, .65), unten=True)
    X = 18.41 / 2; y1, y0 = -2.74, -9.0; H2 = 4.4
    wand(p, (X, y1), (-X, y1), .65, 0, h + H2, "Quader", [(X - 6.6, X - 5.4, h, h + 2.6), (X - .8, X + .8, h, h + 3.0), (X + 5.4, X + 6.6, h, h + 2.6), (X - 6.4, X - 5.2, 0, 2.2), (X - .6, X + .6, 0, 2.2), (X + 5.2, X + 6.4, 0, 2.2)], innen="Putz")
    wand(p, (-X, y0), (X, y0), .65, -1.5, h + H2, "Quader", [(X - 5.6, X - 4.4, 0, 2.2), (X + 4.4, X + 5.6, 0, 2.2)], innen="Putz")
    for s in (-1, 1): wand(p, (s * (X - .3), y0 if s > 0 else y1), (s * (X - .3), y1 if s > 0 else y0), .65, -1.5, h + H2, "Quader", innen="Putz")
    for x in (-3, 3): wand(p, (x, y0), (x, y1), .55, 0, h, "Bruchstein")
    p.quader(-X + .5, X - .5, y0 + .3, y1 - .3, h - .1, h, "Holz", (.9, .75, .6), unten=True)
    for x0, x1, hh in ((-6.6, -5.4, 2.6), (-.8, .8, 3.0), (5.4, 6.6, 2.6)): tuer(p, x0, x1, y1 - .2, y1 + .2, h, 0, np.random.default_rng(3), hh)
    dach(d, -X, X, y0 - .3, y1 + .3, h + H2, None, .4, .2, "Putz", WEISS)
    S.teil("Skene", p); S.teil("Dach_Skene", d)
    for x, a in ((-13, 60), (13.4, -60), (-11.3, 150), (11.5, 210)):
        q = Netz(); q.frame(ox + x, oy - 6.5 if abs(x) > 12 else oy - 9.5, z, a); basis(q, 1.0, .9, 1.3); S.teil(f"Theater_Basis_{int(x * 10)}", q); S.setze("Statue", "Statue_Mann" if x < 0 else "Statue_Athlet", ox + x, oy - 6.5 if abs(x) > 12 else oy - 9.5, z + 1.3, 180)
    return ox, oy, z, w0, w1, reihen, ra


def thron():
    n = Netz(); n.quader(-.45, .45, -.38, .4, 0, .44, M); n.quader(-.45, .45, .22, .4, .44, 1.2, M)
    for s in (-1, 1): n.quader(s * .38 - .07, s * .38 + .07, -.36, .24, .44, .72, M); ellipsoid(n, s * .38, -.34, .12, .1, .1, .13, M, W1, 7, 5); roehre(n, [(s * .38, -.4, .66), (s * .38, -.44, .58), (s * .38, -.38, .5)], [.07, .07, .05], M, W1, 7)
    roehre(n, [(-.45, .31, 1.2), (.45, .31, 1.2)], [.1, .1], M, W1, 8); return n


def hofhaus(S, name, x0, x1, y0, y1, z, hof, h=4.2, tueren=(), saeulen=None, stil="Quader", schmal=5., wandhoehe=None, kammern=4):
    """public building with a colonnaded court: rooms round a peristyle"""
    n, d = Netz(), Netz(); n.frame(0, 0, z); d.frame(0, 0, z); a, b, c, e = hof
    n.polygon(sbox(x0, y0, x1, y1), .01, "Platten")
    ring = [((x0, y0 + .3), (x1, y0 + .3), "s"), ((x1 - .3, y0), (x1 - .3, y1), "o"), ((x1, y1 - .3), (x0, y1 - .3), "n"), ((x0 + .3, y1), (x0 + .3, y0), "w")]
    for p, q, s in ring:
        L = math.dist(p, q); wand(n, p, q, .6, -.8, h, stil, [(L * f - .9, L * f + .9, 0, 2.9) for (ss, f) in tueren if ss == s], innen="Putz")
        for ss, f in tueren:
            if ss == s:
                t = (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f); X = (t[0] - .9, t[0] + .9, t[1] - .3, t[1] + .3) if s in "sn" else (t[0] - .3, t[0] + .3, t[1] - .9, t[1] + .9); tuer(n, *X, 0, .8, np.random.default_rng(5), 2.75)
    W = schmal
    inn = [((a - 2.6, c - 2.6), (b + 2.6, c - 2.6)), ((b + 2.6, c - 2.6), (b + 2.6, e + 2.6)), ((b + 2.6, e + 2.6), (a - 2.6, e + 2.6)), ((a - 2.6, e + 2.6), (a - 2.6, c - 2.6))]
    rand = [c - 2.6 - y0, x1 - b - 2.6, y1 - e - 2.6, a - 2.6 - x0]
    for (p, q), r in zip(inn, rand):
        if r < 2.2: continue
        L = math.dist(p, q); k = max(2, int(L / 5)); wand(n, p, q, .5, 0, h, "Quader", [((i + .5) * L / k - .65, (i + .5) * L / k + .65, 0, 2.4) for i in range(k)], innen="Putz")
    key = f"Saeule_{name}"; S.vorlage(key, dorisch(h - .9, .5, .42))
    for (p, q) in (((a, c), (b, c)), ((b, c), (b, e)), ((b, e), (a, e)), ((a, e), (a, c))):
        L = math.dist(p, q); k = max(1, int(round(L / 2.4)))
        for i in range(k): t = i / k; S.setze(key, key, p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z)
        w = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        with Lokal(n, p[0], p[1], 0, w): n.quader(-.25, L + .25, -.25, .25, h - .9, h - .25, M, unten=True); n.quader(-.3, L + .3, -.3, .3, h - .25, h - .05, M, unten=True)
    dach(d, x0, x1, y0, c, h, "n", .35, .2, "Putz", WEISS); dach(d, x0, x1, e, y1, h, "s", .35, .2, "Putz", WEISS); dach(d, b, x1, c, e, h, "w", .3, .2, "Putz", WEISS); dach(d, x0, a, c, e, h, "o", .3, .2, "Putz", WEISS)
    S.teil(name, n); S.teil("Dach_" + name, d)
    return n


def prytaneion(S):
    hofhaus(S, "Prytaneion", 40.2, 56.0, -73.6, -54.0, 83.2, (45, 51.4, -67.6, -60.6), 4.6, [("s", .5)])
    n = Netz(); n.frame(48.2, -57, 83.25); n.quader(-.9, .9, -.9, .9, 0, .5, M); n.quader(-.6, .6, -.6, .6, .5, .55, "Farbe", F["kohle"]); S.teil("Prytaneion_Herd", n)


def gymnasion_oben(S):
    hofhaus(S, "Gymnasion_oben", 18.8, 56.0, -49.0, -2.2, 88.2, (26.5, 48.5, -41, -11), 5.0, [("s", .3)])


def aegyptisch(S):
    x0, x1, y0, y1, z = 103.9, 134.9, -49.0, -2.0, 87.0; n, d = Netz(), Netz(); n.frame(0, 0, z); d.frame(0, 0, z)
    n.polygon(sbox(x0, y0, x1, y1), .01, "Platten")
    wand(n, (x0, y0 + .3), (x1, y0 + .3), .6, -.5, 1.1, "Quader"); wand(n, (x1 - .3, y0), (x1 - .3, y1), .6, -.5, 3.6, "Quader"); wand(n, (x1, y1 - .3), (x0, y1 - .3), .6, -.5, 3.6, "Quader", [(6, 8.4, 0, 2.8)]); wand(n, (x0 + .3, y1), (x0 + .3, y0), .6, -.5, 4.6, "Quader", innen="Putz")
    S.vorlage("Saeule_Aegypt", dorisch(3.9, .55, .46))
    halle(S, "Aegypt_Halle", x0 + 5.6, -44, z, 90, 40, 5.0, 16, 3.9, .55, .46, 1.9, 2.42, "Saeule_Aegypt", 1, dachart="pult", neig=.12, wandmat="Quader")
    with Lokal(n, 121.8, -25.6, 0): basis(n, 7.31, 14.6, 1.73); freitreppe(n, -2.5, 2.5, -7.4 - 8 * .3, .3, 1.73 / 8, 8, 0); n.quader(-1.1, 1.1, 1.5, 3.5, 1.73, 2.9, M); n.netz(altar(1.0, .4), 0, -3, 1.73)
    for i, x in enumerate((-2.2, 2.2)): S.setze("Statue", "Statue_Frau" if i else "Statue_Mann", 121.8 + x, -20.5, z + 1.73, 0)
    S.teil("Aegyptisches_Heiligtum", n)


def demeter(S):
    x0, x1, y0, y1, z = -168.7, -122.3, 103.3, 121.1, 129.8; n, d = Netz(), Netz(); n.frame(0, 0, z); d.frame(0, 0, z)
    n.polygon(sbox(x0, y0, x1, y1), .01, "Erde", tuple(lin((.74, .68, .55))))
    wand(n, (x0, y0 + .4), (x1, y0 + .4), .8, -3, 3.2, "Quader"); wand(n, (x1 - .4, y0), (x1 - .4, y1), .8, -3, 3.4, "Quader", [(9.4, 11.0, 0, 2.6)]); wand(n, (x1, y1 - .4), (x0, y1 - .4), .8, -1, 3.4, "Quader"); wand(n, (x0 + .4, y1), (x0 + .4, y0), .8, -3, 3.4, "Quader")
    tuer(n, x1 - .7, x1 - .1, y0 + 9.4, y0 + 11.0, 0, .8, np.random.default_rng(1), 2.5)
    S.vorlage("Saeule_Demeter", dorisch(4.4, .635, .47)); a, b, u, v = -167.2, -154.0, 107.6, 119.8; h = 4.4                       # temple in the west half
    for p, q, o in (((a, u), (b, u), []), ((b, v), (a, v), []), ((a, v), (a, u), []), ((b - 4.2, u), (b - 4.2, v), [(5.2, 7.0, .2, 3.2)])): wand(n, p, q, .6, 0, h, "Quader", o, innen="Putz")
    for y in ((u + v) / 2 - 1.5, (u + v) / 2 + 1.5): S.setze("Saeule_Demeter", "Saeule_Demeter", b - .1, y, z)
    n.quader(b - .4, b + .3, u - .3, v + .3, h, h + 1.0, M, unten=True); n.quader(a + .3, a + 1.6, u + .4, v - .4, 0, .75, MF, matoben=M); dach(d, a - .3, b + .3, u - .3, v + .3, h + 1.0, None, .4, .25, MF, W1)
    for i in range(6): n.netz(person((.75, .45, .3), None, True, .55 + .1 * (i % 3), (.75, .45, .3), (.6, .35, .25)), a + .9, u + 1.6 + i * 1.9, .75, 90)
    n.quader(-149.9, -147.6, 104.6, 106.9, -.4, .7, "Quader"); n.polygon(sbox(-149.5, 105, -148, 106.5), .71, "Farbe", F["kohle"])                                                            # sacrificial pit
    with Lokal(n, -134, 118.2, 0): n.netz(altar(1.0, .45))
    S.teil("Demeterheiligtum", n); S.teil("Dach_Demetertempel", d)
    q = Netz(); q.frame(x1 + 1.3, y0 + 7.6, z - .1, 90); basis(q, .8, .8, .9); S.teil("Demeter_Basis", q); S.setze("Statue", "Statue_Frau", x1 + 1.3, y0 + 7.6, z + .8, 90)


def gymnasion_unten(S):
    x0, x1, y0, y1, z = -58.7, -9.5, -322.1, -262.4, 36.34; n, d = Netz(), Netz(); n.frame(0, 0, z); d.frame(0, 0, z)
    a, b, c, e = -50.0, -15.5, -316.8, -280.2
    n.polygon(sbox(x0, y0, x1, y1), .01, "Platten"); n.polygon(sbox(a, c, b, e), .02, "Erde", tuple(lin((.82, .74, .58))))
    wand(n, (x0, y0 + .4), (x1, y0 + .4), .8, -6, 5.2, "Quader"); wand(n, (x1 - .4, y0), (x1 - .4, y1), .8, -4, 6.4, "Quader", [(40, 42.4, 0, 3)]); wand(n, (x1, y1 - .4), (x0, y1 - .4), .8, 0, 6.4, "Quader"); wand(n, (x0 + .4, y1), (x0 + .4, y0), .8, -4, 6.4, "Quader", [(18.6, 21, 0, 3)])
    kx = [-58.7, -49.5, -40.8, -26.7, -18.2, -9.5]; yk = y1 - 8.6                                                                                                # five north rooms, middle one = ephebeion
    wand(n, (x0, yk), (x1, yk), .7, 0, 6.4, "Quader", [(3.6, 5.2, 0, 2.8), (13, 14.6, 0, 2.8), (18.4, 31.6, 0, 5.4), (35.6, 37.2, 0, 2.8), (44, 45.6, 0, 2.8)], innen="Quader")
    for x in kx[1:-1]: wand(n, (x, yk), (x, y1 - .5), .6, 0, 6.4, "Quader", innen="Quader")
    S.vorlage("Saeule_Ephebeion", ionisch(5.6, .62, .53))
    for x in (-35.5, -31.6): S.setze("Saeule_Ephebeion", "Saeule_Ephebeion", x, yk, z)
    n.quader(-40.3, -27.2, yk - .35, yk + .35, 5.4, 6.4, M, unten=True); n.quader(-40.3, -27.2, y1 - 1.5, y1 - .8, 0, .45, M)
    for i in range(4): n.netz(statue(M, i, 1.9), -38.5 + i * 3.2, y1 - 1.0, .9); n.quader(-38.9 + i * 3.2, -38.1 + i * 3.2, y1 - 1.35, y1 - .65, 0, .9, M)
    n.quader(-58.0, -50, y1 - 1.7, y1 - .8, .55, .95, M, unten=True)                                                                                             # washroom: trough with lion heads
    for i in range(7): ellipsoid(n, -57.3 + i * 1.1, y1 - .78, 1.45, .14, .14, .16, M, W1, 8, 6); roehre(n, [(-57.3 + i * 1.1, y1 - .9, 1.38), (-57.3 + i * 1.1, y1 - 1.2, 1.2), (-57.3 + i * 1.1, y1 - 1.25, .9)], [.014, .016, .018], "Farbe", (.75, .88, .92), 5); n.quader(-57.4 + i * 1.1, -57.2 + i * 1.1, y1 - 1.6, y1 - .9, 0, .55, M)
    S.vorlage("Saeule_Gymnasion", dorisch(4.1, .53, .44)); h = 4.1
    for p, q in (((a, c), (b, c)), ((b, c), (b, e)), ((b, e), (a, e)), ((a, e), (a, c))):
        L = math.dist(p, q); k = int(round(L / 2.35))
        for i in range(k): t = i / k; S.setze("Saeule_Gymnasion", "Saeule_Gymnasion", p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z)
        with Lokal(n, p[0], p[1], 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))): gebaelk_dorisch(n, L, h, L / k, L / k, .5, .42, .44, .26, 2, False) if False else (n.quader(-.28, L + .28, -.28, .28, h, h + .45, M, unten=True), n.quader(-.24, L + .24, -.24, .24, h + .45, h + .85, M, (.92, .92, .94)), n.quader(-.55, L + .55, -.55, .3, h + .85, h + 1.05, M, unten=True))
    wand(n, (-55.4, e + 9), (-55.4, c - 4), .55, 0, 5.0, "Quader", [(5, 6.3, 0, 2.5), (14, 15.3, 0, 2.5), (23, 24.3, 0, 2.5), (32, 33.3, 0, 2.5), (41, 42.3, 0, 2.5)], innen="Putz")
    H = h + 1.05
    dach(d, x0, x1, y0, c, H, "n", .4, .16); dach(d, x0, a, c, e, H, "o", .4, .16); dach(d, b, x1, c, e, H, "w", .4, .16); dach(d, x0, x1, e, yk - .35, H, "s", .4, .16); dach(d, x0, -40.5, yk - .3, y1, 6.4, None, .4, .2); dach(d, -26.9, x1, yk - .3, y1, 6.4, None, .4, .2); 
    n.quader(-40.9, -26.5, yk - .35, yk + .35, 6.4, 9.0, "Quader"); n.quader(-40.9, -26.5, y1 - .8, y1, 6.4, 9.0, "Quader"); n.quader(-41.1, -40.4, yk, y1, 6.4, 9.0, "Quader"); n.quader(-27, -26.3, yk, y1, 6.4, 9.0, "Quader"); walmdach(d, -41.1, -26.3, yk - .35, y1, 9.0, .28)
    S.teil("Gymnasion_unten", n); S.teil("Dach_Gymnasion_unten", d)
    antentempel(S, "Gymnasion_Propylon", -60.8, -291.5, z - .75, 270, 7.0, 5.4, 4.6)


def stadion(S):
    rot = 90 - 76.3
    S.vorlage("Saeule_Stadion", dorisch(4.65, .62, .52))
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); mx, my = 82.4, -243.8; L = 191.0
    ox, oy = mx - c * L / 2 + s * 3.9, my - s * L / 2 - c * 3.9          # front line of the hall
    for k in range(3):                                                    # three sections so that the viewer can cull them
        l = L / 3; halle(S, f"Stadionhalle_{k + 1}", ox + c * l * k, oy + s * l * k, 36.35, rot, l, 7.8, 27, 4.65, .62, .52, 1.2, 2.355, "Saeule_Stadion", 1, dachart="pult", neig=.09, wandmat="Quader", enden=(k == 0, k == 2), bild=False)
    n = Netz(); n.frame(ox, oy, 0, rot)
    zT, zP = 31.2, 35.85
    n.quader(0, L, -7.4, -.55, zP - 2.2, zP, "Quader", matoben="Platten")       # promenade in front of the hall
    n.polygon(sbox(-8, -37.5, L + 2, -14.2), zT, "Erde", tuple(lin((.85, .76, .58))))
    k = 10; a, b = 62, 122                                                # stone seats only in the middle, earth bank on both sides
    for i in range(k):
        z = zT + 1.1 + i * .37; y = -14.0 + i * .66; n.quader(a, b, y, y + .67, z - (1.4 if i == 0 else .37), z, M, (.97, .97, .97) if i % 2 else W1)
    for x in np.linspace(a + 1, b - 1, 6):
        for i in range(2 * k): n.quader(x - .4, x + .4, -14.0 + i * .33 - .02, -14 + (i + 1) * .33, zT + .73 + i * .185 - .19, zT + .73 + (i + 1) * .185 + .003, M)
    for u, v in ((0, a), (b, L)):
        q = [(u, -14.2, zT + .02), (v, -14.2, zT + .02), (v, -7.3, zP), (u, -7.3, zP)]; n.flaeche(q, "Erde", tuple(lin((.62, .64, .42))))
    n.quader(0, L, -37.6, -37.0, zT - 9, zT + .9, "Quader")
    for x in np.arange(6, L, 14.5): n.quader(x - .5, x + .5, -38.6, -37.5, zT - 9, zT + .2, "Quader")
    n.quader(3.2, 3.9, -35, -16, zT, zT + .2, M)                            # starting line with ten posts
    for i in range(10): n.quader(3.35, 3.75, -34.4 + i * 1.95, -34 + i * 1.95, zT, zT + 2.6, M); n.quader(3.3, 3.8, -34.45 + i * 1.95, -33.95 + i * 1.95, zT + 2.6, zT + 2.78, M, unten=True)
    n.quader(3.3, 3.8, -34.5, -16.4, zT + 2.78, zT + 3.05, M, unten=True); n.quader(L - 6, L - 5.6, -35, -16, zT, zT + .12, M)
    S.teil("Stadion", n)
    return ox, oy, rot, zT


def sonstige(S, boden):
    b = Netz()                                                             # fish and meat market: tables, two-storey hall in the north
    for i in range(6): 
        for j in (0, 1): x, y = -109 + i * 3.6, -112.6 - j * 4.4; [b.quader(x - .6 + s * .45 - .08, x - .6 + s * .45 + .08, y - .3, y + .3, 78.75, 79.45, M) for s in (0, 2.0)]; b.quader(x - .7, x + .7 - 0, y - .38, y + .38, 79.45, 79.58, M, unten=True); [ellipsoid(b, x - .45 + q * .22, y, 79.62, .16, .04, .035, "Farbe", tuple(lin((.6, .66, .7))), 6, 4) for q in range(4)]
    S.teil("Fischmarkt", b)
    z = boden.hoehe(64.9, 145.1); w = Netz(); w.frame(64.9, 145.1, z)                                        # settling basins
    for i in (-1, 0, 1):
        for a in ((-1.6, 1.6, -1.6, -1.2), (-1.6, 1.6, 1.2, 1.6), (-1.6, -1.2, -1.2, 1.2), (1.2, 1.6, -1.2, 1.2)): w.quader(i * 3.4 + a[0], i * 3.4 + a[1], a[2], a[3], -1.5, 1.5, "Quader")
        w.flaeche([(i * 3.4 - 1.2, -1.2, 1.1), (i * 3.4 + 1.2, -1.2, 1.1), (i * 3.4 + 1.2, 1.2, 1.1), (i * 3.4 - 1.2, 1.2, 1.1)], "Wasser")
    S.teil("Klaerbecken", w)
    k = Netz(); z = boden.hoehe(-312, -115); k.frame(0, 0, z)                                                  # Kybele precinct: open-air, pit
    P = [(-320.4, -107.6), (-320.4, -116.5), (-315, -120.4), (-303, -122.2), (-303, -107.6)]
    for a, c_ in zip(P, P[1:] + P[:1]): wand(k, a, c_, .7, -1.5, 2.4, "Quader", [(6, 7.5, 0, 2.2)] if a[0] == -303 and c_[1] == -107.6 and a[1] < -120 else [])
    k.quader(-313.6, -312.1, -116, -114.5, 0, .5, M); k.polygon(sbox(-313.4, -115.8, -312.3, -114.7), .51, "Farbe", F["kohle"]); k.quader(-311.6, -309.4, -109.2, -108.1, 0, .9, M); k.netz(person((.85, .84, .82), (.8, .8, .78), True, 1.4, (.85, .84, .82), (.8, .79, .77), mat=M, sitzend=True), -310.5, -108.7, .95, 180, 1.2); S.teil("Kybeleheiligtum", k)


# ================================================================== city wall
def stadtmauer(S, boden, csvpfad):
    import csv
    R = list(csv.DictReader(open(csvpfad, encoding="utf-8"))); pt = lambda art: [(float(r["x_m"]), float(r["y_m"])) for r in R if r["art"] == art]
    d = 2.0; H = 6.8
    def zinne(n, x0, x1, y, z):
        n.quader(x0, x1, y - .28, y + .28, z, z + 1.0, "Quader"); 
    def lauf(name, P, luecken, Hx):
        """wall along points (outside to the right), stepping with the ground"""
        nr, n, cnt = 1, Netz(), 0
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            L = math.dist((x0, y0), (x1, y1)); u = ((x1 - x0) / L, (y1 - y0) / L); k = max(1, int(round(L / 6.6))); w = math.degrees(math.atan2(u[1], u[0]))
            for i in range(k):
                a, b = L * i / k, L * (i + 1) / k; m = (x0 + u[0] * (a + b) / 2, y0 + u[1] * (a + b) / 2)
                if any(math.dist(m, g[:2]) < g[2] for g in luecken): continue
                hs = [boden.hoehe(x0 + u[0] * t - u[1] * o, y0 + u[1] * t + u[0] * o) for t in (a, (a + b) / 2, b) for o in (-1.8, 0, 1.8)]
                zu, zt = min(hs) - 1.2, sum(hs) / len(hs) + Hx; e = .25 if i in (0, k - 1) else 0
                n.frame(x0, y0, 0, w); n.quader(a - e, b + e, -d / 2, d / 2, zu, zt, "Quader", matoben="Platten")
                n.quader(a - e, b + e, -d / 2 - .08, -d / 2, zt - .1, zt + .14, M, unten=True)
                q = int((b - a) / 2.2)
                for j in range(q): s = a + (j + .5) * (b - a) / q; n.quader(s - .62, s + .62, -d / 2, -d / 2 + .5, zt, zt + 1.5, "Quader")
                n.quader(a - e, b + e, -d / 2, -d / 2 + .5, zt, zt + .55, "Quader"); cnt += 1
                if cnt % 14 == 0: S.teil(f"{name}_{nr:02d}", n); nr += 1; n = Netz()
        S.teil(f"{name}_{nr:02d}", n)
    st, ak = pt("Stadtmauer"), pt("Akropolismauer")
    tore = [(-333.0, -104.0, 4.3), (238.5, 28.0, 7.2), (291.9, -157.0, 4.2)]
    lauf("Stadtmauer", st[::-1], tore, H); lauf("Stadtmauer_Akropolis", ak[::-1], [], 5.5)
    # turn direction: the recorded points run clockwise in the city (east, south, west), so the outside is on the left -> reversed above
    def turm(i, x, y, w, name, az):
        n, dd = Netz(), Netz(); hs = [boden.hoehe(x + a, y + b) for a in (-3.5, 0, 3.5) for b in (-3.5, 0, 3.5)]; zu, zf = min(hs) - 1.2, sum(hs) / len(hs); h = 12.5 if name == "Stadt" else 10.5; zt = zf + h
        n.frame(x, y, 0, az); dd.frame(x, y, 0, az); a = w / 2
        n.quader(-a, a, -a, a, zu, zt - 3.4, "Quader", oben=False); P = [(-a, -a), (a, -a), (a, a), (-a, a)]
        n.zug(P, [(0, zt - 3.4), (.1, zt - 3.35), (.1, zt - 3.1), (0, zt - 3.05)], M); f = [((j + .5) * w / 3 - .45, (j + .5) * w / 3 + .45, zt - 2.4, zt - 1.1) for j in range(3)]
        for p, q in zip(P, P[1:] + P[:1]):
            L = math.dist(p, q); vx = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); o = (-vx[1] * .35, vx[0] * .35); wand(n, (p[0] + o[0], p[1] + o[1]), (q[0] + o[0], q[1] + o[1]), .7, zt - 3.05, zt, "Quader", f, oben=False)
            for j in range(2): s = (j + .5) * w / 2; m = (p[0] + vx[0] * s + o[0] * -.03, p[1] + vx[1] * s + o[1] * -.03); n.flaeche([(m[0] - vx[0] * .09 - o[0] * .03, m[1] - vx[1] * .09 - o[1] * .03, zf + 3.2), (m[0] + vx[0] * .09 - o[0] * .03, m[1] + vx[1] * .09 - o[1] * .03, zf + 3.2), (m[0] + vx[0] * .09 - o[0] * .03, m[1] + vx[1] * .09 - o[1] * .03, zf + 4.3), (m[0] - vx[0] * .09 - o[0] * .03, m[1] - vx[1] * .09 - o[1] * .03, zf + 4.3)], "Farbe", F["schwarz"])
        n.zug(P, [(0, zt - .25), (.15, zt - .1), (.15, zt), (0, zt)], M); walmdach(dd, -a, a, -a, a, zt, .3); S.teil(f"Stadtmauer_Turm_{name}_{i:02d}", n); S.teil(f"Dach_Turm_{name}_{i:02d}", dd)
    def az(x, y, P):
        b = min(range(len(P) - 1), key=lambda k: abs(math.dist(P[k], (x, y)) + math.dist((x, y), P[k + 1]) - math.dist(P[k], P[k + 1]))); return math.degrees(math.atan2(P[b + 1][1] - P[b][1], P[b + 1][0] - P[b][0]))
    for i, (x, y) in enumerate(pt("Turm Stadt")):
        if i == 7: continue
        if i == 6: continue
        turm(i + 1, x, y, 7.6 if i in (8, 13) else 6.6, "Stadt", az(x, y, st))
    for i, (x, y) in enumerate(pt("Turm Akropolis")): turm(i + 1, x, y, 6.2, "Akropolis", az(x, y, ak))
    # west gate: arch 2.69 m, no towers; projecting wall 14 m; guard house
    n = Netz(); z = boden.hoehe(-332, -103.9); n.frame(-333.0, -104.1, z, 90); bogenwand(n, 2.69, 3.0, 2.0, -5.6, 5.6, -1.2, H, "Quader")
    for j in range(5): n.quader(-5.2 + j * 2.3, -4.0 + j * 2.3, .5, 1.0, H, H + 1.5, "Quader")
    for s in (-1, 1): n.quader(s * 1.38 - .05 if s < 0 else 1.28, -1.28 if s < 0 else s * 1.38 + .05, -.9, .4, .05, 3.0, "Holz", (.7, .55, .45))
    n.frame(-333.4, -101.0, z, 180); n.quader(0, 14, -.9, .9, -4, 4.6, "Quader"); n.frame(-329.0, -111.2, z, 40); n.quader(-2.4, 2.4, -1.8, 1.8, -.8, 3.1, "Bruchstein"); q = Netz(); q.frame(-329, -111.2, z, 40); dach(q, -2.4, 2.4, -1.8, 1.8, 3.1, None); tuer(n, -.5, .5, 1.75, 1.9, 0, 0, np.random.default_rng(2), 2)
    S.teil("Stadtmauer_Westtor", n); S.teil("Dach_Wachhaus", q)
    # east gate: main gate, two towers, court
    n = Netz(); z = boden.hoehe(236.6, 28.6); n.frame(237.2, 28.9, z, 112); bogenwand(n, 3.0, 3.3, 2.0, -5.0, 5.0, -1.5, H + .8, "Quader")
    for j in range(3): n.quader(-2.9 + j * 2.3, -1.7 + j * 2.3, -1.0, -.5, H + .8, H + 2.3, "Quader")
    for s in (-1, 1): n.quader(-1.55 if s < 0 else 1.45, -1.45 if s < 0 else 1.55, .5, 1.9, .05, 3.3, "Holz", (.7, .55, .45))
    S.teil("Stadtmauer_Osttor", n); turm(7, 233.9, 35.6, 6.8, "Stadt", 22); turm(8, 241.6, 21.6, 6.8, "Stadt", 22)
    n = Netz(); z = boden.hoehe(291, -157.4); n.frame(291.9, -157.3, z, 94); bogenwand(n, 2.4, 2.9, 2.0, -6.2, 4.8, -1.5, H, "Quader")
    for j in range(5): n.quader(-6 + j * 2.2, -4.8 + j * 2.2, -1.0, -.5, H, H + 1.5, "Quader")
    n.quader(3.0, 3.9, -1.12, -1.0, 1.5, 2.9, M, unten=True); n.flaeche([(3.1, -1.13, 1.6), (3.8, -1.13, 1.6), (3.8, -1.13, 2.8), (3.1, -1.13, 2.8)], "Farbe", F["schwarz"]); n.netz(person((.8, .8, .82), None, True, 1.0, (.8, .8, .82), (.7, .7, .7), mat=M), 3.45, -1.2, 1.62)
    S.teil("Stadtmauer_Quellentor", n)
