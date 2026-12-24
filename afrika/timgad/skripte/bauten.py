"""Timgad about AD 215: public buildings, stage A. Plan coordinates (E, N) are measured on DZ-194, sizes come from
daten/recherche/bauwerke.csv and raeume_masse.csv; heights marked H? are assumptions (daten/modell_annahmen.md).
Name prefixes: Spaet_ later than AD 215 (off by default), Weg_ hidden while the later buildings are shown, Unsicher_ date open."""
import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
import gelaende as G
from gelaende import P, CF, cf, azp, ground, g1, AZ, FLAT
from kit import Frame, polys
from teile import *
INST = {}
def fig(k, x, y, z, rot=0., sc=1.): INST.setdefault(k, []).append([round(x, 2), round(y, 2), round(z, 2), round(rot, 3), sc])
def R(p, q): (a0, b0), (a1, b1) = cf(*p), cf(*q); return min(a0, a1), max(a0, a1), min(b0, b1), max(b0, b1)
def pp(l): return Polygon([P(*q) for q in l])
def FR(p, az): return Frame(*P(*p), az)
Z = dict(forum=1060.0, dec=1058.0, theater=1062.0, kapitol=1065.4, markt=1059.0, quell=1070.0, ostmarkt=1057.6)
AR = R((385.2, 471.4), (432.6, 428.9))               # open forum square
THC = (417.6, 380.4); TF = FR(THC, (AZ + 180) % 360)
KAP = [(133.2, 337.1), (216, 361), (233.7, 300.5), (152.5, 273.5)]
KF = FR((143.2, 305.2), azp((143.2, 305.2), (192.3, 319.9))); KL = 86.
QF = FR((272.4, -8.5), azp((290.5, -101), (293.5, -8.7)))      # north gate of the sanctuary court, a = north
FOF = FR((306.6, -136.5), AZ)
def ebenen():
    a0, a1, b0, b1 = AR; w = R((357.5, 476), (377, 418)); f = CF.rect(w[0], a1 + 5.5 + 21, b0 - 5, b1 + 7.6)
    FLAT[:] = [(f, Z["forum"], 5.), (Polygon(TF.ell(0, 0, 13, 13)).union(TF.rect(-2, 30, -29, 29)), Z["theater"], 9.), (pp(KAP).buffer(-1), Z["kapitol"], 3.),
             (pp([(212, 466), (238.5, 466), (237, 416), (213, 416)]), Z["markt"], 6.), (pp([(219, 486), (238, 482), (238, 466), (219, 466)]), 1058.6, 5.),
             (pp([(214, 503), (237.6, 496.5), (237.4, 534.8), (219, 535)]), 1059.0, 5.),
             (QF.rect(-152, 0, -22, 21), Z["quell"], 22.), (FR((306.6, -136.8), azp((250, -103.5), (361, -97))).rect(-62, 62, -42, 42), 1070.0, 26.), (pp([(285, 777), (367, 777), (367, 709), (285, 709)]), 1047.0, 8.),
             (pp([(465, 487), (496, 487), (497, 440), (469, 440)]), Z["ostmarkt"], 6.), (pp([(520, 531), (568, 534), (569, 500), (520, 500)]), 1050.6, 6.), (pp([(322, 280), (394, 281), (394, 232), (322, 232)]), 1065.9, 8.)]
# ---------------------------------------------------------------- forum
def forum(K):
    n = "Forum"; a0, a1, b0, b1 = AR; z = Z["forum"]; dp = 4.3; k = dict(order="korinthisch", h=4.4, d=.45, z=z, floor=.36, col=KALK)
    K.flat(n + "_Platz", "pflaster", CF.rect(a0, a1, b0, b1), z + .03, BLAU)
    stoa(K, n + "_Nordhalle", CF, (a1 + 4.7, b0), (a0, b0), dp, 20, **k); stoa(K, n + "_Osthalle", CF, (a1, b1), (a1, b0 + .8), dp, 14, **k); stoa(K, n + "_Suedhalle", CF, (a0 + 2, b1), (a1 + 4.7, b1), dp, 16, **k)
    m = R((385.2, 446), (378, 428)); stoa(K, n + "_Westhalle", CF, (a0 + 2.9, b1 - 17.4), (a0 + 2.9, b1), 4.6, 7, **k); bx(K, n + "_Platz", "pflaster", CF, a0 - 1.2, a0 + 2.5, b1 - 17.8, b1, z - 1, z + .36, BLAU)
    # north side: shops towards the decumanus, halls above them towards the forum (floor of the porticoes)
    g0 = Z["dec"]; bb = b0 - dp - .1; e = cf(409.2, 480)[0]; e2 = cf(423.2, 480)[0]; w0 = cf(357, 480)[0]
    for i, (s0, s1) in enumerate(((w0, e - 4.1), (e + 4.1, e2 - 1.2))):
        shops(K, n + "_Laeden", CF, s0, s1, bb - 6.6, bb, g0 - (.0), 7.2, back=True)
    # monumental entrance: vestibule 8.2 x 6.5, eleven steps, two engaged columns and pilasters on the street
    V = n + "_Haupttor"; ef = Frame(*CF.xy(e, bb - 3.3), AZ + 180 - 90); bx(K, V, "pflaster", CF, e - 4.1, e + 4.1, bb - 6.6, bb + .2, g0 - 1, g0 + .1, BLAU); stairs(K, V, "kalk", Frame(*CF.xy(e, bb), AZ + 180 + 90), .3, 4.6, -1.8, 1.8, g0 + .1, z + .36, KALK, 11)
    for s in (-1, 1): bx(K, V, "sandstein", CF, *sorted((e + s * 3.4, e + s * 4.1)), bb - 6.6, bb, g0 - 1, z + 6.2, SAND)
    for s in (-1.7, 1.7): K.column("korinthisch", 5.6, .62, *CF.xy(e + s, bb - 6.2), g0 + .1, CF.rot, KALK, None, V, "kalk")
    bx(K, V, "kalk", CF, e - 4.3, e + 4.3, bb - 6.7, bb - 5.6, g0 + 5.7, g0 + 6.7, KALK, True); gable(K, V, Frame(*CF.xy(e, bb - 3.3), AZ + 90), -3.4, 3.4, -4.2, 4.2, g0 + 6.7, .4, .35, "kalk", KALK)
    # latrine at the north-east corner (26 seats), roofed; side entrance beside it
    l = R((424.6, 487.2), (433.4, 481)); F = Frame(*CF.xy((l[0] + l[1]) / 2, (l[2] + l[3]) / 2), AZ); saal(K, "Latrine", F, 9.1, 6.6, g0 + .1, 4.2, PUTZ, "putz", [("b0", -2.6)], 3, 2.6, .28, .4, dw=1.4, dh=2.3, fh=.8)
    stairs(K, n + "_Nebeneingang", "kalk", Frame(*CF.xy(e2, bb), AZ + 270), 0, 5, -.9, .9, g0, z + .36, KALK)
    # basilica 28.65 x 14.70 inside, height about 14 m (Ballu)
    q = R((438, 460), (453.4, 430)); F = Frame(*CF.xy((q[0] + q[1]) / 2 + .2, (q[2] + q[3]) / 2), AZ + 90); saal(K, "Basilika", F, 30.05, 16.1, z + .36, 11.2, SAND, "sandstein", [("b1", -7), ("b1", 7)], 9, 7.4, .34, .7, 9, dw=2.0, dh=3.4, fw=1.3, fh=2.4)
    for s, d in ((-1, 3.6), (1, 5.2)): bx(K, "Basilika", "sandstein", F, *sorted((s * 15.0, s * (15 + d))), -7.2, 7.2, z - 1.4, z + 6.4, SAND); K.plane_roof("Basilika_Dach", F.rect(*sorted((s * 15.0, s * (15.4 + d))), -7.6, 7.6), lambda x, y, s=s: z + 7.7 - .28 * (abs(F.inv(x, y)[0]) - 15), TILE)
    q = R((454.6, 460.4), (459.2, 422)); shops(K, "Forum_Ostlaeden", Frame(*CF.xy(q[1], q[2]), AZ + 90), 0, q[3] - q[2], .0, 4.4, None, 4.2, flip=False)
    # curia: hall 16 x 9.9 with vestibule
    q = R((358.2, 445.6), (378, 434.7)); F = Frame(*CF.xy((q[0] + q[1]) / 2, (q[2] + q[3]) / 2), AZ); saal(K, "Kurie", F, 21.6, 11.3, z + .36, 8.4, SAND, "sandstein", [("a1", 0)], 4, 5.4, .36, .7, 4, dw=2.9, dh=4.4, fw=1.2, fh=1.9)
    # temple of Victory with rostra
    F = Frame(*CF.xy(cf(379, 458.6)[0] - 1.6, cf(379, 458.6)[1]), AZ); n = "Forumstempel"; zz = temple(K, n, F, 9.6, 8.6, z, 2.0, 4, (), 6.6, .66, (-4.6, .9, 3.8), KALK); bx(K, n, "kalk", F, 4.8, 8.6, -5.76, 5.76, z - 1, z + 2.0, KALK)
    stairs(K, n, "kalk", Frame(*F.xy(6.7, -5.76), AZ - 90), 0, 3.0, -1.2, 1.2, z, z + 2.0, KALK, 9)
    for s in (-1, 1): bx(K, n, "kalk", F, 7.4, 8.2, s * 3 - .4, s * 3 + .4, z + 2, z + 3.1, KALK); fig("Fig_st_goettin", *F.xy(7.8, s * 3), z + 3.1, F.rot, 1.)
    q = R((365.5, 473), (374, 462.5)); F = Frame(*CF.xy((q[0] + q[1]) / 2, (q[2] + q[3]) / 2 + .2), AZ + 90); saal(K, "Forum_Nordwestsaal", F, 10.0, 8.6, z + .36, 6.0, SAND, "sandstein", [("a0", 0)], 2, 3.8, .32)
    q = R((361, 429.8), (378.2, 418.6)); hof(K, "Forum_Suedwestbau", CF, q[0], q[1], q[2], q[3], z + .3, 4.6, tuer_=("b1", 0))
    # south side: shallow shops, central exit up to the theatre street
    x = cf(411, 421)[0]
    for s0, s1 in ((a0 + 3, x - 1.7), (x + 1.7, a1 + 4.6)): shops(K, "Forum_Suedlaeden", Frame(*CF.xy(s0, b1 + dp + .1), AZ), 0, s1 - s0, 0, 2.6, z + .36, 3.6, flip=False)
    stairs(K, "Forum_Suedausgang", "kalk", Frame(*CF.xy(x, b1 + dp + 3.1), AZ + 270), 0, 3, -1.6, 1.6, z + .36, Z["forum"] + 1.67, KALK)
    # statue bases (daten/recherche/forum_basen.csv); positions along the edges in the order of the list, exact places partly assumed
    n = "Forum_Basen"; am = (a0 + a1) / 2; bm = (b0 + b1) / 2; w = a1 - a0
    for i, k_ in enumerate(("st_toga", "st_toga", "st_toga", "st_goettin", "st_toga", "st_panzer", "st_toga", "st_toga", "st_goettin", "st_toga")): basis(K, n, a0 + w * (.09 + .085 * i + (.07 if i > 4 else 0)), b0 + 1.7, 1.0, 1.0, 1.45, k_, 0)
    for b, k_, l_, t in ((b0 + 8, "st_reiter", 4., 4.2), (b0 + 14.5, "st_reiter", 4., 4.2), (b0 + 23, "st_quadriga", 6.3, 4.15), (b0 + 31, "st_reiter", 3.95, 3.75)): basis(K, n, a1 - 3.4, b, t, l_, 1.7, k_, math.pi / 2)
    basis(K, n, am + 2, bm - 3, 4.1, 4.2, 1.8, "st_reiter", math.pi); basis(K, n, am + 2, bm + 5, 2.7, 2.15, 1.7, "st_panzer", math.pi); basis(K, n, am - 9, bm + 1, .85, .7, 1.2, "st_goettin", 0)
    for i, k_ in enumerate(("st_toga", "st_goettin", "st_toga", "st_toga")): basis(K, n, am - 15 + 2.2 * i, b1 - 2.2 - (.5 if i in (1, 2) else 0), .95, 1.05, 1.4, k_, math.pi)
    for a in (am + 4, am + 11): basis(K, n, a, b1 - 3.6, 4.5, 4.25, 1.8, "st_quadriga" if a > am + 5 else "st_reiter", math.pi)
    for b in (b1 - 7.5, b1 - 15.5): basis(K, n, a0 + 5.2, b, 1.4, 2.15, 1.5, "st_panzer", -math.pi / 2)
    q = F = None
