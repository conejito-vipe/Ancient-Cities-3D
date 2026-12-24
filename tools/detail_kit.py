"""Building parts for the detail standard (tools/DETAIL_STANDARD.md), usable by every city's Blender script.
DE: Bauteile für den Detailstandard: Wände mit Öffnungen, Säulen, Gebälke, Dächer, Häuser, Bäume.

Coordinates: metres, x east, y north, z up. Mesh() collects quads per material; place() copies a mesh into another one.
Materials are names "E_<kind>_<variant>": <kind> selects the browser texture, the colour comes from the material.
"""
import math
import numpy as np


class Mesh:
    def __init__(s): s.v, s.q, s.m, s.sm, s.n = [], [], [], [], 0; s.h, s.hint = [], None      # hint: point the faces look at (interiors)

    def add(s, v, q, mat, smooth=False):
        v = np.asarray(v, float).reshape(-1, 3); q = np.asarray(q, int).reshape(-1, 4)
        s.v.append(v); s.q.append(q + s.n); s.n += len(v); s.m.append([mat] * len(q)); s.sm.append([smooth] * len(q)); s.h.append(s.hint)

    def grid(s, P, mat, smooth=False, cu=False, cv=False):
        P = np.asarray(P, float); a, b = P.shape[:2]
        I, J = np.meshgrid(np.arange(a if cu else a - 1), np.arange(b if cv else b - 1), indexing="ij"); I, J = I.ravel(), J.ravel(); i2, j2 = (I + 1) % a, (J + 1) % b
        s.add(P.reshape(-1, 3), np.stack([I * b + J, i2 * b + J, i2 * b + j2, I * b + j2], 1), mat, smooth)

    def quad(s, a, b, c, d, mat): s.add([a, b, c, d], [[0, 1, 2, 3]], mat)

    def box(s, x0, x1, y0, y1, z0, z1, mat, bottom=False):
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        f = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)] + ([(3, 2, 1, 0)] if bottom else [])
        s.add(v, f, mat)

    def lathe(s, c, rz, mat, n=12, a0=0.0, a1=2 * math.pi, smooth=True, sx=1.0, sy=1.0):
        full = abs(a1 - a0 - 2 * math.pi) < 1e-6; an = np.linspace(a0, a1, n + (0 if full else 1), endpoint=not full)
        s.grid([[(c[0] + sx * r * math.cos(a), c[1] + sy * r * math.sin(a), c[2] + z) for r, z in rz] for a in an], mat, smooth, cu=full)

    def beam(s, p, q, w, h, mat):
        """box beam from p to q (top centre line), width w, height h"""
        p, q = np.array(p, float), np.array(q, float); d = q - p; d /= np.linalg.norm(d); r = np.array((d[1], -d[0], 0.0)); r /= (np.linalg.norm(r) or 1); u = np.array((0, 0, 1.0))
        
        if abs(d[2]) > .8: r = np.array((1.0, 0, 0)); f = np.cross(d, r); f /= np.linalg.norm(f); ring = lambda c: [c - r * w / 2 - f * h / 2, c + r * w / 2 - f * h / 2, c + r * w / 2 + f * h / 2, c - r * w / 2 + f * h / 2]
        else: ring = lambda c: [c - r * w / 2 - u * h, c + r * w / 2 - u * h, c + r * w / 2, c - r * w / 2]
        a, b = ring(p), ring(q); s.grid([a, b], mat, cv=True); s.quad(a[3], a[2], a[1], a[0], mat); s.quad(b[0], b[1], b[2], b[3], mat)

    def place(s, o, x=0, y=0, z=0, rot=0.0, sc=1.0):
        c, sn = math.cos(rot), math.sin(rot)
        for v, q, m, sm, hp in zip(o.v, o.q, o.m, o.sm, o.h):
            s.h.append(None if hp is None else ((hp[0] * c - hp[1] * sn) * sc + x, (hp[0] * sn + hp[1] * c) * sc + y, hp[2] * sc + z))
            w = np.c_[(v[:, 0] * c - v[:, 1] * sn) * sc + x, (v[:, 0] * sn + v[:, 1] * c) * sc + y, v[:, 2] * sc + z]
            s.v.append(w); s.q.append(q - q.min() + s.n + 0 if False else q - o_start(o, q, v) + s.n); s.n += len(w); s.m.append(m); s.sm.append(sm)

    def faces(s): return sum(len(q) for q in s.q)


