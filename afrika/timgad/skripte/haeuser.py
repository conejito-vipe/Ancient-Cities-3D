"""Ordinary houses, stage A. Insula corners from daten/recherche/insulae.csv (measured); division into houses, heights, doors, windows and roofs are assumptions (_RW)."""
import math, random
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from gelaende import P, CF, cf, azp, g1, rows, AZ, ground
from kit import Frame
from teile import *
from bauten import hof, shops, R, FR, pp
FARB = ["#dccdb0", "#d6c3a0", "#e2d6bf", "#cfb994", "#d9c6a8", "#d2b78e"]; ZGL = ["#bf7f5a", "#b87552", "#c48a63", "#ad6f50", "#c0855f"]; SOCK = ["#9a4030", "#8a5a3c", "#a88a5c"]
BLOCKS = []                                          # footprints in local metres, used by streets, trees and the check
INS = {(int(r["reihe_von_nord"]), int(r["spalte_von_west"])): r for r in rows("insulae.csv")}
def ecke(r): Q = [CF.inv(float(r[k + "_x"]), float(r[k + "_y"])) for k in ("nw", "no", "so", "sw")]; return (Q[0][0] + Q[3][0]) / 2, (Q[1][0] + Q[2][0]) / 2, (Q[0][1] + Q[1][1]) / 2, (Q[2][1] + Q[3][1]) / 2
def haus(K, F, a0, a1, b0, b1, rnd, tuer_, kein=(), n="Haus_Stadt_RW", kl=False):
    """one house in a rectangle; tuer_ = (side, position)"""
    L, W = a1 - a0, b1 - b0; S = {"b0": ((a0 + a1) / 2 - tuer_[1], b0 - .7), "b1": ((a0 + a1) / 2 + tuer_[1], b1 + .7), "a0": (a0 - .7, (b0 + b1) / 2 + tuer_[1]), "a1": (a1 + .7, (b0 + b1) / 2 - tuer_[1])}[tuer_[0]]
    z = g1(*F.xy(*S)) + .15; h = rnd.choice((3.5, 3.8, 4.1, 4.4)); c = rnd.choice(FARB); t = rnd.choice(ZGL)
    if min(L, W) < 8.2:                              # narrow house without a court
        g = [g1(*F.xy(a, b)) for a in (a0, a1) for b in (b0, b1)]; bx(K, n, "putz", F, a0, a1, b0, b1, min(g) - .8, z + h, c); G = F if L >= W else Frame(*F.xy((a0 + a1) / 2, (b0 + b1) / 2), F.az + 90); q = (a0, a1, b0, b1) if L >= W else (-W / 2, W / 2, -L / 2, L / 2); gable(K, "Haus_Stadt", G, q[0], q[1], q[2], q[3], z + h, .25, .3, "putz", c, t)
        ss = {"b0": Frame(*F.xy(a1, b0), F.az + 180), "b1": Frame(*F.xy(a0, b1), F.az), "a0": Frame(*F.xy(a0, b0), F.az + 90), "a1": Frame(*F.xy(a1, b1), F.az - 90)}[tuer_[0]]; tuer(K, n, ss, (L if tuer_[0][0] == "b" else W) / 2 + tuer_[1], .03, z, 1.2, 2.3); return
    hof(K, n, F, a0, a1, b0, b1, z, h, tuer_, col=c, tile=t, hofr=rnd.uniform(.3, .4), kein=kein)
    if rnd.random() < .38 and min(L, W) > 11:        # upper floor over the wing on the door side (a stair inside is assumed)
        d = max(3.4, (W if tuer_[0][0] == "b" else L) * .27); o = rnd.uniform(0, .25); q = {"b0": (a0 + L * o, a1, b0, b0 + d), "b1": (a0, a1 - L * o, b1 - d, b1), "a0": (a0, a0 + d, b0, b1 - W * o), "a1": (a1 - d, a1, b0 + W * o, b1)}[tuer_[0]]
        bx(K, n, "putz", F, *q, z + h - .9, z + h + 2.9, c); lg = q[1] - q[0] >= q[3] - q[2]; m = ((q[0] + q[1]) / 2, (q[2] + q[3]) / 2); T = Frame(*F.xy(*m), F.az + (0 if lg else 90)); l, w = (q[1] - q[0], q[3] - q[2]) if lg else (q[3] - q[2], q[1] - q[0]); gable(K, "Haus_Stadt", T, -l / 2, l / 2, -w / 2, w / 2, z + h + 2.9, .3, .3, "putz", c, t)
        for s, G in ((-1, Frame(*T.xy(l / 2, -w / 2), T.az + 180)), (1, Frame(*T.xy(-l / 2, w / 2), T.az))):
            for i in range(int(l // 3)): fenster(K, n, G, l * (i + .5) / int(l // 3), 0, z + h + 1.2, .7, 1.0)
def insula(K, j, i, r, rnd, weg=""):
    a0, a1, b0, b1 = ecke(r); n = weg + "Haus_Stadt_RW" if weg else "Haus_Stadt_RW"; BLOCKS.append(CF.rect(a0, a1, b0, b1)); kein = set()
    def reihe(side):
        d = 5.4                                      # shops on the main streets, open towards the portico
        if side == "b1": shops(K, "Haus_Laeden_RW", Frame(*CF.xy(a1, b1), AZ + 180), 0, a1 - a0, 0, d, None, 3.9, col=rnd.choice(FARB))
        if side == "b0": shops(K, "Haus_Laeden_RW", Frame(*CF.xy(a0, b0), AZ), 0, a1 - a0, 0, d, None, 3.9, col=rnd.choice(FARB))
        if side == "a1": shops(K, "Haus_Laeden_RW", Frame(*CF.xy(a1, B0), AZ + 90), 0, B1 - B0, 0, d, None, 3.9, col=rnd.choice(FARB))
        if side == "a0": shops(K, "Haus_Laeden_RW", Frame(*CF.xy(a0, B1), AZ - 90), 0, B1 - B0, 0, d, None, 3.9, col=rnd.choice(FARB))
        return d
    B0, B1 = b0, b1; A0, A1 = a0, a1
    if j == 6: B1 = b1 - reihe("b1"); kein.add("b1")
    if j == 7 and i < 4 or j == 7 and i in (7, 9, 10, 11): B0 = b0 + reihe("b0"); kein.add("b0")
    if j <= 6 and i == 5: A1 = a1 - reihe("a1"); kein.add("a1")
    if j <= 6 and i == 6: A0 = a0 + reihe("a0"); kein.add("a0")
    L, W = A1 - A0, B1 - B0; m = 1 if rnd.random() < .22 else 2 if rnd.random() < .7 else 3
    if m == 1: haus(K, CF, A0, A1, B0, B1, rnd, (rnd.choice([s for s in ("a0", "a1", "b1", "b0") if s not in kein]), rnd.uniform(-2, 2)), kein, n)
    else:
        cut = A0 + L * rnd.uniform(.44, .56)
        if m == 2:
            if L > 13: haus(K, CF, A0, cut, B0, B1, rnd, ("a0" if "a0" not in kein else "b1" if "b1" not in kein else "b0", 0 if "a0" not in kein else -1), kein | {"a1"}, n); haus(K, CF, cut, A1, B0, B1, rnd, ("a1" if "a1" not in kein else "b1" if "b1" not in kein else "b0", 0 if "a1" not in kein else 1), kein | {"a0"}, n)
            else: haus(K, CF, A0, A1, B0, B1, rnd, ("b1" if "b1" not in kein else "a0" if "a0" not in kein else "a1", 0), kein, n)
        else:
            mb = B0 + W * .5
            if L > 13 and W > 13: haus(K, CF, A0, cut, B0, mb, rnd, ("a0" if "a0" not in kein else "b0", 0), kein | {"a1", "b1"}, n); haus(K, CF, A0, cut, mb, B1, rnd, ("a0" if "a0" not in kein else "b1", 0), kein | {"a1", "b0"}, n); haus(K, CF, cut, A1, B0, B1, rnd, ("a1" if "a1" not in kein else "b1" if "b1" not in kein else "b0", 0), kein | {"a0"}, n)
            else: haus(K, CF, A0, A1, B0, B1, rnd, ("b1" if "b1" not in kein else "a0" if "a0" not in kein else "a1", 0), kein, n)
def stadt(K):
    for (j, i), r in sorted(INS.items()):
        b = r["belegung"]; rnd = random.Random(1000 * j + i)
        if not r["sw_x"]: continue
        if b.split()[0] in ("T20", "T23", "T24", "T28"): BLOCKS.append(CF.rect(*ecke(r))); continue
        if b.startswith(("T35", "T36", "T32")): continue
        if (j, i) in ((5, 10), (5, 11)): pass
        insula(K, j, i, r, rnd, "Weg_" if b.startswith("T18") else "")
    # named houses
    def H(key, q, zz, h, t, **k): BLOCKS.append(CF.rect(*q)); hof(K, key, CF, *q, zz, h, t, **k)
    q = R((442.7, 485.4), (462.7, 465.4)); H("Haus_der_Blumenkuebel", q, g1(*CF.xy((q[0] + q[1]) / 2, q[2] - .7)) + .15, 4.6, ("b0", 0), hofr=.36, col="#dfcfae")
    C = CF; mx, my = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2; zz = g1(*C.xy(mx, q[2] - .7)) + .15
    for s in (-1, 1): bx(K, "Haus_der_Blumenkuebel", "kalk", C, mx + s * 3.3 - .3, mx + s * 3.3 + .3, my - 2.4, my + 2.4, zz, zz + .8, KALK); [K.put("strauch", *C.xy(mx + s * 3.3, my - 1.8 + 1.2 * i), zz + .6, i, .8) for i in range(4)]
    q = R((276, 477.6), (298.3, 431)); H("Haus_der_Piscina", (q[0], q[1], q[2], (q[2] + q[3]) / 2 - .5), g1(*CF.xy(q[1] + .7, q[2] + 11)) + .15, 4.4, ("a1", 0), kein={"b1"}); H("Haus_der_Piscina", (q[0], q[1], (q[2] + q[3]) / 2 - .5, q[3]), g1(*CF.xy(q[1] + .7, q[3] - 11)) + .15, 4.4, ("a1", 0), hofr=.42, becken_=True, kein={"b0"})
    q = R((327, 575.6), (373.8, 552.4)); m = (q[0] + q[1]) / 2; H("Haus_des_Ianuarius", (q[0], m, q[2], q[3]), g1(*CF.xy((q[0] + m) / 2, q[2] - .7)) + .15, 4.4, ("b0", 0), kein={"a1"}); H("Haus_des_Ianuarius", (m, q[1], q[2], q[3]), g1(*CF.xy((m + q[1]) / 2, q[2] - .7)) + .15, 4.4, ("b0", 0), kein={"a0"})
    q = R((269, 319.6), (329.5, 284.4)); m = q[0] + 31; H("Haus_des_Sertius", (m, q[1], q[2], q[3]), g1(*CF.xy(q[1] + .7, (q[2] + q[3]) / 2)) + .2, 5.0, ("a1", 0), hofr=.42, becken_=True, col="#e0d0ac", kein={"a0"}); H("Haus_des_Sertius", (q[0], m, q[2], q[3]), g1(*CF.xy(q[0] - .7, (q[2] + q[3]) / 2)) + .2, 4.8, ("a0", 0), hofr=.38, becken_=True, col="#e0d0ac", kein={"a1"})
    q = R((340, 320), (402.5, 286)); m = q[0] + 24; H("Haus_des_Hermaphroditen", (m, q[1], q[2], q[3]), g1(*CF.xy((m + q[1]) / 2, q[3] + .7)) + .2, 5.0, ("b1", 0), hofr=.5, becken_=True, col="#dcc9a4", kein={"a0"}); H("Haus_des_Hermaphroditen", (q[0], m, q[2], q[3]), g1(*CF.xy(q[0] - .7, (q[2] + q[3]) / 2)) + .2, 4.4, ("a0", 0), col="#dcc9a4", kein={"a1"})
    # strip over the levelled wall: two rows of shops back to back, and quarters outside (outlines from DZ-194, simplified to rectangles)
    rnd = random.Random(7)
    for (e0, n0), (e1, n1) in (((244.5, 655), (263, 612)), ((245, 608), (264, 566)), ((246.5, 562), (266, 503)), ((248, 472), (270, 428)), ((250, 424), (272, 372)), ((252, 368), (273, 322))):
        q = R((e0, n0), (e1, n1)); m = (q[0] + q[1]) / 2; BLOCKS.append(CF.rect(*q)); c = rnd.choice(FARB)
        shops(K, "Haus_Laeden_West_RW", Frame(*CF.xy(q[0], q[3]), AZ - 90), 0, q[3] - q[2], 0, m - q[0], None, 3.9, col=c); shops(K, "Haus_Laeden_West_RW", Frame(*CF.xy(q[1], q[2]), AZ + 90), 0, q[3] - q[2], 0, q[1] - m, None, 3.8, col=rnd.choice(FARB))
    V = [((161, 703), (137, 713), 50, 19, 1), ((214, 612.5), None, 0, 0, 0), ((213, 560.5), (198, 569), 27, 20, 1), ((139, 577), (150, 571), 18, 14, 1), ((164.5, 555), (152, 562), 22, 19, 1), ((188, 537), (176, 543), 26, 17, 1), ((119, 531), (100, 541), 48, 15, 2), ((163, 500), (152, 506), 23, 17, 1), ((187, 488.5), (177, 493), 24, 13, 1), ((107, 475), (95, 470), 23, 17, 1), ((119, 431.5), (113, 454), 47, 17.5, 2),
         ((181, 437), (182, 460), 40, 34, 2), ((153.5, 384), (155, 401), 31, 31, 2), ((195.5, 383), (196, 401), 34, 31, 2), ((222.5, 386), (223, 403), 34, 14.5, 2), ((35, 455), (22, 470), 36, 20, 2), ((118, 345), (125, 360), 30, 12, 1), ((290, 258), (290, 277), 32, 24, 2), ((250, 268), (240, 281), 40, 13, 2), ((315, 263), (322, 277), 22, 12, 1), ((69, 372), None, 0, 0, 0), ((90, 583), (80, 588), 30, 13, 1), ((110, 568), (100, 573), 0, 0, 0)]
    for c, d, l, w, k in V:
        if not l: continue
        F = FR(c, azp(d, c)); BLOCKS.append(F.rect(-l / 2, l / 2, -w / 2, w / 2))
        for s in range(k): a0, a1 = -l / 2 + l * s / k, -l / 2 + l * (s + 1) / k; haus(K, F, a0, a1, -w / 2, w / 2, rnd, ("b1" if rnd.random() < .5 else "b0", 0), ({"a1"} if s < k - 1 else set()) | ({"a0"} if s else set()))
def portiken(K):
    """porticoes on both main streets, in sections per block; 3.3 m deep"""
    kw = dict(h=4.2, d=.5, order="korinthisch", col=KALK, floor=.22)
    def zug(p, q, F=CF):
        """follows the slope in sections of about 10 m"""
        l = math.dist(p, q); k = max(1, round(l / 10.5))
        for i in range(k):
            u, v = (tuple(np.array(p) + (np.array(q) - p) * (i + e) / k) for e in (0, 1)); z = max(g1(*F.xy(*u)), g1(*F.xy(*v))); d = (np.array(v) - u) / math.dist(u, v) * .25; stoa(K, "Strassenportikus", F, tuple(np.array(u) + d), tuple(np.array(v) - d), 3.25, 4, **kw, z=z - .02, back=None, pitch=.2)
    for i in range(1, 10): a0, a1, b0, b1 = ecke(INS[6, i]) if INS[6, i]["sw_x"] else (0,) * 4; a1 and zug((a1, b1 + 3.3), (a0, b1 + 3.3))
    for i in (1, 2, 3, 7, 9, 10, 11):
        if INS[7, i]["belegung"].startswith("T35"): q = R((276, 477.6), (298.3, 431)); a0, a1, b0 = q[0], q[1], q[2]
        else: a0, a1, b0, b1 = ecke(INS[7, i])
        zug((a0, b0 - 3.3), (a1, b0 - 3.3))
    e = cf(409.2, 480)[0]; b = CF.inv(*P(385.2, 471.4))[1]
    from bauten import AR
    bb = AR[2] - 4.4 - 6.6; zug((cf(357.5, 480)[0], bb - 3.3), (e - 4.4, bb - 3.3)); zug((e + 4.4, bb - 3.3), (cf(422, 480)[0], bb - 3.3))
    for j in range(1, 7):
        for i, s in ((5, 1), (6, -1)):
            r = INS[j, i]
            if not r["sw_x"]: continue
            a0, a1, b0, b1 = ecke(r); zug((a1 + 3.3, b1), (a1 + 3.3, b0)) if False else (zug((a1 + 3.3, b0), (a1 + 3.3, b1)) if s > 0 else zug((a0 - 3.3, b1), (a0 - 3.3, b0)))
