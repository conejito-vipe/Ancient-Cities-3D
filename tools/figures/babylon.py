"""Figures in Neo-Babylonian dress: python3 babylon.py <outdir> <names…>; python3 babylon.py <dir> pack  -> data/bab_walker.bin, data/bab_people.bin
Dress (sources: asien/babylon/daten/stufe_d.md): Herodotus 1.195 - a linen tunic reaching to the feet, a woollen tunic over it, a short white mantle,
local shoes, long hair bound with a headband (mitra), a seal and a carved staff with an apple, rose, lily or eagle on top; Neo-Babylonian and Assyrian
reliefs show fringed hems, rosette borders and full beards. Workers in short knee-length tunics, women in long dresses with a shawl (assumption from reliefs)."""
import os
import pickle
import sys

import bpy  # noqa: F401  (makes mathutils importable)
import numpy as np
from mathutils import Vector

import body as B
import cloth as C
import inka as I
import people as P

cos, sin, pi = np.cos, np.sin, np.pi
mix = lambda sex, age, uni: ({f"caucasian-{sex}-{age}": 1.0, f"universal-{sex}-{age}-averagemuscle-averageweight": 1.0 - uni, **({f"universal-{sex}-{age}-maxmuscle-averageweight": uni} if uni else {})})
B.SHAPES.update({"bmann": (mix("male", "young", 0), 1.68), "bstark": (mix("male", "young", .4), 1.70), "balt": (mix("male", "old", 0), 1.63), "bfrau": (mix("female", "young", 0), 1.56), "bkind": (mix("male", "child", 0), 1.14)})
HAIR = (.05, .035, .028)
GOLD, DARK, WHITE, RED, BLUE = [.72, .55, .22], [.10, .07, .06], [.88, .85, .78], [.55, .10, .08], [.12, .22, .45]


def paint(R, kind, f):
    """colours by position on the flat cloth: m=1 main tint, m=2 second tint, m=0 fixed colour"""
    x, z = R[:, 0], R[:, 2]; z0, z1 = z.min(), z.max(); h = (z - z0) / (z1 - z0); hw = np.abs(x).max(); c = np.ones((len(R), 3)); m = np.full(len(R), 1)
    def put(s, col, mask=0): c[s] = col; m[s] = mask
    if kind in ("fransen", "priester"):                          # border with rosettes above a fringe; the fringe in hanging strands
        put(h < .10, [1, 1, 1], 2); put((h < .035) & (np.floor(x / (.012 * f)) % 2 == 0), [.62, .58, .50] if kind == "priester" else DARK, 0 if kind == "priester" else 2)
        ros = (np.abs(h - .068) < .016) & (np.abs(((x / (.06 * f)) % 1) - .5) < .17); put(ros, GOLD); put(np.abs(h - .10) < .006, GOLD)
        put((np.abs(h - .94) < .02), [1, 1, 1], 2)
        if kind == "priester": c[m == 1] = WHITE; m[m == 1] = 0
    if kind == "schlicht":                                       # short work tunic, one coloured hem band
        put(np.abs(h - .045) < .02, [1, 1, 1], 2)
    if kind == "frau":
        put(h < .06, [1, 1, 1], 2); put(np.abs(h - .075) < .008, GOLD); put((h < .025) & (np.floor(x / (.012 * f)) % 2 == 0), DARK)
    return c, m