def o_start(o, q, v):
    k = 0
    for vv in o.v:
        if vv is v: return k
        k += len(vv)
    return 0


def mould(mb, path, prof, mat, closed=True, cap=True):
    """Sweep a profile [(outwards, z), ...] along a plan path with mitred corners; outwards = right of the walking direction."""
    P = np.asarray(path, float); n = len(P); rows = []
    for i in range(n):
        a = P[i] - P[i - 1] if (closed or i > 0) else P[1] - P[0]; b = P[(i + 1) % n] - P[i] if (closed or i < n - 1) else P[-1] - P[-2]
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); na, nb = np.array((a[1], -a[0])), np.array((b[1], -b[0])); m = na + nb; m /= max(1e-6, m @ m) / 2 if False else 1
        m = (na + nb) / max(0.3, 1 + na @ nb); rows.append([(P[i][0] + m[0] * o, P[i][1] + m[1] * o, z) for o, z in prof])
    mb.grid(rows, mat, cu=closed)


def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]      # counter-clockwise: outwards = right side


def entab_profile(z, h, proj=None, base=0.0, back=None):
    """architrave (two fasciae), frieze, cornice; optional back offset closes the beam"""
    a, f = .34 * h, .26 * h; c = h - a - f; proj = proj or .55 * h
    p = [(base, z), (base, z + a * .5), (base + .04 * h, z + a * .52), (base + .04 * h, z + a * .9), (base + .09 * h, z + a), (base + .01 * h, z + a + .01), (base + .01 * h, z + a + f), (base + .10 * h, z + a + f + c * .22), (base + .10 * h, z + a + f + c * .42), (base + proj, z + a + f + c * .5), (base + proj, z + a + f + c * .78), (base + proj * 1.12, z + h)]
    if back is not None: p += [(back, z + h), (back, z), (base, z)]
    return p


def steps_profile(z0, z1, tread=.34, inner=None):
    n = max(1, round((z1 - z0) / .19)); h = (z1 - z0) / n; p = []
    for i in range(n): p += [((n - i) * tread, z0 + i * h), ((n - i) * tread, z0 + (i + 1) * h)]
    return p + [(0 if inner is None else inner, z1)]


def podium_profile(z0, z1):
    h = z1 - z0
    return [(.45, z0 - 1.0), (.45, z0 + .12 * h), (.30, z0 + .17 * h), (.10, z0 + .20 * h), (.10, z0 + .84 * h), (.22, z0 + .87 * h), (.38, z0 + .92 * h), (.38, z1), (-.8, z1)]


