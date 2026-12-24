"""Ephesos stage I: the buildings. Every function returns nothing and places its building; fronts look to local -y.
Sizes: data set v5 where it gives them, footprints from OpenStreetMap; the rest is listed as assumption in daten/stufe_i.md."""
from detail_city import *
import gelaende_i as T
G, W, LV = T.G, T.W, T.LEVEL; g90 = pi / 2; BR, BR1, ST1, A0 = "E_brick_0", "E_brick_1", "E_stone_1", "E_ashlar_0"
COLOR.update({"E_sand_0": (.52, .40, .26), "E_lawn_0": (.11, .17, .05), "E_ashlar_0": (.76, .70, .60), "E_slab_0": (.64, .59, .50), "E_marble_0": (.68, .635, .55), "E_marble_4": (.40, .43, .44), "E_mosaic_0": (.80, .72, .60), "E_mosaic_1": (.70, .56, .44), "E_plaster_r": (.48, .10, .07), "E_plaster_y": (.72, .48, .14), "E_plaster_w": (.84, .80, .72), "E_granite_2": (.47, .49, .50)})
CK["cb"] = ("corinth", "E_marble_0", "E_granite_2"); CK["ib"] = ("ionic", "E_marble_0", "E_granite_2")
C_ = lambda n: T.PADS[n][0]
def figur(b, k, x, y, z, a=0.0, s=1.0): b.i.append(("Fig_" + k, x, y, z, a, s, s, s))
def marmor(b, x, y, z, a=0.0, s=1.05, k=None, ped=0): 
    if ped: b.m.box(x - .42, x + .42, y - .42, y + .42, z, z + ped - .12, M0); b.m.box(x - .5, x + .5, y - .5, y + .5, z + ped - .12, z + ped, M0)
    b.i.append(("Fig_" + (k or rng.choice(["st_toga", "st_goettin", "st_panzer"])), x, y, z + ped, a, s, s, s))
def aed(b, x, w, y, z, H, r, k, eh, ped, d=1.5):
    """aedicula: two columns, entablature block and pediment (t triangular, s segmental, - none) in front of a wall at y"""
    for sg in (-1, 1): b.col(k, x + sg * w / 2, y - d + r * 1.4, z, H, r); b.m.box(x + sg * w / 2 - r * 1.1, x + sg * w / 2 + r * 1.1, y - .12, y, z, z + H, M0)
    R = rect(x - w / 2 - r * 1.2, x + w / 2 + r * 1.2, y - d, y); mould(b.m, R, entab_profile(z + H, eh, eh * .4), M0); b.m.quad(*[(a, c, z + H) for a, c in (R[3], R[2], R[1], R[0])], M0); b.m.quad(*[(a, c, z + H + eh) for a, c in R], M0)
    if ped == "t":
        h = w * .24; x0, x1, zz = R[0][0] - eh * .35, R[1][0] + eh * .35, z + H + eh; b.m.grid([[(x0, q, zz), (x, q, zz + h)] for q in (y - d + .15, y - d + .15001)][:1] * 1 + [[(x1, y - d + .15, zz), (x, y - d + .15, zz + h)]], M0)
        for sg, e in ((1, x0), (-1, x1)): b.m.beam((e, y - d / 2, zz + .16), (x, y - d / 2, zz + h + .16), d + eh * .5, .2, M0)
    if ped == "s":
        zz, R0 = z + H + eh, w / 2 + r * 1.2 + eh * .3; q = [(x + R0 * math.cos(t), zz + R0 * .42 * math.sin(t)) for t in np.linspace(pi, 0, 13)]
        b.m.grid([[(u, y - d + .15, zz), (u, y - d + .15, v)] for u, v in q], M0); b.m.grid([[(u, y - d - .15, v), (u, y - d - .15, v + .2), (u, y, v + .2)] for u, v in q], M0)
def treppe(b, x0, x1, y_top, z_top, z_bot, tread=.34, m=M0, wangen=True):
    """straight stair falling towards -y from y_top"""
    n = max(1, round((z_top - z_bot) / .19)); h = (z_top - z_bot) / n
    for i in range(n): b.m.box(x0, x1, y_top - (i + 1) * tread, y_top + (.3 if i == 0 else -i * tread + .02), z_bot - 1.0, z_top - i * h, m)
    if wangen and n > 4:
        for x in (x0 - .5, x1): b.m.box(x, x + .5, y_top - n * tread, y_top + .3, z_bot - 1, z_bot + .5, m)
    return y_top - n * tread
def dach_innen(b, x0, x1, y0, y1, z): b.m.quad((x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z), "E_wood_0"); [b.m.box(x0, x1, y - .12, y + .12, z - .25, z - .01, "E_wood_1", True) for y in np.arange(y0 + 1.0, y1 - .4, 1.6)]
def tor(b, L, D, h, ops, z=0.0, att=2.4, k="cm", m=M0, cols=True, letters=True, sockel=1.2):
    """city gate / arch with several openings (u0, u1, height)"""
    o = [(a, c, z + .02, z + e, "a") for a, c, e in ops]; wall(b.m, (-L / 2, -D / 2), (L / 2, -D / 2), z, z + h, D, o, m, frame=m); R = rect(-L / 2, L / 2, -D / 2, D / 2)
    for sx in (-1, 1): b.m.quad(*[(sx * L / 2, y, zz) for y, zz in (((-D / 2, z), (D / 2, z), (D / 2, z + h), (-D / 2, z + h)))][::sx], m)
    e = h * .13; mould(b.m, R, entab_profile(z + h - e, e, e * .6), m); mould(b.m, R, [(0, z + h), (0, z + h + att * .8), (.25, z + h + att * .9), (.25, z + h + att), (-D / 2, z + h + att)], m); mould(b.m, R, [(.15, z - 1), (.15, z + sockel * .8), (0, z + sockel)], m)
    ed = sorted([0] + [q for a, c, _ in ops for q in (a, c)] + [L]); mids = [(ed[i] + ed[i + 1]) / 2 for i in range(0, len(ed), 2)]
    if cols:
        for u in mids:
            for sy in (-1, 1): x = u - L / 2; y = sy * (D / 2 + .55); b.m.box(x - .5, x + .5, *sorted((sy * D / 2, sy * (D / 2 + 1.05))), z - .5, z + sockel, m); b.col(k, x, y, z + sockel, h - e - sockel, .34); b.m.box(x - .5, x + .5, *sorted((sy * D / 2, sy * (D / 2 + 1.0))), z + h - e, z + h, m, True)
    if letters:
        for sy in (-1, 1):
            for r_ in (0, 1): b.m.box(-L * .36, L * .36, *sorted((sy * (D / 2), sy * (D / 2 + .04))), z + h + att * (.46 - .3 * r_), z + h + att * (.62 - .3 * r_), "E_gold_0", True)

# ------------------------------------------------------------------ library of Celsus
def celsus():
    b = Bld("Celsus"); ph = 1.8; yw = -2.6; L = 21.0; X4 = (-8.0, -2.65, 2.65, 8.0); treppe(b, -L / 2, L / 2, yw - 2.6, ph, 0, .33); b.m.box(-L / 2, L / 2, yw - 2.6, 11.4, -3, ph, M0)
    for sg in (-1, 1): b.m.box(*sorted((sg * L / 2, sg * (L / 2 + 1.1))), yw - 5.6, yw - 2.2, -1, ph, M0); marmor(b, sg * (L / 2 + .55), yw - 4.4, ph, 0, 1.0, "st_toga")
    H1, r1, e1, H2, r2, e2 = 5.75, .33, .95, 4.55, .27, .8; z2 = ph + H1 + e1; zt = z2 + .55 + H2 + e2
    op = [(L / 2 + x - w / 2, L / 2 + x + w / 2, ph + .02, ph + h, "r") for x, w, h in ((-5.3, 1.75, 3.5), (0, 2.3, 4.6), (5.3, 1.75, 3.5))] + [(L / 2 + x - .62, L / 2 + x + .62, ph + .9, ph + 3.5, "b") for x in X4] + [(L / 2 + x - .75, L / 2 + x + .75, z2 + 1.3, z2 + 3.7, "r") for x in (-5.3, 0, 5.3)]
    wall(b.m, (-L / 2, yw), (L / 2, yw), ph, zt, .9, op, M0, frame=M0)
    for x in (-5.3, 0, 5.3): b.m.box(x - 1.1, x + 1.1, yw - .12, yw, ph + 4.75 - (1.0 if x else 0), ph + 4.95 - (1.0 if x else 0), M0, True); [b.m.box(x + u - .04, x + u + .04, yw + .3, yw + .36, z2 + 1.3, z2 + 3.7, "E_bronze_0") for u in (-.4, 0, .4)]
    for x in X4:
        aed(b, x, 2.2, yw, ph + .75, H1 - .75, r1, "cb", e1, "-", 1.75); b.m.box(x - 1.55, x + 1.55, yw - 1.85, yw, ph, ph + .75, M0); b.m.box(x - .5, x + .5, yw - .75, yw, ph + .75, ph + 1.05, M0); marmor(b, x, yw - .42, ph + 1.05, 0, 1.02, "st_goettin")
    mould(b.m, [(-L / 2, yw), (L / 2, yw)], entab_profile(ph + H1, e1, .3), M0, False); [b.m.box(x0, x1, yw - 1.7, yw - 1.66, ph + H1 + .52, ph + H1 + .62, "E_gold_0", True) for x0, x1 in ((-9.2, -6.8), (-3.8, -1.5), (1.5, 3.8), (6.8, 9.2))]
    for x, p in ((-5.3, "s"), (0, "t"), (5.3, "s")): aed(b, x, 3.1, yw, z2 + .55, H2, r2, "cb", e2, p, 1.6); b.m.box(x - 1.95, x + 1.95, yw - 1.7, yw, z2, z2 + .55, M0)
    for x in (-9.1, 9.1): b.col("cb", x, yw - 1.2, z2 + .55, H2, r2); b.m.box(x - .55, x + .55, yw - 1.7, yw, z2, z2 + .55, M0); b.m.box(x - .5, x + .5, yw - 1.65, yw, z2 + .55 + H2, zt, M0, True)
    for x in (-7.3, -2.6, 2.6, 7.3): marmor(b, x, yw - 1.0, z2, 0, .95, "st_toga")
    R = rect(-L / 2, L / 2, yw, 11.4); mould(b.m, R, entab_profile(zt - e2, e2, .45), M0); mould(b.m, R, [(0, zt), (0, zt + .9), (.2, zt + 1.0), (.2, zt + 1.2), (-.7, zt + 1.2)], M0)
    for p, q in (((L / 2, yw), (L / 2, 11.4)), ((L / 2, 11.4), (-L / 2, 11.4)), ((-L / 2, 11.4), (-L / 2, yw))): wall(b.m, p, q, ph - .1, zt, .8, [], BR, back=False); mould(b.m, [p, q], [(.12, ph), (.12, ph + 2.2), (0, ph + 2.4)], M0, False)
    # hall 16.7 x 10.9 m with a 1 m cavity: three rows of book niches, two galleries on columns, apse with statue
    x, y0, y1 = 8.35, yw + .9, yw + .9 + 10.9; b.m.quad((-x, y0, ph + .03), (x, y0, ph + .03), (x, y1, ph + .03), (-x, y1, ph + .03), "E_marble_4"); 
    for i in range(6): [b.m.quad(*[(-x + .6 + i * 2.7 + a, y0 + .7 + j * 2.5 + c, ph + .04) for a, c in ((0, 0), (1.9, 0), (1.9, 1.7), (0, 1.7))], ("E_marble_1", "E_marble_2")[(i + j) % 2]) for j in range(4)]
    b.m.hint = (0, (y0 + y1) / 2, 6)
    for p, q, n in (((-x, y0), (-x, y1), 3), ((x, y1), (x, y0), 3), ((-x, y1), (-2.3, y1), 2), ((2.3, y1), (x, y1), 2)):
        ln = math.hypot(q[0] - p[0], q[1] - p[1]); o = [(a, c, ph + 1.0 + lv * 4.0, ph + 3.8 + lv * 4.0, "b") for lv in range(3) for a, c, *_ in bays(ln, n, 1.0, 0, 0, "b", .7)]; wall(b.m, p, q, ph, zt, .8, o, "E_marble_0", frame="E_marble_1", back=False)
        d = np.array((q[0] - p[0], q[1] - p[1])) / ln; nr = np.array((d[1], -d[0]))
        for a, c, za, zb, _ in o:
            for s in range(3): P = np.array(p) + d * (a + .06) + nr * -.28; Q = np.array(p) + d * (c - .06) + nr * -.28; b.m.beam((*P, za + .85 * (s + 1) - .2), (*Q, za + .85 * (s + 1) - .2), .5, .05, "E_wood_1"); [b.m.lathe((*(P + (Q - P) * t), za + .85 * s + .12), [(.05, 0), (.05, .42)], ("E_cloth_0", "E_plaster_w", "E_wood_1")[j % 3], 5) for j, t in enumerate((.12, .27, .42, .6, .75, .9))]
    b.m.hint = None
    b.m.hint = (0, y1 - 3, 5); b.m.grid([[(2.3 * math.cos(t), y1 + 1.25 * math.sin(t), z) for z in (ph, ph + 6.2)] + [(2.3 * math.cos(t) * math.cos(f), y1 + 1.25 * math.sin(t) * math.cos(f), ph + 6.2 + 2.3 * math.sin(f)) for f in (.5, 1.0, 1.4, 1.57)] for t in np.linspace(0, pi, 13)], "E_marble_1", True); b.m.quad((-2.3, y1, ph + 8.5), (2.3, y1, ph + 8.5), (2.3, y1, zt), (-2.3, y1, zt), M0); b.m.hint = None
    b.m.box(-.7, .7, y1 - .5, y1 + .6, ph, ph + 1.6, M0); marmor(b, 0, y1, ph + 1.6, 0, 1.5, "st_goettin")
    for lv, H, r in ((0, 3.65, .2), (1, 3.65, .18)):
        zz = ph + lv * 4.0
        for sx in (-1, 1):
            b.row("cb", (sx * (x - 1.1), y0 + .6), (sx * (x - 1.1), y1 - .9), 5, zz, H, r); b.m.box(*sorted((sx * (x - 1.35), sx * x)), y0 + .02, y1 - .02, zz + H, zz + H + .35, "E_marble_0", True)
            for i in range(28): b.m.beam((sx * (x - 1.3), y0 + .2 + i * .38, zz + H + 1.2), (sx * (x - 1.3) + .001, y0 + .2 + i * .38, zz + H + 1.2), .04, .85, "E_bronze_0") if False else b.m.box(sx * (x - 1.3) - .02, sx * (x - 1.3) + .02, y0 + .2 + i * .38, y0 + .24 + i * .38, zz + H + .35, zz + H + 1.2, "E_bronze_0")
            b.m.box(sx * (x - 1.3) - .04, sx * (x - 1.3) + .04, y0, y1, zz + H + 1.2, zz + H + 1.27, "E_bronze_0", True)
    for sx in (-1, 1): b.m.box(sx * 3.2 - 1.3, sx * 3.2 + 1.3, 3.2, 4.1, ph + .72, ph + .8, "E_wood_1", True); [b.m.box(sx * 3.2 + u - .06, sx * 3.2 + u + .06, 3.3, 4.0, ph, ph + .72, "E_wood_1") for u in (-1.1, 1.1)]
    dach_innen(b, -x, x, y0, y1, zt - .3); hip(b.r, -L / 2 + .8, L / 2 - .8, yw + .9, 10.6, zt + .5, 1.8, .2)
    b.put(*W(-2.0, 0, C_("Celsus")), LV["Celsus"], G + g90)

