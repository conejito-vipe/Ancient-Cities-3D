"""Machu Picchu, stage F: building kit. Real wall thickness, trapezoidal doors, windows and niches, stones as geometry, thatch on timber, household goods.
Everything is collected as plain triangles per material (class Netz); build_stufe_f.py turns it into scene objects."""
import math
import random

import numpy as np
import bpy  # noqa: F401  (makes mathutils available)
from mathutils import Vector as Vec
from mathutils.geometry import tessellate_polygon
from shapely.geometry import MultiPoint, Polygon, box as sbox
from shapely.ops import unary_union, voronoi_diagram

T5 = math.tan(math.radians(4.0))                               # inward lean of outer wall faces (data file)


class Netz:
    def __init__(s): s.m = {}

    def add(s, mat, V, T):
        v, t = s.m.setdefault(mat, ([], [])); o = sum(len(a) for a in v); v.append(np.asarray(V, float).reshape(-1, 3)); t.append(np.asarray(T, int).reshape(-1, 3) + o)

    def quad(s, mat, a, b, c, d): s.add(mat, [a, b, c, d], [(0, 1, 2), (0, 2, 3)])

    def arrays(s): return {k: (np.concatenate(v), np.concatenate(t)) for k, (v, t) in s.m.items() if v}

    def plus(s, o, f=lambda V: V):
        for k, (V, T) in o.arrays().items(): s.add(k, f(V), T)
        return s


def teile(g):
    if g.is_empty: return []
    return [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon" and p.area > 1e-4]


def ringe(p): return [np.array(r.coords)[:-1] for r in [p.exterior, *p.interiors]]


def flaeche(N, mat, poly, abb, d, relief=None, hoch=.03, fuge=.02):
    """polygon in wall coordinates (s, z) -> triangles at depth d; abb(s, z, d) gives the point in the room. relief = list of stones"""
    if relief is not None:
        for st in relief:
            for q in teile(st.intersection(poly)):
                q = q.simplify(.004); inn = q.buffer(-fuge, join_style=2).buffer(-fuge * .4, join_style=2).buffer(fuge * .4, join_style=1, quad_segs=1)
                ks = teile(inn)
                if q.area < .015 or len(ks) != 1 or ks[0].interiors: flaeche(N, mat, q, abb, d); continue
                k = ks[0]; h = hoch * (1 + .35 * math.sin(q.centroid.x * 13.7 + q.centroid.y * 7.3)); A = ringe(q); B = ringe(k)[0]
                _tess(N, mat + "_FUGE", [A[0], B[::-1]], [d] * len(A[0]) + [d + h] * len(B), abb); _tess(N, mat, [B], [d + h] * len(B), abb)
        return
    for q in teile(poly): R = ringe(q); _tess(N, mat, R, [d] * sum(len(r) for r in R), abb)


def _tess(N, mat, R, D, abb):
    P = np.concatenate(R); t = np.array(tessellate_polygon([[Vec((*p, 0)) for p in r] for r in R]))
    if not len(t): return
    V = np.array([abb(p[0], p[1], dd) for p, dd in zip(P, D)]); a, b, c = V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]; n = np.cross(b - a, c - a); ok = np.linalg.norm(n, axis=1) > 1e-7; t, n = t[ok], n[ok]
    if not len(t): return
    m = P[t].mean(1); o = np.array([np.subtract(abb(p[0], p[1], .1), abb(p[0], p[1], 0)) for p in m]); flip = (n * o).sum(1) < 0; t[flip] = t[flip][:, ::-1]; N.add(mat, V, t)


def trapez(s, z, w, h, eng=.86): return Polygon([(s - w / 2, z), (s + w / 2, z), (s + w / 2 * eng, z + h), (s - w / 2 * eng, z + h)])