def beard(bd, col=HAIR, n=25, k=16):
    """full beard in rows of curls (reliefs): a shell laid on cheeks and jaw by rays from the head axis, hanging free below the chin"""
    s = I.scale(bd); R = bd.V[:B.NB]; t = I.tree([(R, B.BODY_F)]); (hx, hy, hz), L = P.head_info(bd); chin = bd.tail["jaw"][2] - .012; ax = hy + .010 * s
    V, cc = [], []; last = np.full(n, .06 * s)
    for j in range(k + 1):
        u = j / k; row = abs(sin(pi * j / 2.6))
        for i in range(n):
            a = pi * i / (n - 1); side = cos(a) ** 2; d = np.array([cos(a), -sin(a), 0.0])
            z = chin + (.050 + .035 * side) * s - u * (.160 - .085 * side ** .7) * s            # sides end at the jaw, the middle hangs to the chest
            o = np.array([0, ax, z]) + d * .30 * s; hit = t.ray_cast(Vector(o), Vector(-d), .30 * s)[0]; r = np.hypot(hit[0], hit[1] - ax) if hit else 0     # from outside: the outermost skin, not the mouth
            if z > chin: last[i] = max(r, .03 * s)
            r = max(r, last[i] * (1 - .25 * max(0, (chin - z) / (.10 * s))))
            th = (.009 + .024 * min(1, u * 1.4)) * s * (1 - .6 * side) + .005 * s * row
            V.append([d[0] * (r + th), ax + d[1] * (r + th), z]); cc.append(np.array(col) * (.6 + .6 * row) * (.85 + .3 * abs(sin(9 * a + 2 * j))))
    F = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(k) for i in range(n - 1)]
    V = np.array(V) @ bd.R["head"].T + bd.T["head"]; return V, F, np.array(cc), np.full(len(V), 4)


def stool(bd, Q):
    """low wooden stool under a seated figure"""
    R = bd.V[:B.NB]; q = Q[:B.NB]; hip = q[(R[:, 2] > .78 * I.scale(bd)) & (R[:, 2] < .95 * I.scale(bd))]; z = hip[:, 2].min() - .005; c = hip[:, :2].mean(0) + [0, .04]; wood = (.38, .25, .14); out = []
    out.append(I.lathe([(.001, 0), (.22, 0), (.22, -.04), (.001, -.04)], 4, at=[c[0], c[1], z], col=wood, R=B.rot((0, 0, 1), 45)))
    for sx in (-1, 1):
        for sy in (-1, 1): out.append(I.tube([[c[0] + sx * .12, c[1] + sy * .12, z - .04], [c[0] + sx * .14, c[1] + sy * .14, 0]], .018, 6, wood))
    return out


def staff(bd, S="R", h=1.42):
    """carved staff with a knob (Herodotus 1.195)"""
    a = I.hand(bd, S); wood = (.34, .22, .12); top = [a[0], a[1], max(h, a[2] + .12)]
    return [I.tube([[a[0], a[1] - .01, .01], top], .011, 7, wood), I.lathe([(.002, .05), (.028, .035), (.034, 0), (.022, -.03), (.002, -.035)], 12, at=top, col=GOLD)]


def jar(h, at, R=np.eye(3)):
    """storage jar with a narrow foot and two lugs, clay with a painted band"""
    pr = np.array([(.06, 0), (.12, .03), (.25, .18), (.33, .40), (.32, .58), (.23, .76), (.11, .86), (.10, .95), (.14, 1.0), (.12, .99), (.08, .90)]) * h
    def col(V):
        z = V[:, 2] / h; c = np.tile([.64, .46, .30], (len(V), 1)); c[np.abs(z - .62) < .03] = [.40, .20, .12]; return c
    parts = [I.lathe(pr, 24, col=col)]
    for sg in (1, -1): q = np.linspace(-1.1, 1.1, 7); parts.append(I.tube([[sg * (.30 + .05 * cos(t)) * h, 0, (.66 + .06 * sin(t)) * h] for t in q], .016 * h, 6, (.58, .40, .26)))
    return [(v @ np.array(R).T + at, f, c, m) for v, f, c, m in parts]


