"""Priene: columns, furniture, statues, people, plants (small meshes, placed as instances)."""
import math
import numpy as np
from kern import *


def farbe(k, f=1.): return tuple(np.array(F[k]) * f)


# ------------------------------------------------------------------ columns
def schaft(n, r0, r1, z0, z1, nk, je=3, tief=.09, col=W1, mat="Marmor", glatt_bis=0., stege=False):
    """fluted shaft; glatt_bis: lower part polygonal (Hellenistic stoas)"""
    a, r = [], []
    for i in range(nk):
        t0 = 2 * np.pi * i / nk; w = 2 * np.pi / nk
        if stege: P = [(0, 1), (.16, 1), (.4, 1 - tief), (.76, 1 - tief)]
        else: P = [(0, 1), (.5, 1 - tief)] if je == 2 else [(0, 1), (.3, 1 - tief * .85), (.7, 1 - tief * .85)]
        for u, v in P: a.append(t0 + u * w); r.append(v)
    a, r = np.array(a), np.array(r); m = len(a)
    ent = lambda t: r0 + (r1 - r0) * (t * .8 + .2 * t * t)      # slight entasis
    hs = [z0, (z0 + z1) / 2, z1] if z1 - z0 > 5 else [z0, z1]
    if glatt_bis:
        rr = ent(0); rg = ent((glatt_bis - z0) / (z1 - z0))
        n.drehkoerper([(rr, z0), (rg, glatt_bis)], mat, col, nk if nk < 21 else 16)
        hs = [glatt_bis, z1]
    for h0, h1 in zip(hs, hs[1:]):
        R0, R1 = ent((h0 - z0) / (z1 - z0)), ent((h1 - z0) / (z1 - z0))
        c, s = np.cos(a), np.sin(a)
        A = np.stack([R0 * r * c, R0 * r * s, np.full(m, h0)], 1); B = np.stack([R1 * r * c, R1 * r * s, np.full(m, h1)], 1)
        j = np.roll(np.arange(m), -1)
        e = A[j] - A; N = np.stack([e[:, 1], -e[:, 0], np.zeros(m)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True)
        V = np.stack([A, A[j], B[j], B], 1).reshape(-1, 3); NN = np.repeat(N, 4, 0)
        u0 = a * R0 / 2.; u1 = np.where(j == 0, 2 * np.pi, a[j]) * R0 / 2.
        UV = np.stack([np.stack([u0, np.full(m, h0 / 2)], 1), np.stack([u1, np.full(m, h0 / 2)], 1), np.stack([u1, np.full(m, h1 / 2)], 1), np.stack([u0, np.full(m, h1 / 2)], 1)], 1).reshape(-1, 2)
        I = np.concatenate([[(4 * i, 4 * i + 1, 4 * i + 2), (4 * i, 4 * i + 2, 4 * i + 3)] for i in range(m)])
        n.roh(mat, V, NN, UV, col, I)


def dorisch(h, d0, d1, mat="Marmor", col=W1, kap=None, nk=20, glatt=True, glatt_bis=0., seg=16):
    n = Netz(); r0, r1 = d0 / 2, d1 / 2; hk = .42 * d0; z = h - hk
    kap = kap or col
    if glatt: n.drehkoerper([(r0, 0), (r0 * .985, z * .4), (r1, z)], mat, col, seg)
    else: schaft(n, r0, r1, 0, z, nk, 2, .1, col, mat, glatt_bis)
    n.drehkoerper([(r1 * 1.02, z), (r1 * 1.06, z + hk * .12), (r1 * 1.06, z + hk * .16), (r0 * 1.17, z + hk * .5), (r0 * 1.2, z + hk * .56)][0 if seg > 9 else 1:], mat, kap, seg)
    a = r0 * 1.24
    n.quader(-a, a, -a, a, h - hk * .44, h, mat, kap, unten=True)
    return n


def volute(n, x, y, z, r, tiefe, mat="Marmor", col=W1, fein=26):
    """volute pair element: bolster (axis = y) with a raised spiral on both faces"""
    a = np.linspace(0, 2 * np.pi, 15)
    for s in (-1, 1):
        yy = y + s * tiefe / 2
        n.flaeche([(x + r * math.cos(t) * .93, yy, z + r * math.sin(t) * .93) for t in (a[:-1] if s < 0 else a[:-1][::-1])], mat, tuple(np.array(col) * .8))
        t = np.linspace(0, 2.4 * 2 * np.pi, fein); q = r * np.exp(-t * .125)
        w = q * .2
        for i in range(fein - 1):
            P = []
            for k, e in ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1)):
                R = q[k] - w[k] * e; P.append((x + R * math.sin(t[k]) * (1 if x > 0 else -1), yy + s * r * .1, z + R * math.cos(t[k])))
            nn = np.array([0, s, 0.])
            if np.dot(np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])), nn) < 0: P = P[::-1]
            n.flaeche(P, mat, col)
        n.quader(x - r * .13, x + r * .13, min(yy, yy + s * r * .14), max(yy, yy + s * r * .14), z - r * .13, z + r * .13, mat, col, unten=True)
    V, N, U, I = [], [], [], []
    for i, t in enumerate(a):
        c, q = math.cos(t), math.sin(t)
        for k, (yy, f) in enumerate(((-.5, 1), (0, .74), (.5, 1))):
            V.append((x + r * f * c, y + yy * tiefe, z + r * f * q)); N.append((c, 0, q)); U.append((t * r / 2, yy * tiefe / 2))
    for i in range(14):
        for k in (0, 1):
            p = i * 3 + k; I += [(p, p + 4, p + 3), (p, p + 1, p + 4)]
    V, N = np.array(V), np.array(N); I = np.array(I)
    c = np.einsum("ij,ij->i", np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]), N[I[:, 0]])
    I = np.where((c < 0)[:, None], I[:, ::-1], I)
    n.roh(mat, V, N, U, col, I)