# ------------------------------------------------------------------ squares, agora
def mazeus():
    """gate of Mazeus and Mithridates: three passages, the middle one set back; stair down to the agora behind it"""
    b = Bld("Mazeustor"); L, D = 15.0, 3.8; tor(b, L, D, 8.4, [(1.55, 4.65, 5.2), (5.9, 9.1, 6.2), (10.35, 13.45, 5.2)], 0, 3.1, "cb"); z = LV["Celsus"] - LV["Tetragonos"]
    for x, k in ((-5.6, "st_toga"), (-1.6, "st_goettin"), (1.6, "st_toga"), (5.6, "st_panzer")): marmor(b, x, 0, 11.5, 0, 1.15, k)
    n = 20; [b.m.box(-6.6, 6.6, D / 2 + i * .32, D / 2 + 7.4, -z - 1, -i * z / n, M0) for i in range(n)]
    for sx in (-1, 1): b.m.box(*sorted((sx * 6.6, sx * 7.5)), D / 2, D / 2 + 7.4, -z - 1, 1.1, M0)
    b.put(*T.W(0, 0, MZ), LV["Celsus"], G)
MZ = W(1.7, 0, (16.4, 25.6))
def platz():
    b = Bld("Celsusplatz"); wx, wy = 15.5, 24.0; paving(b, -wx / 2, wx / 2, -wy / 2, wy / 2, 0, SL, False); mould(b.m, rect(-wx / 2, wx / 2, -wy / 2, wy / 2), [(0, -2), (0, 0)], ST1); b.put(*W(0, 0, (16.0, 12.6)), LV["Celsus"], G)
