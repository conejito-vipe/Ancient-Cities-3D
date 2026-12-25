"""Figures in Inca dress and llamas: python3 inka.py <outdir> <names…>; python3 inka.py <dir> pack  -> data/inka_walker.bin, data/inka_people.bin
Dress (sources: suedamerika/machu-picchu/daten/stufe_f.md): men uncu (sleeveless tunic to just above the knee), headband, coca bag, yacolla (mantle), sandals;
women anaku (ankle-length dress) with chumpi (wide belt) and lliclla (shoulder cloth) held by a tupu pin, hair in two tresses."""
import os
import pickle
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import body as B
import cloth as C
import people as P

cos, sin, pi = np.cos, np.sin, np.pi
mix = lambda sex, age, uni: ({f"asian-{sex}-{age}": .75, f"caucasian-{sex}-{age}": .25, f"universal-{sex}-{age}-averagemuscle-averageweight": 1.0 - uni, **({f"universal-{sex}-{age}-maxmuscle-averageweight": uni} if uni else {})})
B.SHAPES.update({"imann": (mix("male", "young", 0), 1.60), "istark": (mix("male", "young", .4), 1.64), "ialt": (mix("male", "old", 0), 1.56), "ifrau": (mix("female", "young", 0), 1.50), "ialtf": (mix("female", "old", 0), 1.47), "ikind": (mix("male", "child", 0), 1.12)})
HAIR = (.045, .032, .026)
RED, BLACK, WHITE, OCHRE, GREEN = [.50, .07, .06], [.06, .045, .04], [.86, .82, .72], [.74, .50, .16], [.22, .32, .20]


def scale(bd): return P.head_info(bd)[0][2] / 1.557


def grounded(bd, p):
    z = bd.pose(B.pose(bd, **p))[:B.NB, 2].min(); return dict(p, at=(0, 0, -z))


def paint(R, kind, f):
    """colours by position on the flat, unworn cloth"""
    x, z = R[:, 0], R[:, 2]; z0, z1 = z.min(), z.max(); h = (z - z0) / (z1 - z0); hw = np.abs(x).max(); c = np.ones((len(R), 3)); m = np.full(len(R), 1); u = np.abs(x) / hw
    def put(s, col, mask=0): c[s] = col; m[s] = mask
    if kind == "alltag":                                         # plain cloth, narrow patterned border at hem and neck
        put(h < .115, [1, 1, 1], 2); put((h > .035) & (h < .08) & (np.floor(x / (.055 * f)) % 2 == 0), BLACK); put((np.abs(h - .135) < .008), WHITE)
    if kind == "streifen":
        put(np.abs(u - .55) < .05, [1, 1, 1], 2); put(np.abs(u - .72) < .03, BLACK); put(h < .05, [1, 1, 1], 2)
    if kind == "schach":                                         # black and white squares with a red yoke, zigzag at the hem (Met 2017.674)
        n = 5; q = (np.floor((x + hw) / hw * n) + np.floor((1 - h) * 11)) % 2 == 0; put(q, BLACK); put(~q, WHITE); put(h > .985 - .36 * np.maximum(0, .62 - u) / .62, RED); put(h < .03, OCHRE)
    if kind == "tocapu":                                         # one belt of tocapu squares on a dark ground
        put(h > -1, [.33, .08, .07]); b = np.abs(h - .52) < .085; k = (np.floor((x + hw) / (hw / 5)) + 2 * (h > .52)).astype(int) % 5; pal = np.array([OCHRE, BLACK, WHITE, RED, GREEN]); c[b] = pal[k[b]]; put(np.abs(np.abs(h - .52) - .088) < .012, OCHRE); put(h < .04, OCHRE)
    if kind == "anaku":
        put(h < .05, [1, 1, 1], 2); put(np.abs(h - .065) < .008, BLACK)
    return c, m


def tree(parts):
    V, F, o = [], [], 0
    for p in parts: V.append(p[0]); F += [[i + o for i in q] for q in p[1]]; o += len(p[0])
    return BVHTree.FromPolygons([tuple(v) for v in np.vstack(V)], F)


def band(t, c, e1, e2, w, n=72, off=.006, col=(1, 1, 1), mask=2, checks=0, sm=3):
    """woven band laid round the dressed body in the plane e1, e2 through c"""
    c, e1, e2 = (np.array(v, float) for v in (c, e1, e2)); e1 /= np.linalg.norm(e1); e2 -= e1 * (e2 @ e1); e2 /= np.linalg.norm(e2); ax = np.cross(e1, e2); r = np.zeros(n); th = np.linspace(0, 2 * pi, n, endpoint=False)
    for i, a in enumerate(th):
        d = e1 * cos(a) + e2 * sin(a); best = 0
        for s in (-.4, 0, .4):
            hit = t.ray_cast(Vector(c + d * 1.2 + ax * s * w), Vector(-d), 1.2)[0]
            if hit: best = max(best, (np.array(hit) - c - ax * s * w) @ d)
        r[i] = best
    for _ in range(sm): r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2)
    V, cc, mm = [], [], []
    for s, o in ((-.5, .001), (-.42, off), (0, off * 1.25), (.42, off), (.5, .001)):
        for i, a in enumerate(th):
            V.append(c + (e1 * cos(a) + e2 * sin(a)) * (r[i] + o) + ax * s * w); k = checks and abs(s) < .3 and int(i * checks / n) % 2; cc.append(BLACK if k else col); mm.append(0 if k else mask)
    F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(4) for i in range(n)]
    return np.array(V), F, np.array(cc, float), np.array(mm)