def ionisch(h, d0, d1, gross=False, basis=True, mat="Marmor", col=W1, bemalt=True):
    """Ionic column, front faces -y and +y; gross = Asiatic base with plinth and full fluting (Athena temple)"""
    n = Netz(); r0, r1 = d0 / 2, d1 / 2; z = 0
    seg = 28 if gross else 16
    if basis:
        p = r0 * 1.42; hp = d0 * .19
        n.quader(-p, p, -p, p, 0, hp, mat, col); z = hp
        t = d0 * .1
        pr = [(p * .96, z), (p * .99, z + t * .3), (p * .96, z + t * .6), (p * .86, z + t * 1.0), (p * .86, z + t * 1.15), (p * .95, z + t * 1.5), (p * .97, z + t * 1.8), (p * .88, z + t * 2.1), (r0 * 1.08, z + t * 2.2),
              (r0 * 1.2, z + t * 2.35), (r0 * 1.26, z + t * 2.9), (r0 * 1.2, z + t * 3.4), (r0 * 1.06, z + t * 3.5), (r0 * 1.02, z + t * 3.7)]
        n.drehkoerper(pr if gross else pr[::2] + [pr[-1]], mat, col, seg); z += t * 3.7
    hk = d0 * .42; zk = h - hk
    if gross: schaft(n, r0, r1, z, zk + .02, 24, 4, .1, col, mat, stege=True)
    else: schaft(n, r0, r1, z, zk + .02, 20, 2, .08, col, mat)
    n.drehkoerper([(r1 * 1.02, zk), (r1 * 1.08, zk + hk * .1), (r1 * 1.08, zk + hk * .16), (r1 * 1.3, zk + hk * .48), (r1 * 1.3, zk + hk * .55)], mat, tuple(np.array(F["rot"]) * 1.2) if bemalt else col, seg)
    rv = d0 * .235; xv = d0 * .5; tb = d0 * .98
    n.quader(-xv, xv, -tb / 2, tb / 2, zk + hk * .52, zk + hk * .8, mat, col, unten=True)
    for s in (-1, 1): volute(n, s * xv, 0, zk + hk * .8 - rv, rv, tb, mat, col, 26 if gross else 14)
    a = r0 * 1.16
    n.quader(-a, a, -a, a, zk + hk * .8, h, mat, farbe("blau", 1.3) if bemalt else col, unten=True)
    n.quader(-a * 1.03, a * 1.03, -a * 1.03, a * 1.03, h - hk * .08, h, mat, col, unten=True)
    return n


# ------------------------------------------------------------------ people and statues
def ellipsoid(n, x, y, z, a, b, c, mat, col, seg=8, ring=5):
    V, N, I = [], [], []
    for i in range(ring + 1):
        t = math.pi * i / ring
        for k in range(seg):
            u = 2 * math.pi * k / seg; d = (math.sin(t) * math.cos(u), math.sin(t) * math.sin(u), -math.cos(t))
            V.append((x + a * d[0], y + b * d[1], z + c * d[2])); e = np.array([d[0] / a, d[1] / b, d[2] / c]); N.append(e / np.linalg.norm(e))
    for i in range(ring):
        for k in range(seg):
            p, q = i * seg + k, i * seg + (k + 1) % seg
            if i > 0: I.append((p, q, q + seg))
            if i < ring - 1: I.append((p, q + seg, p + seg))
    n.roh(mat, V, N, np.zeros((len(V), 2)), col, I)