def wall(mb, p, q, z0, z1, t, op, mat, frame=None, back=True, reveal=None, ends=True):
    """Wall from p to q (plan), outer face on the right-hand side, thickness t inwards.
    op: openings (u0, u1, za, zb, kind); kind "r" rectangular, "a" arched (zb = crown), "b" blind (dark panel), "w" window with frame"""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; nr = np.array((d[1], -d[0]))
    W = lambda u, o, z: (p[0] + d[0] * u + nr[0] * o, p[1] + d[1] * u + nr[1] * o, z)
    op = sorted(op); cuts = sorted({0.0, L} | {round(float(c), 4) for o in op for c in o[:2]})
    for o_, fl in ((0.0, 1),) + (((-t, -1),) if back else ()):
        def face(u0, u1, a, b):
            if u1 - u0 > 1e-4 and b - a > 1e-4: f = [W(u0, o_, a), W(u1, o_, a), W(u1, o_, b), W(u0, o_, b)]; mb.quad(*(f if fl > 0 else f[::-1]), mat)
        for u0, u1 in zip(cuts[:-1], cuts[1:]):
            here = sorted((o for o in op if o[0] < (u0 + u1) / 2 < o[1]), key=lambda o: o[2]); z = z0
            for o in here:
                face(u0, u1, z, o[2]); z = o[3]
                if o[4] == "a":
                    r = (o[1] - o[0]) / 2; c = (o[0] + o[1]) / 2; th = np.linspace(math.pi, 0, 9); A = [(c + r * math.cos(k), o[3] - r + r * math.sin(k)) for k in th]
                    g = [[W(u, o_, zz), W(u, o_, o[3] + .001)] for u, zz in A]; mb.grid(g if fl > 0 else g[::-1], mat)
            face(u0, u1, z, z1)
    for u0, u1, a, b, k in op:
        tt = t if k in "ra" else min(.35, t); rv = reveal or mat
        if k == "a": r = (u1 - u0) / 2; c = (u0 + u1) / 2; ring = [(u0, a)] + [(c + r * math.cos(x), b - r + r * math.sin(x)) for x in np.linspace(math.pi, 0, 9)] + [(u1, a)]
        else: ring = [(u0, a), (u0, b), (u1, b), (u1, a)]
        mb.grid([[W(u, 0, z), W(u, -tt, z)] for u, z in ring], rv)
        if a > z0 + .05: mb.quad(W(u0, 0, a), W(u1, 0, a), W(u1, -tt, a), W(u0, -tt, a), rv)
        if k in "bw": mb.quad(W(u0, -tt, a), W(u1, -tt, a), W(u1, -tt, b), W(u0, -tt, b), "E_dark_0")
        if frame and k in "rw":
            f = min(.22, (u1 - u0) * .16)
            for (x0, x1, za, zb) in ((u0 - f, u0, a, b), (u1, u1 + f, a, b), (u0 - f * 1.4, u1 + f * 1.4, b, b + f * 1.2)) + (((u0 - f * 1.3, u1 + f * 1.3, a - f * .8, a),) if k == "w" else ()):
                P = [W(x0, 0, za), W(x1, 0, za), W(x1, .09, za), W(x0, .09, za)]; Q = [(x, y, zb) for x, y, _ in P]
                mb.add(P + Q, [(3, 2, 6, 7), (2, 1, 5, 6), (0, 3, 7, 4), (7, 6, 5, 4), (0, 1, 2, 3)], frame)
        if frame and k == "a":
            r = (u1 - u0) / 2; c = (u0 + u1) / 2; sp = b - r; w = min(.45, r * .22)
            mb.grid([[W(c + (r + o) * math.cos(x), e, sp + (r + o) * math.sin(x)) for o, e in ((0, 0), (0, .07), (w * .6, .10), (w, .16), (w, 0))] for x in np.linspace(math.pi, 0, 11)], frame)


def bays(L, n, w, za, zb, kind, off=0.0):
    """n equal openings of width w along length L"""
    s = (L - 2 * off) / n
    return [(off + s * (i + .5) - w / 2, off + s * (i + .5) + w / 2, za, zb, kind) for i in range(n)]


def gable(mb, x0, x1, y0, y1, z, rise, axis="x", over=.7, tile="E_tile_0", ped=None, thick=.22, raking=True):
    """Tiled saddle roof; ridge along axis; ped = material of the gable walls with raking cornices"""
    if axis == "y":
        t = Mesh(); gable(t, y0, y1, -x1, -x0, 0, rise, "x", over, tile.replace("E_tile_", "E_tilez_"), ped, thick, raking); mb.place(t, 0, 0, z, math.pi / 2); return
    yc = (y0 + y1) / 2; hw = (y1 - y0) / 2; sl = rise / hw; e = over
    for sg in (-1, 1):
        a = (x0 - e, yc + sg * (hw + e), z - sl * e); b = (x1 + e, yc + sg * (hw + e), z - sl * e); c = (x1 + e, yc, z + rise); d = (x0 - e, yc, z + rise)
        f = [a, b, c, d] if sg < 0 else [b, a, d, c]; up = [(x, y, zz + thick) for x, y, zz in f]; mb.quad(*up, tile); mb.quad(*f[::-1], "E_wood_0"); mb.quad(f[0], f[1], up[1], up[0], tile)
    mb.beam((x0 - e, yc, z + rise + thick + .12), (x1 + e, yc, z + rise + thick + .12), .42, .3, tile)
    for x, o in ((x0, -1), (x1, 1)):
        if ped:
            xi = x - o * .5; tr = [(xi, y0, z), (xi, y1, z), (xi, yc, z + rise)]
            mb.quad(*((tr[0], tr[1], tr[2], tr[2]) if o > 0 else (tr[1], tr[0], tr[2], tr[2])), ped)
            if raking:
                h = min(.55, rise * .22)
                for sg in (-1, 1): mb.beam((x + o * (e - .28), yc + sg * (hw + e), z - sl * e + thick * .9), (x + o * (e - .28), yc, z + rise + thick * .9), .62, h, ped)
        else: mb.quad(*[(x + o * e, y, zz) for y, zz in ((yc - hw - e, z - sl * e), (yc + hw + e, z - sl * e), (yc, z + rise), (yc, z + rise + .001))][::o], "E_wood_0")