def lathe(prof, n=22, at=(0, 0, 0), col=None, R=np.eye(3), ob=1.0):
    V = [[r * cos(a), r * sin(a) * ob, z] for r, z in prof for a in np.linspace(0, 2 * pi, n, endpoint=False)]; F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)]
    V = np.array(V); c = col(V) if callable(col) else np.tile(col, (len(V), 1)); return V @ np.array(R).T + at, F, c, np.zeros(len(V), int)


def tube(pts, r, n=8, col=(.4, .3, .2), mask=0):
    pts = np.array(pts, float); r = np.broadcast_to(r, len(pts)); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; V = []
    for p, t, q in zip(pts, T, r):
        a = np.cross(t, [.31, .95, .05] if abs(t[1]) < .9 else [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(t, a); V += [p + (a * cos(k) + b * sin(k)) * q for k in np.linspace(0, 2 * pi, n, endpoint=False)]
    F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(pts) - 1) for i in range(n)] + [list(range(n)), list(range((len(pts) - 1) * n, len(pts) * n))]
    return np.array(V), F, np.tile(np.array(col, float), (len(V), 1)), np.full(len(V), mask)


def urpu(h, at, R=np.eye(3)):
    """pointed-base jar, cream with bands (Met 1978.412.68), height h"""
    pr = np.array([(.02, 0), (.10, .05), (.24, .15), (.36, .29), (.385, .40), (.34, .52), (.22, .61), (.11, .66), (.09, .74), (.095, .86), (.14, .95), (.20, 1.0), (.17, .985), (.08, .87)]) * h
    def col(V):
        z = V[:, 2] / h; a = np.arctan2(V[:, 1], V[:, 0]); c = np.tile([.60, .33, .20], (len(V), 1)); b = (z > .2) & (z < .60); c[b] = [.74, .62, .45]; k = b & (np.abs(((a / pi * 5) % 1) - .5) < .2); c[k] = BLACK; c[(np.abs(z - .62) < .03)] = [.35, .10, .07]; return c
    parts = [lathe(pr, 26, col=col)]
    for sg in (1, -1): a = np.linspace(-1.2, 1.2, 8); parts.append(tube([[sg * (.37 + .06 * cos(k)) * h, 0, (.36 + .07 * sin(k)) * h] for k in a], .018 * h, 6, (.55, .30, .18)))
    return [(v @ np.array(R).T + at, f, c, m) for v, f, c, m in parts]


def cape(bd, Q, layers, back=.80, front=.93, nth=132, ns=44, loose=.03):
    """lliclla: cloth over both shoulders, closed at the breast"""
    pts = np.concatenate([Q[:B.NB]] + [np.asarray(v) for v in layers]); sh = (bd.joint("upperarm01.L") + bd.joint("upperarm01.R")) / 2; s = scale(bd); nk = bd.joint("neck01"); th = np.linspace(-pi, pi, nth, endpoint=False); c = np.array([nk[0], nk[1] - .01]); zs = np.arange(.4 * s, sh[2] + .02 * s, .03); Rr = np.zeros((len(zs), nth))
    for k, z in enumerate(zs):
        q = pts[abs(pts[:, 2] - z) < .035][:, :2]; Rr[k] = C._hull_r(q, c, th) if len(q) > 5 else Rr[k - 1]
    for k in range(len(zs) - 2, -1, -1): Rr[k] = np.maximum(Rr[k], Rr[k + 1] * .97)
    for _ in range(3): Rr = (np.roll(Rr, 1, 1) + Rr + np.roll(Rr, -1, 1)) / 3
    V = np.zeros((ns + 1, nth, 3)); zt = sh[2] + .105 * s
    for i, t in enumerate(th):
        d = np.array([cos(t), sin(t)]); fr = max(0, -sin(t)) ** 3; r1 = np.interp(sh[2] - .06 * s, zs, Rr[:, i]) + loose; hem = (back + (front - back) * fr + .025 * sin(9 * t)) * s; prof = [[.078 * s + (r1 - .078 * s) * u, zt - .035 * fr - .165 * s * u ** 2.2] for u in np.linspace(0, 1, 14)]
        prof += [[np.interp(z, zs, Rr[:, i]) + loose, z] for z in np.linspace(prof[-1][1], hem, 40)[1:]]; prof = np.array(prof); L = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]; u = np.linspace(0, L[-1], ns + 1); r = np.interp(u, L, prof[:, 0]); z = np.interp(u, L, prof[:, 1])
        r = r + .012 * np.minimum(1, u / .3) * (1 + sin(15 * t + 3 * z)); V[:, i] = np.stack([c[0] + r * d[0], c[1] + r * d[1], z], 1)
    F = [[j * nth + i, (j + 1) * nth + i, (j + 1) * nth + (i + 1) % nth, j * nth + (i + 1) % nth] for j in range(ns) for i in range(nth)]; V = V.reshape(-1, 3)
    W = C.settle([(Q[:B.NB], B.BODY_F)] + [(v, f) for v, f in zip(layers, cape.F)], (V, F), frames=55, friction=16, bend=.5, tension=25, pin=list(range(nth))); W = P.smooth(W, F, 4); row = np.arange(len(V)) // nth; cc = np.ones((len(V), 3)); m = np.full(len(V), 2); k = np.abs(row - ns * .84) < 1.6; cc[k] = BLACK; k = np.abs(row - ns * .93) < 1.6; cc[k] = WHITE; m[k] = 0; m[np.abs(row - ns * .84) < 1.6] = 0
    return W, F, cc, m