def roehre(n, P, R, mat, col, seg=6, kappe=True):
    """tube through points P with radii R"""
    P = np.asarray(P, float); V, N, I = [], [], []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d)
        u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u)
        for k in range(seg):
            t = 2 * math.pi * k / seg; e = u * math.cos(t) + v * math.sin(t); V.append(p + e * R[i]); N.append(e)
    for i in range(len(P) - 1):
        for k in range(seg):
            p, q = i * seg + k, i * seg + (k + 1) % seg; I += [(p, q, q + seg), (p, q + seg, p + seg)]
    if kappe: I += [((len(P) - 1) * seg, (len(P) - 1) * seg + k, (len(P) - 1) * seg + k + 1) for k in range(1, seg - 1)]
    U = np.array([(k / seg, i) for i in range(len(P)) for k in range(seg)], float) * .5
    n.roh(mat, V, N, U, col, I)


def gewand(n, prof, mat, col, seg=12, falten=6, amp=.07, z=0., x=0., y=0.):
    """draped body: elliptical rings (rx, ry, h) with folds that grow towards the hem"""
    V, I = [], []
    H = prof[-1][2] - prof[0][2]
    for rx, ry, h in prof:
        f = amp * (1 - (h - prof[0][2]) / H) ** .7 + .012
        for k in range(seg):
            t = 2 * math.pi * k / seg; s = 1 + f * (1 if k % 2 else -1)
            V.append((x + rx * s * math.cos(t), y + ry * s * math.sin(t), z + h))
    m = len(prof)
    for i in range(m - 1):
        for k in range(seg):
            p, q = i * seg + k, i * seg + (k + 1) % seg; I += [(p, q, q + seg), (p, q + seg, p + seg)]
    I += [((m - 1) * seg, (m - 1) * seg + k, (m - 1) * seg + k + 1) for k in range(1, seg - 1)]
    V, I = np.array(V), np.array(I); N = np.zeros_like(V); fn = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]])
    for k in range(3): np.add.at(N, I[:, k], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    n.roh(mat, V, N, np.zeros((len(V), 2)), col, I)


def person(kleid, mantel=None, frau=False, h=1.68, haut="haut", haar="haar", arm=0, mat="Farbe", korb=False, stab=False, sitzend=False, fein=False):
    n = Netz(); k = h / 1.7
    K, M = farbe(kleid) if isinstance(kleid, str) else kleid, (farbe(mantel) if isinstance(mantel, str) else mantel)
    S, HH = (farbe(haut) if isinstance(haut, str) else haut), (farbe(haar) if isinstance(haar, str) else haar)
    um = 1.0 if frau or M else .55                          # long dress or himation, short chiton
    if sitzend:
        gewand(n, [(.24, .3, .05), (.22, .28, .42), (.2, .2, .55), (.19, .15, .9), (.2, .13, 1.0), (.07, .07, 1.08)], mat, K, 12, z=0)
        z0 = -.42
    else:
        z0 = 0
        if um < 1:
            for s in (-1, 1): roehre(n, [(s * .09, .02 * s, .06), (s * .1, 0, .45), (s * .09, 0, .85)], [.045, .06, .08], mat, S, 6)
            gewand(n, [(.24, .17, .62), (.2, .15, .95), (.17, .12, 1.06), (.21, .13, 1.35), (.19, .11, 1.42), (.06, .06, 1.47)], mat, K, 12)
        else:
            gewand(n, [(.25, .21, .03), (.21, .18, .5), (.19, .16, .9), (.17, .13, 1.06), (.2, .14, 1.3), (.19, .11, 1.42), (.06, .06, 1.47)], mat, K, 44 if fein else 14, amp=.075 if fein else .07)
        if fein:
            gewand(n, [(.225, .185, .78), (.205, .165, .98), (.18, .14, 1.12)], mat, tuple(np.array(K) * .92), 36, amp=.09); gewand(n, [(.225, .165, 1.16), (.222, .155, 1.3), (.19, .118, 1.44)], mat, farbe("gruen", 1.3), 20, amp=.05); ellipsoid(n, 0, -.165, 1.3, .045, .025, .045, mat, farbe("weiss"), 8, 5)
            for s in (-1, 1): roehre(n, [(s * .09, -.02, 1.6), (s * .11, -.06, 1.45), (s * .1, -.12, 1.33)], [.03, .03, .015], mat, HH, 6)
        for s in (-1, 1): ellipsoid(n, s * .09, -.07, .035, .045, .12, .035, mat, farbe("holz") if mat == "Farbe" else K, 5, 3)
    if M is not None and not sitzend:                      # himation: diagonal wrap
        gewand(n, [(.27, .22, .28), (.24, .2, .7), (.22, .17, 1.02), (.2, .15, 1.12)], mat, M, 14, z=0, y=-.01)
        roehre(n, [(-.2, -.13, 1.0), (.02, -.17, 1.2), (.17, -.08, 1.42), (.15, .1, 1.38), (-.1, .16, 1.05)], [.07, .075, .07, .07, .06], mat, M, 6)
    n.drehkoerper([(.05, 1.4 + z0), (.048, 1.53 + z0)], mat, S, 8)
    ellipsoid(n, 0, -.01, 1.6 + z0, .078, .095, .115, mat, S, 8, 5)
    ellipsoid(n, 0, .02, 1.635 + z0, .088, .098, .1, mat, HH, 8, 5)
    if frau: ellipsoid(n, 0, .12, 1.63 + z0, .05, .05, .05, mat, HH, 7, 4)
    for s in (-1, 1):
        if arm == 1 and s > 0: P = [(s * .19, 0, 1.38), (s * .3, -.06, 1.18), (s * .24, -.3, 1.28)]
        elif arm == 2: P = [(s * .19, 0, 1.38), (s * .27, 0, 1.6), (s * .12, 0, 1.84)]
        elif arm == 3: P = [(s * .19, 0, 1.38), (s * .25, -.1, 1.15), (s * .1, -.3, 1.08)]
        else: P = [(s * .2, 0, 1.38), (s * .25, .01, 1.12), (s * .23, -.08, .86)]
        roehre(n, [(a, b, c + z0) for a, b, c in P], [.05, .042, .032], mat, S, 5)
        ellipsoid(n, *P[-1][:2], P[-1][2] + z0 - .03, .035, .035, .05, mat, S, 5, 3)
    if korb: n.netz(amphore() if arm == 2 else korbnetz(), 0, 0 if arm == 2 else -.33, 1.74 if arm == 2 else 1.0, s=.62 if arm == 2 else .8)
    if stab: roehre(n, [(.27, -.3, 0), (.26, -.3, 1.45)], [.016, .016], "Farbe", farbe("holz"), 5)
    if k != 1:
        for L in n.p.values():
            for i, t in enumerate(L): L[i] = (t[0] * k, *t[1:])
    return n


def korbnetz():
    n = Netz(); n.drehkoerper([(.13, 0), (.2, .2), (.21, .22), (.17, .2), (.0, .17)], "Farbe", farbe("stroh"), 10); return n


def statue(mat="Bronze", art=0, h=1.95):
    c = farbe("bronze", 1.5) if mat == "Bronze" else (.8, .8, .8)
    P = dict(mat=mat, haut=c, haar=tuple(np.array(c) * .8), h=h)
    return [person(c, c, False, arm=1, **P), person(c, c, True, arm=0, **P), person(c, None, False, arm=1, stab=False, **P)][art % 3]


def pferd(mat="Bronze", reiter=True):
    n = Netz(); c = farbe("bronze", 1.4)
    ellipsoid(n, 0, 0, 1.3, .3, .85, .34, mat, c, 12, 8)
    roehre(n, [(0, -.6, 1.4), (0, -.95, 1.85), (0, -1.05, 2.15)], [.26, .17, .12], mat, c, 9)
    roehre(n, [(0, -.98, 2.2), (0, -1.25, 2.02), (0, -1.45, 1.86)], [.13, .1, .06], mat, c, 8)
    for s in (-1, 1):
        roehre(n, [(s * .17, -.6, 1.2), (s * .17, -.75, .7), (s * .17, -.62 - .25 * (s > 0), .08 + .3 * (s > 0))], [.13, .07, .05], mat, c, 7)
        roehre(n, [(s * .17, .62, 1.25), (s * .18, .78, .72), (s * .17, .68, .05)], [.17, .08, .055], mat, c, 7)
        roehre(n, [(s * .05, -1.0, 2.25), (s * .07, -1.0, 2.38)], [.04, .01], mat, c, 5)
    roehre(n, [(0, .82, 1.45), (0, 1.05, 1.2), (0, 1.08, .7)], [.08, .07, .03], mat, c, 6)
    if reiter:
        gewand(n, [(.24, .2, 1.45), (.19, .14, 1.75), (.22, .14, 2.05), (.07, .07, 2.18)], mat, c, 10)
        ellipsoid(n, 0, -.02, 2.32, .09, .1, .13, mat, c, 9, 6)
        for s in (-1, 1):
            roehre(n, [(s * .14, 0, 1.55), (s * .33, -.25, 1.3), (s * .34, -.1, .85)], [.1, .08, .05], mat, c, 6)
            roehre(n, [(s * .22, 0, 2.05), (s * .27, -.15, 1.8), (s * .1, -.42, 1.78)], [.055, .045, .035], mat, c, 6)
    return n


def athena(h=6.0):
    """cult statue: Athena with helmet, spear, shield and Nike (Q01; gilt-bronze look and pose are assumptions)"""
    c = farbe("gold"); w = (.82, .74, .62); n = person(c, None, True, 1.7, w, c, arm=1, mat="Bronze", fein=True)
    n.drehkoerper([(.1, 1.66), (.095, 1.74), (.05, 1.8), (0, 1.82)], "Bronze", c, 10)
    n.quader(-.012, .012, -.1, .16, 1.78, 1.92, "Bronze", farbe("rot", 1.5), unten=True)
    roehre(n, [(-.36, -.1, 0), (-.36, -.1, 2.25)], [.018, .012], "Bronze", c, 6)
    n.drehkoerper([(0, 0), (.4, .02), (.42, .05), (.2, .1), (0, .12)], "Bronze", c, 18, kipp=lambda V, nn=False: np.stack([V[:, 0] * .3 - V[:, 2] * .95, V[:, 1], V[:, 0] * .95 + V[:, 2] * .3], 1) + (0 if nn else np.array([-.42, .1, .45])))
    k = person(c, None, True, .32, c, c, arm=2, mat="Bronze"); n.netz(k, .24, -.32, 1.24)
    for s in (-1, 1): n.flaeche([(.24, -.27, 1.5), (.24 + s * .16, -.2, 1.62), (.24 + s * .05, -.24, 1.38)][::s], "Bronze", c)
    f = h / 2.0; m = Netz(); m.netz(n, s=f); return m


# ------------------------------------------------------------------ furniture and equipment
def altar(h=.95, r=.32):
    n = Netz(); n.quader(-r * 1.2, r * 1.2, -r * 1.2, r * 1.2, 0, .1, "Marmor")
    n.drehkoerper([(r * 1.12, .1), (r, .18), (r * .95, h * .82), (r * 1.1, h * .9), (r * 1.15, h), (r * .8, h), (r * .75, h - .05), (0, h - .05)], "Marmor", W1, 14); return n


def bank(l=1.8, mat="Marmor"):
    n = Netz()
    for s in (-1, 1): n.quader(s * (l / 2 - .18) - .07, s * (l / 2 - .18) + .07, -.18, .18, 0, .38, mat)
    n.quader(-l / 2, l / 2, -.22, .22, .38, .47, mat, unten=True); return n


def pithos():
    n = Netz(); n.drehkoerper([(.14, 0), (.33, .32), (.37, .62), (.3, .9), (.2, 1.0), (.25, 1.05), (.25, 1.1), (0, 1.02)], "Farbe", farbe("ton"), 10); return n


def amphore():
    n = Netz(); n.drehkoerper([(.02, 0), (.05, .08), (.16, .42), (.15, .56), (.06, .68), (.05, .82), (.07, .86), (.045, .84)], "Farbe", farbe("ton", 1.15), 7)
    for s in (-1, 1): roehre(n, [(s * .06, 0, .8), (s * .13, 0, .76), (s * .13, 0, .6)], [.014, .014, .014], "Farbe", farbe("ton"), 4)
    return n


def amphoren():
    n = Netz(); r = np.random.default_rng(2)
    for i in range(4): n.netz(amphore(), .32 * (i % 3) - .32, .3 * (i // 3) - .15, 0, r.uniform(0, 360), r.uniform(.85, 1.1))
    n.quader(-.5, .5, -.33, -.29, .3, .36, "Holz", unten=True); n.quader(-.5, .5, .29, .33, .3, .36, "Holz", unten=True); return n


def kline(col="rot"):
    n = Netz(); w = (.75, .6, .5)
    for x in (-.9, .9):
        for y in (-.34, .34): n.drehkoerper([(.045, 0), (.03, .1), (.05, .2), (.05, .38)], "Holz", w, 5, x, y)
    n.quader(-1, 1, -.4, .4, .38, .48, "Holz", w, unten=True); n.quader(-.98, .98, -.38, .38, .48, .58, "Farbe", farbe(col))
    n.quader(-.98, .98, -.4, .4, .54, .6, "Farbe", farbe("weiss", .8)); roehre(n, [(-.82, -.34, .68), (-.82, .34, .68)], [.11, .11], "Farbe", farbe("gelb"), 8)
    n.quader(-1.04, -.98, -.4, .4, .3, .86, "Holz", w, unten=True); return n


def tisch():
    n = Netz()
    for a in (90, 210, 330):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); roehre(n, [(c * .3, s * .3, 0), (c * .24, s * .24, .25), (c * .27, s * .27, .52)], [.03, .025, .04], "Holz", (.75, .6, .5), 5)
    n.drehkoerper([(0, .52), (.4, .52), (.42, .54), (.4, .57), (0, .57)], "Holz", (.85, .7, .6), 12)
    n.drehkoerper([(.03, .57), (.1, .62), (.12, .64), (0, .6)], "Farbe", farbe("ton"), 7, .12, .05); n.drehkoerper([(.05, .57), (.08, .7), (.03, .78), (.05, .82), (0, .8)], "Farbe", farbe("schwarz"), 6, -.12, -.06); return n


def truhe():
    n = Netz(); w = (.8, .65, .5); n.quader(-.55, .55, -.28, .28, .08, .55, "Holz", w, unten=True); n.quader(-.58, .58, -.31, .31, .55, .62, "Holz", w)
    for x in (-.5, .5):
        for y in (-.24, .24): n.quader(x - .04, x + .04, y - .04, y + .04, 0, .1, "Holz", w)
    for x in (-.3, .3): n.quader(x - .02, x + .02, -.3, -.28, .1, .55, "Bronze", farbe("bronze", 1.5))
    return n


def webstuhl():
    n = Netz(); w = (.75, .6, .5)
    for s in (-1, 1): roehre(n, [(s * .7, -.15, 0), (s * .7, .15, 1.9)], [.04, .035], "Holz", w, 5)
    roehre(n, [(-.8, .14, 1.85), (.8, .14, 1.85)], [.045, .045], "Holz", w, 6)
    n.flaeche([(-.6, .1, .95), (.6, .1, .95), (.6, .16, 1.83), (-.6, .16, 1.83)], "Farbe", farbe("rot", 1.2)); n.flaeche([(.6, .12, .95), (-.6, .12, .95), (-.6, .18, 1.83), (.6, .18, 1.83)], "Farbe", farbe("rot"))
    for i in range(9):
        x = -.56 + i * .14; n.quader(x - .004, x + .004, .09, .1, .3, .95, "Farbe", farbe("weiss")); n.quader(x - .035, x + .035, .07, .12, .2, .31, "Farbe", farbe("ton"), unten=True)
    return n


def treppe(h=3.15):
    """wooden inner stair to the upper floor (assumption; stone stairs are attested only in houses I and IV)"""
    n = Netz(); w = (.8, .66, .52); k = 15; L = 3.5
    for i in range(k): n.quader(-L / 2 + i * L / k, -L / 2 + (i + 1) * L / k + .03, -.4, .4, (i + 1) * h / k - .05, (i + 1) * h / k, "Holz", w, unten=True)
    for y in (-.41, .37):
        n.flaeche([(-L / 2, y, 0), (-L / 2 + .3, y, 0), (L / 2, y, h - .3), (L / 2, y, h)], "Holz", w); n.flaeche([(-L / 2, y + .04, 0), (L / 2, y + .04, h), (L / 2, y + .04, h - .3), (-L / 2 + .3, y + .04, 0)], "Holz", w)
        n.quader(L / 2 - .1, L / 2, y, y + .06, 0, h, "Holz", w)
    return n


def leuchter():
    n = Netz(); c = farbe("bronze", 1.6)
    n.drehkoerper([(.16, 0), (.05, .06), (.015, .12), (.012, 1.2), (.03, 1.24), (.09, 1.3), (.09, 1.32), (0, 1.31)], "Bronze", c, 8); n.drehkoerper([(.05, 1.32), (.055, 1.36), (.02, 1.37)], "Farbe", farbe("ton"), 7); return n


def kohlenbecken():
    n = Netz(); c = farbe("bronze", 1.3)
    for a in (30, 150, 270): roehre(n, [(math.cos(math.radians(a)) * .26, math.sin(math.radians(a)) * .26, 0), (math.cos(math.radians(a)) * .2, math.sin(math.radians(a)) * .2, .42)], [.025, .03], "Bronze", c, 5)
    n.drehkoerper([(.05, .36), (.26, .44), (.29, .52), (0, .5)], "Bronze", c, 10); ellipsoid(n, 0, 0, .5, .2, .2, .05, "Farbe", farbe("kohle"), 6, 3); return n


def ladentisch():
    n = Netz(); n.quader(-.9, .9, -.3, .3, 0, .78, "Putz", WE); n.quader(-.98, .98, -.36, .36, .78, .86, "Marmor", unten=True)
    for i, c in enumerate(("gruen", "rot", "gelb", "stroh")): n.netz(korbnetz(), -.66 + i * .44, 0, .86, s=.8); ellipsoid(n, -.66 + i * .44, 0, 1.03, .14, .14, .07, "Farbe", farbe(c, 1.2), 8, 4)
    return n


WE = (.95, .94, .9)


def regal():
    n = Netz(); w = (.7, .55, .45)
    for x in (-.8, .8): n.quader(x - .03, x + .03, -.18, .18, 0, 1.9, "Holz", w)
    for z in (.4, .9, 1.4): n.quader(-.8, .8, -.18, .18, z, z + .04, "Holz", w, unten=True)
    r = np.random.default_rng(3)
    for z in (.44, .94, 1.44):
        for i in range(6): n.netz(topf(), -.65 + i * .26, 0, z, s=r.uniform(.7, 1.1))
    return n


def topf():
    n = Netz(); n.drehkoerper([(.05, 0), (.11, .1), (.1, .2), (.05, .27), (0, .27)], "Farbe", farbe("ton", 1.1), 6); return n


def muehle():
    n = Netz(); n.drehkoerper([(.3, 0), (.3, .3), (.27, .34), (0, .34)], "Bruchstein", (.6, .6, .6), 12); n.drehkoerper([(.25, .35), (.25, .5), (.08, .52), (.06, .46), (0, .46)], "Bruchstein", (.55, .55, .55), 12); roehre(n, [(.2, 0, .44), (.5, 0, .44)], [.025, .025], "Holz", W1, 5); return n


def brunnen():
    """street fountain: marble pillar with spout and basin"""
    n = Netz(); n.quader(-.8, .8, -.55, .55, 0, .12, "Marmor"); n.quader(-.42, .42, .2, .55, .12, 1.75, "Marmor"); n.zug([(-.42, .2), (.42, .2), (.42, .55), (-.42, .55)], [(0, 1.7), (.08, 1.78), (.08, 1.9), (0, 1.9)], "Marmor"); n.quader(-.42, .42, .2, .55, 1.75, 1.9, "Marmor")
    n.flaeche([(-.42, .2, 1.9), (.42, .2, 1.9), (0, .2, 2.12)], "Marmor"); n.flaeche([(.42, .55, 1.9), (-.42, .55, 1.9), (0, .55, 2.12)], "Marmor")
    n.flaeche([(.42, .2, 1.9), (.42, .55, 1.9), (0, .55, 2.12), (0, .2, 2.12)], "Marmor"); n.flaeche([(-.42, .55, 1.9), (-.42, .2, 1.9), (0, .2, 2.12), (0, .55, 2.12)], "Marmor")
    for a in ((-.7, .7, -.5, -.4), (-.7, .7, .1, .2), (-.7, -.6, -.4, .1), (.6, .7, -.4, .1)): n.quader(*a, .12, .62, "Marmor")
    n.flaeche([(-.6, -.4, .54), (.6, -.4, .54), (.6, .1, .54), (-.6, .1, .54)], "Wasser")
    ellipsoid(n, 0, .16, 1.15, .11, .08, .12, "Marmor", W1, 8, 6); roehre(n, [(0, .1, 1.13), (0, -.04, 1.12)], [.03, .025], "Bronze", farbe("bronze", 1.5), 6); roehre(n, [(0, -.04, 1.11), (0, -.1, .9), (0, -.13, .55)], [.012, .014, .016], "Farbe", (.75, .88, .92), 5); return n


def karren():
    n = Netz(); w = (.75, .6, .5)
    n.quader(-.55, .55, -.8, .8, .62, .7, "Holz", w, unten=True)
    for a in ((-.55, -.5, -.8, .8), (.5, .55, -.8, .8), (-.5, .5, .75, .8)): n.quader(*a, .7, 1.05, "Holz", w)
    for s in (-1, 1):
        n.drehkoerper([(.0, -.035), (.45, -.035), (.45, .035), (0, .035)], "Holz", w, 14, kipp=lambda V, nn=False, s=s: np.stack([V[:, 2], V[:, 1], -V[:, 0]], 1) + (0 if nn else np.array([s * .65, 0, .46])))
        roehre(n, [(s * .4, -.8, .66), (s * .35, -2.3, .7)], [.04, .03], "Holz", w, 5)
    for x, y in ((-.25, -.3), (.2, .1), (-.15, .4), (.25, -.5)): n.netz(korbnetz(), x, y, .7, s=1.1)
    return n


# ------------------------------------------------------------------ plants
def karten(n, P, groesse, zelle, rng, kreuz=1, col=(1, 1, 1), stehend=False):
    """leaf cards: random oriented quads with the atlas cell; normals point outward from the crown centre for soft shading"""
    ix, iy = zelle; u0, u1 = ix / 4 + .003, (ix + 1) / 4 - .003; v1, v0 = 1 - iy / 2 - .004, 1 - (iy + 1) / 2 + .004
    P = np.asarray(P, float); c = P.mean(0) - (0, 0, .4)
    for p in P:
        g = groesse * rng.uniform(.75, 1.25)
        for _ in range(kreuz):
            a = rng.uniform(0, 2 * math.pi)
            if stehend: u, v = np.array([math.cos(a), math.sin(a), 0]) * g / 2, np.array([0, 0, g]); q = [p - u, p + u, p + u + v, p - u + v]; N = np.array([0, 0, 1.])
            else:
                e = rng.normal(size=3); e /= np.linalg.norm(e); u = np.cross(e, rng.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(e, u)
                q = [p - (u + v) * g / 2, p + (u - v) * g / 2, p + (u + v) * g / 2, p - (u - v) * g / 2]; N = p - c; N = N / (np.linalg.norm(N) + 1e-6)
            k = rng.uniform(.75, 1.08)
            n.roh("Laub", q, np.tile(N, (4, 1)), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], np.array(col) * k, [(0, 1, 2), (0, 2, 3)])


def baum(art, seed):
    r = np.random.default_rng(seed); n = Netz(); rinde = dict(platane=(.75, .72, .62), olive=(.5, .47, .42), feige=(.6, .58, .54), pappel=(.62, .6, .52), mandel=(.42, .36, .32), zypresse=(.45, .36, .3), weide=(.5, .44, .36))[art]
    H, st, kr, zelle, g, nk = dict(platane=(12, 4.2, (4.6, 4.6, 3.8), (0, 0), 2.3, 46), olive=(5, 1.5, (2.2, 2.2, 1.6), (1, 0), 1.35, 36), feige=(4.4, 1.0, (2.3, 2.3, 1.5), (0, 0), 1.4, 28), pappel=(14, 2.0, (1.4, 1.4, 5.8), (2, 0), 1.6, 40), mandel=(5, 1.6, (2, 2, 1.5), (3, 0), 1.2, 28), zypresse=(11, .8, (.95, .95, 5.0), (2, 0), 1.25, 40), weide=(7, 2.0, (2.9, 2.9, 2.4), (1, 0), 1.8, 40))[art]
    d = H * .033 + .05
    top = np.array([r.normal(0, .25), r.normal(0, .25), st + kr[2] * .5])
    roehre(n, [(0, 0, -.4), (0, 0, st * .3), (top[0] * .6, top[1] * .6, st), top], [d * 1.5, d, d * .85, d * .35], "Holz", rinde, 7)
    mitte = np.array([0, 0, st + kr[2] * .85])
    for i in range(5 if art not in ("zypresse", "pappel") else 0):
        a = i * 2 * math.pi / 5 + r.uniform(-.4, .4); e = mitte + np.array([math.cos(a) * kr[0] * .72, math.sin(a) * kr[1] * .72, r.uniform(-.1, .5) * kr[2]])
        s = np.array([top[0] * .6, top[1] * .6, st * r.uniform(.85, 1.0)]); roehre(n, [s, (s + e) / 2 + (0, 0, .25), e], [d * .5, d * .35, d * .12], "Holz", rinde, 5, False)
    P = []
    while len(P) < nk:
        v = r.normal(size=3); v /= np.linalg.norm(v); v *= r.uniform(.55, 1) ** .5
        if art == "pappel" or art == "zypresse": v[:2] *= np.clip(1.15 - .55 * (v[2] + 1) / 1.6, .25, 1)
        P.append(mitte + v * np.array(kr))
    karten(n, P, g, zelle, r); return n


def busch(seed, zelle=(2, 1), g=.9, k=7, breit=.5):
    r = np.random.default_rng(seed); n = Netz(); karten(n, [(r.normal(0, breit), r.normal(0, breit), r.uniform(.2, .75)) for _ in range(k)], g, zelle, r); return n


def halme(seed, zelle=(0, 1), g=.55, k=3, breit=.22):
    r = np.random.default_rng(seed); n = Netz(); karten(n, [(r.normal(0, breit), r.normal(0, breit), -.04) for _ in range(k)], g, zelle, r, stehend=True); return n


def weinlaube():
    n = Netz(); r = np.random.default_rng(9); w = (.7, .55, .45)
    for x in (-1.4, 1.4):
        for y in (-1, 1): roehre(n, [(x, y, 0), (x, y, 2.3)], [.05, .045], "Holz", w, 5)
    for y in (-1, 0, 1): roehre(n, [(-1.7, y, 2.3), (1.7, y, 2.3)], [.035, .035], "Holz", w, 5)
    roehre(n, [(-1.3, -.9, 0), (-1.25, -.8, 1.2), (-1.2, -.7, 2.35)], [.05, .035, .025], "Holz", (.45, .38, .32), 5)
    karten(n, [(r.uniform(-1.6, 1.6), r.uniform(-1.1, 1.1), 2.35 + r.uniform(-.1, .2)) for _ in range(20)], 1.0, (3, 0), r); return n