def basis(K, n, a, b, w, l, h, k, turn):
    """honorific base in city-frame coordinates; turn = clockwise from facing south"""
    z = Z["forum"]; F = CF; bx(K, n, "kalk", F, a - w / 2 - .1, a + w / 2 + .1, b - l / 2 - .1, b + l / 2 + .1, z - .4, z + .3, "#d8cfbc"); bx(K, n, "kalk", F, a - w / 2, a + w / 2, b - l / 2, b + l / 2, z + .3, z + h - .15, KALK); bx(K, n, "kalk", F, a - w / 2 - .1, a + w / 2 + .1, b - l / 2 - .1, b + l / 2 + .1, z + h - .15, z + h, KALK, True)
    fig(("Fig_gold_" if k in ("st_reiter", "st_quadriga") else "Fig_") + k, *F.xy(a, b), z + h, F.rot - turn, 1.0)
def shops(K, n, F, a0, a1, b0, b1, z, h, back=False, flip=True, w=3.4, col=PUTZ, upper=0):
    """row of shops, open on the b0 side (flip) or b1... front is b0; real openings 2.4 m deep behind a wall with doorways, counter in some"""
    k = max(1, round((a1 - a0) / w)); s = (a1 - a0) / k; hd = 2.7; zf = lambda i: (z if z is not None else g1(*F.xy(a0 + (i + .5) * s, b0 - 1)))
    for i in range(k):
        q0, q1 = a0 + i * s, a0 + (i + 1) * s; zz = zf(i) + .12; dep = min(2.6, (b1 - b0) * .55); low = min(g1(*F.xy(a, b)) for a in (q0, q1) for b in (b0, b1)) - .6; low = min(low, zz - 1); o = min(2.2, s - .9); m = (q0 + q1) / 2; top = zz + h
        A = F.xy(q0, b0); B = F.xy(q1, b0); K.panel(n, "putz", A, B, box(0, low, s, top).difference(box(s / 2 - o / 2, zz, s / 2 + o / 2, zz + hd)), .4, col, -.4)
        bx(K, n, "putz", F, q0, q1, b0 + .4 + dep, b1, low, top, col)
        for a, c in ((q0, q0 + .2), (q1 - .2, q1)): bx(K, n, "putz", F, a, c, b0 + .4, b0 + .4 + dep, low, top, "#cdbd9f")
        K.flat(n, "erde", F.rect(q0, q1, b0, b0 + .45 + dep), zz + .02, "#a89272"); K.flat(n, "holz", F.rect(q0, q1, b0 + .3, b0 + .5 + dep), zz + hd + .15, "#7b6246", up=False); K.flat(n, "putz", F.rect(q0, q1, b0 + .3, b0 + .5 + dep), top, col)
        bx(K, n, "kalk", F, m - o / 2 - .2, m + o / 2 + .2, b0 - .06, b0 + .02, zz + hd, zz + hd + .3, KALK, True)
        if i % 2 == 0: bx(K, n, "kalk", F, m - o / 2 + .02, m + o / 2 - .85, b0 + .1, b0 + .55, zz, zz + 1.0, "#c9c2b4")
        t = zz + h; K.plane_roof(n + "_Dach", F.rect(q0 - .02, q1 + .02, b0 - .45, b1 + .05), lambda x, y, t=t: t + .1 + .22 * (F.inv(x, y)[1] - b0), TILE, .14)
        e = F.rect(q0, q1, b1 - .3, b1); K.prism(n, "putz", e, t - .1, t + .1 + .22 * (b1 - b0 - .3), col)
        for a in (q0, q1 - .02): f = [F.p(a, b0, t), F.p(a, b1, t), F.p(a, b1, t + .22 * (b1 - b0))]; K.face(n, "putz", f, col); K.face(n, "putz", f[::-1], col)
        if h > 5 and back:
            for a in (m - .8, m + .8): fenster(K, n, Frame(*F.xy(a, b0), F.az + 180), 0, 0, zz + hd + 1.6, .7, 1.0, 1)
