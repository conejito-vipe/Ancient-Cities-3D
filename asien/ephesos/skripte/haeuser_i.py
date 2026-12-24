"""Ephesos stage I: peristyle houses, street colonnades with shops, stairs. Prototypes for instances, three levels of detail."""
from bauten_i import *
HW, HD, HB = 12.0, 9.5, 9.0                                      # half width, half depth, depth of the foundations
def saeule(m, x, y, z, H, r, mt=M0, n=8): m.box(x - r * 1.4, x + r * 1.4, y - r * 1.4, y + r * 1.4, z, z + .12, mt); m.lathe((x, y, z), [(r * 1.25, .12), (r * 1.2, .25), (r, .3), (r * .86, H - .32), (r * 1.25, H - .14)], mt, n); m.box(x - r * 1.35, x + r * 1.35, y - r * 1.35, y + r * 1.35, z + H - .14, z + H, mt, True)
def domus(seed, lod=0):
    """town house 24 x 19 m: shops and entrance in front, court with columns, painted rooms, upper floor over the front wing with stair"""
    r = np.random.default_rng(100 + seed); m = Mesh(); X, Y = HW, HD; wm = "E_plaster_%s" % ("w", 0, 1, 4, "w", 2)[seed % 6]; h, h2 = 4.0, 3.2; t0 = str(seed % 3); a, c = 5.8, 4.8; zt = h + h2; shop = seed % 2 == 0
    if lod == 2: m.box(-X, X, -Y, Y, -HB, h, wm); m.box(-X, X, -Y, -c, h, zt, wm)
    gable(m, -X, X, -Y, -c, zt, 1.0, "x", .45, "E_tile_" + t0, wm, raking=False)
    if lod == 2: hip(m, -X, X, -c, Y, h, 1.3, .4, t0); return m
    rl = lambda q0, q1, z0, z1, ax: None
    e = h - .75; o = 3.0                                          # lean-to roofs falling to the court
    shed(m, -X - .3, X + .3, o, Y + .3, e, h + .75, "y0", t0); shed(m, -X - .3, -4.0, -c, o + .01, e, h + .75, "x1", t0); shed(m, 4.0, X + .3, -c, o + .01, e, h + .75, "x0", t0); shed(m, -4.0, 4.0, -c, -o, e, h + .1, "y1", t0)
    F = "E_mosaic_%d" % (seed % 2); m.quad((-X, -Y, .02), (X, -Y, .02), (X, Y, .02), (-X, Y, .02), F)
    win = [(1.6, 2.6), (4.6, 5.6), (18.4, 19.4), (21.4, 22.4)]; up = [(u - .5, u + .5, h + 1.0, h + 2.4, "b") for u in (2.2, 6.2, 10.2, 13.8, 17.8, 21.8)]
    f0 = [(11.1, 12.9, .03, 2.8, "r")] + ([(1.2, 4.0, .03, 2.7, "r"), (5.4, 8.2, .03, 2.7, "r"), (15.8, 18.6, .03, 2.7, "r"), (20.0, 22.8, .03, 2.7, "r")] if shop else [(p, q, 2.2, 3.1, "b") for p, q in win]); bl = lambda L, n: [(p, q, h - 1.3, h - .6, "b") for p, q, *_ in bays(L, n, .8, 0, 0, "b", 1.0)]
    if lod == 1: f0 = [(p, q, z0, z1, "b") for p, q, z0, z1, _ in f0]
    dado = "E_plaster_r" if seed % 3 == 0 else "E_plaster_2" if seed % 3 == 1 else wm
    wall(m, (-X, -Y), (X, -Y), 0, h, .45, f0, dado, back=not lod); wall(m, (-X, -Y), (X, -Y), h, zt, .4, up, wm, frame=ST1 if not lod else None, back=False)
    for p, q in (((X, -Y), (X, -c)), ((-X, -c), (-X, -Y))): wall(m, p, q, h, zt, .4, [(1.8, 2.8, h + 1.0, h + 2.4, "b")], wm, back=False)
    wall(m, (X, -c), (-X, -c), h, zt, .4, [(L_ - .5, L_ + .5, h + 1.0, h + 2.2, "b") for L_ in (3, 9.5, 14.5, 21)], wm, back=False)
    for p, q, n in (((X, -Y), (X, Y), 4), ((-X, Y), (-X, -Y), 4), ((X, Y), (-X, Y), 5)): L = math.hypot(q[0] - p[0], q[1] - p[1]); wall(m, p, q, 0, h + (.75 if n == 5 else 0), .45, [], wm, back=not lod)
    mould(m, rect(-X, X, -Y, Y), [(.12, -HB), (.12, -.05), (.04, 0), (0, 0)], A0); mould(m, [(-X, -Y), (X, -Y)], [(0, h - .1), (.14, h), (.14, h + .14), (0, h + .18)], ST1, False); mould(m, [(-X, -Y), (X, -Y)], [(0, zt - .3), (.12, zt - .2), (.35, zt - .05)], ST1, False)
    if lod: return m
    P = ("E_plaster_r", "E_plaster_y", "E_plaster_w", "E_plaster_3")
    for i, (p, q, o_) in enumerate((((-a, -c), (-a, c), [(1.2, 2.6), (6.6, 8.0)]), ((a, c), (a, -c), [(1.6, 3.0), (7.0, 8.4)]), ((-a, c), (a, c), [(4.0, 7.6)]), ((a, -c), (-a, -c), [(4.9, 6.7)]))):           # rooms open to the court (outer face = court side)
        L = math.hypot(q[0] - p[0], q[1] - p[1]); wall(m, p, q, .02, h - .3, .3, [(u0, u1, .03, 2.7, "r") for u0, u1 in o_], P[(seed + i) % 4], frame=M0); mould(m, [p, q], [(.02, .03), (.02, .5), (0, .5)], "E_marble_4", False) if False else None
    for sg in (-1, 1): m.box(*sorted((sg * a, sg * (X - .45))), -.35, -.05, .02, h + .1, P[(seed + 2) % 4]); m.box(*sorted((sg * a, sg * (X - .45))), c - .15, c + .15, .02, h + .1, P[(seed + 1) % 4]); m.box(*sorted((sg * 1.1, sg * 1.4)), -Y + .45, -c - .3, .02, h - .1, P[seed % 4]); m.box(*sorted((sg * 6.75, sg * 7.05)), -Y + .45, -c - .3, .02, h - .1, wm)
    m.quad((-X, -c, h - .02), (X, -c, h - .02), (X, -Y, h - .02), (-X, -Y, h - .02), "E_wood_0"); m.quad((-X + .4, -Y + .4, h + .02), (X - .4, -Y + .4, h + .02), (X - .4, -c - .3, h + .02), (-X + .4, -c - .3, h + .02), "E_wood_1")
    for x in (-4, 0, 4): [saeule(m, x, y, .03, e - .1, .17, M0 if seed % 2 else "E_plaster_w") for y in (-3, 3)]
    for x in (-4, 4): saeule(m, x, 0, .03, e - .1, .17, M0 if seed % 2 else "E_plaster_w")
    mould(m, rect(-4.0, 4.0, -3.0, 3.0), [(.16, e - .08), (.16, e + .12), (-.16, e + .12), (-.16, e - .08), (.16, e - .08)], "E_wood_1"); mould(m, rect(-1.5, 1.5, -1.0, 1.0), [(.25, .03), (.25, .5), (0, .5), (0, .2)], M0); m.quad((-1.5, -1, .38), (1.5, -1, .38), (1.5, 1, .38), (-1.5, 1, .38), "E_water_0")
    for i in range(15): m.box(a + .32, a + 1.22, -c + .1 - .02 + i * .27 if False else -.4 - (i + 1) * .27, -.4 - i * .27, .02 + i * .26, .02 + (i + 1) * .26, "E_wood_1", True)                                                                                 # stair to the upper floor
    kl = lambda x0, x1, y0, y1: (m.box(x0, x1, y0, y1, .32, .5, "E_wood_1", True), m.box(x0 + .05, x1 - .05, y0 + .05, y1 - .05, .5, .62, "E_cloth_%d" % (seed % 3)), [m.box(p, p + .09, q, q + .09, .02, .32, "E_wood_1") for p in (x0, x1 - .09) for q in (y0, y1 - .09)])
    kl(-X + .6, -X + 1.5, .3, 2.2); kl(-X + .6, -X + 1.5, -4.4, -2.5); kl(X - 1.5, X - .6, .6, 2.5); kl(-4.6, -2.6, Y - 1.5, Y - .6); kl(2.6, 4.6, Y - 1.5, Y - .6); m.lathe((0, 7.6, .02), [(.3, 0), (.06, .1), (.06, .6), (.5, .64), (.5, .7), (0, .7)], "E_marble_4", 12); m.box(-X + .55, -X + 1.2, 3.0, 4.2, .02, .6, "E_wood_1")
    if shop:
        for x in (-9.4, -5.2, 5.2, 9.4):
            m.box(x - .9, x + .3, -Y + 1.3, -Y + 1.85, .02, .95, "E_plaster_w"); [m.lathe((x - 1.0 + j * .5, -c - .75, .02), [(.05, 0), (.22, .3), (.2, .7), (.08, .9), (.1, 1.0)], BR1, 6) for j in range(4)]
    if seed in (1, 3, 4): [m.lathe((sx * 3.1, sy * 2.2, .03), [(.2, 0), (.28, .4), (.3, .45), (.02, .45)], BR1, 8) for sx in (-1, 1) for sy in (-1, 1)]
    return m