def tresses(bd, Q, cloths, col=HAIR):
    s = scale(bd); hd = bd.R["head"]; t = tree([(Q[:B.NB], B.BODY_F)] + cloths); out = []; z0 = bd.head["head"][2] + .035 * s
    for sg in (1, -1):
        top = hd @ np.array([sg * .035 * s, bd.head["head"][1] + .085 * s, z0]) + bd.T["head"]; pts = [top]
        for k in range(1, 15):
            z = top[2] - k * .032 * s; x = top[0] + sg * .012 * min(k, 5) / 5; hit = t.ray_cast(Vector((x, top[1] + .5, z)), Vector((0, -1, 0)), 1.0)[0]; y = (hit[1] if hit else pts[-1][1]) + .012; pts.append([x, pts[-1][1] * .35 + y * .65 if k > 1 else max(y, top[1] - .01), z])
        n = 60; pts = np.array(pts); q = np.linspace(0, len(pts) - 1, n); pp = np.stack([np.interp(q, range(len(pts)), pts[:, a]) for a in range(3)], 1); r = (.0135 + .0035 * np.abs(sin(q * 3.1))) * np.interp(q, [0, 11, 14], [1.1, .9, .35]); v, f, c, m = tube(pp, r, 8, col, 4); c = c * (.7 + .5 * np.repeat(np.abs(sin(q * 3.1)), 8))[:, None]; out.append((v, f, c, m))
    return out


def tupu(bd, cl):
    s = scale(bd); nk = bd.joint("neck01"); hit = tree(cl).ray_cast(Vector((nk[0], nk[1] - 1, nk[2] - .10 * s)), Vector((0, 1, 0)), 2)[0]; p = np.array(hit if hit else nk) + [0, -.012, 0]
    disc = lathe([(.001, .003), (.024, .002), (.024, -.002), (.001, -.003)], 14, col=[.72, .52, .24], R=B.rot((1, 0, 0), 90), at=p + [.02, 0, .03]); return [disc, tube([p + [.02, 0, .03], p + [-.05, -.004, -.05]], .0035, 5, (.72, .52, .24))]


def dressed(bd, pose, wear, floor=True, frames=95):
    Q = bd.pose(B.pose(bd, **pose)); f = scale(bd); fl = [(np.array([[-2, -2, -.004], [2, -2, -.004], [2, 2, -.004], [-2, 2, -.004]], float), [[0, 1, 2, 3]])] if floor else None
    frau = wear.get("frau"); hem = wear.get("hem", .07 if frau else .47) * f
    g = C.tunic(bd, hem, half=.46 if frau else .385, arm=.24, neck=.10, nx=62, nz=74); belt = (1.09 * f, .06 * f, .55) if frau else None
    V = C.sim(bd, pose, g, belt=belt, extra=fl, frames=frames, bend=.12); V = P.smooth(V, g[1], 3); c, m = paint(g[0], wear.get("tuch", "anaku" if frau else "alltag"), f)
    if frau: b = np.abs(g[0][:, 2] - 1.09 * f) < .042 * f; c[b] = 1; m[b] = 2; k = b & (np.abs(g[0][:, 2] - 1.09 * f) < .018 * f) & (np.floor(g[0][:, 0] / .03) % 2 == 0); c[k] = BLACK; m[k] = 0
    parts = [(V, g[1], c, m)]; cl = [(V, g[1])]
    if wear.get("lliclla", frau): cape.F = [g[1]]; w = cape(bd, Q, [V], *wear.get("lang", (.80, .95))); parts.append(w); cl.append((w[0], w[1])); parts += tupu(bd, cl)
    if wear.get("yacolla"): W, F = P.mantle(bd, Q, cl, length=.86); cl.append((W, F)); cc = np.ones((len(W), 3)); mm = np.full(len(W), 2); r = np.arange(len(W)) // 45; k = np.abs(r - 55) < 1.6; cc[k] = WHITE; mm[k] = 0; parts.append((W, F, cc, mm))
    cs, ms = P.skin_colour(bd); sh = P.shoes(bd, Q, cs, ms) if not wear.get("barfuss") else []; hr = P.hair(bd, Q, "long" if frau else "short", wear.get("haar", HAIR))
    if frau: k = len(hr[0]) - 17 * 28; hr = (hr[0][:k], [q for q in hr[1] if max(q) < k], hr[2][:k], hr[3][:k]); parts += tresses(bd, Q, cl, wear.get("haar", HAIR))
    parts += [hr, P.eyes(bd, Q)]
    if not frau or wear.get("band"): parts.append(headband(bd, Q, hr))
    if wear.get("chuspa"): parts += chuspa(bd, Q, cl)
    vis = P.grow(P.visible(Q[:B.NB], B.BODY_F, cl, zr=np.where(bd.V[:B.NB, 2] > bd.head["neck01"][2] - .06, .03, .12)), B.BODY_F, 1); Vb, Fb, u = P.take(Q[:B.NB], B.BODY_F, vis); parts.append((Vb, Fb, cs[u], ms[u])); parts += sh
    return parts, Q, cl


def headband(bd, Q, hr, w=.024):
    (hx, hy, hz), L = P.head_info(bd); R = bd.R["head"]; c = R @ np.array([0, hy + .012, hz + L * .70]) + bd.T["head"]; return band(tree([(Q[:B.NB], B.BODY_F), (hr[0], hr[1])]), c, R @ np.array([1., 0, 0]), R @ np.array([0, 1., .16]), w, n=56, off=.004, checks=28)