def hof(K, n, F, a0, a1, b0, b1, z, h, tuer_=("b1", 0), nc=None, col=PUTZ, tile=TILE, hofr=.36, ord_="toskanisch", ch=None, becken_=False, low=None, sock=ROT, fen=True, kein=()):
    """courtyard house or building: four wings with roofs falling inwards, columns around the court, closed door; side names b0 b1 a0 a1"""
    L, W = a1 - a0, b1 - b0; ca, cb = max(2.4, L * hofr) / 2, max(2.4, W * hofr) / 2; ma, mb = (a0 + a1) / 2, (b0 + b1) / 2; c0, c1, d0, d1 = ma - ca, ma + ca, mb - cb, mb + cb; g = [g1(*F.xy(a, b)) for a in (a0, ma, a1) for b in (b0, mb, b1)]; low = min(min(g) - .7, z - .5); O = F.rect(a0, a1, b0, b1); g_ = 1.5 if min(ca, cb) > 1.7 else .0
    I = F.rect(c0 - g_, c1 + g_, d0 - g_, d1 + g_); K.prism(n, "putz", O.difference(O.buffer(-.35, join_style="mitre")), low, z + h, col, lid=False); K.prism(n, "sandstein", O.buffer(.05, join_style="mitre").difference(O), low, z + .55, SANDD); K.flat(n, "pflaster", I, z + .02, "#b9b3a6")
    p = .26; ze = z + h
    i0, i1, j0, j1 = c0 - g_, c1 + g_, d0 - g_, d1 + g_
    for q, run in (((i0 - .3, i1 + .3, j0 - .3, j0), d0 - b0), ((i0 - .3, i1 + .3, j1, j1 + .3), b1 - d1), ((i0 - .3, i0, j0, j1), c0 - a0), ((i1, i1 + .3, j0, j1), a1 - c1)): bx(K, n, "putz", F, *q, low, ze + .02 - min(p * run, h - 2.6) * (run - g_) / run, col)      # court walls end below the falling roof
    for sd in range(4):                              # roof wings: outer edge high, eave at the court low
        T = [[(a0, b0), (a1, b0), (c1, d0), (c0, d0)], [(a1, b0), (a1, b1), (c1, d1), (c1, d0)], [(a1, b1), (a0, b1), (c0, d1), (c1, d1)], [(a0, b1), (a0, b0), (c0, d0), (c0, d1)]][sd]
        dist = (lambda a, b: b - b0, lambda a, b: a1 - a, lambda a, b: b1 - b, lambda a, b: a - a0)[sd]; run = (d0 - b0, a1 - c1, b1 - d1, c0 - a0)[sd]; top = ze + .15; dr = min(p * run, h - 2.6)
        K.plane_roof(n + "_Dach", F.poly(T), lambda x, y, dist=dist, run=run, top=top, dr=dr: top - dr * dist(*F.inv(x, y)) / run, tile, .13)
    K.prism(n, "putz", O.difference(O.buffer(-.28, join_style="mitre")), ze, ze + .42, col)      # parapet of the outer walls
    if g_ > 0:
        run = d0 - b0; hc = h + .15 - min(p * min(run, c0 - a0), h - 2.6) - .3
        hc = min(h + .15 - min(p * r, h - 2.6) - .28 for r in (d0 - b0, a1 - c1)); hc = max(2.3, hc - .12); na = max(2, round(2 * ca / 2.6) + 1); nb = max(2, round(2 * cb / 2.6) + 1); d = .3 if hc < 3.2 else .38
        pts = {(c0 + (c1 - c0) * i / (na - 1), b) for i in range(na) for b in (d0, d1)} | {(a, d0 + (d1 - d0) * i / (nb - 1)) for i in range(nb) for a in (c0, c1)}
        for a, b in sorted(pts): K.column("dorisch", round(hc, 1), d, *F.xy(a, b), z, F.rot, KALK, None, n + "_Saeulen", "kalk")
        S = F.rect(c0 - .15, c1 + .15, d0 - .15, d1 + .15); K.prism(n, "holz", S.difference(F.rect(c0 + .15, c1 - .15, d0 + .15, d1 - .15)), z + round(hc, 1), z + round(hc, 1) + .25, "#8a6f52", bottom=True)
    if becken_: becken(K, n, F, ma - ca * .5, ma + ca * .5, mb - cb * .35, mb + cb * .35, z)
    ss = {"b0": (Frame(*F.xy(a1, b0), F.az + 180), L), "b1": (Frame(*F.xy(a0, b1), F.az), L), "a0": (Frame(*F.xy(a0, b0), F.az + 90), W), "a1": (Frame(*F.xy(a1, b1), F.az - 90), W)}
    if tuer_: S, l = ss[tuer_[0]]; tuer(K, n, S, l / 2 + tuer_[1], .05, z, 1.5, 2.6)
    if fen:
        for k, (S, l) in ss.items():
            if k in kein: continue
            m = int(l // 5.2)
            for i in range(m):
                a = l * (i + .5) / m
                if tuer_ and k == tuer_[0] and abs(a - l / 2 - tuer_[1]) < 1.8: continue
                if g1(*S.xy(a, .8)) < z + 1.0: fenster(K, n, S, a, 0, z + 2.3, .6, .7)
# ---------------------------------------------------------------- theatre
def theater(K):
    n, F, z = "Theater", TF, Z["theater"]; K.flat(n + "_Orchestra", "pflaster", Polygon(F.ell(0, 0, 10.6, 10.6)), z + .04, BLAU); clip = F.rect(-40, -.4, -40, 40)
    r, zt = cavea(K, n + "_Cavea", F, 7.8, [(3, .9, .22, 0)], z, 90, 270, nseg=30); w = halbring(F, 10.5, 10.68, 92, 268); K.prism(n + "_Cavea", "kalk", w, z, zt + 1.0, KALK)
    r, zt = cavea(K, n + "_Cavea", F, 10.7, [(8, .57, .42, 1.1)], zt, 90, 270, nseg=40, wedges=6); r, zt = cavea(K, n + "_Cavea", F, r, [(14, .57, .42, .9)], zt + .9, 90, 270, nseg=48, wedges=6)
    zg = zt + 1.2; w = [math.radians(90 + 180 * i / 44) for i in range(45)]; ro = 31.5; K.prism(n + "_Cavea", "sandstein", halbring(F, r, r + .5, 90, 270, 44), zt - 1, zg, SAND); K.prism(n, "pflaster", halbring(F, r + .5, ro, 90, 270, 44), zg - .5, zg, BLAU, bottom=True)
    out = halbring(F, ro - .9, ro, 90, 270, 44); K.prism(n, "sandstein", out, 1059.0, zg + 4.6, SAND); K.prism(n, "kalk", out.buffer(.15), zg + 4.6, zg + 5.0, KALK, bottom=True); K.prism(n, "sandstein", F.rect(-.9, 0, r, ro).union(F.rect(-.9, 0, -ro, -r)), 1059.0, zg + 4.6, SAND)
    for i in range(0, 45, 2): K.column("korinthisch", 3.9, .45, *F.xy((r + 1) * math.cos(w[i]), (r + 1) * math.sin(w[i])), zg, F.rot - w[i], KALK, None, n, "kalk")
    pt = lambda q, t: F.xy(q * math.cos(t), q * math.sin(t))
    for t, u in zip(w, w[1:]):                       # roofed gallery at the top
        g = Polygon([pt(r + .5, t), pt(ro, t), pt(ro, u), pt(r + .5, u)]); K.prism(n, "kalk", Polygon([pt(r + .75, t), pt(r + 1.25, t), pt(r + 1.25, u), pt(r + .75, u)]), zg + 3.9, zg + 4.4, KALK, bottom=True); K.plane_roof(n + "_Dach", g, lambda x, y: zg + 4.45 + .2 * (math.hypot(x - F.x, y - F.y) - r), TILE)
    for i in range(24): t = math.radians(94 + 172 * i / 23); wm = Frame(*pt(ro, t), math.degrees(0)); q = pt(ro + .01, t)
    # stage house: pulpitum 1.5 m, three doors, two storeys of columns; roof over the stage
    S = n + "_Buehne"; hw = 17.; bx(K, S, "kalk", F, 1.6, 2.6, -hw, hw, z - .5, z + 1.5, KALK); bx(K, S, "holz", F, 2.6, 8.0, -hw, hw, z - .5, z + 1.5, "#9a7a55"); zs = z + 1.5
    for i in range(7): b = -12 + 4 * i; q = [F.p(1.57, b - .8, z + .15), F.p(1.57, b + .8, z + .15), F.p(1.57, b + .8, z + 1.25), F.p(1.57, b - .8, z + 1.25)]; K.face(S, "putz", q if i % 2 else q, "#8a6f58")
    doors = [box(hw + b - w_ / 2, zs - .1, hw + b + w_ / 2, zs + h_) for b, w_, h_ in ((0, 2.7, 4.2), (-8.5, 2.1, 3.4), (8.5, 2.1, 3.4))]; H = 10.6
    wall(K, S, "sandstein", F, 8.0, -hw, 8.0, hw, z - 1.5, zs + H, 1.0, "#d2bf9c", doors, off=-1.0)
    for b in (-14.5, -11.3, -5.8, -2.9, 2.9, 5.8, 11.3, 14.5):
        for k, (h_, zz) in enumerate(((4.6, zs + .7), (3.7, zs + 6.1))): bx(K, S, "marmor", F, 6.6, 8.0, b - .5, b + .5, zz - .7, zz, MARM, True); K.column("korinthisch", h_, .5 - .08 * k, *F.xy(7.1, b), zz, F.rot, MARM, None, S, "marmor"); bx(K, S, "marmor", F, 6.7, 8.0, b - .55, b + .55, zz + h_, zz + h_ + .55, MARM, True)
    for zz in (zs + 5.3, zs + 9.8): bx(K, S, "marmor", F, 7.75, 8.0, -hw, hw, zz, zz + .55, MARM, True)
    for s in (-1, 1): bx(K, S, "sandstein", F, 1.6, 9.0, *sorted((s * hw, s * (hw + 5.6))), z - 1.5, zs + H - 1.5, SAND); K.plane_roof(S + "_Dach", F.rect(1.2, 9.3, *sorted((s * (hw - .2), s * (hw + 6)))), lambda x, y: zs + H - 1.2 + .15 * (F.inv(x, y)[0] - 1.6), TILE)
    K.plane_roof(S + "_Dach", F.rect(2.2, 9.3, -hw, hw), lambda x, y: zs + H + .6 - .16 * (F.inv(x, y)[0] - 9), TILE); 
    for b in range(-16, 17, 4): bx(K, S + "_Dachbalken", "holz", F, 2.4, 8, b - .12, b + .12, zs + H + .9, zs + H + 1.15, "#8a6f52", True) if False else None
    bx(K, S, "sandstein", F, 9.0, 14.2, -20.1, 20.1, z - 2, z + 5.6, SAND); K.plane_roof(S + "_Dach", F.rect(8.8, 14.4, -20.4, 20.4), lambda x, y: z + 6.5 - .16 * (F.inv(x, y)[0] - 9), TILE); K.prism(S, "sandstein", F.rect(9, 9.3, -20.1, 20.1), z + 5.6, z + 6.4, SAND)
    stoa(K, n + "_Portikus", F, (17.7, -20.1), (17.7, 20.1), 3.45, 16, 4.6, .6, "ionisch", z - .6, KALK, .9, None, step=None)
    for s in (-1, 1): q = F.xy(1, 0)
    for s in (-1, 1): bx(K, n, "sandstein", F, 9.0, 30.0, *sorted((s * 28.6, s * 29.2)), 1058.5, z + 3.0, SAND)
    bx(K, n, "sandstein", F, 29.4, 30.0, -29.2, -2.2, 1058.5, z + 3.0, SAND); bx(K, n, "sandstein", F, 29.4, 30.0, 2.2, 29.2, 1058.5, z + 3.0, SAND)
    # vaulted side passages between cavea and stage
    for s in (-1, 1): bx(K, n, "sandstein", F, -.0, 1.6, *sorted((s * 11.5, s * 31.4)), z - 1, z + 4.2, SAND)
    fig("Fig_st_goettin", *F.xy(6.9, -8.5 + 3.5), zs, F.rot + math.pi)
def tempel_theater(K):
    """enclosure above the theatre, dedication unknown (Ceres?)"""
    n = "Theaterhoehe"; q = R((450.5, 409.4), (466, 378.5)); z = g1(*CF.xy((q[0] + q[1]) / 2, (q[2] + q[3]) / 2)); K.drape(n, "ziegel", CF.rect(*q), z + .06, "#b88a6a", 10); K.prism(n, "sandstein", CF.rect(*q).difference(CF.rect(q[0] + .6, q[1] - .6, q[2] + .6, q[3] - .6)), z - 4, z + 2.6, SAND)
    F = Frame(*P(458, 387), AZ - 90); temple(K, "Tempel_Theaterhoehe", F, 11, 7.6, z, 2.2, 4, (), 5., .5, (-5.2, 1.2, 3.3)); stairs(K, "Tempel_Theaterhoehe", "kalk", F, 5.5, 8.8, -2.6, 2.6, z, z + 2.2, KALK); bx(K, n, "kalk", F, 12, 13.8, -1.3, 1.3, z, z + 1.3, KALK)
# ---------------------------------------------------------------- gates
def tore(K):
    F = FR((261.8, 483.2), AZ); z = 1059.4; n = "Trajansbogen"; bogenbau(K, n, F, 15.1, 2.75, z, 11.7, [(0, 4.2, 6.65), (-5., 2.5, 3.8), (5., 2.5, 3.8)], "#cdae7c", "sandstein", (-7.0, -2.85, 2.85, 7.0), 5.88, .63, 1.75, 2.3, [(-5., 1.5, 4.9, 2.0), (5., 1.5, 4.9, 2.0)])
    ze = z + 1.75 + 5.88 + 1.35
    for s in (-1, 1):                                # segmental pediments over the side bays
        for sg in (-1, 1):
            c = s * 4.925; r = 2.75; g = [(c + 2.7 * math.cos(math.pi * i / 12), ze + 1.5 * math.sin(math.pi * i / 12)) for i in range(13)]; a = sg * 2.6; q = [F.p(a, b, zz) for b, zz in g]; K.face(n, "kalk", q if sg < 0 else q[::-1], KALK)
            for (b, u), (c_, v) in zip(g, g[1:]): f = [F.p(a, b, u), F.p(a, c_, v), F.p(sg * 1.3, c_, v), F.p(sg * 1.3, b, u)]; K.face(n, "kalk", f if sg > 0 else f[::-1], KALK)
        fig("Fig_st_panzer", *F.xy(3.6, s * 2.85), z + 1.3, F.rot); bx(K, n, "kalk", F, 3.2, 4.0, s * 2.85 - .4, s * 2.85 + .4, z - .5, z + 1.3, KALK)
        for a in (-1.6, 1.6): fig("Fig_st_toga" if a < 0 else "Fig_st_goettin", *F.xy(a, s * 5.), z + 4.92, F.rot + (math.pi if a < 0 else 0), .95)
    fig("Fig_gold_st_quadriga", *F.xy(0, 0), z + 11.7, F.rot + math.pi / 2 * 0, 1.15)
    n = "Nordtor"; F = FR((402.6, 668.3), AZ - 90); z = g1(F.x, F.y); bogenbau(K, n, F, 12.25, 4.2, z, 9.2, [(0, 3.5, 5.4)], SAND, "sandstein", (-3.1, 3.1), 5.2, .75, .5, 1.7)
    for s in (-1, 1): bx(K, n, "kalk", F, 3.2, 5.35, *sorted((s * 2.2, s * 4.35)), z - .5, z + 1.6, KALK); fig("Fig_st_toga", *F.xy(4.3, s * 3.27), z + 1.6, F.rot)
    F = FR((580.6, 494.6), AZ); F = Frame(193.4, 119.2, AZ); n = "Osttor"; z = g1(F.x, F.y); bogenbau(K, n, F, 13., 4.2, z, 9.4, [(0, 4.2, 5.8)], SAND, "sandstein", (-3.4, 3.4), 5.2, .58, .6, 1.7)
    F = FR((-22.2, 649.7), azp((-29, 657), (-15, 641)) + 0); n = "Lambaesistor"; z = g1(F.x, F.y); bogenbau(K, n, F, 13.75, 3.2, z, 10.0, [(0, 4.12, 6.0)], SAND, "sandstein", (-5.6, -2.8, 2.8, 5.6), 5.74, .65, .7, 1.8)
    F = Frame(363, 89, AZ + 12); n = "Ostvorstadttor"; z = g1(F.x, F.y); bogenbau(K, n, F, 14.34, 3.2, z, 10.0, [(0, 4.2, 6.0)], SAND, "sandstein", (-5.6, -2.8, 2.8, 5.6), 5.74, .65, .7, 1.8)
# ---------------------------------------------------------------- capitol
def kapitol(K):
    n = "Kapitol"; z = Z["kapitol"]; O = pp(KAP); K.flat(n + "_Hof", "pflaster", O.buffer(-.4), z + .04, BLAU); W = O.difference(O.buffer(-.9, join_style="mitre")); E = [P(*q) for q in KAP]
    gate = Frame(*((np.array(E[1]) + E[2]) / 2), KF.az); W = W.difference(gate.rect(-3, 3, -1.2, 1.2)); K.prism(n + "_Umfassung", "sandstein", W, 1062.0, z + 5.2, SAND); K.prism(n + "_Umfassung", "kalk", W.buffer(.12, join_style="mitre"), z + 5.2, z + 5.5, KALK, bottom=True)
    # temple: 53 x 23 m with stairs, podium 6 m, columns 14 m, 22 in all
    T = Frame(*KF.xy(18.4, 0), KF.az); L = 35.6; f = L / 2; e = 1.44 * .8; dx = 4.15; sides = [f - e - dx * i for i in range(1, 8)]; bf = 11.5 - e
    t = "Kapitolstempel"; zz = temple(K, t, T, L, 23., z, 6.0, 6, sides, 14., 1.44, (-f + 1.2, f - e - 2 * dx - 2.4, 5.6 + .9), KALK, [(f - e - dx, -bf + 2 * bf / 5), (f - e - dx, bf - 2 * bf / 5)], 4.4, .42)
    for s in (-1, 1): bx(K, t, "sandstein", T, f, f + 7.6, *sorted((s * 7.3, s * 11.5)), z - 1.5, z + 6, KALK); bx(K, t, "sandstein", T, f + 7.6, f + 11, *sorted((s * 7.3, s * 11.5)), z - 1.5, z + 2.6, KALK)
    stairs(K, t, "kalk", T, f, f + 9.2, -7.3, 7.3, z + 2.4, z + 6, KALK, 24); stairs(K, t, "kalk", T, f + 9.2, f + 17, -7.3, 7.3, z, z + 2.4, KALK, 16)
    bx(K, n + "_Altar", "kalk", T, f + 27, f + 33, -2.55, 2.55, z - .4, z + 1.7, KALK); bx(K, n + "_Altar", "kalk", T, f + 26.8, f + 33.2, -2.75, 2.75, z + 1.7, z + 1.95, KALK, True)
    # porticoes: columns 3.6 m on three sides, roofs behind them
    I = [np.array(q) for q in O.buffer(-.9, join_style="mitre").exterior.coords[:-1]]; near = lambda q: min(I, key=lambda c: np.hypot(*(c - np.array(q))))
    A, B, C, D = (near(q) for q in E); W0 = Frame(0, 0, 0)
    def hall(p, q, cut0=0., cut1=0.):
        d = (q - p) / np.hypot(*(q - p)); nrm = np.array([d[1], -d[0]]); p, q = p + d * (4.4 + cut0) + nrm * 4.0, q - d * (4.4 + cut1) + nrm * 4.0; l = math.dist(p, q); stoa(K, n + "_Portikus", W0, (q[1], q[0]), (p[1], p[0]), 4.0, max(3, round(l / 3.2) + 1), 3.6, .4, "korinthisch", z, KALK, .35, fcol="#c9c2b4", ends=2.)
    hall(A, B); hall(C, D); hall(B, C, 0, 0)
    d = np.array(A) - np.array(D); d /= np.hypot(*d); l = math.dist(A, D); m = l / 2
    for p, q in ((D, D + d * (m - 13)), (D + d * (m + 13), A)): p, q = np.array(p), np.array(q); nrm = np.array([d[1], -d[0]]); stoa(K, n + "_Portikus", W0, tuple((q + nrm * 4 - d * (.6 if np.allclose(q, A) is False else 4.4))[::-1]), tuple((p + nrm * 4 + d * (4.4 if np.allclose(p, D) else .6))[::-1]), 4., 5, 3.6, .4, "korinthisch", z, KALK, .35, fcol="#c9c2b4")
    # propylaea on the street: 61 x 4.4 m, twelve columns 6.2 m
    g = gate; zs = g1(*g.xy(8, 0)); S, l, hi = stoa(K, n + "_Vorhalle", g, (5.4, -29.5), (5.4, 29.5), 4.8, 12, 6.2, .63, "korinthisch", z - .55, KALK, .55, None, pitch=.3, drop=4); stairs(K, n + "_Vorhalle", "kalk", g, 5.8, 7.4, -29.5, 29.5, min(zs, z - .6), z, KALK, 4 if z - zs < 1.2 else None)
    for s in (-1, 1): tuer(K, n + "_Vorhalle", Frame(*g.xy(.5, 0), g.az - 90), 0, 0, z, 2.2, 4.0) if s > 0 else None
    fig("Fig_st_goettin", *T.xy(-f + 3.2, 3.8), zz, T.rot, 1.9); fig("Fig_st_goettin", *T.xy(-f + 3.2, -3.8), zz, T.rot, 1.9)
# ---------------------------------------------------------------- markets, temple of the Genius
def maerkte(K):
    n = "Sertiusmarkt"; F = FR((225, 444.5), azp((224.2, 416), (225.6, 470))); z = Z["markt"]; hw = 13.0; K.flat(n + "_Hof", "pflaster", F.rect(-17.3, 20.9, -hw, hw), z + .04, BLAU)     # a = north
    for s in (-1, 1): bx(K, n, "sandstein", F, -17.3, 20.9, *sorted((s * hw, s * (hw - .6))), z - 1.5, z + 5.2, SAND) if s < 0 else [bx(K, n, "sandstein", F, u, v, hw - .6, hw, z - 1.5, z + 5.2, SAND) for u, v in ((-17.3, .4), (2.9, 20.9))]
    bx(K, n, "sandstein", F, .4, 2.9, hw - .6, hw, z + 3.4, z + 5.2, SAND, True)
    for s in (-1, 1): K.column("korinthisch", 4.2, .4, *F.xy(1.65 + s * 1.9, hw + .7), z, F.rot, KALK, None, n, "kalk")
    bx(K, n, "kalk", F, -.8, 4.1, hw, hw + 1.1, z + 4.2, z + 4.7, KALK, True)
    x0, x1 = -10.2, 14.1; b = 7.65                   # court 24.3 x 15.3
    stoa(K, n, F, (x1, -b), (x0 - 1, -b), 4.6, 7, 4.5, .45, "korinthisch", z, KALK, .3); stoa(K, n, F, (x0 - 1, b), (x1, b), 4.6, 7, 4.5, .45, "korinthisch", z, KALK, .3); stoa(K, n, F, (x1, b), (x1, -b), 3.4, 6, 4.5, .45, "korinthisch", z, KALK, .3)
    q = F.rect(17.6, 20.9, -hw, hw).difference(F.rect(17, 21, -1.4, 1.4)); K.prism(n, "sandstein", q, z - 1.2, z + 6.6, SAND); K.plane_roof(n + "_Dach", F.rect(17.3, 21.3, -hw - .3, hw + .3), lambda x, y: z + 7.4 - .25 * (F.inv(x, y)[0] - 17.3), TILE); bx(K, n, "sandstein", F, 17.6, 20.9, -1.4, 1.4, z + 3.6, z + 6.6, SAND, True)
    for i in range(6): bb = (-10.5, -7, -3.5, 3.5, 7, 10.5)[i]; tuer(K, n, Frame(*F.xy(20.9, bb), F.az - 90 + 180), 0, 0, z + .4, 1.9, 2.4)
    stoa(K, n + "_Vorhalle", F, (24.6, -11), (24.6, 11), 3.7, 8, 4.4, .45, "korinthisch", z - .1, KALK, .35)
    for s in (-1, 1): bx(K, n, "kalk", F, 21.4, 22.4, s * 2.2 - .45, s * 2.2 + .45, z, z + 1.6, KALK); fig("Fig_st_toga" if s > 0 else "Fig_st_goettin", *F.xy(21.9, s * 2.2), z + 1.6, F.rot)
    # hemicycle: seven radial stalls, timber roof on brackets
    A = Frame(*F.xy(-16.5, 0), F.az); r = 11.95; W = halbring(A, r - .8, r, 90, 270, 28); K.prism(n, "sandstein", W, z - 2, z + 7.0, SAND); K.prism(n, "kalk", W.buffer(.12), z + 7.0, z + 7.3, KALK, bottom=True); K.flat(n, "pflaster", Polygon(A.ell(0, 0, r - .5, r - .5, 28, math.pi / 2, 1.5 * math.pi)).union(A.rect(0, 1.5, -r, r)), z + .4, BLAU); bx(K, n, "kalk", A, 1.2, 1.9, -r, r, z - .5, z + .22, KALK)
    for i in range(8): t = math.radians(90 + 180 * i / 7); Q = Frame(*A.xy(0, 0), A.az + math.degrees(t)); 0 < i < 7 and bx(K, n, "sandstein", Q, 8.0, r - .7, -.28, .28, z, z + 3.6, "#d2bf9c")
    for i in range(7): t = math.radians(90 + 180 * (i + .5) / 7); Q = Frame(*A.xy(0, 0), A.az + math.degrees(t)); bx(K, n, "kalk", Q, 8.1, 8.5, -1.0, 1.0, z + 1.2, z + 1.42, "#c9c2b4", True); [bx(K, n, "kalk", Q, 8.15, 8.45, s * .95 - .1, s * .95 + .1, z + .4, z + 1.2, "#c9c2b4") for s in (-1, 1)]
    for i in range(6): K.column("korinthisch", 5.2, .52, *A.xy(1.0, -9.5 + 3.8 * i), z + .4, A.rot, KALK, None, n, "kalk")
    beam(K, n, Frame(*A.xy(1.0, 0), A.az + 90), -r, r, 0, z + 5.6, .95, .5); ap = z + 10.1
    for i in range(14): t, u = (math.radians(90 + 180 * (i + k) / 14) for k in (0, 1)); f = [(*A.xy(.8, 0), ap), (*A.xy((r + .3) * math.cos(t), (r + .3) * math.sin(t)), z + 7.35), (*A.xy((r + .3) * math.cos(u), (r + .3) * math.sin(u)), z + 7.35)]; nn = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])); f = f if nn[2] > 0 else f[::-1]; K.face(n + "_Dach", "dach", f, TILE); K.face(n + "_Dach", "holz", [(x, y, h - .15) for x, y, h in f[::-1]], "#8a6f52")
    f = [A.p(1.0, -r - .1, z + 6.5), A.p(1.0, r + .1, z + 6.5), A.p(1.0, 0, ap)]; K.face(n + "_Dachgiebel", "putz", f, PUTZ); K.face(n + "_Dachgiebel", "putz", f[::-1], PUTZ)
    C = Frame(*F.xy(2, 0), F.az); K.prism(n + "_Brunnen", "kalk", C.rect(-1.32, 1.32, -1.32, 1.32).difference(C.rect(-1.1, 1.1, -1.1, 1.1)), z - .2, z + .95, KALK); K.flat(n + "_Brunnen_Wasser", "wasser", C.rect(-1.1, 1.1, -1.1, 1.1), z + .75, "#3a6f78"); K.lathe
    # clothes market (date open)
    n = "Unsicher_Kleidermarkt"; F = FR((204.6, 477.4), azp((203, 465), (206.3, 489))); z = 1057.9; saal(K, n, F, 24.25, 10.4, z, 5.4, SAND, "sandstein", [("b1", 1)], 5, 3.5, .34, dw=2., dh=3.); S = stoa(K, n + "_Vorhalle", F, (15.6, -5.2), (15.6, 5.2), 3.3, 4, 4.2, .45, "korinthisch", z, KALK, .0 + .31); stairs(K, n, "kalk", F, 16.1, 18., -5.2, 5.2, z - .9, z + .31, KALK, 6)
    # east market: two half-round courts
    n = "Ostmarkt"; F = FR((481.4, 465.2), azp((482, 440), (480, 490))); z = Z["ostmarkt"]; hw = 14.; O = F.rect(-24.6, 24.4, -hw, hw); K.prism(n, "sandstein", O.difference(F.rect(-24, 23.8, -hw + .6, hw - .6)), z - 2, z + 5.0, SAND); K.flat(n, "pflaster", O.buffer(-.5), z + .04, "#c0b49a")
    for sg, c0 in ((1, 5.), (-1, -5.)):
        C = Frame(*F.xy(c0 - sg * 3.2, 0), F.az + (0 if sg > 0 else 180)); t = [math.radians(-82 + 164 * i / 9) for i in range(10)]
        for u in t: K.column("dorisch", 3.4, .45, *C.xy(8.2 * math.cos(u), 8.2 * math.sin(u)), z, C.rot, SAND, None, n, "sandstein")
        for u, v in zip(t, t[1:]):
            q = lambda r, w_: C.xy(r * math.cos(w_), r * math.sin(w_)); K.prism(n, "sandstein", Polygon([q(8., u), q(8.4, u), q(8.4, v), q(8., v)]), z + 3.4, z + 3.75, SAND, bottom=True); K.plane_roof(n + "_Dach", Polygon([q(7.9, u), q(13.2, u), q(13.2, v), q(7.9, v)]), lambda x, y: z + 3.8 + .22 * (math.hypot(x - C.x, y - C.y) - 8), TILE)
            m = (u + v) / 2; Q = Frame(*C.xy(0, 0), C.az + math.degrees(m)); bx(K, n, "sandstein", Q, 11.8, 12.2, -1.5, 1.5, z, z + 4.5, "#cbb088"); bx(K, n, "sandstein", Q, 11.1, 11.5, -.9, .9, z, z + 1.0, "#c9c2b4")
        K.flat(n, "erde", C.rect(0, 1, -.1, .1), z + .05, "#b0a080")
    stairs(K, n, "kalk", F, 24.4, 27.2, -5, 5, 1057.0, z + .06, KALK); [bx(K, n, "sandstein", F, 23.8, 24.4, *q, z, z + 5, SAND) for q in ()]; tuer(K, n, Frame(*F.xy(24.4, 0), F.az + 90), 0, 0, z, 2.6, 3.4)
    # temple of the Genius of the colony, dedicated AD 169
    n = "Geniustempel"; F = FR((227.2, 527.), azp((227.4, 534), (226.6, 505))); z = g1(*F.xy(12, 0)); O = pp([(214, 502.8), (237.6, 496.2), (237.4, 534.8), (219, 535)]); K.drape(n + "_Hof", "pflaster", O.buffer(-.4), z + .05, BLAU, 40)
    p = [P(214, 502.8), P(237.6, 496.2)]; W = O.difference(O.buffer(-.6, join_style="mitre")); mid = Frame(*((np.array(p[0]) + p[1]) / 2), math.degrees(math.atan2(p[1][0] - p[0][0], p[1][1] - p[0][1]))); W = W.difference(unary_union([mid.rect(a - 1.1, a + 1.1, -1.2, 1.2) for a in (-7.6, 0, 7.6)])); K.prism(n, "sandstein", W, z - 2, z + 4.6, SAND)
    for a in (-7.6, 0, 7.6): zs = g1(*mid.xy(a, 2.6)); bx(K, n, "sandstein", mid, a - 1.1, a + 1.1, -.6, 0, z + 3.0, z + 4.6, SAND, True); stairs(K, n, "kalk", Frame(*mid.xy(a, 0), mid.az + 90), 0, 1.8, -1.2, 1.2, min(zs, z - .3), z + .05, KALK)
    temple(K, n, Frame(*F.xy(0, 0), F.az), 11.5, 8.2, z, 2.6, 4, (), 4.95, .5, (-5.4, 1.6, 3.6)); stairs(K, n, "kalk", F, 5.75, 10.6, -2.8, 2.8, z, z + 2.6, KALK, 16); bx(K, n, "kalk", F, 13.0, 14.6, -.9, .9, z, z + 1.2, KALK)
    for s in (-1, 1): stoa(K, n, F, *(((-6, 7.0), (21, 7.4)) if s > 0 else ((19, -7.0), (-6, -6.4))), 2.4, 6, 3.4, .36, "korinthisch", z, KALK, .3)