JW, JD, SD = 3.4, 4.6, 4.6                                       # bay width, depth of the walk, depth of the shop
def joch(kind, seed=0, lod=0):
    """one bay of a street colonnade; kind: a (harbour street, corinthian), k (Curetes street, ionic), p = plain back wall, s = with shop"""
    m = Mesh(); cor = kind[0] == "a"; H, r, eh = (5.6, .31, .85) if cor else (4.4, .25, .7); x = JW / 2; sh = kind[1] == "s"; hb = H + eh + 1.35
    m.box(-x, x, 0, JD, -4.2, 0, M0); 
    if not lod: m.box(-x, x, -.36, 0, -4.2, -.17, M0)
    m.grid([[(sx * x, .5 - o, z) for o, z in entab_profile(H, eh, eh * .42, .28, -.28)] for sx in (-1, 1)], M0); m.quad((-x, .22, H), (-x, .78, H), (x, .78, H), (x, .22, H), M0)
    shed(m, -x, x, -.25, JD + .25 + (0 if not sh else 0), H + eh, hb + .1, "y0", "0" if cor else "1", .16)
    if lod == 0: column_in(m, 0, .5, H, r, "corinth" if cor else "ionic", ("E_marble_0", "E_granite_2")[seed % 2 if cor else 0])
    elif lod == 1: m.lathe((0, .5, 0), [(r * 1.3, 0), (r * 1.3, .3), (r, .32), (r * .86, H - .6), (r * 1.35, H)], M0, 6)
    else: m.box(-r, r, .5 - r, .5 + r, 0, H, M0)
    wm = ("E_plaster_w", "E_plaster_1", "E_plaster_4", "E_plaster_3")[seed % 4] if sh else ("E_plaster_r" if not cor else A0); y = JD
    op = [(.45, 2.95, .02, 3.0, "r" if not lod else "b")] if sh and seed % 4 != 3 else [(1.0, 2.4, .02, 2.9, "b")] if sh else []
    if lod < 2 or sh: wall(m, (-x, y), (x, y), 0, hb, .4, op + ([(1.2, 2.2, 3.8, 4.9, "b")] if sh else []), wm, frame=M0 if sh and not lod else None, back=sh and not lod)
    else: m.quad((-x, y, 0), (x, y, 0), (x, y, hb), (-x, y, hb), wm)
    m.quad((x, y + .4, -4.2), (-x, y + .4, -4.2), (-x, y + .4, hb), (x, y + .4, hb), A0) if not sh else None
    if not lod: m.quad((-x, .8, .015), (x, .8, .015), (x, JD, .015), (-x, JD, .015), "E_mosaic_%d" % (seed % 2)); m.box(-x, x, JD - .05, JD, .02, 1.1, "E_marble_4") if not sh else None
    if sh:
        y1 = JD + SD; m.box(-x, x, JD, y1, -4.2, 0, A0); m.box(-x, -x + .2, JD, y1, 0, 5.2, wm) ; m.box(x - .2, x, JD, y1, 0, 5.2, wm); m.quad((x, y1, -4.2), (-x, y1, -4.2), (-x, y1, 5.4), (x, y1, 5.4), A0); shed(m, -x, x, JD + .3, y1 + .4, 5.2, 6.6, "y1", "2", .16)
        if not lod:
            m.quad((-x, y1 - .02, 0), (x, y1 - .02, 0), (x, y1 - .02, 5), (-x, y1 - .02, 5), wm); m.quad((-x, y1, 3.6), (x, y1, 3.6), (x, JD, 3.6), (-x, JD, 3.6), "E_wood_0"); m.quad((-x, JD, .02), (x, JD, .02), (x, y1, .02), (-x, y1, .02), "E_slab_1")
            if seed % 4 != 3:
                m.box(-x + .5, .45, JD + 1.2, JD + 1.75, .02, .95, ("E_marble_0", "E_wood_1", "E_plaster_2")[seed % 3]); 
                for k in range(2): m.box(-x + .3, x - .3, y1 - .45, y1 - .05, 1.3 + k * .75, 1.35 + k * .75, "E_wood_1", True); [m.lathe((-1.2 + j * .42, y1 - .25, 1.35 + k * .75), [(.05, 0), (.12, .12), (.1, .26), (.05, .32)], (BR1, "E_bronze_0", "E_cloth_1")[(seed + k) % 3], 6) for j in range(6)]
                if seed % 3 == 0: m.quad((-1.45, JD - .05, 3.35), (1.45, JD - .05, 3.35), (1.45, JD - 1.5, 2.75), (-1.45, JD - 1.5, 2.75), "E_cloth_%d" % (seed % 3))
            else: m.box(-.65, .65, JD - .06, JD + .02, .05, 2.8, "E_wood_0")
    return m
def column_in(m, x, y, H, r, order, shaft): m.place(skal(column(order, M0, shaft), r / .5, H / 10), x, y, 0)
def skal(o, sxy, sz):
    n = Mesh(); 
    for v, q, mt, sm in zip(o.v, o.q, o.m, o.sm): w = v * [sxy, sxy, sz]; n.v.append(w); n.q.append(q); n.m.append(mt); n.sm.append(sm); n.h.append(None); n.n += len(w)
    return n
STUFEN = [.4, .8, 1.2, 1.7, 2.3, 3.0]
def stufen(h):
    """stair in front of a house door, top at z = 0, falling towards -y"""
    m = Mesh(); n = max(1, round(h / .2))
    for i in range(n): m.box(-1.3, 1.3, -.9 - (i + 1) * .3, 0 if i == 0 else -.9 - i * .3 + .02, -h - .8, -h * i / n - .02, ST1)
    return m