def chuspa(bd, Q, cl, n=60):
    s = scale(bd); a, b = bd.joint("upperarm01.R"), bd.joint("upperleg01.L"); c = (a + b) / 2 + [0, 0, .04 * s]; e = np.array([a[0] - b[0] * 1.9, 0, a[2] - b[2] + .1]); st = band(tree([(Q[:B.NB], B.BODY_F)] + cl), c, e, [0, 1, 0], .016, n=n, off=.005, sm=6)
    p = st[0][2 * n + n // 2] + [.012, -.01, -.02]; V, F, cc = [], [], []                 # bag hangs at the lowest point of the strap, left hip
    for j, z in enumerate(np.linspace(0, -.17, 8)):
        for i in range(16):
            t = 2 * pi * i / 16; bl = .020 * sin(pi * min(1, (j + .6) / 7.6)); V.append(p + [bl * cos(t) + .004 * np.sign(cos(t)), .078 * sin(t), z]); cc.append([RED, OCHRE, BLACK, RED, WHITE, RED, OCHRE, RED][j])
    F = [[j * 16 + i, j * 16 + (i + 1) % 16, (j + 1) * 16 + (i + 1) % 16, (j + 1) * 16 + i] for j in range(7) for i in range(16)] + [list(range(112, 128))]; return [st, (np.array(V), F, np.array(cc, float), np.zeros(len(V), int))]


def bundle(bd, Q, cl):
    """load in a carrying cloth on the back"""
    s = scale(bd); b = bd.joint("spine01"); t = tree(cl); hit = t.ray_cast(Vector((0, b[1] + 1, b[2] + .06)), Vector((0, -1, 0)), 2)[0]; y = (hit[1] if hit else b[1] + .12); u, v = np.meshgrid(np.linspace(0, 2 * pi, 28, endpoint=False), np.linspace(0, pi, 18)); d = np.stack([cos(u) * sin(v), sin(u) * sin(v), cos(v)], -1).reshape(-1, 3); r = 1 + .07 * sin(5 * d[:, 0] + 2) * sin(4 * d[:, 2]) + .05 * sin(9 * d[:, 1] + 3 * d[:, 0])
    V = d * r[:, None] * np.array([.23, .15, .17]) * s + [0, y + .10 * s, b[2] + .06]; F = [[j * 28 + i, (j + 1) * 28 + i, (j + 1) * 28 + (i + 1) % 28, j * 28 + (i + 1) % 28] for j in range(17) for i in range(28)]; c = np.ones((len(V), 3)); m = np.full(len(V), 2); k = np.abs(d[:, 0] * .23 + .0) % .09 < .02; c[k] = RED; m[k] = 0
    return [(V, F, c, m)]


def hand(bd, S): return bd.joint("wrist." + S, end="tail")


SITZ = dict(legL=(84, 8), legR=(84, 7), kneeL=84, kneeR=84, at=(0, 0, -.40))
KNIE = dict(legL=(58, 7), legR=(56, 7), kneeL=148, kneeR=146, footL=-38, footR=-38)
STAND = {
    "mann_uncu": ("imann", dict(legL=(4, 5), legR=(-3, 5), kneeR=3, armL=(11, 4, 10), elbL=28, armR=(13, 18, 15), elbR=60, head=(2, 0, -16)), dict(chuspa=True)),
    "mann_zeigt": ("istark", dict(legL=(-6, 5), legR=(8, 5), kneeR=6, armL=(12, -4, 0), elbL=22, armR=(46, 62, 0), elbR=14, curlR=6, spine=(0, 0, -8), head=(-3, 0, -14)), dict(tuch="streifen")),
    "mann_yacolla": ("imann", dict(legL=(5, 5), legR=(-3, 4), armL=(14, 10, 20), elbL=70, armR=(10, 6, 0), elbR=22, head=(0, 0, 12)), dict(tuch="tocapu", yacolla=True)),
    "mann_wache": ("istark", dict(legL=(2, 7), legR=(-2, 7), armL=(10, 2, 0), elbL=14, armR=(22, 38, 0), elbR=62, curlR=48, head=(-2, 0, 6)), dict(tuch="schach", yacolla=True)),
    "alter": ("ialt", dict(legL=(3, 5), legR=(-2, 5), armL=(14, 10, 20), elbL=78, armR=(14, 24, 0), elbR=58, curlR=46, spine=(13, 0, 0), head=(-4, 0, 12)), dict(yacolla=True, haar=(.34, .33, .32))),
    "frau_lliclla": ("ifrau", dict(armL=(12, 14, 20), elbL=78, armR=(12, 12, 20), elbR=70, legR=(5, 4), kneeR=8, head=(4, 0, 14)), dict(frau=True)),
    "frau_last": ("ifrau", dict(armL=(12, 22, 30), elbL=96, armR=(12, 22, 30), elbR=96, legL=(8, 4), legR=(-8, 4), spine=(12, 0, 0), head=(-6, 0, -10)), dict(frau=True)),
    "frau_spinnt": ("ifrau", dict(armL=(16, 34, 0), elbL=92, armR=(16, 28, 0), elbR=40, legL=(3, 4), legR=(-2, 4), head=(12, 0, -8)), dict(frau=True, lliclla=False)),
    "frau_kniet": ("ifrau", dict(KNIE, armL=(14, 44, 10), elbL=30, armR=(14, 46, 10), elbR=30, spine=(24, 0, 0), head=(4, 0, 0)), dict(frau=True, lliclla=False)),
    "frau_webt": ("ialtf", dict(legL=(88, 5), legR=(88, 5), kneeL=6, kneeR=6, footL=6, footR=6, armL=(16, 40, 0), elbL=56, armR=(16, 44, 0), elbR=50, spine=(8, 0, 0), head=(16, 0, 0)), dict(frau=True, lliclla=False, haar=(.16, .15, .15))),
    "bauer": ("istark", dict(legL=(34, 5), kneeL=48, legR=(-12, 6), kneeR=10, armL=(20, 46, 0), elbL=46, armR=(20, 34, 0), elbR=52, curl=52, spine=(16, 0, 0), head=(8, 0, 0)), dict(tuch="streifen", hem=.52)),
    "sitz_mann": ("imann", dict(SITZ, armL=(14, 28, 10), elbL=48, armR=(14, 26, 10), elbR=52, spine=(10, 0, 0), head=(-6, 0, 8)), dict(hem=.55)),
    "kind": ("ikind", dict(legL=(8, 5), legR=(-8, 4), kneeR=8, armL=(14, 25, 0), elbL=35, armR=(20, -10, 0), elbR=20, head=(-10, 0, 10)), dict(tuch="alltag", hem=.44, barfuss=True)),
}


def props(name, bd, Q, cl):
    s = scale(bd); out = []; wood = (.36, .24, .13)
    if name == "mann_wache": h = hand(bd, "R"); out += [tube([[h[0], h[1], .01], [h[0], h[1], 1.75]], .013, 8, wood), lathe([(.004, .06), (.035, .045), (.05, .02), (.075, 0), (.05, -.02), (.035, -.045), (.004, -.06)], 12, at=[h[0], h[1], 1.76], col=[.66, .46, .22])]
    if name == "alter": h = hand(bd, "R"); out.append(tube([[h[0], h[1] - .04, .01], [h[0], h[1], h[2] + .08]], .012, 7, wood))
    if name == "frau_last": out += bundle(bd, Q, cl)
    if name == "frau_spinnt":
        a, b = hand(bd, "L"), hand(bd, "R"); q = [b[0], b[1] - .03, b[2] - .42]; out += [tube([a, b, q], .0025, 4, WHITE), lathe([(.003, .12), (.018, .06), (.016, .02), (.004, -.01), (.035, -.02), (.035, -.03), (.003, -.09)], 10, at=q, col=[.6, .45, .3]), lathe([(.002, .07), (.035, .05), (.045, 0), (.03, -.05), (.002, -.06)], 10, at=a, col=[.8, .76, .68])]
    if name == "frau_webt":
        w = bd.joint("spine05") if "spine05" in bd.R else bd.joint("spine04"); y0, z0 = w[1] - .20, .30; y1, z1 = -1.55, .62; n, k = 40, 13; V = [[(i / (k - 1) - .5) * .42, y0 + (y1 - y0) * j / n, z0 + (z1 - z0) * j / n] for j in range(n + 1) for i in range(k)]; F = [[j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1] for j in range(n) for i in range(k - 1)]
        c = [([RED, OCHRE, WHITE, BLACK, RED, GREEN, RED, GREEN, RED, BLACK, WHITE, OCHRE, RED][i] if j < 15 or i % 2 == 0 else [.80, .74, .62]) for j in range(n + 1) for i in range(k)]; out.append((np.array(V), F, np.array(c, float), np.zeros(len(V), int)))
        for t in (0, .36, .46, 1): y, z = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t; out.append(tube([[-.27, y, z], [.27, y, z]], .013, 8, wood))
        for sg in (1, -1): out.append(tube([[sg * .25, y1, z1], [0, y1 - .22, z1 + .03]], .006, 5, (.55, .45, .3))); out.append(tube([[sg * .25, y0, z0], [sg * .20, w[1] + .02, .22]], .008, 5, RED))
        out.append(tube([[0, y1 - .22, -.02], [0, y1 - .22, 1.0]], .035, 10, wood))
    if name == "bauer":                                          # chaquitaclla, foot plough
        a, b = hand(bd, "R"), hand(bd, "L"); d = (a - b) if a[2] > b[2] else (b - a); f = bd.joint("foot.L"); foot = np.array([f[0] * .4, f[1] - .10, .02]); top = (a + b) / 2; ax = (top - foot) / np.linalg.norm(top - foot); out += [tube([foot - ax * .06, foot + ax * .5, top, top + ax * .28], [.028, .026, .022, .020], 9, wood), tube([foot + ax * .28 - [.05, 0, 0], foot + ax * .28 + [.16, -.02, 0]], .017, 7, wood), tube([top - [.10, .0, 0], top + [.12, .02, .0]], .013, 7, wood), tube([foot + ax * .02, foot - ax * .20], [.03, .012], 6, (.55, .40, .20))]
    return out


def stand(name):
    kind, pose, wear = STAND[name]; bd = B.make(kind); pose = pose if name == "sitz_mann" else grounded(bd, pose)
    if name == "frau_webt": pose["at"] = (0, 0, pose["at"][2] + .0)
    parts, Q, cl = dressed(bd, pose, wear, floor=name != "sitz_mann"); return parts + props(name, bd, Q, cl)


N = 28


def gait(ph, k=1.0, arms="frei"):
    p = {}
    for S, q in (("L", ph), ("R", ph + pi)):
        A = 21 * k; p["leg" + S] = (A * cos(q) + 2, 3); p["knee" + S] = 5 + 50 * k * max(0, -sin(q - .35)) ** 1.4 + 9 * max(0, sin(q + .2)) ** 3; p["foot" + S] = -14 * max(0, -cos(q)) ** 2 * (sin(q) > -.6) + 10 * max(0, cos(q)) ** 3
        if arms == "frei": p["arm" + S] = (10, -20 * k * cos(q) + 2, 0); p["elb" + S] = 18 + 12 * max(0, -cos(q))
        else: p["arm" + S] = (12, 22, 30); p["elb" + S] = 98
    lean = 3 if arms == "frei" else 12; p["spine"] = (lean, 0, (5 if arms == "frei" else 2) * cos(ph)); p["head"] = (-lean + 1, 0, -(4 if arms == "frei" else 1.5) * cos(ph)); return p


WALK = {"geht_mann": ("imann", dict(chuspa=True), 1.0, "frei"), "geht_frau": ("ifrau", dict(frau=True, last=True), .85, "last"), "geht_mann2": ("istark", dict(tuch="streifen", krug=True), .9, "last")}


def walk(name):
    kind, o, k, arms = WALK[name]; bd = B.make(kind); f = scale(bd); move = 34; total = move + 2 * N; path = lambda fr: grounded(bd, gait(2 * pi * (fr - move) / N, k, arms)); frau = o.get("frau")
    g = C.tunic(bd, (.09 if frau else .47) * f, half=.46 if frau else .385, arm=.24, neck=.10, nx=62, nz=74); out = C.sim(bd, None, g, belt=(1.09 * f, .06 * f, .55) if frau else None, frames=total, move=move, path=path, friction=10, bend=.12)
    cc, cm = paint(g[0], "anaku" if frau else o.get("tuch", "alltag"), f)
    if frau: b = np.abs(g[0][:, 2] - 1.09 * f) < .042 * f; cc[b] = 1; cm[b] = 2
    fr = list(range(total - N + 1, total + 1, 2)); cl = [P.smooth(out[i], g[1], 3) for i in fr]; zr = np.where(bd.V[:B.NB, 2] > bd.head["neck01"][2] - .06, .03, .12); cs, ms = P.skin_colour(bd); vis = np.zeros(B.NB, bool); Fr = []; rigid = None
    for i, n in enumerate(fr):
        Q = bd.pose(B.pose(bd, **path(n))); c2, m2 = cs.copy(), ms.copy(); sh = P.shoes(bd, Q, c2, m2); layers = [(cl[i], g[1])]; hr = P.hair(bd, Q, "long" if frau else "short", HAIR)
        if frau: q = len(hr[0]) - 17 * 28; hr = (hr[0][:q], [t for t in hr[1] if max(t) < q], hr[2][:q], hr[3][:q])
        extra = [hr, P.eyes(bd, Q)]
        if not frau: extra.append(headband(bd, Q, hr))
        if o.get("chuspa"): extra += chuspa(bd, Q, layers)
        T = lambda V, b="spine01": (V - bd.T[b]) @ bd.R[b]; U = lambda V, b="spine01": V @ bd.R[b].T + bd.T[b]       # carried things follow the upper back
        if (frau or o.get("krug")) and rigid is None:
            if frau: cape.F = [g[1]]; w = cape(bd, Q, [cl[i]]); things = [w] + tupu(bd, [(cl[i], g[1]), (w[0], w[1])]) + bundle(bd, Q, [(w[0], w[1])]); things += tresses(bd, Q, [(w[0], w[1])])
            else:
                b = bd.joint("spine01"); hit = tree(layers).ray_cast(Vector((0, b[1] + 1, b[2])), Vector((0, -1, 0)), 2)[0]; things = urpu(.62, np.array([0, hit[1] + .20, b[2] - .33]), B.rot((1, 0, 0), 8)); jar = tree([things[0], (Q[:B.NB], B.BODY_F), (cl[i], g[1])]); things.append(band(jar, np.array([0, b[1] + .10, b[2] + .06]), [1, 0, 0], [0, 1, -.35], .022, n=80, off=.006, col=(.55, .42, .25), mask=0, sm=8))
            rigid = [(T(v), t, c, m) for v, t, c, m in things]
        if rigid: extra += [(U(v), t, c, m) for v, t, c, m in rigid]
        if frau: layers.append((extra[2][0], extra[2][1]))
        vis |= P.visible(Q[:B.NB], B.BODY_F, layers, zr=zr); Fr.append((Q, sh, extra))
    vis = P.grow(vis, B.BODY_F, 1); _, Fb, u = P.take(Fr[0][0][:B.NB], B.BODY_F, vis); st = lambda get: np.stack([get(i) for i in range(len(fr))])
    def loop(V): return .25 * np.roll(V, 1, 0) + .5 * V + .25 * np.roll(V, -1, 0)
    parts = [(st(lambda i: cl[i]), g[1], cc, cm), (st(lambda i: Fr[i][0][u]), Fb, c2[u], m2[u])]
    for j, e in enumerate(Fr[0][2]): v = st(lambda i: Fr[i][2][j][0]); parts.append((loop(v) if o.get("chuspa") and j >= 2 else v, e[1], e[2], e[3]))
    for j in (0, 1): s = Fr[0][1][j]; parts.append((st(lambda i: Fr[i][1][j][0]), s[1], s[2], s[3]))
    return parts


# ---------------------------------------------------------------- llama: smooth union of round cones, meshed once, then posed by its leg and neck bones
def ao_like(V, F):
    """darker in the hollows of the fleece"""
    N = P.normals(V, F); from scipy.spatial import cKDTree as T; _, i = T(V).query(V, k=24); d = ((V[i].mean(1) - V) * N).sum(1); return np.clip(1 - d / .0035 * .30, .55, 1.12)


def llama(pose="steht"):
    from skimage.measure import marching_cubes
    # joints, y to the front = -y; crown 1.72 m (up to 1.7-1.8 m at the head, Wikipedia: Llama)
    B_ = {"rumpf": [((0, .42, .93), .215), ((0, .08, .90), .235), ((0, -.26, .93), .215)], "hals": [((0, -.36, .98), .165), ((0, -.50, 1.22), .105), ((0, -.55, 1.50), .083)], "kopf": [((0, -.55, 1.57), .088), ((0, -.66, 1.555), .066), ((0, -.79, 1.515), .046)], "schwanz": [((0, .62, .98), .055), ((0, .70, .86), .060), ((0, .71, .74), .035)]}
    for S, x in (("L", 1), ("R", -1)):
        B_["v" + S] = [((x * .12, -.28, .80), .105), ((x * .12, -.29, .46), .043), ((x * .12, -.285, .40), .040), ((x * .12, -.29, .11), .028), ((x * .12, -.315, .035), .040)]
        B_["h" + S] = [((x * .115, .44, .82), .140), ((x * .12, .37, .60), .075), ((x * .12, .48, .42), .038), ((x * .12, .44, .11), .029), ((x * .12, .415, .035), .040)]
        B_["ohr" + S] = [((x * .042, -.505, 1.62), .020), ((x * .066, -.495, 1.69), .023), ((x * .064, -.50, 1.745), .018), ((x * .040, -.51, 1.80), .007)]
    h = .0125; lo, hi = np.array([-.36, -.90, -.02]), np.array([.36, .82, 1.84]); ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]; G = np.stack(np.meshgrid(*ax, indexing="ij"), -1).astype(np.float32); D = None
    def cone(P_, a, ra, b, rb): a, b = np.array(a, np.float32), np.array(b, np.float32); ab = b - a; t = np.clip(((P_ - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P_ - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
    def smin(a, b, k): q = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - q) + a * q - k * q * (1 - q)
    fld = {}
    for n, j in B_.items():
        d = None
        for (a, ra), (b, rb) in zip(j, j[1:]): e = cone(G, a, ra, b, rb); d = e if d is None else smin(d, e, .02)
        fld[n] = d; D = d if D is None else smin(D, d, .015 if n.startswith("ohr") else .085 if n in ("hals", "vL", "vR", "hL", "hR") else .05)
    from scipy.ndimage import gaussian_filter
    X, Y, Z = G[..., 0], G[..., 1], G[..., 2]; r = np.random.default_rng(4); nz = lambda *q: (lambda a: a / a.std())(gaussian_filter(r.standard_normal(D.shape).astype(np.float32), q))
    head = np.minimum(fld["kopf"], np.minimum(fld["ohrL"], fld["ohrR"])) < .03; wool = np.clip((Z - .50) / .22, 0, 1) * np.where(head, 0, 1) * np.clip((1.50 - Z) / .08, 0, 1); wool = gaussian_filter(wool.astype(np.float32), 2)
    lock = np.abs(nz(1.6, 1.6, 4.5)); D = D - wool * (.020 + .0085 * np.minimum(lock, 2) + .006 * nz(5, 5, 6) + .010 * np.clip((Y + .3) * 3, 0, 1))         # fleece in hanging locks
    V, F, _, _ = marching_cubes(D, 0); V = V * h + lo; F = [list(t[::-1]) for t in F]; V[:, 2] = np.maximum(V[:, 2], 0)
    d = lambda n: np.min([cone(V, a, ra, b, rb) for (a, ra), (b, rb) in zip(B_[n], B_[n][1:])], 0)
    col = np.ones((len(V), 3)); m = np.full(len(V), 1); x, y, z = V.T; head = np.minimum(d("kopf"), np.minimum(d("ohrL"), d("ohrR"))) < .012; low = z < .52; col[low] *= .82; hoof = z < .045; col[hoof] = [.10, .08, .07]; m[hoof] = 0
    muz = head & (y < -.765); col[muz] = [.20, .15, .13]; m[muz] = 0; mouth = head & (np.abs(z - 1.497 + .1 * (y + .79)) < .005) & (y < -.735); col[mouth] = [.08, .05, .05]; m[mouth] = 0
    for sg in (1, -1):
        e = np.hypot(np.hypot(x - sg * .072, y + .625), z - 1.592); s = e < .022; col[s] = [.03, .02, .02]; m[s] = 0
        n = np.hypot(np.hypot(x - sg * .018, y + .835), z - 1.522) < .009; col[n] = [.05, .03, .03]; m[n] = 0
        t = np.hypot(np.hypot((x - sg * .055) * 1, (y + .52)), 0) < .016; t &= z > 1.66; col[t] = [.55, .38, .32]; m[t] = 0
    pat = (sin(5.1 * y + 2.2 + 2 * sin(4 * z)) + sin(6 * z + 3 * y)) > .75; m[(m == 1) & pat & ~head & (z > .5)] = 2; cr = ao_like(V, F); col[m > 0] *= cr[m > 0][:, None]                                           # patches of a second colour
    bones = {"rumpf": None}; W = {}; names = ["vL", "vR", "hL", "hR", "hals"]; inv = np.stack([1 / (np.maximum(d(n), 0) + .012) ** 2 * (1 if n != "rumpf" else 1) for n in ["rumpf"] + names], 1)
    kd = np.minimum(d("kopf"), np.minimum(d("ohrL"), d("ohrR"))); inv[:, 5] = np.maximum(inv[:, 5], 1 / (np.maximum(kd, 0) + .012) ** 2); inv[z > .80, 1:5] *= np.clip((.93 - z[z > .80]) / .13, 0, 1)[:, None]; W = inv / inv.sum(1, keepdims=True)
    def rx(a): a = np.radians(a); return np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])
    def posed(leg, neck, dz=0):
        O = V * W[:, [0]]
        for i, n in enumerate(names[:4]):
            up, kn, ft = leg[n]; J = [np.array(p) for p, _ in B_[n]]; k = J[1] if n[0] == "v" else J[2]; hip, fet = J[0], J[3]; U = (V - hip) @ rx(up).T + hip; w2 = np.clip((k[2] + .05 - z) / .10, 0, 1)[:, None]; kk = (k - hip) @ rx(up).T + hip; L = (V - k) @ (rx(up) @ rx(kn)).T + kk; ff = (fet - k) @ (rx(up) @ rx(kn)).T + kk; w3 = np.clip((fet[2] + .03 - z) / .06, 0, 1)[:, None]; Fo = (V - fet) @ (rx(up) @ rx(kn) @ rx(ft)).T + ff; O += W[:, [i + 1]] * (U * (1 - w2) + (L * (1 - w3) + Fo * w3) * w2)
        p0 = np.array([0, -.34, .98]); a, b = neck; h0 = np.array([0, -.55, 1.55]); u = np.clip((z - .98) / .4, 0, 1); A = np.stack([(V - p0) @ rx(a * q).T + p0 for q in (0, .5, 1)]); Nn = np.where((u < .5)[:, None], A[0] * (1 - 2 * u)[:, None] + A[1] * (2 * u)[:, None], A[1] * (2 - 2 * u)[:, None] + A[2] * (2 * u - 1)[:, None]); hh = (h0 - p0) @ rx(a).T + p0; H_ = (V - h0) @ (rx(a) @ rx(b)).T + hh; wh = np.clip(((h0[1] + .02 - y) / .06 + (z - 1.52) / .05), 0, 1)[:, None] * (z > 1.42)[:, None]; O += W[:, [5]] * (Nn * (1 - wh) + H_ * wh); O[:, 2] += dz; return O
    null = {n: (0, 0, 0) for n in names[:4]}
    if pose == "steht": W_ = posed(dict(null, vL=(-4, 0, 0), hR=(5, 0, 0)), (2, -4))
    elif pose == "grast": W_ = posed(dict(null, vL=(-10, 0, 6), vR=(6, 0, -4)), (118, -52))
    elif pose == "liegt":
        W_ = posed({"vL": (62, -158, 60), "vR": (60, -156, 60), "hL": (-58, 0, 0), "hR": (-58, 0, 0)}, (0, 0)); body = V.copy(); lg = np.max(W[:, 1:5], 1) > .5; W_ = np.where(lg[:, None], [1, 1, 1] * V * [1.15, 1, .16] + [0, -.06, .50], V); W_ = V * W[:, [0]] + sum(W[:, [i + 1]] * (V * [1.25, 1, .15] + [0, -.05, .56]) for i in range(4)) + W[:, [5]] * V; W_[:, 2] -= .56; W_[:, 2] = np.maximum(W_[:, 2], 0)
    else:
        fr = []
        for i in range(14):
            q = 2 * pi * i / 14; leg = {}
            for n, o in (("hL", 0), ("vL", .28), ("hR", .5), ("vR", .78)):
                a = q + 2 * pi * o; up = 17 * cos(a); lift = max(0, -sin(a)); leg[n] = (-up, (-46 if n[0] == "v" else 34) * lift ** 1.5 * (-1 if n[0] == "v" else 1) * (-1), 20 * lift)
            v = posed(leg, (4 + 3 * sin(2 * q), -4)); v[:, 2] -= v[:, 2].min(); fr.append(v)
        W_ = np.stack(fr)
    return [(W_, F, col, m)]