def dressed(bd, pose, wear, floor=True, frames=95):
    Q = bd.pose(B.pose(bd, **pose)); f = I.scale(bd); fl = [(np.array([[-2, -2, -.004], [2, -2, -.004], [2, 2, -.004], [-2, 2, -.004]], float), [[0, 1, 2, 3]])] if floor else None
    frau = wear.get("frau"); kurz = wear.get("kurz"); hem = wear.get("hem", .47 if kurz else .07) * f
    g = C.tunic(bd, hem, half=.46 if not kurz else .385, arm=.24, neck=.10, nx=62, nz=74); belt = (1.06 * f, .05 * f, .55)
    V = C.sim(bd, pose, g, belt=belt, extra=fl, frames=frames, bend=.12); V = P.smooth(V, g[1], 3); c, m = paint(g[0], wear.get("tuch", "frau" if frau else "schlicht" if kurz else "fransen"), f)
    b = np.abs(g[0][:, 2] - 1.06 * f) < .03 * f; c[b] = 1; m[b] = 2
    parts = [(V, g[1], c, m)]; cl = [(V, g[1])]
    if wear.get("mantel", not kurz):
        I.cape.F = [g[1]]; w = I.cape(bd, Q, [V], *((.66, .88) if frau else (.86, .96)))
        if not frau: cc = w[2].copy(); mm = w[3].copy(); keep = mm == 2; cc[keep] = WHITE; mm[keep] = 0; w = (w[0], w[1], cc, mm)
        parts.append(w); cl.append((w[0], w[1]))
    cs, ms = P.skin_colour(bd); sh = P.shoes(bd, Q, cs, ms) if not wear.get("barfuss") else []; hr = P.hair(bd, Q, wear.get("frisur", "bun" if frau else "long"), wear.get("haar", HAIR))
    parts += [hr, P.eyes(bd, Q)]
    if not frau and wear.get("band", True): parts.append(I.headband(bd, Q, hr, .020))
    if not frau and wear.get("bart", True): parts.append(beard(bd, wear.get("haar", HAIR)))
    vis = P.grow(P.visible(Q[:B.NB], B.BODY_F, cl, zr=np.where(bd.V[:B.NB, 2] > bd.head["neck01"][2] - .06, .03, .12)), B.BODY_F, 1); Vb, Fb, u = P.take(Q[:B.NB], B.BODY_F, vis); parts.append((Vb, Fb, cs[u], ms[u])); parts += sh
    return parts, Q, cl


SITZ, KNIE = I.SITZ, I.KNIE
STAND = {
    "buerger_stab": ("bmann", dict(legL=(4, 5), legR=(-3, 5), kneeR=3, armL=(11, 4, 10), elbL=28, armR=(16, 20, 10), elbR=62, curlR=48, head=(2, 0, -12)), dict()),
    "buerger_spricht": ("bstark", dict(legL=(-6, 5), legR=(8, 5), kneeR=6, armL=(12, -4, 0), elbL=22, armR=(46, 62, 0), elbR=14, curlR=6, spine=(0, 0, -8), head=(-3, 0, -14)), dict(mantel=False)),
    "priester": ("balt", dict(legL=(3, 5), legR=(-2, 5), armL=(16, 30, 10), elbL=70, armR=(16, 30, 10), elbR=70, head=(6, 0, 0)), dict(tuch="priester", mantel=False, band=False, frisur="bald", haar=(.30, .29, .28))),
    "alter": ("balt", dict(legL=(3, 5), legR=(-2, 5), armL=(14, 10, 20), elbL=78, armR=(14, 24, 0), elbR=58, curlR=46, spine=(13, 0, 0), head=(-4, 0, 12)), dict(haar=(.36, .35, .34))),
    "arbeiter": ("bstark", dict(legL=(4, 6), legR=(-4, 6), armL=(10, 2, 0), elbL=18, armR=(12, 10, 0), elbR=30, head=(0, 0, 10)), dict(kurz=True, barfuss=True, bart=True)),
    "arbeiter_traegt": ("bstark", dict(legL=(8, 4), legR=(-8, 4), armL=(12, 22, 30), elbL=96, armR=(12, 22, 30), elbR=96, spine=(12, 0, 0), head=(-6, 0, -10)), dict(kurz=True, barfuss=True)),
    "haendler_sitzt": ("bmann", dict(SITZ, armL=(14, 28, 10), elbL=48, armR=(14, 26, 10), elbR=52, spine=(10, 0, 0), head=(-6, 0, 8)), dict(kurz=True, hem=.55)),
    "frau_schal": ("bfrau", dict(armL=(12, 14, 20), elbL=78, armR=(12, 12, 20), elbR=70, legR=(5, 4), kneeR=8, head=(4, 0, 14)), dict(frau=True)),
    "frau_steht": ("bfrau", dict(armL=(11, 4, 10), elbL=24, armR=(14, 20, 10), elbR=60, legL=(3, 4), legR=(-2, 4), head=(-4, 0, -16)), dict(frau=True, mantel=False)),
    "frau_kniet": ("bfrau", dict(KNIE, armL=(14, 44, 10), elbL=30, armR=(14, 46, 10), elbR=30, spine=(24, 0, 0), head=(4, 0, 0)), dict(frau=True, mantel=False)),
    "kind": ("bkind", dict(legL=(8, 5), legR=(-8, 4), kneeR=8, armL=(14, 25, 0), elbL=35, armR=(20, -10, 0), elbR=20, head=(-10, 0, 10)), dict(kurz=True, hem=.44, barfuss=True, bart=False, band=False, frisur="short")),
}