def leibung(N, mat, tr, abb, d0, d1, boden=None):
    """reveal of an opening between two depths; normals look into the opening"""
    P = ringe(tr)[0]; c = P.mean(0)
    for i, (p, q) in enumerate(zip(P, np.roll(P, -1, 0))):
        V = [abb(*p, d0), abb(*q, d0), abb(*q, d1), abb(*p, d1)]; n = np.cross(np.subtract(V[1], V[0]), np.subtract(V[2], V[0])); m = np.subtract(abb(*c, d0), V[0]); V = V if n @ m > 0 else V[::-1]; N.quad(boden if boden and abs(p[1] - q[1]) < 1e-6 and p[1] < c[1] else mat, *V)


# ---------------------------------------------------------------- stone patterns
def quader(x0, x1, lagen, breite, seed):
    """courses: list of heights from the bottom; stones of about `breite` metres"""
    r = random.Random(seed); out = []; z = lagen[0]
    for h in lagen[1]:
        x = x0 - r.uniform(0, breite)
        while x < x1: w = breite * r.uniform(.65, 1.45) * (1 + .5 * (h > .8)); j = [r.uniform(-.02, .02) for _ in range(4)]; out.append((x, x + w, z, z + h)); x += w
        z += h
    return [sbox(a, c, b, d) for a, b, c, d in out]


def polygonal(x0, x1, z0, z1, gr, seed, flach=1.35):
    r = random.Random(seed); P = []; nz = max(int((z1 - z0) / gr * flach), 2); nx = max(int((x1 - x0) / gr), 2)
    for j in range(-1, nz + 1):
        for i in range(-1, nx + 1): P.append(((i + .5 + .5 * (j % 2) + r.uniform(-.3, .3)) * (x1 - x0) / nx, ((j + .5 + r.uniform(-.28, .28)) * (z1 - z0) / nz) * flach))
    return [Polygon([(x + x0, y / flach + z0) for x, y in g.exterior.coords]) for g in voronoi_diagram(MultiPoint(P)).geoms]


