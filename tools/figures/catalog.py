"""Simulates one figure of the catalogue and stores it: python3 catalog.py <name> <outdir>. See build.sh / README.md"""
import pickle
import sys

import numpy as np

import body as B
import cloth as C
import people as P

cos, sin, pi = np.cos, np.sin, np.pi
TOGA = dict(tun=.42, over=lambda t: .16, over2=lambda t: .84 + .16 * cos(t), shoe="boot", stripe=True)
PALLA = dict(tun=.05, over=lambda t: .45 + .1 * cos(t), style="bun", belt=1.2)
SIT = dict(legL=(84, 8), legR=(84, 7), kneeL=84, kneeR=84, at=(0, 0, -.43))
F = {   # name: (body, pose, outfit)
    "mann_tunika": ("man", dict(legL=(4, 5), legR=(-3, 5), kneeR=3, armL=(9, 4, 10), elbL=30, armR=(13, 18, 15), elbR=62, head=(3, 0, -18)), dict(tun=.44)),
    "mann_zeigt": ("man", dict(legL=(-6, 5), legR=(8, 5), kneeR=6, armL=(10, -4, 0), elbL=22, armR=(48, 62, 0), elbR=14, curlR=6, spine=(0, 0, -8), head=(-3, 0, -14)), dict(tun=.46, haircol=(.22, .13, .07))),
    "mann_toga": ("man", dict(legL=(5, 5), legR=(-3, 4), armL=(14, 8, 20), elbL=88, armR=(10, 8, 0), elbR=25, head=(0, 0, -12)), TOGA),
    "alter_toga": ("old", dict(legL=(3, 5), legR=(-2, 5), armL=(14, 10, 20), elbL=84, armR=(12, 14, 0), elbR=40, spine=(12, 0, 0), head=(-2, 0, 14)), dict(TOGA, haircol=(.42, .40, .38), stripe=False)),
    "frau_palla": ("woman", dict(armL=(12, 10, 10), elbL=80, legR=(5, 4), kneeR=8, head=(6, 0, 15)), PALLA),
    "frau_stola": ("woman", dict(armL=(12, 22, 20), elbL=72, armR=(12, 20, 20), elbR=80, legR=(4, 4), kneeR=6, head=(4, 0, -20)), dict(tun=.05, style="bun", belt=1.2, haircol=(.20, .11, .05))),
    "kind": ("child", dict(legL=(8, 5), legR=(-8, 4), kneeR=8, armL=(14, 25, 0), elbL=35, armR=(20, -10, 0), elbR=20, head=(-10, 0, 10)), dict(tun=.52, haircol=(.24, .14, .07))),
    "sitz_mann": ("man", dict(SIT, armL=(14, 28, 10), elbL=48, armR=(14, 26, 10), elbR=52, spine=(10, 0, 0), head=(-6, 0, 8)), dict(tun=.50)),
    "sitz_frau": ("woman", dict(SIT, at=(0, 0, -.40), armL=(12, 26, 20), elbL=58, armR=(12, 30, 20), elbR=50, spine=(6, 0, 0), head=(-4, 0, -10)), dict(tun=.05, style="bun", belt=1.2)),
    "jubel": ("man", dict(legL=(3, 6), legR=(-3, 6), armL=(150, 12, 0), elbL=18, armR=(140, 25, 0), elbR=30, curl=6, head=(-10, 0, 0)), dict(tun=.44, haircol=(.05, .035, .03))),
    "st_toga": ("man", dict(legL=(-4, 4), legR=(8, 5), kneeR=12, armL=(14, 8, 20), elbL=88, armR=(16, 34, 0), elbR=42, head=(0, 0, -16)), dict(TOGA, stripe=False, bust=True)),
    "st_panzer": ("strong", dict(armR=(85, 35, 0), elbR=35, curlR=8, armL=(14, 5, 20), elbL=70, legL=(-10, 5), kneeL=16, footL=-4, head=(-3, 0, -18)), dict(tun=.60, armour=True, cloak=True, bust=True)),
    "st_goettin": ("woman", dict(armL=(12, 10, 10), elbL=84, armR=(60, 40, 0), elbR=35, legR=(8, 4), kneeR=14, head=(2, 0, -12)), dict(PALLA, tun=.03)),
    "reiter": ("strong", dict(legL=(38, 33), legR=(38, 33), kneeL=58, kneeR=58, footL=8, footR=8, armL=(14, 22, 10), elbL=62, armR=(62, 50, 0), elbR=40, curlR=6, head=(-2, 0, -10)), dict(tun=.60, armour=True, cloak=True, bust=True)),
    "lenker": ("man", dict(legL=(10, 7), legR=(-6, 7), kneeL=10, armL=(12, 38, 10), elbL=50, armR=(12, 38, 10), elbR=50, curl=45, spine=(8, 0, 0), head=(-6, 0, 0)), dict(tun=.14, belt=1.16, bust=True)),
}
WALK = {"geht_mann": ("man", dict(tun=.44)), "geht_frau": ("woman", dict(tun=.09, style="bun", belt=1.2)), "geht_mann2": ("strong", dict(tun=.50, haircol=(.20, .12, .06)))}
N = 28                                                          # frames of one step cycle at 24 fps