# ---------------------------------------------------------------- baths: masses with vaults over the documented halls
def thermen(K):
    n = "Grosse_Nordthermen"; z = 1048.9; O = pp([(285.7, 774), (364.4, 775.5), (365.6, 725), (342.7, 724), (342.7, 710), (313.5, 710), (313.5, 723.5), (287, 723.5)]); K.prism(n, "ziegel", O, 1045.5, z + 6.2, "#b5937a"); K.prism(n, "kalk", O.buffer(.2, join_style="mitre").difference(O.buffer(-.7, join_style="mitre")), z + 6.2, z + 6.6, KALK, bottom=True); K.flat(n + "_Dachterrasse", "mosaik", O.buffer(-.7, join_style="mitre"), z + 6.22, "#55524e"); K.prism(n, "sandstein", O.buffer(.15, join_style="mitre").difference(O), 1045.5, z + .6, SANDD)
    F = FR((326.3, 749.5), AZ); t = lambda a0, a1, b0, b1, h0, h: tonne(K, n, F, a0, a1, b0, b1, z + h0, h, base=z + 6)
    t(-14.6, 14.6, -14.2, -.2, 10.5, 5.4); [tonne(K, n, Frame(*F.xy(s * 21.8, -7.5), AZ + 90), -11.8, 11.8, -6.6, 6.6, z + 8.2, 4.8, base=z + 6) for s in (-1, 1)]; t(-8, 8, -22.4, -15, 7.4, 3.2); tonne(K, n, Frame(*F.xy(0, 31.4), AZ + 90), -8., 7., -6.2, 6.2, z + 8.2, 4.8, base=z + 5.5); [tonne(K, n, Frame(*F.xy(s * 9.5, 12.5), AZ + 90), -5, 5, -4.6, 4.6, z + 6.9, 3.6, base=z + 6) for s in (-1, 1)]
    for s in (-1, 1): tonne(K, n, Frame(*F.xy(s * 33.4, 14), AZ + 90), -5.4, 5.4, -4.8, 4.8, z + 6.9, 3.6, base=z + 6)
    q = FR((364.8, 758.5), AZ); stairs(K, n, "kalk", q, 0, 5.2, -5.6, 5.6, 1046.9, z, KALK, 10); tuer(K, n, Frame(q.x, q.y, AZ - 90), 0, .15, z, 2.6, 3.8)
    for a in range(-34, 35, 7): fenster(K, n, Frame(*F.xy(a, -25.2), AZ + 180), 0, .0, z + 3.2, 1.6, 2.0)
    n = "Grosse_Suedthermen"; z = 1066.2; O = pp([(324.5, 255), (331, 270), (342, 278.6), (353, 278.6), (361, 279.4), (372, 277), (381, 263), (385, 256), (379, 247), (370, 244), (363, 240), (354, 244), (343, 239)]); K.prism(n, "bruch", O, 1062.5, z + 5.4, "#c7ab84"); K.prism(n, "kalk", O.buffer(.15, join_style="mitre").difference(O.buffer(-.6, join_style="mitre")), z + 5.4, z + 5.75, KALK, bottom=True); K.flat(n + "_Dachterrasse", "mosaik", O.buffer(-.6, join_style="mitre"), z + 5.42, "#6a655d")
    az = azp((361, 279), (382, 262)); S = FR((368.5, 261.5), az); saal(K, n, S, 24, 9, z + 5.4, 3.6, "#c7ab84", "bruch", (), 6, 1.4, .34, drop=.4, fw=1., fh=1.3)
    for c, a_, L, W, h in (((340, 263), az, 13.3, 6.4, 3.2), ((343.5, 252.5), az, 9.6, 6.4, 3.0), ((350, 266.5), az, 7, 7, 3.0), ((336, 257), az + 90, 9, 6, 2.8), ((357, 252), az, 8, 7.6, 3.0)): tonne(K, n, FR(c, a_), -L / 2, L / 2, -W / 2, W / 2, z + 6.6, h, base=z + 5, wcol="#c08c6c")
    for c, r, d in (((380.5, 268.5), 12.4, az - 90), ((379, 248.4), 7.6, 160), ((352.3, 241.2), 8.0, 195)): Q = FR(c, d); W = halbring(Q, r - .7, r, -92, 92, 24); K.prism(n, "bruch", W, 1062.5, z + 4.2, "#c7ab84"); K.flat(n, "pflaster", Polygon(Q.ell(0, 0, r - .3, r - .3, 24, -math.pi / 2, math.pi / 2)), z + .05, BLAU); K.prism(n, "kalk", W.buffer(.1), z + 4.2, z + 4.45, KALK, bottom=True)
    K.prism(n + "_Zisterne", "bruch", pp([(326.5, 243.5), (335.5, 239), (330.5, 230.5), (321, 235.5)]), 1062, z + 3.2, "#c7ab84"); K.prism(n + "_Zisterne", "bruch", pp([(340.5, 234.5), (349.8, 228), (346.5, 222.5), (337, 229)]), 1061.5, z + 2.0, "#c7ab84")
    n = "Grosse_Ostthermen"; z = 1051.2; F = FR((544.2, 516.5), AZ); bx(K, n, "sandstein", F, -24.4, 24.4, -16.8, 15.2, 1046.5, z + 5.8, "#c7ab84"); K.prism(n, "kalk", F.rect(-24.6, 24.6, -17, 15.4).difference(F.rect(-23.8, 23.8, -16.2, 14.6)), z + 5.8, z + 6.2, KALK, bottom=True); K.flat(n + "_Dachterrasse", "mosaik", F.rect(-23.8, 23.8, -16.2, 14.6), z + 5.82, "#6a655d"); tuer(K, n, Frame(*F.xy(0, 15.2), AZ), 8, 0, z, 2.6, 3.6)
    tonne(K, n, Frame(*F.xy(-2, -8), AZ + 90), -6.8, 6.8, -4., 4., z + 7.6, 3.4, base=z + 5); tonne(K, n, F, -20, -7.5, -14, -7.5, z + 7.2, 3., base=z + 5); tonne(K, n, F, -22, -7.2, 0, 7, z + 7.2, 3.1, base=z + 5); saal(K, n, Frame(*F.xy(12, 0), AZ), 20, 14, z + 5.6, 3.2, "#c7ab84", "sandstein", (), 5, 1.2, .32, drop=.3, fw=1., fh=1.3)
    for a in range(-20, 24, 6): abs(a - 8) > 3 and fenster(K, n, Frame(*F.xy(a, 15.2), AZ), 0, 0, z + 3., 1.3, 1.6)
    for n, e, zf, col in (("Kleine_Nordthermen", ((410, 655.3), (430, 634.4)), None, "#c7ab84"), ("Kleine_Ostthermen", ((496, 461), (517.3, 440.8)), None, "#c08c6c"), ("Kleine_Zentralthermen", ((333.7, 400.7), (351.6, 380.6)), None, "#c7ab84")): bad(K, n, R(*e), col)