# ---------------------------------------------------------------- building on a rectangle
class Haus:
    """walls 0 front (+v), 1 back, 2 right (+u), 3 left. Openings: (wall, s, z, w, h, 'tuer' | 'fenster' | 'nische'). z = 0 is the floor"""

    def __init__(s, cx, cy, L, B, az, z, h, foot, th=.72, first=0.0, offen=False, lean=T5):
        s.cx, s.cy, s.L, s.B, s.z, s.h, s.foot, s.th, s.first, s.offen, s.lean = cx, cy, L, B, z, h, foot, th, first, offen, lean; a = math.radians(az); s.az = az; s.eu, s.ev = np.array([math.cos(a), -math.sin(a)]), np.array([math.sin(a), math.cos(a)]); s.o = []; s.N = Netz(); s.D = Netz()

    def welt(s, u, v, z): p = u * s.eu + v * s.ev; return np.array([s.cx + p[0], s.cy + p[1], s.z + z])

    def abb(s, w):
        """map of wall w: outer face d >= 0 leans, inner side d = -th is vertical"""
        def f(q, z, d):
            H = s.B / 2 if w < 2 else s.L / 2; k = min(1.0, max(0.0, -d / s.th)); out = H + (d if d > 0 else 0) - max(z, 0) * s.lean * (1 - k) - k * s.th - max(-d - s.th, 0)
            return s.welt(q, out, z) if w == 0 else s.welt(-q, -out, z) if w == 1 else s.welt(out, -q, z) if w == 2 else s.welt(-out, q, z)
        return f

    def aussen(s, w):
        half = s.L / 2 if w < 2 else s.B / 2; t = half - s.h * s.lean; P = [(-half, -s.foot), (half, -s.foot), (half, 0), (t, s.h)]
        if w > 1 and s.first: P.append((0, s.h + s.first))
        return Polygon(P + [(-t, s.h), (-half, 0)])

    def innenhoehe(s):
        t = s.B / 2 - s.h * s.lean; return s.h + s.first * (1 - (s.B / 2 - s.th) / t) if s.first else s.h

    def innen(s, w):
        half = (s.L if w < 2 else s.B) / 2 - s.th; zi = s.innenhoehe()
        if s.offen and w > 1:                                    # side wall runs to its free end at the open front, under the slope of the roof
            e, b = s.B / 2, s.B / 2 - s.h * s.lean; k = 1 if w == 3 else -1; P = [(-half, 0), (e, 0), (b, s.h)] + ([(0, s.h + s.first)] if s.first else []) + [(-half, zi)]; return Polygon([(k * x, z) for x, z in P])
        P = [(-half, 0), (half, 0), (half, zi)]
        if w > 1 and s.first: P.append((0, s.h + s.first))
        return Polygon(P + [(-half, zi)])

    def mauern(s, mat, innen, muster=None, muster_innen=None, baender=None, sockel=None, sturz=None, rahmen=None, hoch=.03, fuge=.02, nischen_mat=None):
        """baender = [(z0, z1, material)] for painted plaster on the outer face"""
        for w in range(4):
            if w == 0 and s.offen: continue
            f = s.abb(w); O = [(trapez(q, z, b, h), k) for ww, q, z, b, h, k in s.o if ww == w]; durch = [t for t, k in O if k != "nische"]; alle = [t for t, _ in O]; A = s.aussen(w); I = s.innen(w)
            if durch: A = A.difference(unary_union(durch))
            if alle: I = I.difference(unary_union(alle))
            if baender:
                rest = A
                for z0, z1, m in baender: b = sbox(-99, z0, 99, z1); flaeche(s.N, m, A.intersection(b), f, 0); rest = rest.difference(b)
                flaeche(s.N, sockel or mat, rest, f, 0)
            else: flaeche(s.N, mat, A, f, 0, muster(w) if muster else None, hoch, fuge)
            flaeche(s.N, innen, I, lambda a, b, d, f=f: f(a, b, -s.th - d) if d > 0 else f(a, b, -s.th), 0) if not muster_innen else _innen_relief(s, w, I, innen, muster_innen(w), hoch, fuge)
            for t, k in O:
                if k == "nische":
                    g = lambda a, b, d, f=f: f(a, b, -s.th) + (f(a, b, 0) - f(a, b, -s.th)) / np.linalg.norm(f(a, b, 0) - f(a, b, -s.th)) * d
                    nm = "NISCHE_GRANIT" if (nischen_mat or innen).startswith(("GRANIT", "MAT_")) else "NISCHE_PUTZ"; leibung(s.N, nm, t, g, 0, .30); flaeche(s.N, nm, t, lambda a, b, d, g=g: g(a, b, .30 - d), 0)
                else:
                    leibung(s.N, mat, t, f, 0, -s.th, boden="STEINPLATTE")
                    x0, z0, x1, z1 = t.bounds
                    if sturz: flaeche(s.N, sturz, sbox(x0 - .18, z1, x1 + .18, z1 + .28), lambda a, b, d, f=f: f(a, b, d), .018); [s.N.quad(sturz, f(a, z, 0), f(b, z, 0), f(b, z, .018), f(a, z, .018)) for a, b, z in ((x0 - .18, x1 + .18, z1), (x1 + .18, x0 - .18, z1 + .28))]
                    if rahmen and k == "tuer": flaeche(s.N, rahmen, unary_union([t.buffer(.11, join_style=2).intersection(sbox(-99, 0, 99, 99)).difference(t)]), f, .008 if not sturz else .022)
        # wall tops
        zi = s.innenhoehe(); a, b = s.L / 2 - s.h * s.lean, s.B / 2 - s.h * s.lean; ai, bi = s.L / 2 - s.th, s.B / 2 - s.th; W = s.welt
        for sg in ((-1,) if s.offen else (1, -1)): q = [W(-a, sg * b, s.h), W(a, sg * b, s.h), W(ai, sg * bi, zi), W(-ai, sg * bi, zi)]; s.N.quad(mat, *(q if sg < 0 else q[::-1]))
        for sg in (1, -1):
            if s.first: P = [(-b, s.h), (0, s.h + s.first), (b, s.h)]; Q = [(-bi, zi), (0, s.h + s.first), (b, s.h) if s.offen else (bi, zi)]
            else: P = [(-b, s.h), (b, s.h)]; Q = [(-bi, s.h), (b if s.offen else bi, s.h)]
            for i in range(len(P) - 1): q = [W(sg * a, *P[i]), W(sg * a, *P[i + 1]), W(sg * ai, *Q[i + 1]), W(sg * ai, *Q[i])]; s.N.quad(mat, *(q if sg > 0 else q[::-1]))
            if s.offen:                                          # free ends of the side walls
                e = s.B / 2; q = [W(sg * s.L / 2, e, 0), W(sg * a, b, s.h), W(sg * ai, b, s.h), W(sg * ai, e, 0)]; s.N.quad(mat, *(q if sg < 0 else q[::-1])); q = [W(sg * s.L / 2, e, -s.foot), W(sg * s.L / 2, e, 0), W(sg * ai, e, 0), W(sg * ai, e, -s.foot)]; s.N.quad(mat, *(q if sg < 0 else q[::-1]))
        v0, v1 = -bi, (s.B / 2 if s.offen else bi); s.N.quad("ERDE", W(-ai, v0, .012), W(ai, v0, .012), W(ai, v1, .012), W(-ai, v1, .012))
        if s.offen: s.N.quad("STEINPLATTE", W(-ai, v1, -s.foot), W(ai, v1, -s.foot), W(ai, v1, .012), W(-ai, v1, .012))

    # ------------------------------------------------------------ thatch roof on poles
    def dach(s, seed, ueber=.45, dick=.34):
        r = random.Random(seed); b = s.B / 2 - s.h * s.lean; tan = s.first / b; c = 1 / math.sqrt(1 + tan * tan); n_ = lambda sg: np.array([sg * tan * c, c]); D, W = s.D, s.welt; hl = s.L / 2 + .32; nu = max(int(hl * 2 / .55), 6); us = np.linspace(-hl, hl, nu + 1); lag = 6; vmax = b + ueber
        for sg in (1, -1):
            jit = [r.uniform(-.06, .06) for _ in us]; prof = []                                # layered courses of ichu, thicker to the eaves
            for k in range(lag): prof += [(k / lag, dick * (.80 + .10 * math.sin(k * 2.1))), ((k + .97) / lag, dick * (1.02 + .06 * math.sin(k * 1.7)))]
            prof.append((1.0, dick * .62)); G = []
            for i, u in enumerate(us):
                row = []
                for t, d in prof: v = t * (vmax + (jit[i] if t > .9 else 0)); p = np.array([sg * v, s.h + s.first - v * tan]) + n_(sg) * (d + r.uniform(-.012, .012)); row.append(W(u, p[0], p[1]))
                v = vmax + jit[i] - .02; row.append(W(u, sg * v, s.h + s.first - v * tan + .02)); G.append(row)
            m = len(G[0]); V = np.array(G).reshape(-1, 3); T = []
            for i in range(nu):
                for j in range(m - 1): a, bb, cc, d = i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1; T += [(a, bb, cc), (a, cc, d)] if sg < 0 else [(a, cc, bb), (a, d, cc)]
            D.add("STROH", V, T); z = lambda v: s.h + s.first - v * tan + .015; q = [W(-hl, 0, z(0)), W(hl, 0, z(0)), W(hl, sg * vmax, z(vmax)), W(-hl, sg * vmax, z(vmax))]; D.quad("STROH_INNEN", *(q[::-1] if sg > 0 else q))
            for e, i in ((-1, 0), (1, nu)):                      # gable edge of the thatch
                R = V[i * m:(i + 1) * m]; o = W(e * hl, 0, z(0)); P = np.vstack([[o], R]); T = [(0, j, j + 1) if sg * e < 0 else (0, j + 1, j) for j in range(1, m)]; D.add("STROH", P, T)
        first = s.h + s.first + dick * .95; pts = [W(u, 0, first + r.uniform(-.015, .015)) for u in np.linspace(-hl - .05, hl + .05, max(nu // 2, 4))]; rohr(D, "STROH", pts, .19, 7)
        for u in np.arange(-hl + .5, hl - .3, 1.25): rohr(D, "SEIL", [W(u, -.42, first - .42 * tan * .75 + .06), W(u, -.16, first + .14), W(u, .16, first + .14), W(u, .42, first - .42 * tan * .75 + .06)], .022, 4)
        z = lambda v, d: s.h + s.first - v * tan - d
        rohr(D, "HOLZ", [W(-hl + .1, 0, z(0, .10)), W(hl - .1, 0, z(0, .10))], .075, 6)
        for sg in (1, -1):
            for t in (.36, .72): v = t * b; rohr(D, "HOLZ", [W(-hl + .1, sg * v, z(v, .15)), W(hl - .1, sg * v, z(v, .15))], .055, 5)
            for u in np.arange(-s.L / 2 + s.th + .35, s.L / 2 - s.th, .95): rohr(D, "HOLZ", [W(u, 0, z(0, .04)), W(u, sg * (vmax - .08), z(vmax - .08, .04))], .04, 5)
            for e in (1, -1):                                    # stone pegs on the gable, to which the roof was tied
                for t in (.30, .66): v = t * b; h = z(v, .38); x = s.L / 2 - h * s.lean; rohr(s.N, "GRANIT_HELL", [W(e * (x - .05), sg * v, h), W(e * (x + .30), sg * v, h + .02)], .065, 7)

    def fussabdruck(s, grow=0.0): return Polygon([tuple(s.welt(u, v, 0)[:2]) for u, v in ((-s.L / 2 - grow, -s.B / 2 - grow), (s.L / 2 + grow, -s.B / 2 - grow), (s.L / 2 + grow, s.B / 2 + grow), (-s.L / 2 - grow, s.B / 2 + grow))])


def _innen_relief(s, w, I, mat, M, hoch, fuge):
    f = s.abb(w); g = lambda a, b, d: f(a, b, -s.th) - (f(a, b, 0) - f(a, b, -s.th)) / np.linalg.norm(f(a, b, 0) - f(a, b, -s.th)) * d; flaeche(s.N, mat, I, g, 0, M, hoch * .7, fuge)


def rohr(N, mat, pts, r, n=6, zu=True):
    P = np.array(pts, float); r = np.broadcast_to(r, len(P)); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; V = []
    for p, d, q in zip(P, t, r):
        a = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(d, a); V += [p + (a * math.cos(k) + b * math.sin(k)) * q for k in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    T = []
    for j in range(len(P) - 1):
        for i in range(n): a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i; T += [(a, b, c), (a, c, d)]
    if zu: k = (len(P) - 1) * n; T += [(0, i + 1, i) for i in range(1, n - 1)] + [(k, k + i, k + i + 1) for i in range(1, n - 1)]
    N.add(mat, V, T)


def dreh(N, mat, prof, n=16, at=(0, 0, 0), farbe=None, ob=1.0):
    """turned shape; farbe(i) = material of ring i"""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    for j, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])):
        A = np.stack([r0 * np.cos(a), r0 * np.sin(a) * ob, np.full(n, z0)], 1) + at; B = np.stack([r1 * np.cos(a), r1 * np.sin(a) * ob, np.full(n, z1)], 1) + at; T = [t for i in range(n) for t in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))]; N.add(farbe(j) if farbe else mat, np.vstack([A, B]), T)