def agora():
    b = Bld("Tetragonos"); c = C_("Tetragonos"); a = 70.0; gx = T.L(*MZ, c)[0]
    court(b, -a + 5, a - 5, -a + 5, a - 5, 0, 10.5, 3.7, .31, "tt", 3.35, two=True, centre=SL)
    for p, q in (((-a + 10.2, -a + 10.2), (a - 10.2, -a + 10.2)), ((-a + 10.2, a - 10.2), (a - 10.2, a - 10.2))): b.row("im", p, q, 19, 0, 4.2, .3)
    for x in (-a + 10.2, a - 10.2): b.row("im", (x, -a + 10.2), (x, a - 10.2), 19, 0, 4.2, .3, (0, 18))
    for k, (p, q) in enumerate((((a - 5, -a + 5), (-a + 5, -a + 5)), ((a - 5, a - 5), (a - 5, -a + 5)), ((-a + 5, a - 5), (a - 5, a - 5)), ((-a + 5, -a + 5), (-a + 5, a - 5)))):   # S E N W: shop fronts face the court
        L = 2 * a - 10; n = 32; cut = {0: (L / 2 - gx - 7.5, L / 2 - gx + 7.5), 2: (L / 2 - 4, L / 2 + 4), 3: (L / 2 - 4, L / 2 + 4)}.get(k); d = np.array((q[0] - p[0], q[1] - p[1])) / L; nr = np.array((d[1], -d[0])); U = lambda u, o, z: (*(np.array(p) + d * u + nr * o), z)
        for u0, u1 in (((0, cut[0]), (cut[1], L)) if cut else ((0, L),)):
            if u1 - u0 < 3: continue
            m = max(1, round((u1 - u0) / 4.05)); wall(b.m, U(u0, 0, 0)[:2], U(u1, 0, 0)[:2], 0, 8.6, .5, bays(u1 - u0, m, 2.5, .02, 3.0, "r") + bays(u1 - u0, m, 1.3, 4.9, 6.6, "b"), "E_plaster_1", frame=M0); wall(b.m, U(u0, 0, 0)[:2], U(u1, 0, 0)[:2], 8.6, 12.27, .5, [], "E_plaster_1")
            for i in range(m + 1): u = u0 + (u1 - u0) * i / m; b.m.beam(U(u, -.5, 4.1), U(u, -4.9, 4.1), .35, 4.6, "E_plaster_1")
            b.m.quad(U(u0, -.5, .03), U(u1, -.5, .03), U(u1, -5, .03), U(u0, -5, .03), "E_slab_1"); b.m.quad(U(u0, -5, 4.1), U(u1, -5, 4.1), U(u1, -.4, 4.1), U(u0, -.4, 4.1), "E_wood_0")
            for i in range(m):
                u = u0 + (u1 - u0) * (i + .5) / m
                if (i * 7 + k) % 3: P, Q = U(u - 1.2, -1.9, .95), U(u + .5, -1.9, .95); b.m.beam(P, Q, .55, .95, "E_plaster_w" if i % 2 else "E_wood_1"); [b.m.lathe(U(u - 1.0 + j * .4, -1.9, .95), [(.07, 0), (.13, .1), (.1, .22), (.05, .3)], "E_brick_1", 6) for j in range(4)]
                if (i + k) % 2: [b.m.lathe(U(u - 1.3 + j * .5, -4.4, 0), [(.12, 0), (.26, .35), (.24, .8), (.1, 1.0), (.12, 1.1)], "E_brick_1", 7) for j in range(5)]
                b.m.beam(U(u - 1.5, -4.6, 1.9), U(u + 1.5, -4.6, 1.9), .4, .05, "E_wood_1")
            wall(b.m, U(u1, -5, 0)[:2], U(u0, -5, 0)[:2], -2.5, 10.0, .45, bays(u1 - u0, max(1, m // 2), .9, 5.2, 6.4, "b"), A0)
        for u0, u1, z0 in ((-5, 0, -2.5), (L, L + 5, -2.5)) + (((cut[0], cut[1], 8.5),) if cut else ()): wall(b.m, U(u1, -5, 0)[:2], U(u0, -5, 0)[:2], z0, 10.0, .45, [], A0)
    q, o, hi, zo = a - 5, a + .6, 8.806 + 11.4 * .33, 9.75        # outer half of the roof: ridge over the shop fronts, hipped corners, one ring with the roof of the court
    for (x0, y0_), (x1, y1_), kk in (((-1, -1), (1, -1), "tile"), ((1, -1), (1, 1), "tilez"), ((1, 1), (-1, 1), "tile"), ((-1, 1), (-1, -1), "tilez")): b.r.quad((x0 * o, y0_ * o, zo), (x1 * o, y1_ * o, zo), (x1 * q, y1_ * q, hi), (x0 * q, y0_ * q, hi), "E_%s_0" % kk); b.r.beam((x0 * q, y0_ * q, hi + .12), (x1 * q, y1_ * q, hi + .12), .4, .25, "E_%s_0" % kk)
    mould(b.r, rect(-o, o, -o, o), [(-.6, zo - .16), (0, zo - .16), (0, zo + .02)], "E_tile_0")
    for x, y in [(sx * (18 + 13 * i), sy * 40) for i in range(3) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 40, y) for sx in (-1, 1) for y in (-26, -9, 9, 26)]: marmor(b, x, y, .03, 0 if y < 0 else pi, 1.08, None, 1.5)
    b.m.box(-1.6, 1.6, -3.4, 3.4, 0, .4, M0); b.m.box(-1.2, 1.2, -2.9, 2.9, .4, 2.5, M0); b.m.box(-1.45, 1.45, -3.2, 3.2, 2.5, 2.75, M0); b.i.append(("Reiter", 0, 0, 2.75, 0, 1.25, 1.25, 1.25))      # Claudius on horseback, centre of the court
    for sg, y in ((1, a), (-1, None)):                                                                                                                                                                    # north and west gate
        if y: b.m.quad((-4, a - 5, .02), (4, a - 5, .02), (4, a + 1, .02), (-4, a + 1, .02), SL); wall(b.m, (4, a), (-4, a), -2, 8.6, 1.2, [(1.6, 6.4, .02, 6.0, "a")], M0, frame=M0); mould(b.m, rect(-4, 4, a - 1.2, a), entab_profile(7.6, 1.2, .5), M0)
        else: b.m.quad((-a - 1, -4, .02), (-a + 5, -4, .02), (-a + 5, 4, .02), (-a - 1, 4, .02), SL); wall(b.m, (-a, 4), (-a, -4), -2, 8.6, 1.2, [(1.6, 6.4, .02, 6.0, "a")], M0, frame=M0); mould(b.m, rect(-a, -a + 1.2, -4, 4), entab_profile(7.6, 1.2, .5), M0)
    b.put(*c, LV["Tetragonos"], G)
def nerohalle():
    """hall of Nero: raised two-aisled hall between agora and Marble Street, 145 m"""
    b = Bld("Nerohalle"); L, D, H = 142.0, 8.0, 6.0; b.m.box(-L / 2, L / 2, 0, D, -8, 0, A0); b.m.quad((-L / 2, 0, .02), (L / 2, 0, .02), (L / 2, D, .02), (-L / 2, D, .02), "E_mosaic_0"); mould(b.m, [(-L / 2, 0), (L / 2, 0)], [(.35, -4), (.35, -.35), (.18, -.35), (.18, 0), (-.2, 0)], M0, False)
    n = 45; b.row("tt", (-L / 2 + .5, .45), (L / 2 - .5, .45), n, 0, H, .36); b.row("im", (-L / 2 + 4, 4.2), (L / 2 - 4, 4.2), 23, 0, H + .4, .33); mould(b.m, rect(-L / 2, L / 2, .1, .85), entab_profile(H, 1.15, .45), M0); b.m.quad((-L / 2, .85, H), (L / 2, .85, H), (L / 2, .1, H), (-L / 2, .1, H), M0)
    wall(b.m, (L / 2, D), (-L / 2, D), 0, H + 3.05, .6, bays(L, 28, 1.2, 3.0, 4.8, "b"), A0); [b.m.quad((x0, D - .62, .05), (x1, D - .62, .05), (x1, D - .62, 2.4), (x0, D - .62, 2.4), "E_plaster_r") for x0, x1 in ((-L / 2, L / 2),)]
    shed(b.r, -L / 2 - .4, L / 2 + .4, -.6, D + .3, H + 1.1, H + 3.2, "y0", "0")
    for x in (-L / 2, L / 2): wall(b.m, *(((-L / 2, D), (-L / 2, 0)) if x < 0 else ((L / 2, 0), (L / 2, D))), 0, H + 1.1, .6, [(2.6, 5.4, .02, 4.0, "a")], A0); b.m.quad((x, -.2, H + 1.05), (x, D, H + 1.05), (x, D, H + 3.12), (x, -.2, H + 1.2), A0)
    for i in range(12): marmor(b, -L / 2 + 6 + i * 11.8, D - 1.3, .02, 0, .98, None, 1.2)
    for x in (-52, 0, 52): treppe(b, x - 1.6, x + 1.6, -.1, 0, -1.75, .30)
    b.put(61.6, 93.8, 11.4, G + g90)

# ------------------------------------------------------------------ theatre
def scaenae(b, w, floors, y, z, doors=(0,), k="cm", depth=1.6, sm=M0):
    """columnar stage front looking to -y, wall at y; floors = [(column height, entablature, radius)]"""
    for lv, (H, e, r) in enumerate(floors):
        n = max(3, int(w / 4.6)); xs = np.linspace(-w / 2 + 2.4, w / 2 - 2.4, n); o = []
        for i, x in enumerate(xs):
            d = min(abs(x - q) for q in doors) if lv == 0 else 9; ww, hh = (1.9, 3.6) if d < 2.4 else (1.5, H * .55); o.append((x + w / 2 - ww / 2, x + w / 2 + ww / 2, z + (.02 if d < 2.4 else H * .2), z + (hh if d < 2.4 else H * .8), "r" if d < 2.4 else "b"))
            aed(b, x, 2.6, y, z + .5, H - .5, r, ("cb", "cm", "cr")[(i + lv) % 3], e, ("ts"[i % 2] if (i + lv) % 2 == 0 else "-") if lv < len(floors) else "-", depth); b.m.box(x - 1.75, x - .85, y - depth, y, z, z + .5, sm); b.m.box(x + .85, x + 1.75, y - depth, y, z, z + .5, sm)
            if d >= 2.4: marmor(b, x, y - .5, z + (H * .2 if lv else .5), 0, .98)
        wall(b.m, (-w / 2, y), (w / 2, y), z, z + H + e, 1.2, o, sm, frame=sm); mould(b.m, [(-w / 2, y), (w / 2, y)], entab_profile(z + H, e, .35), sm, False); z += H + e
    return z
def raenge(b, r0, r1, a0, a1, rows, rise, stairs, n, dia=(), m=M0, wall_m=A0, z=0.0, base=-3.0):
    """curved seating with stairways and walkways; returns the outer height"""
    k = len(dia); tw = (r1 - r0 - 2.0 * k) / rows; prof = [(r0, z), (r0, z + .9), (r0 + .25, z + .9), (r0 + .25, z)]; r, h = r0 + .25, z; R = []
    r += .9; prof.append((r, z))
    for i in range(rows):
        if i in dia: prof += [(r, h + 1.1), (r + .3, h + 1.1)] if False else []; r += 2.0; prof.append((r, h))
        R.append((r, h)); prof += [(r, h + rise), (r + tw * .97, h + rise)]; h += rise; r += tw * (1 - .9 / (tw * rows)) if False else tw - .9 / rows - .25 / rows; prof.append((r, h))
    A = np.linspace(a0, a1, n + 1); b.m.hint = (0, 0, 90.0); b.m.grid([[(q * math.cos(t), q * math.sin(t), zz) for q, zz in prof] for t in A][::-1], m); b.m.hint = None
    for i in range(stairs + 1):
        t = a0 + (a1 - a0) * i / stairs; t = min(max(t, a0 + .7 / r0), a1 - .7 / r0)
        for (q, zz) in R:
            c, s = math.cos(t), math.sin(t)
            P = lambda u, v, w: ((q + u) * c - v * s, (q + u) * s + v * c, w); b.m.quad(P(-tw / 2, -.4, zz + rise / 2), P(0.02, -.4, zz + rise / 2), P(.02, .4, zz + rise / 2), P(-tw / 2, .4, zz + rise / 2), ST1); b.m.quad(P(-tw / 2, .4, zz), P(-tw / 2, -.4, zz), P(-tw / 2, -.4, zz + rise / 2), P(-tw / 2, .4, zz + rise / 2), ST1)
    SITZE[:] = R; return r, h
SITZE, PUBLIKUM = [], []
def theater():
    b = Bld("Theater"); a0, a1 = -.20, pi + .20; r, h = raenge(b, 13.2, 72.0, a0, a1, 66, .425, 10, 56, (22, 44)); sitze = list(SITZE)
    b.m.lathe((0, 0, .03), [(0, 0), (13.4, 0)], SL, 40, smooth=False)
    for t in np.linspace(a0 + .05, a1 - .05, 15): b.m.lathe((14.0 * math.cos(t), 14.0 * math.sin(t), 0), [(.5, 0), (.42, .45), (.5, .5), (.02, .5)], M0, 8)
    A = np.linspace(a0, a1, 57); R = r + 2.6; b.m.grid([[(q * math.cos(t), q * math.sin(t), z) for q, z in ((r, h), (R - .8, h + .03), (R - .8, h + 5.2), (R, h + 5.2), (R, -4))] for t in A][::-1], A0)      # gallery wall
    b.row("tt", (0, 0), (0, 0), 1, 0, .01, .01) if False else None
    for t in np.linspace(a0 + .02, a1 - .02, 90): b.col("tt", (r + .5) * math.cos(t), (r + .5) * math.sin(t), h, 4.4, .26)
    for q0, q1 in zip(A[:-1], A[1:]): b.m.grid([[((r + u) * math.cos(t), (r + u) * math.sin(t), z) for u, z in ((.1, h + 4.4), (.1, h + 5.0), (.9, h + 5.0), (.9, h + 4.4), (.1, h + 4.4))] for t in (q1, q0)], M0); b.r.grid([[((r + u) * math.cos(t), (r + u) * math.sin(t), z) for u, z in ((-.4, h + 5.0), (2.9, h + 6.0))] for t in (q1, q0)], "E_tile_1")
    for t in (A[0], A[-1]): b.m.quad(*[((r + u) * math.cos(t), (r + u) * math.sin(t), z) for u, z in ((.1, h), (2.7, h), (2.7, h + 5.95), (.1, h + 5.15))], A0)
    for sg, t in ((-1, a0), (1, a1)):                                                             # end walls (analemmata)
        c, s = math.cos(t), math.sin(t); n = 14; q = np.linspace(13.2, R, n); hh = np.interp(q, [13.2, 14.4, r, R], [1.2, 1.4, h + 1.0, h + 1.0]); g = [[(x * c, x * s, -4), (x * c, x * s, z)] for x, z in zip(q, hh)]; b.m.grid(g if sg < 0 else g[::-1], A0)
        o = [(x * c - e * sg * s * 0 + (-s) * e * sg, x * s + c * e * sg) for x, z, e in ((13.2, 0, 1.2), (R, 0, 1.2))]; g2 = [[((x * c - s * 1.2 * sg), (x * s + c * 1.2 * sg), z0) for z0 in (-4, z)] for x, z in zip(q, hh)]; b.m.grid(g2 if sg > 0 else g2[::-1], A0); b.m.grid([[(x * c, x * s, z), (x * c - s * 1.2 * sg, x * s + c * 1.2 * sg, z)] for x, z in zip(q, hh)], ST1)
    for t in np.linspace(a0 + .1, a1 - .1, 9): c, s = math.cos(t), math.sin(t); P = lambda u, v, z: (u * c - v * s, u * s + v * c, z); [b.m.quad(P(x, -.9, z), P(x, .9, z), P(x, .9, z + 2.1), P(x, -.9, z + 2.1), "E_dark_0") for x, z in ((13.25 + 22 * .8 + 1.8 + 1.0, 22 * .425 + .1),)] if False else None
    s = Bld("x"); w = 44.0; pz = 2.6                                                              # stage house, front towards the seats
    s.m.box(-w / 2, w / 2, -16.6 + 1.2, -9.2, -3, pz, M0) if False else None
    s.m.quad((-w / 2, 9.4, pz), (w / 2, 9.4, pz), (w / 2, 15.6, pz), (-w / 2, 15.6, pz), "E_wood_1"); wall(s.m, (-w / 2, 9.4), (w / 2, 9.4), -1, pz, .6, bays(w, 11, 1.7, .05, 2.1, "b"), M0, back=False); s.row("tt", (-w / 2 + .4, 9.0), (w / 2 - .4, 9.0), 23, 0, 2.2, .16); s.m.box(-w / 2, w / 2, 8.75, 9.4, 2.2, pz, M0, True)
    zt = scaenae(s, w, [(5.6, .9, .34), (4.6, .8, .29), (3.6, .7, .25)], 15.6, pz, (-15, -8.4, 0, 8.4, 15)); s.m.box(-w / 2, w / 2, 16.8, 24.0, -3, pz, A0)
    wall(s.m, (w / 2, 24.0), (-w / 2, 24.0), -3, zt, 1.2, bays(w, 9, 2.0, .05, 3.4, "a") + bays(w, 9, 1.3, 7.6, 10.0, "b") + bays(w, 9, 1.3, 12.8, 14.8, "b"), A0, frame=ST1); 
    for x in (-w / 2, w / 2): wall(s.m, *(((x, 24), (x, 9.4)) if x < 0 else ((x, 9.4), (x, 24))), -3, zt if True else 0, 1.2, [(4, 6, pz + .02, pz + 3.2, "r")] if False else [], A0)
    mould(s.m, rect(-w / 2, w / 2, 9.4, 24), entab_profile(zt - 1, 1, .6), M0); gable(s.r, -w / 2, w / 2, 9.4 + 5.0, 24, zt, 2.6, "x", .7, "E_tile_0", A0, raking=False); s.r.quad((-w / 2, 9.0, zt - .1), (w / 2, 9.0, zt - .1), (w / 2, 14.6, zt + .5), (-w / 2, 14.6, zt + .5), "E_tile_0"); s.m.quad((-w / 2, 14.6, zt - .15), (w / 2, 14.6, zt - .15), (w / 2, 9.4, zt - .15), (-w / 2, 9.4, zt - .15), "E_wood_0")
    b.m.place(s.m, 0, 0, 0, pi); b.r.place(s.r, 0, 0, 0, pi); b.c += [(k, -x, -y, z, H, r_) for k, x, y, z, H, r_ in s.c]; b.i += [(k, -x, -y, z, a + pi, *q) for k, x, y, z, a, *q in s.i]
    b.fp = [(-75, 75, 0, 52), (-56, 56, 52, 75), (-23, 23, -25, -8), (-74, -42, -15, 0), (42, 74, -15, 0)]; b.put(129.0, 225.9, LV["Theater"], G - g90)
    PUBLIKUM.append(((129.0, 225.9, LV["Theater"], G - g90), sitze, -.1, pi + .1, 420, 34))
def odeon():
    """bouleuterion: roofed council hall, 22 rows, two-storey stage wall, opens to the basilica"""
    b = Bld("Odeon"); r, h = raenge(b, 5.4, 21.0, 0.0, pi, 22, .40, 6, 36, (12,)); ods = list(SITZE); b.m.lathe((0, 0, .03), [(0, 0), (5.6, 0)], "E_marble_4", 28, smooth=False); R = 22.6; H = 13.5
    A = np.linspace(0, pi, 25); P = [(R * math.cos(t), R * math.sin(t)) for t in A]
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])): wall(b.m, p, q, -3, H, 1.0, [(1.1, 2.1, h + 1.7, h + 3.4, "a")] if i % 2 else [], BR, frame=M0)
    b.m.grid([[(q * math.cos(t), q * math.sin(t), h) for q in (r - .1, R - .9)] for t in A], M0); mould(b.m, P, entab_profile(H - 1, 1, .6), M0, False)
    s = Bld("x"); w = 2 * R; s.m.quad((-9.5, 3.4, 1.1), (9.5, 3.4, 1.1), (9.5, 6.4, 1.1), (-9.5, 6.4, 1.1), "E_wood_1"); s.m.quad((-9.5, 3.4, 0), (9.5, 3.4, 0), (9.5, 3.4, 1.1), (-9.5, 3.4, 1.1), M0); scaenae(s, 27.0, [(4.4, .7, .24), (3.8, .65, .21)], 6.4, 1.1, (-9.7, -4.85, 0, 4.85, 9.7), depth=1.3)
    b.m.place(s.m, 0, 0, 0, pi); b.c += [(k, -x, -y, z, H_, r_) for k, x, y, z, H_, r_ in s.c]; b.i += [(k, -x, -y, z, a + pi, *q) for k, x, y, z, a, *q in s.i]
    y = -9.8; b.m.quad((-R, y, .02), (R, y, .02), (R, 0, .02), (-R, 0, .02), M0); wall(b.m, (-R, y), (R, y), -3, H, 1.0, [(R + x - 1.2, R + x + 1.2, .03, 3.9, "r") for x in (-16, -8, 0, 8, 16)] + [(R + x - .7, R + x + .7, 6.6, 9.0, "a") for x in range(-18, 19, 6)], M0, frame=M0)
    for p, q in (((R, y), (R, 0)), ((-R, 0), (-R, y))): wall(b.m, p, q, -3, H, 1.0, [(3.4, 6.2, .03, 4.0, "a")], BR, frame=M0)
    mould(b.m, [(-R, 0), (-R, y), (R, y), (R, 0)], entab_profile(H - 1, 1, .6), M0, False)
    zr = H + .05; C = (0, 1.5, H + 6.4); O = [(-R - .7, y - .7), (R + .7, y - .7)] + [((R + .7) * math.cos(t), (R + .7) * math.sin(t)) for t in A]; [b.r.quad((*p, zr), (*q, zr), C, C, "E_tile_0" if abs(q[0] - p[0]) > abs(q[1] - p[1]) else "E_tilez_0") for p, q in zip(O, O[1:] + O[:1])]
    b.m.hint = (0, 2, 3); [b.m.quad((*p, zr - .1), (*q, zr - .1), (C[0], C[1], C[2] - .4), (C[0], C[1], C[2] - .4), "E_wood_0") for p, q in zip(O, O[1:] + O[:1])]; b.m.hint = None
    for i in range(7): x = -18 + i * 6; ym = math.sqrt(max(0, 21.5 ** 2 - x * x)); b.m.box(x - .22, x + .22, y + 1, ym, H - .1, H + .45, "E_wood_1", True)
    b.put(*W(0, 0, (354.6, -243.5)), LV["Odeon"], G); PUBLIKUM.append(((*W(0, 0, (354.6, -243.5)), LV["Odeon"], G), ods, .1, pi - .1, 70, 20))