LAMA = {"lama_steht": "steht", "lama_grast": "grast", "lama_liegt": "liegt", "lama_geht": "geht"}
if __name__ == "__main__":
    out, names = sys.argv[1], sys.argv[2:]
    if names == ["pack"]:
        sys.argv = [sys.argv[0], out, os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"), "none"]; import pack as K
        ld = lambda n: pickle.load(open(f"{out}/{n}.pkl", "rb")); D = sys.argv[2]
        p = K.Pack(); p.add("geht_mann", ld("geht_mann"), [11000, 2600, 550]); p.save(f"{D}/inka_walker.bin"); p = K.Pack()
        for n in ("geht_frau", "geht_mann2", "lama_geht"): p.add(n, ld(n), [4200, 1400, 380])
        for n in STAND: p.add(n, ld(n), [9000, 2300, 380])
        for n in ("lama_steht", "lama_grast", "lama_liegt"): p.add(n, ld(n), [9000, 2200, 420])
        p.save(f"{D}/inka_people.bin")
    else:
        for n in names or list(STAND) + list(WALK) + list(LAMA):
            q = llama(LAMA[n]) if n in LAMA else walk(n) if n in WALK else stand(n); pickle.dump(q, open(f"{out}/{n}.pkl", "wb")); print(n, sum(len(x[2]) for x in q), flush=True)