def bad(K, n, q, col, F=CF, h=5.0):
    a0, a1, b0, b1 = q; g = [g1(*F.xy(a, b)) for a in (a0, a1) for b in (b0, b1)]; z = sum(g) / 4 + .4; z = max(z, max(g) - .5); bx(K, n, "bruch", F, a0, a1, b0, b1, min(g) - 1, z + h, col); K.flat(n + "_Dachterrasse", "mosaik", F.rect(a0 + .4, a1 - .4, b0 + .4, b1 - .4), z + h + .03, "#6a655d"); K.prism(n, "kalk", F.rect(a0 - .1, a1 + .1, b0 - .1, b1 + .1).difference(F.rect(a0 + .4, a1 - .4, b0 + .4, b1 - .4)), z + h, z + h + .35, KALK, bottom=True)
    L, W = a1 - a0, b1 - b0; tonne(K, n, F, a0 + L * .08, a0 + L * .5, b0 + W * .1, b0 + W * .45, z + h + 1.0, W * .17, base=z + h - .2, wcol=col); tonne(K, n, F, a0 + L * .08, a0 + L * .42, b0 + W * .55, b0 + W * .9, z + h + .8, W * .16, base=z + h - .2, wcol=col); saal(K, n, Frame(*F.xy(a0 + L * .74, b0 + W * .5), F.az + 90), W * .62, L * .36, z + h - .1, 2.0, col, "bruch", (), 3, .6, .32, drop=.1, fw=.8, fh=.9)
    S = Frame(*F.xy(a0 + L * .5, b1), F.az); zd = g1(*S.xy(0, .8)); tuer(K, n, S, 0, 0, max(zd, z - 1.2) + .1, 1.7, 2.7); [fenster(K, n, S, a, 0, z + 3.0, .9, 1.1) for a in (-L * .32, L * .32)]