def hip(mb, x0, x1, y0, y1, z, rise, over=.6, tile="0"):
    x0 -= over; x1 += over; y0 -= over; y1 += over; w, l = x1 - x0, y1 - y0; k = min(w, l) / 2
    if w >= l: r0, r1 = (x0 + k, (y0 + y1) / 2), (x1 - k, (y0 + y1) / 2)
    else: r0, r1 = ((x0 + x1) / 2, y0 + k), ((x0 + x1) / 2, y1 - k)
    A, B, C, D = (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z); R0, R1 = (*r0, z + rise), (*r1, z + rise); tx, tz = "E_tile_" + tile, "E_tilez_" + tile
    if w >= l: mb.quad(A, B, R1, R0, tx); mb.quad(C, D, R0, R1, tx); mb.quad(B, C, R1, R1, tz); mb.quad(D, A, R0, R0, tz)
    else: mb.quad(B, C, R1, R0, tz); mb.quad(D, A, R0, R1, tz); mb.quad(A, B, R0, R0, tx); mb.quad(C, D, R1, R1, tx)
    mould(mb, rect(x0, x1, y0, y1), [(-over, z - .22), (0, z - .22), (0, z + .02)], tx)


def shed(mb, x0, x1, y0, y1, z_lo, z_hi, low, tile="0", thick=.18):
    """lean-to roof; low = side of the eaves: 'x0','x1','y0','y1'"""
    z = {"x0": (z_lo, z_hi, z_hi, z_lo), "x1": (z_hi, z_lo, z_lo, z_hi), "y0": (z_lo, z_lo, z_hi, z_hi), "y1": (z_hi, z_hi, z_lo, z_lo)}[low]; m = ("E_tilez_" if low[0] == "x" else "E_tile_") + tile
    P = [(x0, y0, z[0]), (x1, y0, z[1]), (x1, y1, z[2]), (x0, y1, z[3])]; U = [(a, b, c + thick) for a, b, c in P]
    mb.quad(*U, m); mb.quad(*P[::-1], "E_wood_0")
    for i in range(4): j = (i + 1) % 4; mb.quad(P[i], P[j], U[j], U[i], m)