def gait(ph, k=1.0):
    p = {}
    for S, q in (("L", ph), ("R", ph + pi)):
        A = 21 * k; p["leg" + S] = (A * cos(q) + 2, 3); p["knee" + S] = 5 + 50 * k * max(0, -sin(q - .35)) ** 1.4 + 9 * max(0, sin(q + .2)) ** 3; p["foot" + S] = -14 * max(0, -cos(q)) ** 2 * (sin(q) > -.6) + 10 * max(0, cos(q)) ** 3
        p["arm" + S] = (8, -20 * k * cos(q) + 2, 0); p["elb" + S] = 18 + 12 * max(0, -cos(q))
    p["spine"] = (3, 0, 5 * cos(ph)); p["head"] = (-2, 0, -4 * cos(ph)); return p


def grounded(bd, p):
    z = bd.pose(B.pose(bd, **p))[:B.NB, 2].min(); return dict(p, at=(0, 0, -z))


def walk(name):
    kind, o = WALK[name]; bd = B.make(kind); f = P.head_info(bd)[0][2] / 1.557; k = 1.0 if kind != "woman" else .85; move = 34; total = move + 2 * N
    path = lambda fr: grounded(bd, gait(2 * pi * (fr - move) / N, k)); belt = o.get("belt", 1.06)
    g = C.tunic(bd, o["tun"] * f); out = C.sim(bd, None, g, belt=(belt * f, .045 * f, .6), frames=total, move=move, path=path, friction=10)
    cm = np.full(len(g[0]), 1); cc = np.ones((len(g[0]), 3)); b = np.abs(g[0][:, 2] - belt * f) < .016 * f; cc[b] = [.25, .13, .07]; cm[b] = 0
    fr = list(range(total - N + 1, total + 1, 2)); poses = [bd.pose(B.pose(bd, **path(i))) for i in fr]; cl = [P.smooth(out[i], g[1], 4) for i in fr]
    # close the loop: spread the small difference between first and last frame
    nxt = P.smooth(out[total - N + 1], g[1], 4); parts = []; vis = np.zeros(B.NB, bool); zr = np.where(bd.V[:B.NB, 2] > bd.head["neck01"][2] - .06, .03, .12)
    c, m = P.skin_colour(bd); allp = []
    for i, Q in enumerate(poses):
        bd.pose(B.pose(bd, **path(fr[i]))); c2, m2 = c.copy(), m.copy(); sh = P.shoes(bd, Q, c2, m2); vis |= P.visible(Q[:B.NB], B.BODY_F, [(cl[i], g[1])], zr=zr); allp.append((Q, sh, P.hair(bd, Q, o.get("style", "short"), o.get("haircol", (.10, .065, .04))), P.eyes(bd, Q)))
    vis = P.grow(vis, B.BODY_F, 1); _, Fb, u = P.take(poses[0][:B.NB], B.BODY_F, vis)
    frames = lambda get: np.stack([get(i) for i in range(len(fr))])
    parts.append((frames(lambda i: cl[i]), g[1], cc, cm)); parts.append((frames(lambda i: allp[i][0][u]), Fb, c2[u], m2[u])); h = allp[0][2]; parts.append((frames(lambda i: allp[i][2][0]), h[1], h[2], h[3]))
    e = allp[0][3]; parts.append((frames(lambda i: allp[i][3][0]), e[1], e[2], e[3]))
    for j in (0, 1): s = allp[0][1][j]; parts.append((frames(lambda i: allp[i][1][j][0]), s[1], s[2], s[3]))
    return parts


if __name__ == "__main__":
    for name in sys.argv[2:]:
        if name in WALK: parts = walk(name)
        else:
            kind, pose, o = F[name]; o = dict(o)
            if o.get("bust"): o["bust"] = P.bust()
            parts = P.figure(kind, pose, **o)[1]
        pickle.dump(parts, open(f"{sys.argv[1]}/{name}.pkl", "wb")); print(name, sum(len(p[2]) for p in parts), flush=True)