def stadion():
    b = Bld("Stadion"); hw, r1, rows, rise = 15.0, 37.0, 27, .44; x0, x1 = -132.0, 96.0; path = [(x0, -hw), (x1, -hw)] + [(x1 + hw * math.sin(t), -hw * math.cos(t)) for t in np.linspace(0, pi, 19)[1:-1]] + [(x1, hw), (x0, hw)]; tw = .74
    prof = [(0, -.3), (0, 1.1), (.3, 1.1), (.3, .3), (1.5, .3)]; r, h = 1.5, .3
    for i in range(rows):
        if i == 14: r += 1.3; prof.append((r, h))
        prof += [(r, h + rise), (r + tw, h + rise)]; r += tw; h += rise
    prof += [(r, h + 1.0), (r + .5, h + 1.0), (r + .5, -7)]
    for (p, q) in ((path[:2], None), (path[1:-1], None), (path[-2:], None)): pass
    full = [(x0 + (x1 - x0) * i / 24, -hw) for i in range(24)] + path[1:-1] + [(x1 + (x0 - x1) * i / 24, hw) for i in range(1, 25)]; mould(b.m, full, prof, A0, False)
    for i in range(0, 25, 3):
        for sy in (-1, 1):
            x = x0 + 2 + (x1 - x0 - 4) * i / 24; rr, hh = 1.5, .3
            for k in range(rows):
                if k == 14: rr += 1.3
                b.m.box(x - .45, x + .45, *sorted((sy * (hw + rr - .37), sy * (hw + rr))), hh, hh + rise / 2, ST1); rr += tw; hh += rise
    b.m.quad((x0, -hw, .03), (x1 + 0, -hw, .03), (x1, hw, .03), (x0, hw, .03), "E_sand_0"); b.m.lathe((x1, 0, .03), [(0, 0), (hw, 0)], "E_sand_0", 18, -pi / 2, pi / 2, False)
    for sy in (-1, 1): x = x0; q = np.linspace(0, r + .5, 12); hh = np.interp(q, [0, 1.5, r, r + .5], [1.1, 1.3, h + 1.0, h + 1.0]); g = [[(x, sy * (hw + a), -5), (x, sy * (hw + a), z)] for a, z in zip(q, hh)]; b.m.grid(g[::sy * -1], A0)
    for i in range(33):                                                                            # vaulted openings of the north side
        x = x0 + 5 + i * 6.9; yy = hw + r + .5; b.m.grid([[(x + 1.6 * math.cos(t), yy + .03, z) for z in (0, 4.0 + 1.6 * math.sin(t))] for t in np.linspace(0, pi, 9)], "E_dark_0"); b.m.box(x + 2.9, x + 4.0, yy - .1, yy + .8, -5, h, A0)
    s = Bld("x"); tor(s, 34, 3.2, 8.6, [(2, 5, 4.4), (7.5, 11.5, 5.6), (14.5, 19.5, 7.0), (22.5, 26.5, 5.6), (29, 32, 4.4)], 0, 2.4, "im", A0, letters=False); b.m.place(s.m, x0 - 3.5, 0, 0, -g90); b.c += [(k, x0 - 3.5 + y, -x, z, H, q) for k, x, y, z, H, q in s.c]
    b.put(*W(0, 0, (441, 797.5)), LV["Stadion"], G)

# ------------------------------------------------------------------ baths and gymnasia
def tonne(b, x0, x1, y0, y1, z, axis="x", m=BR, tile=True):
    """barrel vault seen from outside, with closed ends"""
    if axis == "y": t = Bld("x"); tonne(t, y0, y1, -x1, -x0, z, "x", m); b.r.place(t.r, 0, 0, 0, g90); return
    w = (y1 - y0) / 2 + .4; yc = (y0 + y1) / 2; q = [(yc - w * math.cos(t), z + w * .62 * math.sin(t)) for t in np.linspace(0, pi, 15)]; b.r.grid([[(x, y, zz) for y, zz in q] for x in (x0 - .5, x1 + .5)], "E_tile_1", True)
    for x, o in ((x0 - .5, 1), (x1 + .5, -1)): b.r.grid([[(x, y, z - .2), (x, y, zz)] for y, zz in q][::o], m)
def therme(name, front, W_, D_, rot, c, lv, pal=None, big=1.0, pool=True):
    """bath-gymnasium, symmetrical: palaestra in front (court), marble hall, frigidarium, tepidarium, caldarium behind each other, side halls"""
    b = Bld(name); x = W_ / 2; y0, y1 = -D_ / 2, D_ / 2; ym = y0 + (pal or 0); b.m.box(-x, x, y0, y1, -3, 0, ST1)
    if pal: court(b, -x, x, y0, ym, .02, 7.5, 5.6 * min(1, .7 + big * .3), .36, "cb", 3.7, wallm=A0, centre="E_sand_0"); [marmor(b, sx * x * .5, y0 + pal * t, .06, 0, 1.0, None, 1.3) for sx in (-1, 1) for t in (.35, .65)]
    if pal: b.m.box(-3, 3, y0 - .6, y0 + .5, -1, .02, M0); wall(b.m, (-4.5, y0 - .55), (4.5, y0 - .55), 0, 8.2, 1.1, [(2.6, 6.4, .03, 5.6, "a")], M0, frame=M0); mould(b.m, rect(-4.5, 4.5, y0 - .55, y0 + .55), entab_profile(7.2, 1.1, .5), M0)
    d = y1 - ym; h = 13.0 * big; op = lambda L, n, w, a, z: bays(L, n, w, a, z, "a"); s = x * 2 / 3; rows = [(ym, ym + d * .30, h), (ym + d * .30, ym + d * .62, h * 1.18), (ym + d * .62, y1, h)]
    for k, (a, c_, hh) in enumerate(rows):
        L, D = s, c_ - a; ds = [(L / 2 - 1.8, L / 2 + 1.8, .05, 5.2, "a")]; hall(b, -s / 2, s / 2, a, c_, .05, hh, BR if k else M0, {"s": ds + ([(q[0], q[1], hh * .55, hh * .82, "a") for q in op(L, 5, 2.4, 0, 0)]), "n": (ds if k < 2 else []) + [(q[0], q[1], hh * .5, hh * .82, "a") for q in op(L, 3, 3.6, 0, 0)], "e": [(D / 2 - 1.4, D / 2 + 1.4, .05, 4.4, "a")], "w": [(D / 2 - 1.4, D / 2 + 1.4, .05, 4.4, "a")]}, None, None, 1.3, "0", ST1, ("E_marble_4", "E_marble_0", "E_marble_1")[k])
        tonne(b, -s / 2, s / 2, a, c_, hh + .05, "x" if k != 1 else "y")
        for sg in (-1, 1): hall(b, *sorted((sg * s / 2, sg * x)), a, c_, .05, hh * .72, BR, {("e" if sg > 0 else "w"): [(q[0], q[1], hh * .3, hh * .56, "a") for q in op(D, max(1, int(D / 7)), 2.6, 0, 0)], ("w" if sg > 0 else "e"): [(D / 2 - 1.4, D / 2 + 1.4, .05, 4.4, "a")], "n": [(q[0], q[1], hh * .3, hh * .56, "a") for q in op(x - s / 2, 2, 2.4, 0, 0)] if k == 2 else [], "s": [(q[0], q[1], .05, 4.6, "a") for q in op(x - s / 2, 1, 2.8, 0, 0)] if k == 0 else []}, "x" if (x - s / 2) > D else "y", None, 1.1, "2", ST1, "E_marble_0")
    a, c_, hh = rows[1]
    if pool: q = s / 2 * .55; mould(b.m, rect(-q, q, a + 3.4, c_ - 4.2), [(.8, .07), (.8, .7), (0, .7), (0, .3)], M0); b.m.quad((-q, a + 3.4, .55), (q, a + 3.4, .55), (q, c_ - 4.2, .55), (-q, c_ - 4.2, .55), "E_water_0")
    for sx in (-1, 1):
        for sy in (a + 2.0, c_ - 2.0): b.col("cg", sx * s * .22, sy, .07, hh * .56, .46 * big); b.col("cg", sx * s * .40, sy, .07, hh * .56, .46 * big); [b.m.box(sx * s * q - .75, sx * s * q + .75, sy - .75, sy + .75, hh * .56, hh * .56 + 1.2, M0, True) for q in (.22, .40)]
        for t in (.25, .5, .75): marmor(b, sx * (s / 2 - 1.9), ym + d * .30 * t, .07, -sx * g90, 1.05, None, 1.2)
    a, c_, hh = rows[2]; b.m.lathe((0, c_, -1), [(6.2 * big, 0), (6.2 * big, hh * .7), (6.6 * big, hh * .72)], BR, 14, 0, pi, False); b.r.lathe((0, c_, hh * .7 - 1), [(6.6 * big, 0), (5.4 * big, 2.6), (2.8 * big, 4.1), (.02, 4.6)], "E_tile_1", 14, 0, pi)
    b.put(*c, lv, rot); return b
def thermen():
    c = C_; therme("Hafenthermen", "E", 158, 80, G + g90, c("Hafenthermen"), LV["Hafenthermen"], None, 1.45); 
    b = Bld("Hafengymnasium"); court(b, -66, 66, -47, 47, .02, 9, 7.2, .44, "cb", 4.1, wallm=A0, centre="E_sand_0")
    for sg in (-1, 1): hall(b, *sorted((sg * 48, sg * 64.5)), -14, 14, .05, 12.5, M0, {("w" if sg > 0 else "e"): bays(28, 5, 2.8, .1, 7.5, "a")}, "y", 3.4, 1.2, "0", M0, "E_marble_1"); [marmor(b, sg * 62, y, .07, -sg * g90, 1.1, None, 1.3) for y in (-9, -3, 3, 9)]
    b.put(*c("Hafengymnasium"), LV["Hafengymnasium"], G + g90)
    b = Bld("Xystoi"); court(b, -112, 112, -92, 92, .02, 14, 6.6, .42, "cm", 4.4, wallm=A0, centre="E_sand_0"); [b.row("im", (sx * 105, -84), (sx * 105, 84), 26, .02, 7.6, .4) for sx in (-1, 1)]; [b.row("im", (-98, sy * 85), (98, sy * 85), 30, .02, 7.6, .4) for sy in (-1, 1)]
    for sx in (-1, 1): b.m.quad(*[(sx * 50 + p, q, .09) for p, q in ((-30, -62), (30, -62), (30, 62), (-30, 62))], "E_lawn_0"); mould(b.m, rect(sx * 50 - 30, sx * 50 + 30, -62, 62), [(0, 0), (0, .35), (-.35, .35), (-.35, .05)], ST1)
    for y, o in ((-92, 1), (92, -1)): wall(b.m, (-5 * o, y - .6 * o), (5 * o, y - .6 * o), -1, 8.6, 1.4, [(2.4, 7.6, .03, 6.2, "a")], M0, frame=M0)
    b.put(*c("Xystoi"), LV["Xystoi"], G + g90)
    therme("Theatergymnasium", "S", 72, 127, G, c("Theatergymnasium"), LV["Theatergymnasium"], 48, 1.1); therme("Vediusgymnasium", "E", 76, 126, G + g90, c("Vedius"), LV["Vedius"], 46, 1.1); therme("Ostgymnasium", "S", 110, 140, G, c("Ostgymnasium"), LV["Ostgymnasium"], 56, 1.15); therme("Oberthermen", "W", 41, 69, G - g90, c("Oberthermen"), LV["Oberthermen"], 18, .85)