# ------------------------------------------------------------------ columns: height 10, lower radius 0.5; scale per use
def column(order, cap, shaft, lod=0):
    mb = Mesh(); r = .5
    if lod: mb.box(-.66, .66, -.66, .66, 0, .35, cap); mb.lathe((0, 0, 0), [(r, .35), (r * .86, 8.95)], shaft, 6); mb.lathe((0, 0, 0), [(r * .9, 8.95), (r * 1.25, 9.75)], cap, 6); mb.box(-.68, .68, -.68, .68, 9.75, 10, cap); return mb
    n = 12; mb.box(-.70, .70, -.70, .70, 0, .20, cap)
    mb.lathe((0, 0, 0), [(.69, .20), (.70, .28), (.66, .35), (.56, .37), (.55, .42), (.61, .47), (.60, .54), (.52, .58)], cap, n)
    ch = {"tuscan": .62, "ionic": .62, "corinth": 1.18}[order]; zc = 10 - ch; rt = r * .86
    mb.lathe((0, 0, 0), [(r, .58), (r * .985, 3.6), (r * .93, 6.6), (rt, zc)], shaft, n)
    mb.lathe((0, 0, 0), [(rt, zc), (rt * 1.1, zc + .03), (rt * 1.1, zc + .08), (rt, zc + .10)], cap, n)
    if order == "tuscan": mb.lathe((0, 0, 0), [(rt, zc + .1), (rt, zc + .24), (rt * 1.32, zc + .40)], cap, n); mb.box(-.63, .63, -.63, .63, 9.8, 10, cap, True)
    elif order == "ionic":
        mb.lathe((0, 0, 0), [(rt, zc + .1), (rt * 1.3, zc + .32)], cap, n); mb.box(-.60, .60, -.52, .52, 9.70, 9.88, cap, True); mb.box(-.66, .66, -.60, .60, 9.88, 10, cap, True)
        for sx in (-1, 1):
            for sy in (-1, 1):
                t = np.linspace(0, 3.6 * math.pi, 15); rr = .26 * np.exp(-.17 * t)
                mb.grid([[(sx * (.50 + k * math.cos(a + math.pi / 2)), sy * y, 9.62 + k * math.sin(a + math.pi / 2)) for k, y in ((q, .0), (q, .56), (q * .78, .56), (q * .78, .52))] for a, q in zip(t, rr)], cap, True)
    else:
        mb.lathe((0, 0, 0), [(rt * .95, zc + .1), (rt * 1.0, zc + .55), (rt * 1.32, zc + 1.03)], cap, n)
        def leaf(a, r0, z0, h, w, curl):
            pts = []
            for t in (0, .45, .8, 1.0):
                rr = r0 + .02 + curl * t ** 3 * 1.7; z = z0 + h * (t if t < .85 else .80); ww = w * (1 - .5 * t * t)
                pts.append([((rr + dr) * math.cos(a) - k * ww * math.sin(a), (rr + dr) * math.sin(a) + k * ww * math.cos(a), z) for k, dr in ((-.5, -.02), (0, .035), (.5, -.02))])
            mb.grid(pts, cap, True)
        for i in range(8): leaf(i * math.pi / 4, rt, zc + .10, .44, .34, .13)
        for i in range(8): leaf((i + .5) * math.pi / 4, rt, zc + .18, .74, .34, .17)
        for i in range(4): leaf(math.pi / 4 + i * math.pi / 2, rt * 1.05, zc + .55, .52, .17, .32)
        mb.box(-.69, .69, -.69, .69, 9.84, 10, cap, True)
    return mb