def props(name, bd, Q, cl):
    out = []
    if name in ("buerger_stab", "alter"): out += staff(bd, "R", 1.45 if name == "buerger_stab" else 1.20)
    if name == "haendler_sitzt": out += stool(bd, Q)
    if name == "arbeiter_traegt":
        b = bd.joint("spine01"); hit = I.tree(cl).ray_cast(Vector((0, b[1] + 1, b[2])), Vector((0, -1, 0)), 2)[0]; y = hit[1] if hit else b[1] + .12; out += jar(.60, np.array([0, y + .20, b[2] - .30]), B.rot((1, 0, 0), 8))
    if name == "frau_kniet":                                     # saddle quern with a rubbing stone (grinding grain)
        h = (I.hand(bd, "L") + I.hand(bd, "R")) / 2; base = I.lathe([(.001, .07), (.20, .07), (.22, .03), (.20, 0), (.001, 0)], 16, at=[h[0], h[1] - .02, 0], col=[.42, .40, .38], ob=.45); out += [base, I.lathe([(.001, .05), (.08, .045), (.09, .02), (.08, 0), (.001, 0)], 12, at=[h[0], h[1] - .02, h[2] - .05], col=[.50, .48, .45], ob=.6)]
    return out


def stand(name):
    kind, pose, wear = STAND[name]; bd = B.make(kind); pose = pose if name == "haendler_sitzt" else I.grounded(bd, pose)
    parts, Q, cl = dressed(bd, pose, wear, floor=name != "haendler_sitzt"); return parts + props(name, bd, Q, cl)


N = I.N
WALK = {"geht_mann": ("bmann", dict(), 1.0, "frei"), "geht_frau": ("bfrau", dict(frau=True), .85, "frei"), "geht_arbeiter": ("bstark", dict(kurz=True, krug=True), .9, "last")}