def varius():
    """bath of Varius (later Scholastikia): halls from the footprint, latrine with 48 seats beside it, temple of Hadrian in front"""
    b = Bld("Variusbad"); b.m.box(-18, 18, -12, 35, -5, 0, ST1); b.m.box(2, 18, -28, -12, -5, 0, ST1); b.fp = [(-18.6, 18.6, -12.4, 35.6), (1.6, 18.6, -28.6, -12.4)]; A = lambda L, n, w, a, z: bays(L, n, w, a, z, "a"); dr = lambda L, w=2.4, h=3.6: (L / 2 - w / 2, L / 2 + w / 2, .05, h, "a")
    for (x0, x1, y0, y1, h, ax, fl) in ((2, 18, -28, -14, 8.6, "y", "E_marble_4"), (-18, 2, -12, 0, 9.0, "x", "E_mosaic_0"), (2, 18, -14, 0, 9.0, "y", "E_marble_0"), (-18, 2, 0, 19, 11.5, "y", "E_marble_1"), (2, 18, 0, 19, 9.0, "y", "E_marble_0"), (-18, 18, 19, 35, 9.5, "x", "E_marble_0")):
        L, D = x1 - x0, y1 - y0; hall(b, x0, x1, y0, y1, .05, h, BR, {"s": [dr(L)] + [(q[0], q[1], h * .55, h * .8, "a") for q in A(L, 2, 2.0, 0, 0)], "n": [dr(L)] if y1 < 35 else [], "w": [(q[0], q[1], h * .5, h * .78, "a") for q in A(D, 2, 2.2, 0, 0)] if x0 < -10 else [dr(D)], "e": [dr(D)] if x1 < 10 else [(q[0], q[1], h * .5, h * .78, "a") for q in A(D, 2, 2.2, 0, 0)]}, None, None, 1.1, "0", ST1, fl); tonne(b, x0, x1, y0, y1, h + .05, ax)
    mould(b.m, rect(-14, -2, 5, 13), [(.6, .07), (.6, .8), (0, .8), (0, .3)], M0); b.m.quad((-14, 5, .6), (-2, 5, .6), (-2, 13, .6), (-14, 13, .6), "E_water_0"); b.put(*C_("Varius"), LV["Varius"], G)
    l = Bld("Latrine"); a = 7.0; court(l, -a, a, -a, a, 0, 2.6, 3.4, .2, "im", 2.6, wallm="E_plaster_3", centre="E_mosaic_0"); mould(l.m, rect(-2.4, 2.4, -2.4, 2.4), [(.5, .03), (.5, .5), (0, .5), (0, .2)], M0); l.m.quad((-2.4, -2.4, .35), (2.4, -2.4, .35), (2.4, 2.4, .35), (-2.4, 2.4, .35), "E_water_0")
    for p, q in (((-a, -a), (-a, a)), ((a, a), (a, -a)), ((-a, a), (a, a))):
        d = np.array((q[0] - p[0], q[1] - p[1])) / (2 * a); n_ = np.array((d[1], -d[0])); l.m.beam((*(np.array(p) + n_ * .32 + d * .1), .48), (*(np.array(q) + n_ * .32 - d * .1), .48), .56, .48, M0)
        for i in range(16): c = np.array(p) + d * (1.0 + i * .8) + n_ * .32; l.m.lathe((*c, .487), [(0, 0), (.12, 0)], "E_dark_0", 8, smooth=False)
    l.m.quad(*[(x, -a - .02, z) for x, z in ((-1, .02), (1, .02), (1, 2.6), (-1, 2.6))], "E_dark_0"); l.put(*W(0, 0, (77.0, -24.5)), 14.4, G)

# ------------------------------------------------------------------ temples and monuments along the street
def hadrian():
    """temple of Hadrian: two columns between pillars, arch rising into the pediment, small cella"""
    b = Bld("Hadrianstempel"); w = 9.4; H, r, eh = 5.3, .33, .85; yf = -4.6; b.m.box(-w / 2, w / 2, yf - .5, 5.0, -3, .62, M0); treppe(b, -w / 2, w / 2, yf - .5, .62, 0, .3); z = .62
    for x in (-4.1, 4.1): b.m.box(x - .42, x + .42, yf - .42, yf + .42, z, z + H, M0); mould(b.m, rect(x - .42, x + .42, yf - .42, yf + .42), [(0, z + H - .6), (.12, z + H - .3), (.16, z + H), (-.4, z + H)], M0)
    for x in (-1.55, 1.55): b.col("cm", x, yf, z, H, r)
    for sg in (-1, 1): R = rect(*sorted((sg * 1.2, sg * 4.6)), yf - .45, yf + .45); mould(b.m, R, entab_profile(z + H, eh, .3), M0); b.m.quad(*[(a, c, z + H) for a, c in R[::-1]], M0)
    A = np.linspace(pi, 0, 17); pf = [(1.2, -.45), (1.36, -.5), (1.5, -.46), (1.62, -.56), (2.05, -.75), (2.05, .45), (1.2, .45), (1.2, -.45)]; b.m.grid([[(q * math.cos(t), yf + o, z + H + eh * .12 + q * math.sin(t)) for q, o in pf] for t in A], M0); b.m.lathe((0, yf - .72, z + H + .1 + 1.62), [(.02, -.3), (.2, -.2), (.24, 0), (.16, .25), (.02, .32)], M0, 8)
    zt = z + H + eh; b.m.grid([[(x, yf - .4, max(zt, z + H + eh * .12 + math.sqrt(max(0, 1.95 ** 2 - x * x)))), (x, yf - .4, zt + 2.6 * (1 - abs(x) / 4.9) + .12)] for x in np.linspace(-4.7, 4.7, 41)], M0); [b.m.beam((sg * 5.0, yf - .1, zt + .1), (0, yf - .1, zt + 2.85), 1.3, .3, M0) for sg in (-1, 1)]
    wall(b.m, (-w / 2, -1.2), (w / 2, -1.2), z, zt, .8, [(w / 2 - 1.05, w / 2 + 1.05, z + .02, z + 3.9, "r")], M0, frame=M0); b.m.grid([[(1.7 * math.cos(t), -1.32, z + 4.35), (1.7 * math.cos(t), -1.32, z + 4.35 + 1.5 * math.sin(t))] for t in np.linspace(pi, 0, 11)], "E_marble_1"); figur(b, "st_goettin", 0, -1.45, z + 4.3, 0, .55) if False else None
    for sg in (-1, 1): wall(b.m, *(((w / 2, yf + .5), (w / 2, 5)) if sg > 0 else ((-w / 2, 5), (-w / 2, yf + .5))), z, zt, .7, [], M0)
    wall(b.m, (w / 2, 5), (-w / 2, 5), z, zt, .7, [], A0); b.m.box(-1.0, 1.0, 2.9, 4.2, z, z + 1.2, M0); marmor(b, 0, 3.6, z + 1.2, 0, 1.25, "st_panzer"); b.m.box(-w / 2, w / 2, -1.62, -1.22, z + 4.9, z + 5.4, M0, True); dach_innen(b, -w / 2 + .6, w / 2 - .6, yf + .5, 4.4, zt - .1)
    gable(b.r, -w / 2, w / 2, yf, 5.0, zt, 2.6, "y", .35, "E_tile_0", None); b.put(*W(0, 0, (96.0, -59.0), math.radians(-44.8)), 17.7, math.radians(-44.8))
def brunnen_trajan():
    """Nymphaeum Traiani: two storeys on three sides around a basin 11.9 x 5.4 m, statue of Trajan with one foot on the globe"""
    b = Bld("Trajansbrunnen"); a = math.radians(-43.8); L = 12.6; b.m.box(-L / 2 - .4, L / 2 + .4, -4.2, 4.0, -3, .35, M0); mould(b.m, rect(-5.95, 5.95, -3.4, 2.0), [(.35, .35), (.35, 1.35), (.45, 1.45), (0, 1.45), (0, .6)], M0); b.m.quad((-5.95, -3.4, 1.15), (5.95, -3.4, 1.15), (5.95, 2.0, 1.15), (-5.95, 2.0, 1.15), "E_water_0")
    s = [(4.3, .7, .24), (3.4, .6, .19)]; z = 1.45
    wall(b.m, (-L / 2, 2.6), (L / 2, 2.6), 0, z + 9.0, 1.0, [], M0)
    for lv, (H, e, r) in enumerate(s):
        for x in (-4.4, 0, 4.4):
            if x == 0 and lv == 1: continue
            aed(b, x, 2.7 if x else 3.0, 2.6, z, (H if x else 8.0 - .0), r if x else .33, "cb" if lv == 0 else "cm", e, "ts"[lv] if lv else ("-" if x else "t"), 1.35); 
            if x: marmor(b, x, 1.95, z, 0, .95)
        for sg in (-1, 1): 
            for y in (-2.9, -.6): b.col("cb", sg * (L / 2 - .9), y, z, H, r)
            b.m.box(*sorted((sg * (L / 2 - 1.35), sg * (L / 2 - .1))), -3.4, 2.6, z + H, z + H + e, M0, True); wall(b.m, *(((L / 2, -3.4), (L / 2, 2.6)) if sg > 0 else ((-L / 2, 2.6), (-L / 2, -3.4))), z - 1.4, z + H + e, .5, [], M0); marmor(b, sg * (L / 2 - .8), -1.75, z, -sg * g90, .95)
        z += H + e
    b.m.box(-.9, .9, 1.2, 2.6, 1.0, 2.2, M0); b.m.lathe((.5, 1.0, 2.2), [(.02, 0), (.32, .2), (.36, .36), (.3, .55), (.02, .72)], M0, 10); marmor(b, 0, 1.8, 2.2, 0, 1.95, "st_panzer"); b.m.quad((-.35, 1.18, 1.0), (.35, 1.18, 1.0), (.35, 1.05, 2.0), (-.35, 1.05, 2.0), "E_water_0"); b.put(142.6, -107.3, 24.0, a)
def kleinmonumente():
    """Hadrian's gate, octagon, heroon of Androklos, monuments at the lower square"""
    b = Bld("Hadrianstor"); a = math.radians(-39.4); L = 9.0; tor(b, L, 1.5, 6.4, [(.75, 2.35, 3.6), (3.1, 5.9, 5.1), (6.65, 8.25, 3.6)], 0, .3, "cb", letters=False, sockel=.7); z = 6.7
    for lv, (H, e, xs) in enumerate(((3.6, .6, (-3.6, -1.7, 1.7, 3.6)), (2.8, .55, (-1.7, 1.7)))):
        [b.col("cm", x, y, z, H, .2) for x in xs for y in (-.45, .45)]; R = rect(xs[0] - .35, xs[-1] + .35, -.75, .75); mould(b.m, R, entab_profile(z + H, e, .25), M0); b.m.quad(*[(p, q, z + H) for p, q in R[::-1]], M0); b.m.quad(*[(p, q, z + H + e) for p, q in R], M0); z += H + e
    gable(b.r, -2.05, 2.05, -.75, .75, z, .9, "x", .2, "E_tile_0", M0); [marmor(b, x, 0, 6.7, 0, .95) for x in (-2.65, 0, 2.65)]; b.put(31.3, -18.4, 11.0, a)
    b = Bld("Oktogon"); b.m.box(-2.6, 2.6, -2.6, 2.6, -2, 2.4, M0); mould(b.m, rect(-2.6, 2.6, -2.6, 2.6), [(.35, 0), (.35, .3), (.1, .5), (0, .5)], M0); mould(b.m, rect(-2.6, 2.6, -2.6, 2.6), [(0, 2.0), (.2, 2.2), (.2, 2.45), (-2.6, 2.45)], M0); b.m.lathe((0, 0, 2.45), [(1.45, 0), (1.45, 4.6)], M0, 8, smooth=False)
    [b.col("cm", 2.0 * math.cos(t), 2.0 * math.sin(t), 2.45, 4.0, .21) for t in np.linspace(0, 2 * pi, 8, endpoint=False) + pi / 8]; b.m.lathe((0, 0, 6.45), [(1.7, 0), (2.25, 0), (2.25, .45), (2.6, .55), (2.6, .75), (2.1, .8), (.35, 4.6), (.35, 4.9), (.02, 5.4)], M0, 8, pi / 8, 2 * pi + pi / 8, False); b.put(51.4, -42.2, 14.6, G)
    b = Bld("Heroon"); L = 9.0; b.m.box(-L / 2, L / 2, -2.4, 2.4, -2, .5, M0); wall(b.m, (-L / 2, .9), (L / 2, .9), .5, 9.0, 1.2, [(L / 2 - 1.3, L / 2 + 1.3, .7, 4.0, "b")], M0, frame=M0)
    for lv, (z, H, e) in enumerate(((.5, 3.6, .55), (4.65, 3.0, .5))): [aed(b, x, 1.9, .9, z, H, .18, "im", e, "-", 1.3) for x in (-3.2, 3.2)]; mould(b.m, [(-L / 2, .9), (L / 2, .9)], entab_profile(z + H, e, .25), M0, False)
    gable(b.r, -L / 2, L / 2, .2, 2.1, 9.0, 1.0, "x", .25, "E_tile_0", M0); mould(b.m, rect(-2.4, 2.4, -2.1, .3), [(.3, .5), (.3, 1.3), (0, 1.3), (0, .7)], M0); b.m.quad((-2.4, -2.1, 1.1), (2.4, -2.1, 1.1), (2.4, .3, 1.1), (-2.4, .3, 1.1), "E_water_0"); b.put(41.4, -34.0, 13.2, math.radians(-39.6) + pi)
    b = Bld("Theaterbrunnen"); b.m.box(-3.6, 3.6, -2.4, 2.6, -2, .4, M0); wall(b.m, (-3.6, 1.4), (3.6, 1.4), .4, 5.6, 1.0, [], M0); b.row("im", (-3.1, -1.2), (3.1, -1.2), 4, 1.2, 3.6, .22); mould(b.m, rect(-3.5, 3.5, -1.5, 1.4), entab_profile(4.8, .8, .3), M0); mould(b.m, rect(-3.2, 3.2, -2.0, -.2), [(.25, .4), (.25, 1.2), (0, 1.2), (0, .6)], M0); b.m.quad((-3.2, -2, 1.0), (3.2, -2, 1.0), (3.2, -.2, 1.0), (-3.2, -.2, 1.0), "E_water_0"); gable(b.r, -3.5, 3.5, -1.5, 1.8, 5.6, 1.1, "x", .3, "E_tile_0", M0); b.put(119.5, 281.0, 9.4, G - g90)