def quaderstein(N, mat, x0, y0, z0, x1, y1, z1, rund=.0):
    P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; g = [(x0 + rund, y0 + rund), (x1 - rund, y0 + rund), (x1 - rund, y1 - rund), (x0 + rund, y1 - rund)]
    for i in range(4): j = (i + 1) % 4; N.quad(mat, (*P[i], z0), (*P[j], z0), (*P[j], z1 - rund), (*P[i], z1 - rund)); rund and N.quad(mat, (*P[i], z1 - rund), (*P[j], z1 - rund), (*g[j], z1), (*g[i], z1))
    N.quad(mat, *[(*p, z1) for p in g])


# ---------------------------------------------------------------- household goods; origin on the floor, back towards -v. name: (Netz, half width, half depth)
def hausrat():
    H = {}; rn = random.Random(3)
    def neu(n, a, b): N = Netz(); H[n] = (N, a, b); return N
    U = np.array([(.02, 0), (.10, .05), (.24, .15), (.36, .29), (.385, .40), (.34, .52), (.22, .61), (.11, .66), (.09, .74), (.095, .86), (.14, .95), (.20, 1.0), (.17, .985), (.08, .87)]); col = ["TON", "TON", "TON", "CREME", "SCHWARZ", "CREME", "ROT", "TON", "TON", "TON", "TON", "TON", "SCHWARZ"]
    for n, h in (("urpu_gross", .95), ("urpu", .58)):            # pointed-base jar set in a ring of clay (Met 1978.412.68: shape and decoration)
        N = neu(n, .40 * h + .05, .40 * h + .05); dreh(N, "TON", U * h, 20, (0, 0, .03), lambda j: col[j]); dreh(N, "ERDE", [(.30 * h, 0), (.24 * h, .10 * h), (.13 * h, .11 * h)], 12)
        for sg in (1, -1): rohr(N, "TON", [(sg * h * (.37 + .06 * math.cos(k)), 0, h * (.36 + .07 * math.sin(k)) + .03) for k in np.linspace(-1.2, 1.2, 6)], .018 * h, 5)
        for k in range(8): a = k * math.pi / 4; rohr(N, "SCHWARZ", [(math.cos(a) * .389 * h, math.sin(a) * .389 * h, .335 * h + .03), (math.cos(a + .2) * .386 * h, math.sin(a + .2) * .386 * h, .40 * h + .03), (math.cos(a) * .362 * h, math.sin(a) * .362 * h, .48 * h + .03)], .007, 3, False)
    N = neu("herd", .42, .36)                                    # clay stove with cooking pot, fire hole to the front
    P = [(.34, 0), (.36, .10), (.32, .24), (.20, .30), (.13, .30), (.13, .22)]; dreh(N, "LEHM", P, 16, ob=.85); quaderstein(N, "GLUT", -.10, .24, .0, .10, .315, .13); dreh(N, "TON_DUNKEL", [(.06, .22), (.17, .30), (.20, .40), (.15, .50), (.11, .53), (.15, .58), (.13, .58), (.09, .52)], 16); dreh(N, "ASCHE", [(.0, .012), (.30, .010)], 12, (0, .40, 0), ob=.5)
    for k in range(4): rohr(N, "HOLZ", [(-.12 + .07 * k, .30, .04), (-.16 + .1 * k, .62, .03)], .018, 5)
    N = neu("reibstein", .42, .30); quaderstein(N, "GRANIT_HELL", -.36, -.24, 0, .36, .24, .13, .03); rohr(N, "GRANIT_HELL", [(-.20, -.02, .20), (.0, .0, .215), (.20, .02, .20)], [.055, .075, .055], 9); dreh(N, "MAIS", [(.10, .13), (.05, .165), (.0, .175)], 9, (.24, -.1, 0))
    N = neu("lager", 1.0, .52); quaderstein(N, "MATTE", -.98, -.50, 0, .98, .50, .05, .01)   # sleeping place: reed mat, hide, folded blankets
    for x0, x1, z, m in ((-.90, .88, .05, "FELL"), (-.20, .86, .10, "WOLLE_ROT")): quaderstein(N, m, x0, -.43, z, x1, .42, z + .05, .02)
    for i, (x, m) in enumerate(((.02, "SCHWARZ"), (.22, "OCKER"), (.42, "CREME"), (.60, "SCHWARZ"))): quaderstein(N, m, x, -.432, .10, x + .06, .422, .152)
    dreh(N, "WOLLE_BRAUN", [(.0, .24), (.10, .23), (.16, .17), (.17, .11), (.13, .05)], 12, (-.68, 0, 0), ob=2.0)
    N = neu("decken", .34, .26); z = 0
    for m, h in (("WOLLE_BRAUN", .09), ("WOLLE_ROT", .08), ("CREME", .07), ("OCKER", .07), ("WOLLE_BRAUN", .06)): e = rn.uniform(-.02, .02); quaderstein(N, m, -.32 + e, -.24, z, .32 + e, .24, z + h, .025); z += h
    N = neu("korb", .26, .26); dreh(N, "KORB", [(.17, 0), (.22, .10), (.25, .22), (.24, .30), (.225, .30), (.20, .22)], 16); dreh(N, "MAIS", [(.215, .235), (.13, .29), (.0, .31)], 12)
    N = neu("saecke", .55, .30)
    for x, y, h, m in ((-.30, 0, .62, "WOLLE_BRAUN"), (.06, -.04, .70, "CREME"), (.34, .06, .52, "WOLLE_BRAUN")): dreh(N, m, [(.13, 0), (.20, .08 * h), (.21, .45 * h), (.15, .80 * h), (.05, .88 * h), (.09, h), (.0, h * .97)], 11, (x, y, 0), ob=.85); dreh(N, "SCHWARZ", [(.205, .33 * h), (.213, .35 * h), (.215, .40 * h)], 11, (x, y, 0), ob=.86)
    N = neu("kero", .16, .10)
    for x in (-.08, .08): dreh(N, "HOLZ", [(.045, 0), (.047, .06), (.055, .12), (.068, .17), (.060, .17), (.045, .05)], 12, (x, 0, 0), lambda j: "ROT" if j == 2 else "HOLZ")
    N = neu("krug", .14, .14); dreh(N, "TON", U * .30, 14, (0, 0, 0), lambda j: col[j])
    N = neu("teller", .16, .16)
    for z in (0, .03): dreh(N, "TON", [(.05, z), (.13, z + .025), (.135, z + .04), (.12, z + .032), (.0, z + .012)], 16)
    N = neu("hocker", .24, .18)                                  # tiyana, low wooden seat
    for i, u in enumerate(np.linspace(-.22, .22, 9)[:-1]): v = u + .055; z = lambda q: .19 + 1.1 * q * q; N.quad("HOLZ", (u, -.15, z(u)), (v, -.15, z(v)), (v, .15, z(v)), (u, .15, z(u))); [N.quad("HOLZ", (u, sg * .15, z(u) - .05), (v, sg * .15, z(v) - .05), (v, sg * .15, z(v)), (u, sg * .15, z(u))) for sg in (1, -1)]
    for sg in (1, -1): quaderstein(N, "HOLZ", sg * .15 - .03, -.13, 0, sg * .15 + .03, .13, .20)
    N = neu("teppich", .75, .50); n = 10
    for i in range(n): x = -.75 + 1.5 * i / n; m = ["WOLLE_ROT", "OCKER", "WOLLE_ROT", "SCHWARZ", "CREME"][i % 5]; quaderstein(N, m, x, -.5, 0, x + 1.5 / n, .5, .02)
    N = neu("feuerholz", .45, .22)
    for j in range(4):
        for i in range(5 - j): rohr(N, "HOLZ", [(-.42 + rn.uniform(-.03, .03), -.16 + .08 * i + .04 * j, .04 + .07 * j), (.42 + rn.uniform(-.03, .03), -.16 + .08 * i + .04 * j, .04 + .07 * j)], .036, 6)
    return H