def walk(name):
    kind, o, k, arms = WALK[name]; bd = B.make(kind); f = I.scale(bd); move = 34; total = move + 2 * N; path = lambda fr: I.grounded(bd, I.gait(2 * pi * (fr - move) / N, k, arms)); frau, kurz = o.get("frau"), o.get("kurz")
    g = C.tunic(bd, (.47 if kurz else .09) * f, half=.385 if kurz else .46, arm=.24, neck=.10, nx=62, nz=74); out = C.sim(bd, None, g, belt=(1.06 * f, .05 * f, .55), frames=total, move=move, path=path, friction=10, bend=.12)
    cc, cm = paint(g[0], "frau" if frau else "schlicht" if kurz else "fransen", f); b = np.abs(g[0][:, 2] - 1.06 * f) < .03 * f; cc[b] = 1; cm[b] = 2
    fr = list(range(total - N + 1, total + 1, 2)); cl = [P.smooth(out[i], g[1], 3) for i in fr]; zr = np.where(bd.V[:B.NB, 2] > bd.head["neck01"][2] - .06, .03, .12); cs, ms = P.skin_colour(bd); vis = np.zeros(B.NB, bool); Fr = []; rigid = None
    for i, n in enumerate(fr):
        Q = bd.pose(B.pose(bd, **path(n))); c2, m2 = cs.copy(), ms.copy(); sh = P.shoes(bd, Q, c2, m2); layers = [(cl[i], g[1])]; hr = P.hair(bd, Q, "bun" if frau else "long", HAIR)
        extra = [hr, P.eyes(bd, Q)]
        if not frau: extra += [I.headband(bd, Q, hr, .020), beard(bd)]
        T = lambda V, b="spine01": (V - bd.T[b]) @ bd.R[b]; U = lambda V, b="spine01": V @ bd.R[b].T + bd.T[b]       # carried things follow the upper back
        if rigid is None and (o.get("krug") or not kurz):
            if o.get("krug"):
                b = bd.joint("spine01"); hit = I.tree(layers).ray_cast(Vector((0, b[1] + 1, b[2])), Vector((0, -1, 0)), 2)[0]; things = jar(.60, np.array([0, hit[1] + .20, b[2] - .30]), B.rot((1, 0, 0), 8))
            else:
                I.cape.F = [g[1]]; w = I.cape(bd, Q, [cl[i]], *((.66, .88) if frau else (.86, .96)))
                if not frau: c3 = w[2].copy(); m3 = w[3].copy(); keep = m3 == 2; c3[keep] = WHITE; m3[keep] = 0; w = (w[0], w[1], c3, m3)
                things = [w]
            rigid = [(T(v), t, c, m) for v, t, c, m in things]
        if rigid: extra += [(U(v), t, c, m) for v, t, c, m in rigid]
        if rigid and not o.get("krug"): layers.append((extra[-1][0], extra[-1][1]))
        vis |= P.visible(Q[:B.NB], B.BODY_F, layers, zr=zr); Fr.append((Q, sh, extra))
    vis = P.grow(vis, B.BODY_F, 1); _, Fb, u = P.take(Fr[0][0][:B.NB], B.BODY_F, vis); st = lambda get: np.stack([get(i) for i in range(len(fr))])
    parts = [(st(lambda i: cl[i]), g[1], cc, cm), (st(lambda i: Fr[i][0][u]), Fb, c2[u], m2[u])]
    for j, e in enumerate(Fr[0][2]): parts.append((st(lambda i: Fr[i][2][j][0]), e[1], e[2], e[3]))
    for j in (0, 1): s = Fr[0][1][j]; parts.append((st(lambda i: Fr[i][1][j][0]), s[1], s[2], s[3]))
    return parts


if __name__ == "__main__":
    out, names = sys.argv[1], sys.argv[2:]
    if names == ["pack"]:
        sys.argv = [sys.argv[0], out, os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"), "none"]; import pack as K
        ld = lambda n: pickle.load(open(f"{out}/{n}.pkl", "rb")); D = sys.argv[2]
        p = K.Pack(); p.add("geht_mann", ld("geht_mann"), [11000, 2600, 550]); p.save(f"{D}/bab_walker.bin"); p = K.Pack()
        for n in ("geht_mann", "geht_frau", "geht_arbeiter"): p.add(n, ld(n), [4200, 1400, 380])
        for n in STAND: p.add(n, ld(n), [9000, 2300, 380])
        p.save(f"{D}/bab_people.bin")
    else:
        for n in names or list(STAND) + list(WALK):
            q = walk(n) if n in WALK else stand(n); pickle.dump(q, open(f"{out}/{n}.pkl", "wb")); print(n, sum(len(x[2]) for x in q), flush=True)