# ---------------------------------------------------------------- water sanctuary (AD 213); hidden under the later fort
def quellheiligtum(K):
    n = "Weg_Quellheiligtum"; F = QF; z = Z["quell"]; L = 148.; hw = 21.7; kw = dict(order="korinthisch", h=4.6, d=.48, z=z, floor=.35, fcol="#c9c2b4", col=KALK)
    K.flat(n + "_Hof", "pflaster", F.rect(-L, 0, -hw, hw), z + .03, "#c3b9a4"); wl = F.rect(-L, 0, -hw, hw); W = wl.difference(wl.buffer(-.6, join_style="mitre")).difference(F.rect(-1, 1, -3, 3)); K.prism(n, "putz", W, z - 3, z + 6.6, PUTZ); K.prism(n, "putz", W.buffer(-.0), z + 6.6, z + 6.75, KALK)
    g = 6.; stoa(K, n, F, (-L + 14, -hw + 6), (-6.2, -hw + 6), 5.3, 40, **kw, back=None) if False else None
    stoa(K, n, F, (-6.4, -hw + 6), (-L + 14, -hw + 6), 5.4, 38, **kw); stoa(K, n, F, (-L + 14, hw - 6), (-6.4, hw - 6), 5.4, 38, **kw); stoa(K, n, F, (-6.4, hw - 6), (-6.4, 3.4), 5.7, 5, **kw); stoa(K, n, F, (-6.4, -3.4), (-6.4, -hw + 6), 5.7, 5, **kw)
    bx(K, n, "sandstein", F, -1.6, 1.0, -4.6, -2.6, z - 1, z + 7.4, SAND); bx(K, n, "sandstein", F, -1.6, 1.0, 2.6, 4.6, z - 1, z + 7.4, SAND); bx(K, n, "kalk", F, -1.8, 1.2, -4.8, 4.8, z + 6.2, z + 7.4, KALK, True); gable(K, n, F, -1.6, 1.0, -4.6, 4.6, z + 7.4, .4, .4, "kalk", KALK)
    # pool 27 x 7 m, marble, bronze railing
    q = FR((274.5, -133.9), F.az); a0, a1, b0, b1 = -14.0, 13.6, -3.6, 3.6; Q = q.rect(a0, a1, b0, b1); K.prism(n + "_Becken", "marmor", Q.buffer(.8, join_style="mitre").difference(Q), z - 1.8, z + .3, MARM); K.flat(n + "_Becken_Wasser", "wasser", Q, z - .25, "#2f7f88")
    r = Q.buffer(.4, join_style="mitre"); c = list(r.exterior.coords); [K.prism(n + "_Becken", "metall", LineString([p, s]).buffer(.035, cap_style="square"), z + h, z + h + .06, "#a8834a", bottom=True) for p, s in zip(c, c[1:]) for h in (.75, 1.25)]
    for p, s in zip(c, c[1:]):
        l = math.dist(p, s); m = max(1, round(l / 1.7)); [K.prism(n + "_Becken", "metall", Point(p[0] + (s[0] - p[0]) * i / m, p[1] + (s[1] - p[1]) * i / m).buffer(.05, quad_segs=2), z + .3, z + 1.31, "#a8834a") for i in range(m)]
    # three temples at the south end, facing north
    B = FR((274.9, -159.), F.az); temple(K, n + "_Tempel", B, 9.8, 7.5, z, 1.8, 4, (), 5., .5, (-4.6, .9, 3.2)); stairs(K, n + "_Tempel", "kalk", B, 4.9, 7.6, -2.6, 2.6, z, z + 1.8, KALK)
    for s in (-1, 1): T = Frame(*B.xy(-.6, s * 9.4), F.az); temple(K, n + "_Tempel", T, 7.1, 5.1, z, 1.5, 2, (), 4., .42, (-3.3, .9, 2.1), door=1.6); stairs(K, n + "_Tempel", "kalk", T, 3.55, 5.8, -1.9, 1.9, z, z + 1.5, KALK)
    return wl