def memmius():
    b = Bld("Memmiusmonument"); w = 5.0; mould(b.m, rect(-w, w, -w, w), steps_profile(-.4, 1.1, .36), A0); b.m.box(-w, w, -w, w, -3, 1.1, A0); q = 4.1; b.m.box(-q, q, -q, q, 1.1, 6.6, M0); mould(b.m, rect(-q, q, -q, q), entab_profile(6.0, .7, .35), M0)
    for a in range(4):                                                                              # half-round niches with arch on each side, figures of the family above
        c, s = math.cos(a * g90), math.sin(a * g90); P = lambda x, y, z: (x * c - y * s, x * s + y * c, z); b.m.grid([[P(1.7 * math.cos(t), -q - .02, 1.2), P(1.7 * math.cos(t), -q - .02, 3.6 + 1.7 * math.sin(t))] for t in np.linspace(pi, 0, 13)], "E_marble_4"); b.m.grid([[P(r_ * math.cos(t), -q - o, 3.6 + r_ * math.sin(t)) for r_, o in ((1.7, 0), (1.7, .12), (2.1, .18), (2.1, 0))] for t in np.linspace(pi, 0, 13)], M0)
        for x in (-2.6, -.9, .9, 2.6): p = P(x, -3.0, 0); marmor(b, p[0], p[1], 6.7, a * g90, 1.0)
    b.m.box(-2.4, 2.4, -2.4, 2.4, 6.7, 10.6, M0); [b.col("cm", sx * 3.4, sy * 3.4, 6.7, 3.4, .24) for sx in (-1, 1) for sy in (-1, 1)]; mould(b.m, rect(-3.7, 3.7, -3.7, 3.7), entab_profile(10.1, .7, .35), M0); b.m.quad((3.7, -3.7, 10.1), (-3.7, -3.7, 10.1), (-3.7, 3.7, 10.1), (3.7, 3.7, 10.1), M0); hip(b.r, -3.7, 3.7, -3.7, 3.7, 10.8, 2.0, .3); b.put(*W(0, 0, C_("Memmius")), LV["Memmius"], G)
    b = Bld("Hydreion"); b.m.box(-5.5, 5.5, -2.4, 2.4, -3, .3, M0); wall(b.m, (-5.5, 1.4), (5.5, 1.4), .3, 4.6, 1.0, [], M0); [aed(b, x, 2.0, 1.4, .3, 3.4, .19, "cm", .5, "-", 1.0) for x in (-3.6, 0, 3.6)]; [marmor(b, x, .85, 1.0, 0, .92) for x in (-3.6, 0, 3.6)]; mould(b.m, rect(-4.8, 4.8, -2.0, .2), [(.25, .3), (.25, 1.1), (0, 1.1), (0, .5)], M0); b.m.quad((-4.8, -2, .9), (4.8, -2, .9), (4.8, .2, .9), (-4.8, .2, .9), "E_water_0"); b.put(*W(1.0, 0, (208.5, -194.7)), 36.9, G - g90)
def pollio():
    b = Bld("Polliobau"); b.m.box(-8.5, 8.5, -4.6, 4.6, -4, 0, M0); wall(b.m, (-8.5, 3.6), (8.5, 3.6), 0, 9.9, 1.4, [(5.1, 11.9, .3, 8.6, "a")], M0, frame=M0); b.m.hint = (0, 0, 3); b.m.grid([[(3.4 * math.cos(t), 4.9 + 2.6 * math.sin(t), z) for z in (.3, 5.2)] for t in np.linspace(0, pi, 13)], M0, True); b.m.hint = None; b.m.quad((-3.4, 3.6, .3), (3.4, 3.6, .3), (3.4, 7.5, .3), (-3.4, 7.5, .3), M0); marmor(b, 0, 5.6, .3, 0, 1.7, "st_toga", 1.6); mould(b.m, rect(-8.5, 8.5, 2.2, 3.6), entab_profile(8.9, .8, .4), M0) if False else mould(b.m, [(-8.5, 3.6), (8.5, 3.6)], entab_profile(9.0, .9, .4), M0, False)
    b.m.hint = (0, -2, 2); b.m.grid([[(3.4 * math.cos(t) * math.cos(f), 4.9 + 2.6 * math.sin(t) * math.cos(f), 5.2 + 3.4 * math.sin(f)) for f in (0, .4, .8, 1.2, 1.57)] for t in np.linspace(0, pi, 11)], M0, True); b.m.hint = None
    [aed(b, x, 2.6, 3.6, .3, 5.0, .26, "cb", .7, "s", 1.5) for x in (-6.3, 6.3)]; mould(b.m, rect(-6.6, 6.6, -3.6, 1.6), [(.4, 0), (.4, 1.2), (.5, 1.35), (0, 1.35), (0, .5)], M0); b.m.quad((-6.6, -3.6, 1.05), (6.6, -3.6, 1.05), (6.6, 1.6, 1.05), (-6.6, 1.6, 1.05), "E_water_0"); [marmor(b, x, 2.0, 1.35, 0, 1.1) for x in (-5.8, -3.5, 3.5, 5.8)]; b.put(*W(0, -3.4, (227.1, -258.2), G - g90), 40.6, G - g90)
    b = Bld("Chalkidikum"); hall(b, -8.5, 8.5, -11.5, 11.5, 0, 8.0, A0, {"w": bays(23, 5, 2.2, .1, 4.6, "a"), "s": [(7, 10, .1, 4.6, "a")]}, "y", 3.2, .8, "1", ST1, "E_slab_0"); b.put(*W(0, 0, (228.0, -232.0)), 41.6, G)
def nymphaeum():
    b = Bld("Nymphaeum"); L = 40.0; b.m.box(-L / 2, L / 2, -8, 8, -3, .3, M0); scaenae(b, 36.0, [(5.0, .8, .28), (4.2, .7, .24)], 3.0, .3, (99,)); mould(b.m, rect(-17, 17, -6.0, .8), [(.4, .3), (.4, 1.3), (.5, 1.45), (0, 1.45), (0, .6)], M0); b.m.quad((-17, -6, 1.15), (17, -6, 1.15), (17, .8, 1.15), (-17, .8, 1.15), "E_water_0")
    for sg in (-1, 1): b.m.box(*sorted((sg * 18, sg * 20)), -6.4, 6, .3, 8.0, M0); mould(b.m, rect(*sorted((sg * 18, sg * 20)), -6.4, 6), entab_profile(7.3, .8, .4), M0)
    b.m.box(-18, 18, 4.2, 7.0, .3, 11, A0); b.put(*W(0, 0, C_("Nymphaeum")), LV["Nymphaeum"], G + pi)

# ------------------------------------------------------------------ upper city
def staatsagora():
    b = Bld("Staatsagora"); x, y0, y1 = 78.0, -50.0, 32.0; b.m.quad((-x, y0, 0), (x, y0, 0), (x, y1, 0), (-x, y1, 0), SL); mould(b.m, rect(-x, x, y0, y1), [(.0, -5), (0, 0)], A0)
    for (p, q, n, lo) in (((-x + 7, y0 + 8.5), (x - 7, y0 + 8.5), 47, "y1"), ((x - 7.5, y0 + 9), (x - 7.5, y1 - 1), 22, "x0")):
        b.row("tt" if lo == "y1" else "im", p, q, n, 0, 5.4, .33)
        if lo == "y1": wall(b.m, (-x, y0), (x, y0), -5, 8.4, .7, bays(2 * x, 27, 1.2, 4.6, 6.2, "b") + [(x - 2.5, x + 2.5, .05, 5.0, "a")], A0); mould(b.m, rect(-x + 6.6, x - 6.6, y0 + 8.1, y0 + 8.9), entab_profile(5.4, 1.0, .4), M0); shed(b.r, -x - .4, x + .4, y0 - .4, y0 + 9.6, 6.5, 8.6, "y1", "0"); b.row("im", (-x + 6, y0 + 4.4), (x - 6, y0 + 4.4), 24, 0, 5.9, .32)
        else: wall(b.m, (x, y0), (x, y1), -5, 8.4, .7, [(38, 43, .05, 5.2, "a")], A0); mould(b.m, rect(x - 7.9, x - 7.1, y0 + 9, y1 - 1), entab_profile(5.4, 1.0, .4), M0); shed(b.r, x - 8.8, x + .4, y0 + 9.7, y1, 6.5, 8.6, "x0", "0")
    for sx in (-1, 1): b.m.quad((sx * x, y0, 6.3), (sx * x, y0 + 9.2, 6.3), (sx * x, y0 + 9.2, 6.6), (sx * x, y0, 8.5), M0)      # gables of the halls
    for yy in (y0 + 9.75, y1 - .05): b.m.quad((x - 8.4, yy, 6.3), (x, yy, 6.3), (x, yy, 8.5), (x - 8.4, yy, 6.6), M0)
    wall(b.m, (-x, y1), (-x, y0), -7, 2.4, .7, [(y1 - 4, y1 + 0 + 2, .05, 2.3, "r")] if False else [(28, 34, .02, 2.39, "r")], A0)
    t = Bld("x"); temple(t, 14.6, 20.0, 1.6, 6, 10, 5.6, .36, "cm"); b.m.place(t.m, -20, -6, 0, g90); b.r.place(t.r, -20, -6, 0, g90); b.c += [(k, -20 - q, -6 + p, z, H, r) for k, p, q, z, H, r in t.c]                     # temple in the square
    for i in range(16): marmor(b, -66 + i * 8.6, 27.5, .02, 0, 1.05, None, 1.5)
    b.m.box(46, 52, -14, -6, 0, .3, M0); mould(b.m, rect(46, 52, -14, -6), [(0, .3), (0, 1.0), (-.4, 1.0), (-.4, .5)], M0); b.m.quad((46.4, -13.6, .8), (51.6, -13.6, .8), (51.6, -6.4, .8), (46.4, -6.4, .8), "E_water_0"); b.put(*W(8.5, 0, C_("Staatsagora")), LV["Staatsagora"], G)
    b = Bld("Basilika_Stoa"); L, D = 156.0, 15.4; H, H2 = 5.8, 3.4; b.m.box(-L / 2, L / 2, -D / 2, D / 2, -4, .6, M0); mould(b.m, [(-L / 2, -D / 2), (L / 2, -D / 2)], steps_profile(-.3, .6, .36), M0, False); n = 34; b.row("ib", (-L / 2 + 1, -D / 2 + .5), (L / 2 - 1, -D / 2 + .5), n, .6, H, .36)
    for y in (-2.9, 2.9): b.row("im", (-L / 2 + 3, y), (L / 2 - 3, y), n, .6, H + .3, .36); b.m.box(-L / 2, L / 2, y - .4, y + .4, H + .9, H + 1.7, M0, True); wall(b.m, *(((-L / 2, y - .35), (L / 2, y - .35)) if y < 0 else ((L / 2, y + .35), (-L / 2, y + .35))), H + 1.7, H + 1.7 + H2, .7, bays(L, 33, 1.7, H + 2.8, H + 4.5, "r"), "E_plaster_w")
    wall(b.m, (L / 2, D / 2), (-L / 2, D / 2), -3, H + 1.6, .8, [(L / 2 - u - 1.6, L / 2 - u + 1.6, .62, 4.4, "r") for u in (-26, 6, 24, 54, 64)], A0, frame=M0); mould(b.m, rect(-L / 2, L / 2, -D / 2 + .1, -D / 2 + .9), entab_profile(H + .6, 1.0, .45), M0)
    for sx in (-1, 1): wall(b.m, *(((L / 2, -D / 2), (L / 2, D / 2)) if sx > 0 else ((-L / 2, D / 2), (-L / 2, -D / 2))), -2, H + 1.6, .8, [(D / 2 - 1.6, D / 2 + 1.6, .62, 4.6, "a")], M0, frame=M0)
    shed(b.r, -L / 2 - .5, L / 2 + .5, -D / 2 - .5, -3.2, H + 1.6, H + 3.2, "y0", "0"); shed(b.r, -L / 2 - .5, L / 2 + .5, 3.2, D / 2 + .5, H + 1.6, H + 3.2, "y1", "0"); gable(b.r, -L / 2, L / 2, -3.25, 3.25, H + 1.7 + H2, 1.7, "x", .5, "E_tile_0", M0); dach_innen(b, -L / 2, L / 2, -2.6, 2.6, H + 1.6 + H2); marmor(b, L / 2 - 4, 0, .62, -g90, 1.7, "st_toga", 1.6); marmor(b, L / 2 - 4, 2.0, .62, -g90, 1.6, "st_goettin", 1.6)
    for sx in (-1, 1):
        for sy in (-1, 1): b.m.quad((sx * L / 2, sy * (D / 2 + .1), H + 1.55), (sx * L / 2, sy * 3.2, H + 1.55), (sx * L / 2, sy * 3.2, H + 3.2), (sx * L / 2, sy * (D / 2 + .1), H + 1.75), M0)
    b.put(*W(8.5, 41.2, C_("Staatsagora")), LV["Staatsagora"], G)
