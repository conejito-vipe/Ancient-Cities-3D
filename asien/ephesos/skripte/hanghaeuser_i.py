"""Ephesos stage I: Terrace Houses 1 and 2 built room by room from hanghaus_plan.py: walls with doors, painted rooms, peristyles, upper floors, stairs, roofs; stair alleys, terraces, retaining walls."""
from bauten_i import *
import hanghaus_plan as HP
W_T, A_T = .4, .5                                                  # wall thickness
PUTZ = ("E_plaster_w", "E_plaster_r", "E_plaster_y", "E_plaster_w", "E_plaster_3", "E_plaster_w", "E_plaster_1")
def saeule_(m, x, y, z, H, r, mt=M0, n=8): m.box(x - r * 1.4, x + r * 1.4, y - r * 1.4, y + r * 1.4, z, z + .12, mt); m.lathe((x, y, z), [(r * 1.25, .12), (r * 1.2, .25), (r, .3), (r * .86, H - .32), (r * 1.25, H - .14)], mt, n); m.box(x - r * 1.35, x + r * 1.35, y - r * 1.35, y + r * 1.35, z + H - .14, z + H, mt, True)
def _in(r, x, y, e=0): return r[0] - e < x < r[1] + e and r[2] - e < y < r[3] + e
def wohneinheit(b, p):
    m, z = b.m, p["z"]; R = dict(p["rooms"]); R.update(p["peri"]); NM = list(R); parts = p["parts"]; T_ = lambda n: next(q for q in parts if _in(q[0], (R[n][0] + R[n][1]) / 2, (R[n][2] + R[n][3]) / 2)); H = {n: T_(n)[2] for n in R}; H2 = {n: T_(n)[3] for n in R}; ho = p["name"] != "Hanghaus_1_Domus"
    col = {n: {"P1": "E_plaster_w", "P22": "E_plaster_w", "P3": "E_plaster_w", "P38b": "E_plaster_w", "PA": "E_plaster_y", "PT": "E_plaster_1", "PN": "E_plaster_1"}.get(n, "E_plaster_r") if n in p["peri"] else PUTZ[(i * 3 + len(p["name"])) % 7] for i, n in enumerate(NM)}; col.update({k: "E_marble_0" for k in ("31", "8", "36", "SR24")})
    # walls: every edge between two rooms once, two painted faces, doors cut through both
    E = {}
    for n, (x0, x1, y0, y1) in R.items():
        for ax, c, a, d, s in (("x", x0, y0, y1, 1), ("x", x1, y0, y1, -1), ("y", y0, x0, x1, 1), ("y", y1, x0, x1, -1)): E.setdefault((ax, round(c, 2)), []).append((a, d, n, s))      # s = side of the line on which the room lies
    seg = []
    for (ax, c), l in E.items():
        ks = sorted({round(q, 2) for a, d, *_ in l for q in (a, d)}); last = None
        for a, d in zip(ks[:-1], ks[1:]):
            mid = (a + d) / 2; f = {s: n for a_, d_, n, s in l if a_ < mid < d_}; pr = (f.get(-1), f.get(1))
            if pr == (None, None): last = None; continue
            if last and last[4] == pr and abs(last[3] - a) < .01: last[3] = d
            else: last = [ax, c, a, d, pr]; seg.append(last)
    used = set()
    for ax, c, a, d, (lo, hi_) in seg:
        op = []
        for q in p["doors"]:
            if {q[0], q[1]} == {lo, hi_}:
                at = q[3] if len(q) > 3 else (a + d) / 2
                if not a + q[2] / 2 + .15 < at < d - q[2] / 2 - .15:
                    if d - a < q[2] + .3: continue
                    at = min(max(at, a + q[2] / 2 + .2), d - q[2] / 2 - .2)
                op.append((at, q[2])); used.add(q[:2])
        for n, s, at, w in p["ext"]:
            if None in (lo, hi_) and n in (lo, hi_) and ax == ("x" if s in "ew" else "y") and a < at < d and (s in "en") == (hi_ is None): op.append((at, w)); used.add((n, s))
        hh = max(H.get(n, 0) for n in (lo, hi_)); up = [n for n in (lo, hi_) if n and H2[n]]; t = W_T / 2
        for room, other, sg in ((lo, hi_, -1), (hi_, lo, 1)):                                     # the face that looks into `room`
            mt = col[room] if room else (A0 if hh < 4.3 and not up else "E_plaster_w")
            tt = t if room else t - .03                                                             # outer faces lie a little behind the inner faces of the house next door
            def face(z0, z1, ops, mt, fr, ti=0):
                L = d - a; fl = (ax == "x" and sg < 0) or (ax == "y" and sg > 0)                   # outer face lies to the right of the direction
                P = (lambda u: (c + sg * (tt - ti), u)) if ax == "x" else (lambda u: (u, c + sg * (tt - ti))); q0, q1 = (P(d), P(a)) if fl else (P(a), P(d)); f = (lambda u: d - u) if fl else (lambda u: u - a)
                wall(m, q0, q1, z0, z1, t, [(min(f(u0), f(u1)), max(f(u0), f(u1)), za, zb, k) for u0, u1, za, zb, k in ops], mt, frame=fr, back=False)
            dh = lambda w: 2.35 if w < 1.35 else 2.7 if w < 2 else 3.1 if w < 4 else 3.6
            peri = bool(room) and room in p["peri"]; g = [(at - w / 2, at + w / 2, z + .02, z + min(dh(w), hh - .5), "r") for at, w in op]
            face(z, z + hh, g, mt, M0 if op and (peri or not room) else None)
            if room and mt == "E_plaster_w" and d - a > 1.2:                                      # painted dado
                cuts = [a + .2] + [q for at, w in sorted(op) for q in (at - w / 2 - .25, at + w / 2 + .25)] + [d - .2]; o_ = c + sg * (t + .012)
                for u0, u1 in zip(cuts[::2], cuts[1::2]):
                    if u1 - u0 > .1:
                        for z0, z1, k_ in ((z + .02, z + .85, "E_plaster_r"), (z + .85, z + .93, "E_plaster_y")): m.quad(*[((o_, u, q) if ax == "x" else (u, o_, q)) for u, q in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))], k_)
            if not room: face(z - 8.5, z, [], A0, None, .03)
            if up:
                za = z + hh; o2 = [(at - .5, at + .5, za + .02, za + 2.2, "r") for at, w in op if lo and hi_]
                if not room or not other: 
                    n_ = int((d - a) // 3.4); o2 += [(a + (d - a) * (i + .5) / n_ - .4, a + (d - a) * (i + .5) / n_ + .4, za + 1.2, za + 2.2, "r") for i in range(n_)]
                face(za, za + H2[up[0]], o2, "E_plaster_w" if not room else PUTZ[(NM.index(room) * 5 + 2) % 7], None)
    fehl = [q for q in p["doors"] if q[:2] not in used] + [q for q in p["ext"] if (q[0], q[1]) not in used]
    if fehl: print("  !! doors without a wall:", p["name"], fehl)
    ecken_ = {(round(x, 2), round(y, 2)) for x0, x1, y0, y1 in R.values() for x in (x0, x1) for y in (y0, y1)}
    for x, y in ecken_:                                          # posts fill the corners
        ns = [n for n in R if _in(R[n], x, y, .05)]; hh = max(H[n] + H2[n] for n in ns); k = W_T / 2 - .04; aus = sum(any(_in(R[n], x + dx, y + dy) for n in R) for dx in (-.3, .3) for dy in (-.3, .3)) < 4; m.box(x - k, x + k, y - k, y + k, z - (8.5 if aus else 0), z + hh, "E_plaster_w" if aus else col[ns[0]])
    # floors, ceilings, stairs
    loch = p["stairs"]
    def platte(x0, x1, y0, y1, zz, mt, holes=()):
        xs, ys = sorted({x0, x1} | {c for h in holes for c in h[:2] if x0 < c < x1}), sorted({y0, y1} | {c for h in holes for c in h[2:4] if y0 < c < y1})
        for u0, u1 in zip(xs[:-1], xs[1:]):
            for v0, v1 in zip(ys[:-1], ys[1:]):
                if not any(_in(h, (u0 + u1) / 2, (v0 + v1) / 2) for h in holes): m.quad((u0, v0, zz), (u1, v0, zz), (u1, v1, zz), (u0, v1, zz), mt)
    for i, (n, r) in enumerate(p["rooms"].items()):
        gross = (r[1] - r[0]) * (r[3] - r[2]); fb = "E_marble_0" if n in ("31", "8", "36", "SR24") else "E_mosaic_%d" % (i % 2) if gross > 9 else "E_slab_1"; ho_ = [(s[0], s[1], s[2] + (.9 if s[4] == "-v" else 0), s[3] - (.9 if s[4] == "+v" else 0)) if s[4][1] == "v" else (s[0] + (.9 if s[4] == "-u" else 0), s[1] - (.9 if s[4] == "+u" else 0), s[2], s[3]) for s in loch]
        platte(*r, z + .012, fb); platte(*r, z + H[n] - .03, "E_wood_0", ho_ if H2[n] else ())
        if H2[n]: platte(*r, z + H[n] + .012, "E_wood_1", ho_); platte(*r, z + H[n] + H2[n] - .03, "E_wood_0")
    for (n, r) in p["peri"].items():
        q = T_(n); C = q[1]; h, h2 = q[2], q[3]; ho_ = [(s[0], s[1], s[2] + (.9 if s[4] == "-v" else 0), s[3] - (.9 if s[4] == "+v" else 0)) for s in loch if s[4][1] == "v"]
        platte(*r, z + .012, "E_mosaic_0", [C]); platte(*C, z - .10, M0); mould(m, rect(*C), [(0, z - .1), (0, z + .02), (.35, z + .02)], M0); platte(*r, z + h - .03, "E_wood_0", [C] + (ho_ if h2 else []))
        if h2: platte(*r, z + h + .012, "E_mosaic_1", [C] + ho_); platte(*r, z + h + h2 - .03, "E_wood_0", [C]); mould(m, rect(*C), [(.06, z + h), (.06, z + h + .9), (.16, z + h + .9), (.16, z + h)], "E_wood_1")
        nx, ny = max(2, round((C[1] - C[0]) / 2.6) + 1), max(2, round((C[3] - C[2]) / 2.6) + 1); r_ = .24 if h > 4.3 else .19
        pts = [(C[0] - .3 + (C[1] - C[0] + .6) * i / (nx - 1), y) for i in range(nx) for y in (C[2] - .3, C[3] + .3)] + [(x, C[2] - .3 + (C[3] - C[2] + .6) * j / (ny - 1)) for j in range(1, ny - 1) for x in (C[0] - .3, C[1] + .3)]
        for x, y in pts:
            saeule_(m, x, y, z + .012, h - .5, r_, M0 if n != "P31a" else "E_marble_2")
            if h2: saeule_(m, x, y, z + h + .012, h2 - .42, .15)
        mould(m, rect(C[0] - .3, C[1] + .3, C[2] - .3, C[3] + .3), [(.24, z + h - .5), (-.24, z + h - .5), (-.24, z + h), (.24, z + h), (.24, z + h - .5)], M0)
        if h2: mould(m, rect(C[0] - .3, C[1] + .3, C[2] - .3, C[3] + .3), [(.16, z + h + h2 - .42), (-.16, z + h + h2 - .42), (-.16, z + h + h2), (.16, z + h + h2), (.16, z + h + h2 - .42)], "E_wood_1")
        cx, cy = (C[0] + C[1]) / 2, (C[2] + C[3]) / 2; w = min(1.5, (C[1] - C[0]) / 4); mould(m, rect(cx - w, cx + w, cy - w * .7, cy + w * .7), [(.22, z - .1), (.22, z + .45), (0, z + .45), (0, z + .1)], M0); m.quad((cx - w, cy - w * .7, z + .3), (cx + w, cy - w * .7, z + .3), (cx + w, cy + w * .7, z + .3), (cx - w, cy + w * .7, z + .3), "E_water_0")
    for x0, x1, y0, y1, dr in loch:
        x0, x1, y0, y1 = x0 + (.9 if dr == "-u" else 0), x1 - (.9 if dr == "+u" else 0), y0 + (.9 if dr == "-v" else 0), y1 - (.9 if dr == "+v" else 0)      # landing at the top
        h = next(q[2] for q in parts if _in(q[0], (x0 + x1) / 2, (y0 + y1) / 2)); n = max(18, round(h / .215)); L = (y1 - y0 if dr[1] == "v" else x1 - x0)
        for i in range(n):
            a, c = L * i / n, L * (i + 1) / n; zt = z + h * (i + 1) / n + .012
            if dr[0] == "-": a, c = L - c, L - a
            B = (x0, x1, y0 + a, y0 + c) if dr[1] == "v" else (x0 + a, x0 + c, y0, y1); m.box(*B, max(z, zt - .6), zt, "E_wood_1", True)
    # roofs: rings falling to the court, all with their high edge on the outline of the field; halls with hipped roofs
    for (x0, x1, y0, y1), C, h, h2 in parts:
        zt = z + h + h2; f = "01"[len(p["name"]) % 2]; o = .1
        if not C: hip(b.r, x0, x1, y0, y1, zt + .02, min(x1 - x0, y1 - y0) * .17, .16, f); continue
        g = .45; q = (C[0] + g - .3, C[1] - g + .3, C[2] + g - .3, C[3] - g + .3); hi = zt + min(2.3, .24 * max(q[0] - x0, x1 - q[1], q[2] - y0, y1 - q[3])); lo = zt + .06; xo, xp, yo, yp = x0 - o, x1 + o, y0 - o, y1 + o
        for A, B, D, F, k in (((xo, yo), (xp, yo), (q[1], q[2]), (q[0], q[2]), "tile"), ((xp, yp), (xo, yp), (q[0], q[3]), (q[1], q[3]), "tile"), ((xp, yo), (xp, yp), (q[1], q[3]), (q[1], q[2]), "tilez"), ((xo, yp), (xo, yo), (q[0], q[2]), (q[0], q[3]), "tilez")):
            U = [(*A, hi + .16), (*B, hi + .16), (*D, lo + .16), (*F, lo + .16)]; b.r.quad(*U, "E_%s_%s" % (k, f)); b.r.quad(*[(x, y, c - .16) for x, y, c in U][::-1], "E_wood_0"); b.r.quad((*F, lo), (*D, lo), (*D, lo + .16), (*F, lo + .16), "E_%s_%s" % (k, f))
        mould(m, rect(x0, x1, y0, y1), [(.165, zt - .02), (.165, hi + .02), (-.165, hi + .02), (-.165, zt - .02)], "E_plaster_w"); mould(b.r, rect(x0, x1, y0, y1), [(.17, hi + .02), (.17, hi + .2), (0, hi + .3), (-.17, hi + .2), (-.17, hi + .06)], "E_tile_" + f)
def moebel(b, p):
    """couches and tables in the larger rooms: along the wall opposite the door"""
    dw = {q[0]: 1 for q in p["doors"]}
    for i, (n, r) in enumerate(p["rooms"].items()):
        w, d = r[1] - r[0], r[3] - r[2]
        if n in ("31", "8", "36", "36a", "33", "39", "2", "4", "SR1", "SR27c", "32") or min(w, d) < 2.9 or any(_in(r, (s[0] + s[1]) / 2, (s[2] + s[3]) / 2) for s in p["stairs"]): continue
        tür = [(R_, q) for q in p["doors"] for R_ in (q[0], q[1]) if n in q[:2] and R_ != n]; x, y = r[1] - 1.0, r[3] - 1.35
        sp = {**p["rooms"], **p["peri"]}; frei = [(x_, y_) for x_, y_ in ((r[1] - .85, r[3] - 1.4), (r[0] + .85, r[3] - 1.4), (r[1] - .85, r[2] + 1.4), (r[0] + .85, r[2] + 1.4))]
        def ok(x_, y_):
            for R_, q in tür:
                s = sp[R_]; tx = (max(r[0], s[0]) + min(r[1], s[1])) / 2; ty = (max(r[2], s[2]) + min(r[3], s[3])) / 2
                if len(q) > 3: tx, ty = (q[3], ty) if abs(s[2] - r[3]) < .1 or abs(s[3] - r[2]) < .1 else (tx, q[3])
                if math.hypot(tx - x_, ty - y_) < q[2] / 2 + 1.35: return False
            return True
        g = [f for f in frei if ok(*f)][:2]; g = g[:1] if len(g) == 2 and math.hypot(g[0][0] - g[1][0], g[0][1] - g[1][1]) < 2.4 and abs(g[0][0] - g[1][0]) < 1 else g
        for x_, y_ in g: b.i.append(("Joch_bett%d" % (i % 3), x_, y_, p["z"] + .012, 0, 1, 1, 1))
        if g and w * d > 14: b.i.append(("Joch_tisch", (r[0] + r[1]) / 2, (r[2] + r[3]) / 2, p["z"] + .012, 0, 1, 1, 1))
def bett(k):
    m = Mesh(); m.box(-.45, .45, -.95, .95, .3, .42, "E_wood_1", True); m.box(-.41, .41, -.9, .9, .42, .55, "E_cloth_%d" % k); m.box(-.38, .38, .55, .9, .55, .68, "E_cloth_2"); [m.box(x, x + .08, y, y + .08, 0, .3, "E_wood_1") for x in (-.45, .37) for y in (-.95, .87)]; return m
def tisch(): m = Mesh(); m.lathe((0, 0, 0), [(.3, 0), (.06, .1), (.06, .6), (.5, .64), (.5, .7), (0, .7)], "E_marble_4", 12); return m
def front(u):
    """back of the shops along Curetes Street, in local coordinates"""
    P = T.STREET["Kuretenstrasse"][0]; t = np.gradient(P[:, :2], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; Q = P[:, :2] + np.stack([t[:, 1], -t[:, 0]], 1) * (5.5 + 9.2 + .9); l = np.array([T.L(x, y, HP.O) for x, y in Q]); l = l[l[:, 0].argsort()]; return float(np.interp(u, l[:, 0], l[:, 1]))
def strassenhoehe(u, v):
    P = T.STREET["Kuretenstrasse"][0]; x, y = T.W(u, v, HP.O); return float(P[((P[:, 0] - x) ** 2 + (P[:, 1] - y) ** 2).argmin(), 2]) + .12
def hanghaeuser():
    for p in HP.PLAENE: b = Bld(p["name"]); wohneinheit(b, p); moebel(b, p); b.fp = [q[0] for q in p["parts"]]; b.put(*HP.O, 0, G)
    b = Bld("Stiegengassen"); m = b.m; b.fp = []
    for nm, (u0, u1, pr) in HP.GASSEN.items():
        pr = [(v, strassenhoehe((u0 + u1) / 2, v) if z is None else z) for v, z in pr]; b.fp.append((u0, u1, pr[-1][0], pr[0][0]))
        for (v0, z0), (v1, z1) in zip(pr[:-1], pr[1:]):
            n = max(1, math.ceil((z1 - z0) / .19 - 1e-6)); 
            for i in range(n):
                a, c = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n; zt = z0 + (z1 - z0) * (i + (1 if z1 - z0 > .02 else 0)) / n; m.quad((u0 - .3, c, zt), (u1 + .3, c, zt), (u1 + .3, a, zt), (u0 - .3, a, zt), "E_slab_1"); m.quad((u0 - .3, a, zt - .2 if i else zt - 3), (u1 + .3, a, zt - .2 if i else zt - 3), (u1 + .3, a, zt), (u0 - .3, a, zt), ST1)
    for u0, u1, v0, z in HP.TERRASSEN:                           # paved terraces behind the shops
        us = np.linspace(u0, u1, 9); F = [front(u) for u in us]
        for a, c, fa, fc in zip(us[:-1], us[1:], F[:-1], F[1:]):
            if min(fa, fc) - v0 < .4: continue
            m.quad((a, v0, z), (c, v0, z), (c, fc, z), (a, fa, z), SL); m.quad((a, fa, z - 9), (c, fc, z - 9), (c, fc, z + 1.0), (a, fa, z + 1.0), A0); m.quad((a, fa - .35, z), (c, fc - .35, z), (c, fc - .35, z + 1.0), (a, fa - .35, z + 1.0), A0); m.quad((a, fa - .35, z + 1.0), (c, fc - .35, z + 1.0), (c, fc, z + 1.0), (a, fa, z + 1.0), ST1); b.fp.append((a, c, v0, min(fa, fc)))
        for u, fu in ((u0, F[0]), (u1, F[-1])):
            if fu - v0 > .5: s = .2 if u == u0 else -.2; m.quad((u - s, v0, z - 9), (u - s, fu, z - 9), (u - s, fu, z + 1.0), (u - s, v0, z + 1.0), A0); m.quad((u + s, v0, z), (u + s, fu, z), (u + s, fu, z + 1.0), (u + s, v0, z + 1.0), A0); m.quad((u - .2, v0, z + 1.0), (u + .2, v0, z + 1.0), (u + .2, fu, z + 1.0), (u - .2, fu, z + 1.0), ST1)
    for x0, x1, y1 in ((.5, 56.2, 1.0), (56.2, 106, 0)): m.quad((x0, -.8, 33.5), (x1, -.8, 33.5), (x1, y1, 33.5), (x0, y1, 33.5), "E_slab_1")      # passage behind the upper houses
    na = lambda u, v: T.nat(*T.W(u, v, HP.O)); g3 = sorted(HP.GASSEN["Stiegengasse_3"][2]); zg = lambda v: np.interp(v, [q[0] for q in g3], [q[1] or 11.5 for q in g3])
    def stuetz(P, unten, innen):                                 # retaining wall along the slope: P in plan, inner side towards the houses
        top = [max(na(u + innen[0] * -1.2, v + innen[1] * -1.2) + .7, unten(u, v) + 1.0) for u, v in P]
        for (p0, z0), (p1, z1) in zip(zip(P[:-1], top[:-1]), zip(P[1:], top[1:])):
            f = lambda p_, o, z: (p_[0] + innen[0] * o, p_[1] + innen[1] * o, z); m.quad(f(p0, .25, unten(*p0) - 2), f(p1, .25, unten(*p1) - 2), f(p1, .25, z1), f(p0, .25, z0), A0); m.quad(f(p0, -.25, z0 - 6), f(p1, -.25, z1 - 6), f(p1, -.25, z1), f(p0, -.25, z0), A0); m.quad(f(p0, -.3, z0), f(p1, -.3, z1), f(p1, .3, z1), f(p0, .3, z0), ST1)
    stuetz([(.45, v) for v in np.arange(-.6, 100, 3.0)], lambda u, v: float(zg(v)), (1, 0)); stuetz([(u, -.85) for u in np.linspace(.2, 106.2, 36)], lambda u, v: 33.5, (0, 1))
    b.put(*HP.O, 0, G)
def hang_boden():
    """the natural slope around the cut, finer than the terrain grid"""
    m = Mesh(); us = np.r_[np.arange(-27.55, .46, 2.0), np.arange(2.45, 97.3, 2.0), 97.25, np.arange(99.25, 105.9, 2.0), 106.05, np.arange(108.05, 134, 2.0)]; vs = np.r_[np.arange(-28.85, -.8, 2.0), np.arange(1.15, 16.9, 2.0), 16.75, np.arange(18.75, 104, 2.0)]
    for a, c in zip(us[:-1], us[1:]):
        for e, f in zip(vs[:-1], vs[1:]):
            x, y = (a + c) / 2, (e + f) / 2
            if T.in_schnitt(x, y): continue
            Q = [T.W(p, q, HP.O) for p, q in ((a, e), (c, e), (c, f), (a, f))]; z = [T.nat(*q) for q in Q]
            if all(abs(T.jetzt(*q) - w) < .02 for q, w in zip(Q, z)): continue
            m.quad(*[(*q, w) for q, w in zip(Q, z)], "GELAENDE_GROUND")
    return m