# ---------------------------------------------------------------- fountains
def brunnen(K):
    for a, b, w, l in ((cf(357.5, 485.5)[0], cf(357.5, 485.5)[1], 2.1, 1.3), (cf(437.6, 484.5)[0], cf(437.6, 484.5)[1], 1.8, 1.4)): trog(K, *CF.xy(a, b), w, l, AZ + 90)
    trog(K, *P(296.4, 372), 2.0, 1.2, AZ); trog(K, *P(329.8, 280.8), 2.6, 1.6, AZ + 45); [trog(K, *Frame(193.4, 119.2, AZ).xy(-8.4, s * 4.4), 3.0, 1.7, AZ) for s in (-1, 1)]
    T = Frame(*((np.array(P(216, 361)) + P(233.7, 300.5)) / 2), KF.az); trog(K, *T.xy(9.6, -27), 4.8, 1.2, KF.az + 90)
def trog(K, x, y, w, l, az):
    F = Frame(x, y, az); z = g1(x, y) + .05; n = "Brunnen"; g = F.rect(-w / 2, w / 2, -l / 2, l / 2); K.prism(n, "sandstein", g.difference(F.rect(-w / 2 + .18, w / 2 - .18, -l / 2 + .18, l / 2 - .18)), z - .5, z + .85, "#cdb083"); K.flat(n + "_Wasser", "wasser", F.rect(-w / 2 + .15, w / 2 - .15, -l / 2 + .15, l / 2 - .15), z + .68, "#3a6f78"); bx(K, n, "sandstein", F, -w / 2, w / 2, l / 2, l / 2 + .3, z - .5, z + 1.7, "#cdb083")