# ------------------------------------------------------------------ plants
def tree(kind, lod=0, seed=0):
    r = np.random.default_rng(seed); mb = Mesh()
    def limb(p, q, a, b, n=5):
        p, q = np.array(p, float), np.array(q, float); d = q - p; d /= np.linalg.norm(d); e = np.cross(d, (.9, .3, .1)); e /= np.linalg.norm(e); f = np.cross(d, e)
        mb.grid([[p + (e * math.cos(t) + f * math.sin(t)) * a, q + (e * math.cos(t) + f * math.sin(t)) * b] for t in np.linspace(0, 2 * math.pi, n, endpoint=False)], "E_bark_0", True, cu=True)
    def tuft(c, R, sq, m, size, mat):
        d = r.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P = np.array(c) + d * r.uniform(.6, 1, (m, 1)) * np.array((R, R, R * sq)); ax = d + r.normal(0, .6, (m, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; sd = np.cross(ax, r.normal(size=(m, 3))); sd /= np.linalg.norm(sd, axis=1)[:, None]
        v = np.stack([P - sd * size * .5 - ax * size * .5, P + sd * size * .5 - ax * size * .5, P + sd * size * .5 + ax * size * .5, P - sd * size * .5 + ax * size * .5], 1).reshape(-1, 3); mb.add(v, np.arange(m * 4).reshape(-1, 4), mat)
    def blob(c, R, sq, mat, nu=7, nv=4):
        mb.grid([[(c[0] + R * w * math.cos(t) * math.cos(a), c[1] + R * w * math.cos(t) * math.sin(a), c[2] + R * sq * w * math.sin(t)) for t, w in zip(np.linspace(-math.pi / 2, math.pi / 2, nv + 1), r.uniform(.85, 1.15, nv + 1))] for a in np.linspace(0, 2 * math.pi, nu, endpoint=False)], mat, True, cu=True)
    if kind == "pinie":
        limb((0, 0, -1), (.3, .1, 9), .42, .27, 6 if not lod else 4)
        for i in range(12 if not lod else 4):
            a, q = 2.4 * i, 4.4 * math.sqrt((i + .3) / (12 if not lod else 4)); c = (.3 + q * math.cos(a), .1 + q * math.sin(a), 12.4 - .07 * q * q)
            if lod: blob(c, 3.0, .45, "E_leaf_pine", 5, 3)
            else: limb((.3, .1, 8.6), c, .13, .05, 3); tuft(c, 1.3, .35, 14, 1.0, "E_foliage_pine"); tuft(c, 2.1, .5, 46, .85, "E_foliage_pine")
    elif kind == "zypresse":
        limb((0, 0, -1), (0, 0, 2), .22, .18, 4); mb.lathe((0, 0, 0), [(.3, .9), (1.05, 2.6), (1.15, 5), (.85, 8.5), (.4, 11.5), (.02, 13)], "E_leaf_cypress", 7 if not lod else 5)
        if not lod:
            for z, R in ((2.5, .95), (4.5, 1.1), (6.5, .95), (8.5, .75), (10.5, .5)): tuft((0, 0, z), R * 1.08, 1.3, 34, .6, "E_foliage_cypress")
    else:                                         # olive / evergreen oak: short trunk, broad crown
        big = kind == "eiche"; H = 7.5 if big else 4.4; cm = "E_leaf_oak" if big else "E_leaf_olive"; fm = cm.replace("leaf", "foliage")
        limb((0, 0, -1), (.1, 0, H * .4), .34 if big else .22, .2 if big else .14, 5)
        for i in range(8 if not lod else 3):
            a, q = 2.4 * i, H * .30 * math.sqrt(i / 3); c = (q * math.cos(a), q * math.sin(a), H * (.72 + .1 * math.sin(i * 2.1)))
            if not lod: limb((.1, 0, H * .38), c, .09, .03, 3); tuft(c, H * .11, .8, 12, .8 if big else .55, fm); tuft(c, H * .215, .85, 52, .66 if big else .45, fm)
            else: blob(c, H * .30, .75, cm, 5, 3)
    return mb


# ------------------------------------------------------------------ dwellings
def block(seed, w=56.0, l=42.0, lod=0):
    """City block (insula): attached houses around a yard; shops, windows with shutters, balconies, cornices, tiled roofs."""
    r = np.random.default_rng(seed); mb = Mesh(); d = 11.5; walls = ["E_plaster_%d" % k for k in range(6)] + ["E_brick_0", "E_brick_1"]
    def house(x0, x1, y0, y1, front, yard):
        n = int(r.integers(2, 6)); h0 = 4.3; hs = 3.25; H = h0 + hs * (n - 1) + .5; m = walls[r.integers(0, len(walls))]; band = "E_plaster_red" if m.startswith("E_plaster") and r.random() < .5 else m
        sides = {"y0": ((x0, y0), (x1, y0)), "y1": ((x1, y1), (x0, y1)), "x0": ((x0, y1), (x0, y0)), "x1": ((x1, y0), (x1, y1))}
        if lod:
            mb.box(x0, x1, y0, y1, -6, H, m)
            if lod == 1:                              # middle distance: openings as flat dark panels
                for k in front + yard:
                    (px, py), (qx, qy) = sides[k]; L = math.hypot(qx - px, qy - py); dx, dy = (qx - px) / L, (qy - py) / L; U = lambda u, z: (px + dx * u + dy * .04, py + dy * u - dx * .04, z); nw = max(1, int(L / 2.9)); o = bays(L, nw, .95, 0, 0, "b", .6)
                    for f in range(1, n):
                        for a, b, *_ in o: z = h0 + hs * (f - 1) + 1.15; mb.quad(U(a, z), U(b, z), U(b, z + 1.4), U(a, z + 1.4), "E_dark_0")
                    if k in front:
                        for a, b, *_ in bays(L, max(1, int(L / 4.4)), 2.7, 0, 0, "b", .5): mb.quad(U(a, .05), U(b, .05), U(b, 3.1), U(a, 3.1), "E_dark_0")
        else:
            for k, (p, q) in sides.items():
                L = math.hypot(q[0] - p[0], q[1] - p[1]); op, og = [], []
                if k in front:
                    ns = max(1, int(L / 4.4)); og = bays(L, ns, 2.7, 0.02, 3.1, "b", .5)
                    og = [(a, b, c, e if i % 3 else 2.7, "b") if i % 3 else ((a + b) / 2 - .65, (a + b) / 2 + .65, c, 2.6, "b") for i, (a, b, c, e, _) in enumerate(og)]
                if k in front or k in yard:
                    nw = max(1, int(L / 2.9))
                    for f in range(1, n): op += bays(L, nw, .95, h0 + hs * (f - 1) + 1.15, h0 + hs * (f - 1) + 2.55, "b", .6)
                wall(mb, p, q, -6, h0, .3, og, band, back=False); wall(mb, p, q, h0, H, .3, op, m, back=False)
                dv = np.array((q[0] - p[0], q[1] - p[1])) / L; nr = (dv[1], -dv[0]); U = lambda u, o, z: (p[0] + dv[0] * u + nr[0] * o, p[1] + dv[1] * u + nr[1] * o, z)
                if k in front:
                    for a, b, c, e, _ in op:
                        if r.random() < .55:
                            for s_, uu in ((-1, a), (1, b)): mb.quad(U(uu, .02, c), U(uu + s_ * .46, .12, c), U(uu + s_ * .46, .12, e), U(uu, .02, e), "E_wood_%d" % (seed % 3))
                        mb.box(*sorted((U(a - .1, 0, 0)[0], U(b + .1, .12, 0)[0])), *sorted((U(a - .1, 0, 0)[1], U(b + .1, .12, 0)[1])), c - .12, c, "E_stone_1")
                    for a, b, c, e, _ in og:
                        mb.box(*sorted((U(a - .15, 0, 0)[0], U(b + .15, .14, 0)[0])), *sorted((U(a - .15, 0, 0)[1], U(b + .15, .14, 0)[1])), e, e + .28, "E_wood_0")
                        if b - a > 2 and r.random() < .4: mb.quad(U(a, .05, e + .25), U(b, .05, e + .25), U(b, 1.5, e - .55), U(a, 1.5, e - .55), "E_cloth_%d" % r.integers(0, 3))
                    if n > 2 and r.random() < .5:
                        a, b = L * .15, L * .85; z = h0 + .05; X = sorted((U(a, 0, 0)[0], U(b, 1.15, 0)[0])); Y = sorted((U(a, 0, 0)[1], U(b, 1.15, 0)[1])); mb.box(*X, *Y, z - .2, z, "E_wood_0", True)
                        for i in range(int((b - a) / .6) + 1): u = a + i * .6; mb.beam(U(u, 1.08, z + .95), U(u + .05, 1.08, z + .95), .05, .95, "E_wood_1")
                        mb.beam(U(a, 1.08, z + 1.0), U(b, 1.08, z + 1.0), .08, .08, "E_wood_1")
            mould(mb, rect(x0, x1, y0, y1), [(0, h0 - .12), (.14, h0 - .04), (.14, h0 + .1), (0, h0 + .14)], "E_stone_1"); mould(mb, rect(x0, x1, y0, y1), [(0, H - .5), (.12, H - .4), (.2, H - .2), (.42, H - .08), (.42, H + .02)], "E_stone_1")
        t = str(r.integers(0, 3)); w_, l_ = x1 - x0, y1 - y0
        if w_ > l_ * 1.15: gable(mb, x0, x1, y0, y1, H, l_ * .21, "x", .55, "E_tile_" + t, m, raking=False)
        elif l_ > w_ * 1.15: gable(mb, x0, x1, y0, y1, H, w_ * .21, "y", .55, "E_tile_" + t, m, raking=False)
        else: hip(mb, x0, x1, y0, y1, H, min(w_, l_) * .2, .5, t)
        if not lod and r.random() < .6: cx, cy = r.uniform(x0 + 2, x1 - 2), (y0 + y1) / 2 + r.uniform(-1.5, 1.5); mb.box(cx - .4, cx + .4, cy - .4, cy + .4, H, H + min(w_, l_) * .21 + 1.2, "E_brick_0")
    def split(L, k):
        c = np.cumsum(r.uniform(.8, 1.25, k)); return [0] + list(c / c[-1] * L)
    for y0, y1, fr, yd in ((0, d, "y0", "y1"), (l - d, l, "y1", "y0")):
        c = split(w, int(r.integers(3, 5)))
        for i in range(len(c) - 1): house(c[i] - w / 2, c[i + 1] - w / 2, y0 - l / 2, y1 - l / 2, [fr] + (["x0"] if i == 0 else []) + (["x1"] if i == len(c) - 2 else []), [yd])
    for x0, x1, fr, yd in ((0, d, "x0", "x1"), (w - d, w, "x1", "x0")): house(x0 - w / 2, x1 - w / 2, d - l / 2, l / 2 - d, [fr], [yd])
    if not lod: mb.box(-w / 2 - 1.6, w / 2 + 1.6, -l / 2 - 1.6, l / 2 + 1.6, -6, .02 - .0, "E_slab_1")
    return mb


# ------------------------------------------------------------------ Blender output
def orient(mb, faces=6, rays=5):
    """turn every sheet towards its open side"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    v = np.concatenate(mb.v); q = np.concatenate(mb.q); bv = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(i) for i in f) for f in q]); rg = np.random.default_rng(1)
    for k, part in enumerate(mb.q):
        vote = 0.0
        if mb.h[k] is not None:
            P = v[part]; nn = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); flip = ((np.array(mb.h[k]) - P.mean(1)) * nn).sum(1) < 0; part = part.copy(); part[flip] = part[flip][:, ::-1]; mb.q[k] = part; continue
        if mb.m[k][0].startswith(("E_tile", "E_slab", "E_water", "E_lawn", "E_sand")):      # roofs and floors: upper side outwards
            P = v[part]; nz = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1])[:, 2]
            if np.abs(nz).max() > 1e-6 and (np.sign(nz[np.abs(nz) > 1e-6]) == np.sign(nz.sum())).all():
                if nz.sum() < 0: mb.q[k] = part[:, ::-1]
                continue
        for f in part[rg.choice(len(part), min(len(part), faces), replace=False)]:
            P = v[f]; n = np.cross(P[2] - P[0], P[3] - P[1]); L = np.linalg.norm(n)
            if L < 1e-9: continue
            n = n / L; c = P.mean(0)
            for d in rg.normal(size=(rays, 3)):
                d = d / np.linalg.norm(d); d = d if d @ n > 0 else -d
                for sg in (1, -1): h = bv.ray_cast(Vector(c + n * sg * .004), Vector(d * sg), 40.0); vote += sg * (h[3] if h[0] is not None else 40.0)
        if vote < 0: mb.q[k] = part[:, ::-1]


def to_blender(name, mb, materials, collection, do_orient=True):
    import bpy
    if do_orient: orient(mb)
    v = np.concatenate(mb.v); q = np.concatenate(mb.q); m = sum(mb.m, []); sm = sum(mb.sm, []); names = sorted(set(m)); me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); F = len(q); me.loops.add(F * 4); me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel()); me.polygons.add(F); me.polygons.foreach_set("loop_start", (np.arange(F) * 4).astype(np.int32))
    for x in names: me.materials.append(materials(x))
    lut = {x: i for i, x in enumerate(names)}; me.polygons.foreach_set("material_index", np.array([lut[x] for x in m], np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.array(sm, bool)); me.validate()
    o = bpy.data.objects.new(name, me); collection.objects.link(o); return o