def rathaus():
    """prytaneion with hearth hall, temenos with two small temples, banqueting house"""
    b = Bld("Prytaneion"); x, y = 14.8, 18.6; b.m.box(-x, x, -y, y, -5, 0, A0); court(b, -x, x, -y, -.5, .02, 4.4, 4.8, .34, "tt", 3.0, wallm=None, centre=SL); wall(b.m, (-x, -y), (x, -y), -3, 7.2, .6, [(x - 1.7, x + 1.7, .05, 4.4, "r")], A0, frame=M0); [wall(b.m, *q, -3, 7.2, .6, [], A0) for q in (((x, -y), (x, -.5)), ((-x, -.5), (-x, -y)))]
    hall(b, -8.5, 8.5, -.5, y, .02, 9.6, M0, {"s": [(6.9, 10.1, .05, 5.0, "r")], "e": [(6, 8, .05, 3.0, "r")], "w": [(11, 13, .05, 3.0, "r")]}, "y", 3.2, .8, "0", M0, "E_mosaic_0"); [b.m.lathe((sx * 4.6, 9 + sy * 4.6, .04), [(.95, 0), (.95, .4), (.72, .6), (.66, 7.4), (.95, 7.9), (.95, 8.3)], M0, 14) for sx in (-1, 1) for sy in (-1, 1)]; b.m.box(-1.3, 1.3, 7.7, 10.3, .03, .75, A0); b.m.lathe((0, 9, .75), [(.8, 0), (.5, .3), (.02, .5)], "E_gold_0", 9); marmor(b, 0, 16.6, .04, 0, 1.35, "st_goettin", 1.3)
    for sg in (-1, 1): hall(b, *sorted((sg * 8.5, sg * x)), -.5, y, .02, 6.4, A0, {("w" if sg > 0 else "e"): []}, "y", 1.8, .6, "1", ST1)
    b.put(*C_("Prytaneion"), LV["Prytaneion"], G)
    b = Bld("Temenos"); x, y = 10.4, 22.4; b.m.box(-x, x, -y, y, -5, 0, A0); court(b, -x, x, -y, y, .02, 4.0, 4.6, .3, "im", 3.0, wallm=A0, centre=SL)
    for sy in (-6, 6): b.m.box(-4, 4, sy - 4.6, sy + 4.6, .03, 1.0, M0); treppe(b, -2.4, 2.4, sy - 4.6, 1.0, .05, .28, wangen=False); hall(b, -2.9, 2.9, sy - 2.0, sy + 4.2, 1.0, 4.4, M0, {"s": [(2.1, 3.7, 1.05, 3.8, "r")]}, None, t=.5); b.row("cm", (-2.6, sy - 4.1), (2.6, sy - 4.1), 4, 1.0, 4.4, .22); mould(b.m, rect(-2.9, 2.9, sy - 4.4, sy + 4.2), entab_profile(5.4, .7, .3), M0); gable(b.r, -2.9, 2.9, sy - 4.4, sy + 4.2, 6.1, 1.2, "y", .3, "E_tile_0", M0)
    b.put(*C_("Temenos"), LV["Temenos"], G)
    b = Bld("Hestiahaus"); x, y = 21.4, 12.6; b.m.box(-x, x, -y, y, -5, 0, A0); court(b, -x + 12, x - 12, -y, y, .02, 3.6, 4.0, .27, "im", 2.8, wallm="E_plaster_1", centre="E_mosaic_0"); [hall(b, *sorted((sg * (x - 12), sg * x)), c, c + 12.6, .02, 5.6, "E_plaster_1", {("w" if sg > 0 else "e"): [(5.4, 7.2, .05, 2.9, "r")], ("e" if sg > 0 else "w"): [(3, 4, 3.0, 4.2, "b"), (8, 9, 3.0, 4.2, "b")]}, "x", 2.0, .5, "1", ST1, "E_mosaic_0") for sg in (-1, 1) for c in (-y, 0)]; b.put(*C_("Hestiahaus"), LV["Hestiahaus"], G)
def domitian():
    """temple of the Sebastoi, 8 x 13 columns, on a vaulted terrace with a two-storey figured front to the square"""
    b = Bld("Domitiantempel"); X, Y = 39.0, 21.5; h = LV["Domitian"] - LV["Domitianplatz"] + .4
    for p, q, o in (((-X, Y), (-X, -Y), 0), ((-X, -Y), (X, -Y), 0), ((X, -Y), (X, Y), 1), ((X, Y), (-X, Y), 1)):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int(L / 4.3); wall(b.m, p, q, -h - 1, 0, 1.2, (bays(L, n, 2.4, -h + .05, -h + 3.6, "b") + bays(L, n, 1.6, -4.0, -1.6, "b")) if o else [], A0, frame=ST1, back=False); mould(b.m, [p, q], entab_profile(-.9, .9, .4), M0, False)
        if o:
            d = np.array((q[0] - p[0], q[1] - p[1])) / L; nr = np.array((d[1], -d[0]))
            for i in range(n + 1): u = np.array(p) + d * (L * i / n) + nr * .55; b.col("tt", *u, -h, 4.3, .3); b.col("im", *u, -h + 5.0, h - 5.9, .24); 
            mould(b.m, [np.array(p) + nr * .2, np.array(q) + nr * .2], [(0, -h + 4.3), (.75, -h + 4.3), (.75, -h + 5.0), (0, -h + 5.0)], M0, False); mould(b.m, [p, q], [(0, -.95), (.95, -.95), (.95, 0), (0, 0)], M0, False)
            [marmor(b, *(np.array(p) + d * (L * (i + .5) / n) + nr * .45), -h + 5.0, math.atan2(nr[0], -nr[1]), .95) for i in range(0, n, 2)]
    paving(b, -X, X, -Y, Y, 0, SL, False); mould(b.m, rect(-X, X, -Y, Y), [(-.1, 0), (-.1, 1.0), (-.4, 1.0), (-.4, 0)], M0)
    t = Bld("x"); temple(t, 24.0, 34.0, 2.2, 8, 13, 8.6, .52, "cm", cw=6.6); q = lambda x, y: (-y - 6 + 0, x); b.m.place(t.m, -9, 0, 0, g90); b.r.place(t.r, -9, 0, 0, g90); b.c += [(k, -9 - y, x, z, H, r) for k, x, y, z, H, r in t.c]
    b.m.box(20, 30, -8, 8, 0, .9, M0); b.m.box(23, 27, -5, 5, .9, 2.4, M0); [b.m.box(20, 30, *sorted((s * 7, s * 8)), .9, 2.6, M0) for s in (-1, 1)]; 
    s = Bld("x"); treppe(s, -3.0, 3.0, 0, 0, -h, .36, A0); b.m.place(s.m, 16, Y + .0, 0, pi) if False else None
    b.put(*C_("Domitian"), LV["Domitian"], G)
    b = Bld("Domitianplatz"); x0, x1, y0, y1 = -40, 38, -6.5, 6.0; paving(b, -14.5, 14.5, -12, 12, 0, SL, False); mould(b.m, rect(-14.5, 14.5, -12, 12), [(0, -4), (0, 0)], ST1); [marmor(b, x, 9.5, .02, 0, 1.0, None, 1.4) for x in (-9, -4, 4, 9)]; b.put(*W(-13, 1, C_("Domitianplatz")), LV["Domitianplatz"] + .1, G) if False else None

# ------------------------------------------------------------------ sanctuaries outside the centre
def heiligtuemer():
    b = Bld("Serapeion"); c = C_("Serapeion"); court(b, -28, 28, -46, 46, 0, 7, 6.0, .38, "cb", 3.8, wallm=A0, centre=SL); t = Bld("x"); temple(t, 26.0, 36.0, 2.0, 8, 9, 12.6, .72, "cm", per=False, porch=2); b.m.place(t.m, 0, 18, 0); b.r.place(t.r, 0, 18, 0); b.c += [(k, x, y + 18, z, H, r) for k, x, y, z, H, r in t.c]; tz = Bld("x"); tor(tz, 14, 2.4, 8.0, [(5.2, 8.8, 5.8), (1.4, 3.8, 4.0), (10.2, 12.6, 4.0)], 0, 1.6, "cb", letters=False); b.m.place(tz.m, 0, -46.2, 0); b.c += [(k, x, y - 46.2, z, H, r) for k, x, y, z, H, r in tz.c]; b.put(*c, LV["Serapeion"], G + pi)
    b = Bld("Olympieion"); court(b, -92, 92, -132, 132, 0, 13, 7.6, .46, "cm", 4.6, wallm=A0, centre=SL); [b.row("im", (-84, y), (84, y), 24, 0, 8.6, .44) for y in (-125.5, 125.5)]; t = Bld("x"); temple(t, 37.0, 71.0, 3.2, 8, 14, 15.0, .9, "cm", cw=10.5); b.m.place(t.m, 0, 28, 0); b.r.place(t.r, 0, 28, 0); b.c += [(k, x, y + 28, z, H, r) for k, x, y, z, H, r in t.c]
    b.m.box(-11, 11, -46, -36, 0, 1.6, M0); b.m.box(-7, 7, -44, -39, 1.6, 3.0, M0); wall(b.m, (-9, -132.7), (9, -132.7), -1, 11, 1.6, [(6, 12, .05, 8.0, "a"), (1.4, 4.2, .05, 5.4, "a"), (13.8, 16.6, .05, 5.4, "a")], M0, frame=M0); mould(b.m, rect(-9, 9, -132.7, -131.1), entab_profile(9.8, 1.3, .6), M0); b.put(*C_("Olympieion"), LV["Olympieion"], G)
    b = Bld("Macellum"); court(b, -29, 29, -27, 27, 0, 8, 5.4, .34, "cb", 3.6, wallm="E_plaster_1", centre=SL); mould(b.m, rect(-1, 1, -1, 1), [(0, 0)], M0) if False else None; b.m.lathe((0, 0, 0), [(6.4, 0), (6.4, .25), (6.0, .25), (6.0, .5), (5.6, .5), (5.6, .7), (0, .7)], M0, 28, smooth=False); [b.col("cm", 4.8 * math.cos(t), 4.8 * math.sin(t), .7, 4.8, .3) for t in np.linspace(0, 2 * pi, 10, endpoint=False)]; b.m.lathe((0, 0, 5.5), [(4.4, 0), (5.2, 0), (5.2, .5), (5.5, .7), (5.5, .9), (4.4, .9), (4.4, 0)], M0, 28); b.r.lathe((0, 0, 6.4), [(5.6, 0), (2.8, 1.3), (.3, 2.3), (.3, 2.9), (.02, 3.1)], "E_tile_1", 20); wall(b.m, (-3.5, -27.7), (3.5, -27.7), -1, 7.6, 1.2, [(2, 5, .03, 4.8, "a")], M0, frame=M0); b.put(*C_("Macellum"), LV["Macellum"], G)
    b = Bld("Rundbau"); b.m.lathe((0, 0, 0), [(10.4, -2), (10.4, .3), (9.9, .3), (9.9, .6), (9.2, .6), (9.2, 1.0), (0, 1.0)], M0, 36, smooth=False); b.m.lathe((0, 0, 1.0), [(5.6, 0), (5.6, 6.6)], M0, 32); [b.col("cb", 8.2 * math.cos(t), 8.2 * math.sin(t), 1.0, 6.0, .36) for t in np.linspace(0, 2 * pi, 16, endpoint=False)]; b.m.lathe((0, 0, 7.0), [(7.8, 0), (8.7, 0), (8.7, .5), (9.0, .9), (9.0, 1.2), (5.0, 1.2)], M0, 36); b.m.lathe((0, 0, 7.0), [(5.5, 0), (7.8, 0)], "E_wood_0", 36); b.r.lathe((0, 0, 8.2), [(9.2, 0), (4.5, 2.2), (.4, 4.0), (.4, 4.8), (.02, 5.2)], "E_tile_0", 28); b.m.grid([[(5.63 * math.sin(t), -5.63 * math.cos(t), z) for z in (1.02, 4.6)] for t in np.linspace(-.24, .24, 4)], "E_dark_0"); b.put(*C_("Rundbau"), LV["Rundbau"], G)