# ---------------------------------------------------------------- date open
def unsicher(K):
    n = "Unsicher_Filadelfesthermen"; F = FR((250.5, 735), azp((234, 685), (228, 754.3))); bad(K, n, (-20, 20, -11, 13), "#c7ab84", F); z = g1(*F.xy(-34, 0)); K.prism(n, "putz", F.rect(-45, -20, -14, 13).difference(F.rect(-44.5, -20.5, -13.5, 12.5)), z - 1.5, z + 3.4, PUTZ)
    bad(K, "Unsicher_Nordostthermen", R((542, 672), (574, 641.5)), "#c08c6c"); bad(K, "Unsicher_Kleine_Suedthermen", (-9, 9, -8, 8), "#c08c6c", FR((396.5, 184), 45)); bad(K, "Unsicher_Westthermen", (-18, 18, -14, 14), "#c7ab84", FR((44, 404), azp((31, 410), (59, 421)))); bad(K, "Unsicher_Kapitolsthermen", (-11, 11, -9, 9), "#c7ab84", FR((79, 309), azp((67, 314), (84, 325))))
    n = "Unsicher_Haus_Lambaesistor"; F = FR((-52, 608), azp((-88, 583), (-19, 633))); F = Frame(F.x, F.y, F.az); hof(K, n, F, -36, 2, -15, 15, g1(*F.xy(-17, 0)) + .8, 5.0, ("b0", 0)); hof(K, n, F, 4, 34, -14, 16, g1(*F.xy(18, 0)) + .8, 5.0, ("a1", 0))
    n = "Unsicher_Nordvorstadt"; [hof(K, n, CF, *R(*q), g1(*P((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2)) + .7, 4.4, ("a0", 0)) for q in (((408, 716), (432, 693)), ((411, 690), (436, 666)), ((436, 716), (463, 692)), ((440, 689), (464, 666)))]
    F = Frame(-193, 683, 85); z = g1(-193, 683); temple(K, "Unsicher_Saturntempel", F, 13, 8.5, z, 1.8, 4, (), 5., .5, (-6, 2.4, 3.7)); stairs(K, "Unsicher_Saturntempel", "kalk", F, 6.5, 9.4, -3, 3, z - .3, z + 1.8, KALK)
# ---------------------------------------------------------------- later than AD 215
def basilika_chr(K, n, F, L, W, nave, hn=8.6, ha=4.8, col=SAND, front=True):
    """church with three aisles, apse at the a0 end; F centred on the nave"""
    g = [g1(*F.xy(a, b)) for a in (-L / 2, 0, L / 2) for b in (-W / 2, W / 2)]; z = sum(g) / 6 + .35; bx(K, n, "bruch", F, -L / 2, L / 2, -W / 2, W / 2, min(g) - 1, z + ha, col); m = nave / 2
    for s in (-1, 1): K.plane_roof(n + "_Dach", F.rect(-L / 2 - .3, L / 2 + .3, *sorted((s * m, s * (W / 2 + .5)))), lambda x, y: z + ha + .15 + .3 * (W / 2 - abs(F.inv(x, y)[1])), TILE)
    bx(K, n, "bruch", F, -L / 2, L / 2, -m - .3, m + .3, z + ha - .2, z + hn, col); gable(K, n, F, -L / 2, L / 2, -m - .3, m + .3, z + hn, .4, .45, "bruch", col); A = Frame(*F.xy(-L / 2, 0), F.az + 180); r = m * .86; K.prism(n, "bruch", Polygon(A.ell(0, 0, r, r, 16, -math.pi / 2, math.pi / 2)), min(g) - 1, z + hn - 2, col)
    for i in range(16): t, u = (math.radians(-90 + 180 * (i + k) / 16) for k in (0, 1)); f = [A.p((r + .3) * math.cos(t), (r + .3) * math.sin(t), z + hn - 2), A.p((r + .3) * math.cos(u), (r + .3) * math.sin(u), z + hn - 2), A.p(0, 0, z + hn - .4)]; nn = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])); K.face(n + "_Dach", "dach", f if nn[2] > 0 else f[::-1], TILE)
    k = max(3, int(L // 4))
    for s, S in ((-1, Frame(*F.xy(L / 2, -m - .3), F.az + 180)), (1, Frame(*F.xy(-L / 2, m + .3), F.az))): [fenster(K, n, S, L * (i + .5) / k, 0, z + hn - 1.9, .8, 1.2) for i in range(k)]
    S = Frame(*F.xy(L / 2, 0), F.az - 90); [tuer(K, n, S, b, .0, max(z, g1(*S.xy(b, .8))) + .02, w, h) for b, w, h in ((0, 2., 3.2),) + (((-(m + (W / 2 - m) / 2), 1.2, 2.4), (m + (W / 2 - m) / 2, 1.2, 2.4)) if W / 2 - m > 1.8 else ())]
    return z
def spaeter(K):
    n = "Spaet_Westbasilika"; ax = azp((961, 210), (945.5, 260.5)); F = FR((-36.2, 236.5), ax); basilika_chr(K, n, F, 52, 22, 9.8); A = Frame(*F.xy(36.6, 0), F.az); z = g1(*F.xy(37, 0)) + .3; bx(K, n, "pflaster", A, -10.4, 10.4, -11, 11, z - 1.6, z, "#c3b9a4"); [stoa(K, n, A, p, q, 3., 6, 3.4, .38, "korinthisch", z, KALK, .2) for p, q in (((-7, 7.8), (7.2, 7.8)), ((7.2, -7.8), (-7, -7.8)), ((7.2, 7.8), (7.2, -7.8)))]
    M = pp([(-86.5, 285), (-68, 257), (-49, 211), (-30, 133.5), (71.5, 185.5), (50, 232), (24, 289), (0, 285), (-34, 280)]); W = M.difference(M.buffer(-.8, join_style="mitre")); g0 = G.gz(-1.); [K.prism("Spaet_Westkloster", "bruch", q, g0, G.gz(3.2), "#c4aa84") for i in range(-560, -200, 12) for j in range(-280, 0, 12) for q in polys(W.intersection(box(i, j, i + 12, j + 12)))]
    B = FR((-13, 245), ax + 90); basilika_chr(K, "Spaet_Westkloster_Nebenkirche", Frame(*B.xy(2, 0), B.az), 24, 16, 6.4, 7.2, 4.2)
    for c, L, W_ in (((-12, 268), 24, 16), ((-12, 218), 22, 16), ((13, 272), 20, 18), ((14, 250), 20, 16), ((10, 214), 20, 18), ((36, 222), 22, 20), ((46, 200), 18, 16), ((-24, 184), 22, 20), ((4, 176), 22, 18), ((-56, 270), 20, 18)): Q = FR(c, ax); hof(K, "Spaet_Westkloster_Hof", Q, -L / 2, L / 2, -W_ / 2, W_ / 2, g1(Q.x, Q.y) + .8, 4.0, ("b1", 0), col="#d3c3a4")
    basilika_chr(K, "Spaet_Nordbasilika", FR((158.5, 641), azp((175, 638), (143, 643.8))), 33, 15.4, 7.); F = FR((154.5, 676.5), azp((138, 668), (170, 663.8))); hof(K, "Spaet_Nordbasilika_Hof", F, -14, 14, -10, 10, g1(F.x, F.y) + .7, 4.2, ("b1", 0), hofr=.5)
    basilika_chr(K, "Spaet_Suedkirche", Frame(-262, -157, 60), 15, 10, 4.7, 6., 3.6); basilika_chr(K, "Spaet_Nordwestkirche", Frame(-564, 449, 130), 14, 10, 4.7, 6., 3.6); basilika_chr(K, "Spaet_Johanneskapelle", Frame(-331, -744, 135), 16, 10, 4.7, 6., 3.6); basilika_chr(K, "Spaet_Friedhofskirche", Frame(-214, -878, 60), 24, 14, 6., 7., 4.)
    # late city wall on the old line, north side and north-east corner, height assumed
    n = "Spaet_Mauer"; L = [(262, 492), (257.5, 657), (396, 666.8)], [(409, 667.8), (531, 673.2)], [(535, 673.2), (566, 675), (578, 664), (580.5, 502)], [(583, 480), (588, 330)], [(268, 474), (268, 318)]
    for l in L:
        q = [P(*p) for p in l]
        for p, s in zip(q, q[1:]):
            d = math.dist(p, s); k = math.ceil(d / 9)
            for i in range(k): u, v = ((p[0] + (s[0] - p[0]) * j / k, p[1] + (s[1] - p[1]) * j / k) for j in (i, i + 1)); g = min(g1(*u), g1(*v)); K.prism(n, "bruch", LineString([u, v]).buffer(.55, cap_style="square"), g - 1.2, g + 4.6, "#c4aa84")
    # fountain of Liberalis, octagon, middle of the 3rd century
    n = "Spaet_Liberalisbrunnen"; x, y = P(61.5, 619.5); z = g1(x, y); o = lambda r: Polygon([(x + r * math.cos(math.pi / 8 + math.pi * i / 4), y + r * math.sin(math.pi / 8 + math.pi * i / 4)) for i in range(8)]); K.prism(n, "sandstein", o(3.4), z - .8, z + .15, SANDD); K.prism(n, "sandstein", o(3.2).difference(o(3.0)), z, z + .85, SAND); K.flat(n + "_Wasser", "wasser", o(3.0), z + .6, "#3a6f78"); K.prism(n, "sandstein", o(2.35), z, z + 1.1, SAND); K.prism(n, "kalk", o(2.2), z + 1.1, z + 3.6, KALK); K.prism(n, "marmor", o(2.45), z + 3.6, z + 4.1, MARM, bottom=True); ap = (x, y, z + 5.2); c = list(o(2.45).exterior.coords); [K.face(n + "_Dach", "kalk", [(*p, z + 4.1), (*q, z + 4.1), ap], KALK) for p, q in zip(c, c[1:])]
    # library of Rogatianus, 26.5 x 25 m; replaces an ordinary house
    n = "Spaet_Bibliothek"; q = R((412.3, 548), (434, 524.5)); z = g1(*CF.xy(q[0], (q[2] + q[3]) / 2)) + .6; F = Frame(*CF.xy(q[0], (q[2] + q[3]) / 2), AZ); hw = (q[3] - q[2]) / 2; bx(K, n, "pflaster", F, 0, 12.4, -hw, hw, z - 2, z, BLAU); stairs(K, n, "kalk", F, 0, -1.0, -3.4, 3.4, z - .6, z, KALK, 3)
    [bx(K, n, "bruch", F, 0, 12, *sorted((s * hw, s * (hw - .6))), z - 2, z + 5.2, SAND) for s in (-1, 1)]; stoa(K, n, F, (.4, 6), (8.6, 6), 5, 4, 4.4, .42, "korinthisch", z, KALK, .16); stoa(K, n, F, (8.6, -6), (.4, -6), 5, 4, 4.4, .42, "korinthisch", z, KALK, .16); stoa(K, n, F, (8.6, 6), (8.6, -6), 3.6, 6, 4.4, .42, "korinthisch", z, KALK, .16)
    bx(K, n, "ziegel", F, 12.2, 23.0, -hw, -6.6, z - 2, z + 5, "#c08c6c"); bx(K, n, "ziegel", F, 12.2, 23.0, 6.6, hw, z - 2, z + 5, "#c08c6c"); [K.plane_roof(n + "_Dach", F.rect(12., 23.3, *sorted((s * 6.4, s * (hw + .3)))), lambda x, y: z + 5.2 + .25 * (hw - abs(F.inv(x, y)[1])), TILE) for s in (-1, 1)]
    C = Frame(*F.xy(17.0, 0), AZ); H = halbring(C, 5.5, 7.0, -90, 90, 20); K.prism(n, "ziegel", H, z - 2, z + 8.4, "#c08c6c"); bx(K, n, "ziegel", F, 12.2, 17.0, -7, 7, z - 2, z + 8.4, "#c08c6c"); gable(K, n, F, 12.2, 17.2, -7, 7, z + 8.4, .3, .36, "ziegel", "#c08c6c"); tuer(K, n, Frame(*F.xy(12.2, 0), AZ + 90), 0, 0, z, 3.0, 4.4)
    for i in range(5):                               # half dome
        w0, w1 = math.pi / 2 * i / 5, math.pi / 2 * (i + 1) / 5
        for j in range(16): t, u = (math.radians(-90 + 180 * (j + k) / 16) for k in (0, 1)); v = lambda w_, t_: C.p(7.1 * math.cos(w_) * math.cos(t_), 7.1 * math.cos(w_) * math.sin(t_), z + 8.4 + 3.0 * math.sin(w_)); f = [v(w0, t), v(w0, u), v(w1, u), v(w1, t)]; nn = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])); K.face(n + "_Dach", "dach", f if nn[2] > 0 else f[::-1], TILE)
    # Byzantine fort, AD 539: curtain 111.25 x 67 m, eight towers
    n = "Spaet_Festung"; F = FR((306.6, -136.8), azp((250, -103.5), (361, -97))); z = 1070.; a, b = 55.6, 33.5; st = "#c2a87f"; O = F.rect(-a, a, -b, b); K.prism(n, "sandstein", O.difference(O.buffer(-2.6, join_style="mitre")), z - 5, z + 9.2, st); K.flat(n + "_Hof", "erde", O.buffer(-2.6, join_style="mitre"), z + .1, "#ab9674")
    par = O.difference(O.buffer(-.5, join_style="mitre")); K.prism(n, "sandstein", par, z + 9.2, z + 10.1, st)
    for l, f in ((2 * a, lambda s, t: F.xy(t - a, s * (b - .25))), (2 * b, lambda s, t: F.xy(s * (a - .25), t - b))):
        for s in (-1, 1):
            for i in range(int(l / 2.4)): x, y = f(s, 1.2 + 2.4 * i); K.prism(n, "sandstein", Frame(x, y, F.az).rect(-.55, .55, -.25, .25) if l > 100 else Frame(x, y, F.az).rect(-.25, .25, -.55, .55), z + 10.1, z + 10.9, st)
    for ta, tb in ((-a, -b), (a, -b), (a, b), (-a, b), (-4, -b - 2), (1, b + 2), (-a - 2, 1), (a + 2, 1)):
        T = Frame(*F.xy(ta, tb), F.az); w = 3.9; bx(K, n, "sandstein", T, -w, w, -w, w, z - 5, z + 13.2, st); bx(K, n, "sandstein", T, -w - .15, w + .15, -w - .15, w + .15, z + 13.2, z + 13.5, SANDD, True); [bx(K, n, "sandstein", T, x - .5, x + .5, y - .5, y + .5, z + 13.5, z + 14.4, st) for x in (-3.4, -1.1, 1.1, 3.4) for y in (-3.4, -1.1, 1.1, 3.4) if max(abs(x), abs(y)) > 3]
    zt = g1(*F.xy(-4, -b - 7)); tuer(K, n, Frame(*F.xy(-4, -b - 2 - 3.9), F.az + 180), 0, 0, zt, 2.6, 3.4)
    for (a0, a1, b0, b1) in ((4, 45, -15.5, -10.4), (0, 44, 4, 14.5), (-52, -44, -24, 24), (-34, 52, 25, 30.6), (8, 50, -30.8, -25.5), (46, 52.4, -24, 24), (-40, -12, -26, -16), (-26, -9, 14, 21)):
        T = Frame(*F.xy((a0 + a1) / 2, (b0 + b1) / 2), F.az + (0 if a1 - a0 > b1 - b0 else 90)); l, w = max(a1 - a0, b1 - b0), min(a1 - a0, b1 - b0); saal(K, n + "_Kaserne", T, l, w, z + .1, 3.2, "#cbb592", "bruch", [("b1", -l / 2 + 2 + 3.6 * i) for i in range(int((l - 1) / 3.6))], 0, None, .3, .5, dw=1.0, dh=2.0)
    q = FR((274.5, -133.9), QF.az); Q = q.rect(-14, 13.6, -3.6, 3.6); K.prism(n + "_Becken", "marmor", Q.buffer(.8, join_style="mitre").difference(Q), z - 1, z + 1.1, MARM); K.flat(n + "_Becken_Wasser", "wasser", Q, z + .7, "#2f7f88")