def artemision():
    """temple of Artemis: 127 ionic columns 18.4 m high on 13 steps, stylobate 115 x 55 m"""
    b = Bld("Artemision"); w, l, H, r = 55.0, 115.0, 18.4, .925; z = 2.9; R = rect(-w / 2, w / 2, -l / 2, l / 2); b.m.box(-w / 2, w / 2, -l / 2, l / 2, -2, z, M0)
    mould(b.m, R, [q for i in range(13) for q in ((12.0 * (13 - i) / 13, z * i / 13), (12.0 * (13 - i) / 13, z * (i + 1) / 13))] + [(0, z)], M0); ix, iy = w / 2 - 1.5, l / 2 - 1.5; n = 0
    for k in range(2):                                                                              # double ring, three rows at the ends
        a, c = ix - k * 6.0, iy - k * 6.0; nx, ny = (8, 21) if k == 0 else (6, 19); xs, ys = np.linspace(-a, a, nx), np.linspace(-c, c, ny); P = [(x, y) for x in xs for y in (-c, c)] + [(x, y) for x in (-a, a) for y in ys[1:-1]]
        for x, y in P: b.col("im", x, y, z, H, r); n += 1; (abs(y) > c - .1) and b.m.lathe((x, y, z), [(r * 1.5, 0), (r * 1.5, .4), (r * 1.22, .5), (r * 1.22, 2.3), (r * 1.02, 2.5)], M0, 16)
    for x in np.linspace(-9, 9, 4): [b.col("im", x, y, z, H, r) for y in (-iy + 12.5, -iy + 19, iy - 12.5)]; n += 3
    for i in range(127 - n if 127 > n else 0): b.col("im", -9 if i % 2 else 9, -20 + (i // 2) * 7.5, z, H, r)
    c, f, g_ = 12.0, -iy + 24, iy - 16; wall(b.m, (-c, f), (c, f), z, z + H, 1.8, [(c - 4, c + 4, z + .03, z + 12.5, "r")], M0, frame=M0); [wall(b.m, p, q, z, z + H, 1.8, [], M0) for p, q in (((c, f), (c, g_)), ((c, g_), (-c, g_)), ((-c, g_), (-c, f)))]; b.m.quad((-c + 1.8, f + 1.8, z + .03), (c - 1.8, f + 1.8, z + .03), (c - 1.8, g_ - 1.8, z + .03), (-c + 1.8, g_ - 1.8, z + .03), "E_marble_4")
    b.m.box(-2.5, 2.5, g_ - 16, g_ - 11, z, z + 1.6, M0); [b.col("im", sx * 2.9, g_ - 13.5 + sy * 2.9, z, 7.6, .4) for sx in (-1, 1) for sy in (-1, 1)]; b.m.box(-3.6, 3.6, g_ - 17.1, g_ - 9.9, z + 7.6, z + 8.5, M0, True); b.m.lathe((0, g_ - 13.5, z + 1.6), [(.62, 0), (.5, .3), (.5, 1.6), (.72, 2.4), (.62, 3.1), (.30, 3.3), (.36, 3.8), (.42, 4.3), (.30, 4.9), (.02, 5.0)], "E_gold_0", 14)
    eh = 3.0; R2 = rect(-ix - r, ix + r, -iy - r, iy + r); mould(b.m, R2, entab_profile(z + H, eh, 1.3), M0); mould(b.m, R2, [(-2 * r, z + H + eh), (-2 * r, z + H), (0, z + H)], M0); b.m.quad((ix, -iy, z + H + .1), (-ix, -iy, z + H + .1), (-ix, iy, z + H + .1), (ix, iy, z + H + .1), "E_wood_0")
    h = ix * .30; gable(b.r, -ix - r, ix + r, -iy - r, iy + r, z + H + eh, h, "y", 1.3, "E_tile_0", M0); [b.m.box(x - .9, x + .9, -iy - r + .42, -iy - r + .5, z + H + eh + 1.0, z + H + eh + 3.4, "E_dark_0") for x in (-7, 0, 7)]; [b.i.append(("Statue", x, -iy - .6, z + H + eh + zz, 0, 1.7, 1.7, 1.7)) for x, zz in ((0, h + .6),)]
    b.m.box(-9, 9, -l / 2 - 38, -l / 2 - 26, -.5, 1.8, M0); b.m.box(-6, 6, -l / 2 - 35, -l / 2 - 29, 1.8, 3.4, M0); b.put(*C_("Artemision"), LV["Artemision"], math.radians(-12) - g90)

# ------------------------------------------------------------------ city wall, gates, harbour
def stadtmauer(hz):
    b = Bld("Stadtmauer"); n_t = 0
    for pts in (T.WALL, T.WALL_E, T.WALL_N, T.WALL_NW):
        P = T.dens(pts, 9.0); P = np.array([p for p in P if T.X0 + 12 < p[0] < T.X1 - 12 and T.Y0 + 12 < p[1] < T.Y1 - 12])
        if len(P) < 2: continue
        t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nr = np.stack([t[:, 1], -t[:, 0]], 1); lo = np.array([min(hz(*(p + n * o)) for o in (-3, 0, 3)) for p, n in zip(P, nr)]) - 1.5; hi = np.array([max(hz(*(p + n * o)) for o in (-2, 0, 2)) for p, n in zip(P, nr)]) + 6.2; S = [(1.7, None), (1.6, 0), (1.6, 1.2), (1.1, 1.2), (1.1, 0), (-1.6, 0), (-1.7, None)]
        b.m.grid([[(p[0] + n[0] * o, p[1] + n[1] * o, l if q is None else h + q) for o, q in S] for p, n, l, h in zip(P, nr, lo, hi)], A0)
        for i in range(len(P) - 1):
            for s in (.17, .5, .83): p = P[i] * (1 - s) + P[i + 1] * s; h = hi[i] * (1 - s) + hi[i + 1] * s; d = t[i]; b.m.beam((*(p + nr[i] * 1.35 - d * .8), h + 2.0), (*(p + nr[i] * 1.35 + d * .8), h + 2.0), .5, .85, A0)
        for i in range(3, len(P) - 2, 6):
            s = Bld("x"); h = hi[i] - lo[i]; w = 3.6; wall(s.m, (-w, -w), (w, -w), 0, h + 4.6, .8, [(1.6, 2.2, h + 1.2, h + 2.6, "b"), (5.0, 5.6, h + 1.2, h + 2.6, "b")], A0, back=False)
            for p, q in (((w, -w), (w, w)), ((w, w), (-w, w)), ((-w, w), (-w, -w))): wall(s.m, p, q, 0, h + 4.6, .8, [(1.6, 2.2, h + 1.2, h + 2.6, "b"), (5.0, 5.6, h + 1.2, h + 2.6, "b")], A0, back=False)
            hip(s.r, -w, w, -w, w, h + 4.6, 1.7, .5, "1"); a = math.atan2(nr[i][0], -nr[i][1]); q = P[i] + nr[i] * 2.0; b.m.place(s.m, q[0], q[1], lo[i], a); b.r.place(s.r, q[0], q[1], lo[i], a); n_t += 1
    b.put(0, 0, 0); print("Tuerme", n_t)
def tore():
    b = Bld("Magnesisches_Tor"); s = Bld("x"); tor(s, 17, 3.0, 8.4, [(1.5, 4.9, 4.6), (6.4, 10.6, 5.8), (12.1, 15.5, 4.6)], 0, 2.2, "im", A0); b.m.place(s.m, 0, 5, 0); b.c += [(k, x, y + 5, z, H, r) for k, x, y, z, H, r in s.c]; paving(b, -8.5, 8.5, -14, 6, 0, SL, False)
    for sg in (-1, 1):
        x0, x1 = sorted((sg * 8.5, sg * 17.5)); [wall(b.m, *q, -4, 12.5, 1.6, [(2.6, 3.4, 8.6, 10.2, "b"), (5.6, 6.4, 8.6, 10.2, "b")], A0) for q in (((x0, -14), (x1, -14)), ((x1, -14), (x1, -5)), ((x1, -5), (x0, -5)), ((x0, -5), (x0, -14)))]; mould(b.m, rect(x0, x1, -14, -5), entab_profile(11.8, .9, .5), A0); hip(b.r, x0, x1, -14, -5, 12.6, 2.2, .6, "1"); wall(b.m, *(((sg * 8.5, -5), (sg * 8.5, 6)) if sg < 0 else ((sg * 8.5, 6), (sg * 8.5, -5))), -4, 7.5, 1.4, [], A0)
    b.put(840, -503, LV["MagnesischesTor"], math.radians(75)); T.GATE_M = (840, -503)
    b = Bld("Koressostor"); tor(b, 13, 3.4, 7.6, [(4.4, 8.6, 5.4)], 0, 1.6, "tt", A0, letters=False)
    for sg in (-1, 1): x0, x1 = sorted((sg * 6.5, sg * 14)); [wall(b.m, *q, -4, 11.5, 1.4, [(2.2, 2.9, 7.8, 9.2, "b"), (4.6, 5.3, 7.8, 9.2, "b")], A0) for q in (((x0, -4), (x1, -4)), ((x1, -4), (x1, 3.5)), ((x1, 3.5), (x0, 3.5)), ((x0, 3.5), (x0, -4)))]; hip(b.r, x0, x1, -4, 3.5, 11.5, 2.0, .6, "1")
    b.put(338, 1002, 12.5, math.radians(-7) + pi)
    b = Bld("Hafentor"); tor(b, 18, 4.2, 9.6, [(1.7, 4.9, 5.6), (6.6, 11.4, 7.8), (13.1, 16.3, 5.6)], 0, 2.6, "cb"); [marmor(b, x, 0, 12.2, 0, 1.2) for x in (-6.5, 0, 6.5)]; b.put(*W(-596, 0, (108.8, 270)), 3.1, G - g90)
def hafen():
    b = Bld("Hafen"); H = np.array(T.HARBOUR); sel = [(-564, 332), (-553.4, 360.6), (-567.3, 394.9), (-542.4, 472.2), (-523.4, 510.8), (-482.5, 524.6), (-488.3, 577.9), (-508.8, 612.9)]; P = T.dens(sel, 6.0); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nr = np.stack([-t[:, 1], t[:, 0]], 1)
    b.m.grid([[(p[0] + n[0] * o, p[1] + n[1] * o, z) for o, z in ((-26, 2.95), (0, 2.95), (.25, 2.95), (.25, 2.6), (0, 2.6), (0, -4))] for p, n in zip(P, nr)], SL)
    for i in range(2, len(P), 3): p = P[i] - nr[i] * 1.0; b.m.lathe((*p, 2.95), [(.3, 0), (.24, .7), (.34, .8), (.34, .95), (.02, 1.0)], ST1, 8)
    for i in range(4, len(P) - 2, 5):
        p, d, n = P[i], t[i], nr[i]
        for j in range(5): q = p - n * (3.5 + (j % 2) * 1.0) + d * (j * .9 - 2); b.m.lathe((*q, 2.95), [(.05, 0), (.24, .35), (.22, .75), (.09, .95), (.11, 1.05)], BR1, 7)
        q = p - n * 5.5 + d * 3; s = Mesh(); [s.box(x, x + .9, y, y + .8, 0, .8, "E_wood_1") for x, y in ((0, 0), (1.1, .2), (.3, 1.0))]; s.box(.4, 1.2, .3, 1.0, .8, 1.5, "E_wood_1"); b.m.place(s, *q, 2.95, .4 * i)
    b.put(0, 0, 0)
    for k, (x, y) in enumerate(((-14, 14), (14, 14))):
        o = Bld("Horreum_%d" % k); hall(o, -9.5, 9.5, -13, 13, 0, 7.2, A0, {"s": [(7.5, 11.5, .05, 4.6, "a")], "n": [(7.5, 11.5, .05, 4.6, "a")], "e": bays(26, 5, 1.2, 4.6, 5.8, "b"), "w": bays(26, 5, 1.2, 4.6, 5.8, "b")}, "y", 4.0, .9, "1", ST1, "E_slab_1"); [o.m.lathe((sx * 6, -10 + j * 1.1, .03), [(.05, 0), (.24, .35), (.22, .75), (.09, .95), (.11, 1.05)], BR1, 6) for sx in (-1, 1) for j in range(18)]; o.put(*W(x * .85, y - 12, C_("Horrea")), LV["Horrea"], G)
def schiff(seed=0):
    """merchant ship, 22 m: planked hull, mast with square sail, steering oars"""
    m = Mesh(); L = 11.0; X = np.linspace(-1, 1, 15); w = lambda t: 3.1 * (1 - abs(t) ** 2.6) ** .7 + .05; sh = lambda t: 1.9 + 1.9 * abs(t) ** 2.4 + (.9 * max(0, t) ** 3); kl = lambda t: -1.4 + 2.6 * abs(t) ** 4
    sec = lambda t: [(s * w(t) * q, kl(t) + (sh(t) - kl(t)) * z) for s, q, z in ((-1, 1.0, 1), (-1, .98, .72), (-1, .84, .42), (-1, .5, .14), (1, 0, 0), (1, .5, .14), (1, .84, .42), (1, .98, .72), (1, 1.0, 1))]
    m.grid([[(t * L, y, z) for y, z in sec(t)] for t in X], "E_wood_0", True); m.grid([[(t * L, y * .96, sh(t) - .55 if abs(t) < .8 else sh(t) - .4) for y in (-w(t), 0, w(t))] for t in X], "E_wood_1")
    for s in (-1, 1): m.grid([[(t * L, s * (w(t) + o), sh(t) + z) for o, z in ((-.1, .06), (.14, .06), (.14, -.18), (0, -.18))] for t in X], "E_cloth_1" if seed else "E_wood_1"); m.beam((L * .8, s * 2.1, 3.4), (L * .98, s * 2.4, -1.2), .28, .1, "E_wood_1")
    m.lathe((-.6, 0, .8), [(.17, 0), (.1, 13.2), (.02, 13.4)], "E_wood_1", 7); m.beam((-.6, -5.2, 11.4), (-.6, 5.2, 11.4), .18, .18, "E_wood_1")
    if seed: m.grid([[(-.75 - 1.0 * math.sin(pi * v) * math.cos(pi * u / 2.4), 5.0 * u, 11.2 - 6.6 * v) for v in np.linspace(0, 1, 7)] for u in np.linspace(-1, 1, 9)], "E_cloth_0", True)
    else: m.lathe((0, 0, 0), [(.01, 0)] * 2, "E_cloth_0", 3) if False else m.grid([[(-.6 + .32 * math.cos(a), y, 11.0 + .3 * math.sin(a)) for a in np.linspace(0, 2 * pi, 7)] for y in np.linspace(-4.9, 4.9, 9)], "E_cloth_0", True)
    m.box(L * .45, L * .75, -1.5, 1.5, 1.4, 3.4, "E_wood_0"); m.quad((L * .43, -1.7, 3.4), (L * .77, -1.7, 3.4), (L * .77, 1.7, 3.4), (L * .43, 1.7, 3.4), "E_wood_1"); return m
