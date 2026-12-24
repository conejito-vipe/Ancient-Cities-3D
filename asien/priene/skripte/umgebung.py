"""Priene: natural ground, distant landscape, water, plants, people, furniture of the excavated houses."""
import math
import numpy as np
from shapely.geometry import Point, Polygon, box as sbox
from kern import *
from gelaende import natur, ebene, cop, rausch, Zu, DU, WASSER, GX, GW, SY, SW
from scipy.ndimage import map_coordinates


def gras_farbe(x, y, z, stadt=None):
    """vertex colours by height, slope and use (sRGB, then linear)"""
    e = 6.
    zx, zy = natur(x + e, y, False), natur(x, y + e, False); s = np.hypot(zx - z, zy - z) / e
    n1, n2 = rausch(x, y, 9.), rausch(x, y, 24., 1)
    trocken, gruen, erde, felsc = np.array((.66, .60, .40)), np.array((.42, .47, .27)), np.array((.60, .52, .39)), np.array((.66, .64, .60))
    g = np.clip(.42 + .22 * n2 + .1 * n1, 0, 1)[..., None]; c = trocken * (1 - g) + gruen * g
    t = np.clip(.18 + .3 * n1 - .1 * n2, 0, .7)[..., None]; c = c * (1 - t) + erde * t
    f = np.clip((s - .42) / .3 + .12 * n1, 0, 1)[..., None]; c = c * (1 - f) + felsc * f
    p = np.clip((9 - z) / 4, 0, 1)[..., None]                                 # plain: fields and reeds
    feld = np.where((np.floor((x + .3 * y) / 74) + np.floor((y - .3 * x) / 52)) % 3 == 0, 1, 0)[..., None]
    c2 = np.where(feld == 1, np.array((.68, .60, .36)), np.array((.45, .50, .28))) * (1 + .06 * n1[..., None]); c = c * (1 - p) + c2 * p
    u = np.clip((1.9 - z) / 1.2, 0, 1)[..., None]; c = c * (1 - u) + np.array((.40, .41, .27)) * u
    return lin(np.clip(c, .05, 1)), s


def gitter(S, name, xs, ys, hoehe, mat, felsmat, loch=None, spalten=None, schuerze=None):
    X, Y = np.meshgrid(xs, ys); Z = hoehe(X.ravel(), Y.ravel()).reshape(X.shape)
    C, _ = gras_farbe(X, Y, Z)
    gy, gx = np.gradient(Z, ys, xs); N = np.stack([-gx, -gy, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    ny, nx = X.shape; idx = np.arange(nx * ny).reshape(ny, nx); V = np.stack([X, Y, Z], -1).reshape(-1, 3); N = N.reshape(-1, 3); C = C.reshape(-1, 3)
    a, b, c, d = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel(); m = np.ones(len(a), bool)
    mx, my = (X[:-1, :-1] + X[1:, 1:]).ravel() / 2, (Y[:-1, :-1] + Y[1:, 1:]).ravel() / 2
    if loch: m = ~((mx > loch[0]) & (mx < loch[1]) & (my > loch[2]) & (my < loch[3]))
    steil = np.maximum.reduce([Z.ravel()[q] for q in (a, b, c, d)]) - np.minimum.reduce([Z.ravel()[q] for q in (a, b, c, d)]) > .95 * (xs[1] - xs[0])
    kac = np.abs(Z.ravel()[a] - Z.ravel()[c]) <= np.abs(Z.ravel()[b] - Z.ravel()[d])
    k = spalten or 1; grp = (np.clip(((mx - xs[0]) / (xs[-1] - xs[0]) * k).astype(int), 0, k - 1)) + k * np.clip(((my - ys[0]) / (ys[-1] - ys[0]) * k).astype(int), 0, k - 1)
    for g in range(k * k):
        n = Netz()
        for fl, ma in ((False, mat), (True, felsmat)):
            q = m & (grp == g) & (steil == fl)
            if not q.any(): continue
            A = np.concatenate([np.stack([a, b, c], 1)[q & kac], np.stack([a, c, d], 1)[q & kac], np.stack([a, b, d], 1)[q & ~kac], np.stack([b, c, d], 1)[q & ~kac]])
            u, inv = np.unique(A, return_inverse=True); s = MAT[ma][1]; v = V[u]
            if fl:                                                                   # rock: project along the main direction so that cliffs are not stretched
                nn = N[u]; w = np.abs(nn[:, 0]) > np.abs(nn[:, 1]); U = np.stack([np.where(w, v[:, 1], v[:, 0]), v[:, 2] + .35 * np.where(w, v[:, 0], v[:, 1])], 1) / s
            else: U = v[:, :2] / s
            n.roh(ma, v, N[u], U, C[u] * (1.12 if fl else 1), inv.reshape(-1, 3))
        if not n.leer(): S.teil(f"{name}_{g:02d}", n)
    return V, m


def umgebung(S, B, nat, rng, saeulen, raeume, gaerten, TH, ST, H, A, mauer):
    MAT.setdefault("Gelaende", ("erde.jpg", 9.0, 1.0, 0, (.70, .68, .62), "")); MAT.setdefault("GelaendeFels", ("fels.jpg", 11.0, .97, 1.0, (.66, .645, .61), "")); MAT.setdefault("Umland", ("erde.jpg", 60.0, 1.0, 0, (.70, .69, .64), ""))
    hz = lambda x, y: B.gel(x, y)
    fein = (-495., 345., -345., 600.)
    gitter(S, "Gelaende_Stadt", np.arange(fein[0], fein[1] + 1, 5.), np.arange(fein[2], fein[3] + 1, 5.), hz, "Gelaende", "GelaendeFels", None, 5)
    gitter(S, "Gelaende_Umgebung", np.arange(-1500, 1501, 15.), np.arange(-1500, 1501, 15.), hz, "Gelaende", "GelaendeFels", fein, 3)
    def fern(x, y):                                                                  # 200 m grid outside, meets the 15 m grid
        z = map_coordinates(Zu, [(y + 13000) / DU, (x + 13000) / DU], order=1, mode="nearest"); z = ebene(x, y, z)
        r = np.maximum(np.abs(x), np.abs(y)); k = np.clip((r - 1500) / 500, 0, 1); q = np.clip(x, -1500, 1500), np.clip(y, -1500, 1500)
        far = np.where((x < -5200) & (z < 6), z - 5, z)                                # open bay in the west
        return far * k + (1 - k) * (nat(q[0], q[1], False) - .0)
    ax = np.unique(np.concatenate([np.arange(-13000, -3000, 250.), np.arange(-3000, 3001, 100.), np.arange(3250, 13001, 250.)]))
    gitter(S, "Umland", ax, ax, fern, "Umland", "Umland", (-1500, 1500, -1500, 1500), None)
    w = Netz(); k = np.linspace(-13000, 13000, 9)
    for x0, x1 in zip(k, k[1:]):
        for y0, y1 in zip(k, k[1:]):
            if y0 < 5000: w.flaeche([(x0, y0, WASSER), (x1, y0, WASSER), (x1, y1, WASSER), (x0, y1, WASSER)], "Wasser", uv=np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]) / 14.)
    S.teil("Wasser", w)

    # ---- columns of the excavated houses
    for x, y, z, h in saeulen:
        key = f"Saeule_Haus_{h:.1f}"
        if key not in S.meshes: S.vorlage(key, A.dorisch(round(h, 1), .5, .42, seg=10))
        S.setze("Saeule_Haus", key, x, y, z, 0, 1)

    # ---- furniture
    M_ = dict(kline=A.kline(), kline2=A.kline("blau"), tisch=A.tisch(), truhe=A.truhe(), webstuhl=A.webstuhl(), leuchter=A.leuchter(), kohlenbecken=A.kohlenbecken(), ladentisch=A.ladentisch(), regal=A.regal(), muehle=A.muehle(), pithos=A.pithos(), amphoren=A.amphoren(), altar=A.altar(), bank=A.bank(), korb=A.korbnetz(), brunnen=A.brunnen(), karren=A.karren(), laube=A.weinlaube())
    for k_, m in M_.items(): S.vorlage("Moebel_" + k_, m)
    mb = lambda k_, x, y, z, r=0, s=1.: S.setze("Moebel_" + k_, "Moebel_" + k_, x, y, z, r, s)
    from shapely.ops import unary_union
    from shapely.prepared import prep
    L = H.LOG; Wg = unary_union([w for w, z in L["wand"]]); W = prep(Wg.buffer(.1)); teppich = Netz()
    E = H.Einrichter(Wg, L["tuer"], [(c[0], c[1]) for c in L["saeule"]])
    for g, z_, *_ in L["moebel"]: E.belegt.append(g); E.mitte.append(g.bounds[:2])          # stairs already placed
    fehlt = 0
    for i, (x, y, lx, ly, art) in enumerate(raeume):
        z = B.hoehe(x, y); r = (x - lx / 2, x + lx / 2, y - ly / 2, y + ly / 2); fl = lx * ly
        def an(k_, wo="wand", bei=None):
            nonlocal fehlt
            p = E.stelle(M_[k_], r, wo, rng, bei)
            if p is None: fehlt += 1; return None
            q = [B.hoehe(*c) for c in E.belegt[-1].exterior.coords]                  # never across a change of level
            if max(q) - min(q) > .05 or abs(q[0] - z) > .05: E.belegt.pop(); E.mitte.pop(); return None
            mb(k_, p[0], p[1], z + .01, p[2]); return p
        if art == "Laden": an("ladentisch", "mitte"); an("regal", "n"); an("amphoren", "ecke"); continue
        if art.startswith("Hof"): an("altar", "mitte"); an("bank"); an("pithos", "ecke"); an("pithos", "ecke"); continue
        if art.startswith("Prostas"): an("kohlenbecken", "mitte"); an("bank"); an("altar", "ecke"); continue
        if art.startswith("Oecus") or fl > 17:
            k = an("kline", "n")
            if k: a_ = math.radians(k[2]); an("tisch", "mitte", None) if fl < 14 else None
            an("kline2")
            if fl > 24: an("kline")
            an("tisch", "mitte"); an("leuchter", "ecke"); an("kohlenbecken", "ecke")
            if abs(lx) > 3 and abs(ly) > 3 and not W.intersects(sbox(x - lx * .3, y - ly * .3, x + lx * .3, y + ly * .3)): teppich.quader(x - lx * .3, x + lx * .3, y - ly * .3, y + ly * .3, z - .05, z + .012, "Kiesel", (.9, .88, .84))
        elif fl > 9: an(("webstuhl", "kline", "truhe", "tisch")[i % 4], "n"); an("truhe" if i % 3 else "amphoren", "ecke")
        elif fl > 3: an(("amphoren", "pithos", "muehle", "truhe")[i % 4], "ecke"); an("pithos", "ecke") if i % 2 else None
    print("Möbel ohne passenden Platz weggelassen:", fehlt)
    from shapely.strtree import STRtree
    mt = STRtree(E.belegt)
    def frei(x, y, r): p = Point(x, y).buffer(r); return not W.intersects(p) and not any(E.belegt[j].intersects(p) for j in mt.query(p))
    S.teil("Moebel_Mosaike", teppich)
    TF = [H.tuerfeld(d, .92) for d in L["tuer"]]
    from shapely.strtree import STRtree as _ST
    TT = _ST(TF)
    def stelle_frei(k_, x, y, r):                                               # nearest place that blocks no door
        f_ = H.fuss(M_[k_])
        for t in sorted(np.arange(-14, 14.1, .5), key=abs):
            for q in (0, .3, -.3, .7, -.7):
                p = (x + t, y + q); g = H.lage(f_, *p, r, 1)
                if not W.intersects(g) and not any(TF[j].intersects(g) for j in TT.query(g)) and B.belegt(*p): return mb(k_, *p, B.hoehe(*p) + (.02 if k_ == "karren" else 0), r)
        print("kein Platz:", k_, x, y)
    for x, y, r in ((-124.2, -99.7, 180), (-187.4, -154.6, 180), (-223.8, 4.0, 180), (-100, -108.6, 0), (57.4, -96.6, 180), (32.5, 6.5, 0), (-60.5, -46.5, 0), (100.6, -99.8, 180), (180.8, -46, 90)): stelle_frei("brunnen", x, y, r)
    for x, y, r in ((-200, -103, 80), (-90, -105.5, 95), (120, -102.4, 85), (-160, -157.3, 95), (-66, -160.5, 10), (229.5, 17, 40)): stelle_frei("karren", x, y, r)
    for x, y in ((-212.6, 3.35), (-206.9, 3.35)): mb("altar", x, y, B.hoehe(x, y), 0, .85)
    for x0, y0, x1, y1, z in gaerten: mb("laube", (x0 + x1) / 2 + rng.uniform(-4, 4), y0 + 5, z, 90 * int(rng.integers(0, 2)))

    # ---- people
    P = [A.person("weiss", "rot"), A.person("creme", "hellblau", True), A.person("gelb"), A.person("weiss", "weiss"), A.person("rot", "creme", True, 1.6, arm=2, korb=True), A.person("hellblau", None, False, 1.72, arm=3, korb=True), A.person("creme", "purpur", stab=True), A.person("weiss", None, True, 1.2), A.person("gruen", "creme", True, 1.62, arm=1), A.person("creme", None, False, 1.25, arm=1)]
    for i, p in enumerate(P): S.vorlage(f"Person_{i}", p)
    sitz = [A.person("weiss", "rot", sitzend=True), A.person("hellblau", None, True, sitzend=True), A.person("creme", None, sitzend=True)]
    for i, p in enumerate(sitz): S.vorlage(f"Person_sitzend_{i}", p)
    da = [n_[2][:2] for n_ in S.nodes if n_[0] == "Statue" and n_[2]]
    def leute(x, y, k, r, z=None, arten=None):
        for _ in range(k):
            for _ in range(8):
                px, py = x + rng.normal(0, r), y + rng.normal(0, r)
                if B.belegt(px, py) and frei(px, py, .3) and all(math.dist((px, py), q) > .65 for q in da): da.append((px, py)); break
            else: continue
            i = int(rng.choice(arten if arten else 10)); S.setze("Person", f"Person_{i}", px, py, (B.hoehe(px, py) if z is None else z(py) if callable(z) else z) + .02, rng.uniform(0, 360))
    for x, y, k_, r in ((-23, -104, 12, 13), (-40, -138, 8, 7), (-8, -140, 7, 6), (-91, -115, 8, 7), (-250, -104, 6, 10), (-205, -104, 6, 9), (-160, -104, 5, 8), (-285, -104, 4, 8), (118, -104, 4, 8), (190, -104, 3, 8), (-23, -46, 4, 5), (-200, .6, 5, 14), (-320, 1, 3, 8), (90, .6, 4, 10), (-150, -158, 4, 10), (20, -160, 5, 14), (100, -52, 3, 8), (-78, -44, 4, 3.5), (-85, -30, 3, 5), (231, 24, 4, 2), (-25, -210, 3, 9)): leute(x, y, k_, r)
    for x, y, k_ in ((-30, -94, 6), (20, -93, 5), (-50, -85, 3), (0, -85.5, 4), (30, -86, 3)): leute(x, y, k_, 2.2, lambda q: 82.43 if q > -89.95 else 81.49 if q > -95.6 else 80.06 + .235 * max(0, math.ceil((q + 98.4) / .465)))
    for x in (-64, 17): leute(x, -128, 4, 1.6, 79.99)
    leute(2, 8, 3, 2.5, 91.41); leute(38, -118.6 + 23, 2, 1, None); leute(-32, -300, 9, 7, 36.38, [2, 5, 9]); leute(120, -26, 3, 5, 87.02)
    ox, oy, zt, w0, w1, reihen, ra = TH
    for _ in range(46):                                                               # spectators
        i = int(rng.integers(0, 30)); q = reihen[i]
        if q is None: continue
        a = rng.uniform(w0 + .1, w1 - .1); r = q[0] + .28
        if abs(r * math.cos(a)) > 27.6: continue
        S.setze("Person", f"Person_sitzend_{int(rng.integers(0, 3))}", ox + r * math.cos(a), oy + r * math.sin(a), zt + q[1] - .42 * 0 - .42, math.degrees(a) - 90 + 0)
    sx, sy, rot, zz = ST; c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i, (u, v) in enumerate(((70, -22), (76, -25), (79, -20), (83, -27.5), (90, -30))): S.setze("Person", "Person_2", sx + c * u - s * v, sy + s * u + c * v, zz + .02, rot + 90)
    for _ in range(22): u, k_ = rng.uniform(64, 120), int(rng.integers(0, 9)); v = -14 + k_ * .66 + .3; S.setze("Person", f"Person_sitzend_{int(rng.integers(0, 3))}", sx + c * u - s * v, sy + s * u + c * v, zz + 1.1 + k_ * .37 - .42, rot)

    # ---- plants
    arten = dict(platane=2, olive=3, feige=2, pappel=2, mandel=2, zypresse=1, weide=2)
    for a, k_ in arten.items():
        for i in range(k_): S.vorlage(f"Baum_{a}_{i}", A.baum(a, i * 7 + 3))
    for i in range(3): S.vorlage(f"Busch_{i}", A.busch(i + 20)); S.vorlage(f"Busch_Gras_{i}", A.halme(i + 30, (0, 1), .6)); S.vorlage(f"Busch_Schilf_{i}", A.halme(i + 40, (1, 1), 2.6, 5, 1.2)); S.vorlage(f"Busch_Blume_{i}", A.halme(i + 50, (3, 1), .7))
    krone = dict(platane=4.6, olive=2.3, feige=2.3, pappel=1.6, mandel=2.1, zypresse=1.0, weide=3.0); WT = STRtree([w for w, z in L["wand"]])
    def pfl(a, x, y, s=1., tief=.05):
        r_ = krone[a.split("_")[1]] * s * .75 if a.startswith("Baum_") else .3
        p_ = Point(x, y).buffer(r_)
        if any(WT.geometries[j].intersects(p_) for j in WT.query(p_)): return          # crown or trunk would stand in a house
        S.setze(a, a, x, y, float(B.gel(np.array([x]), np.array([y]))[0]) - tief if not B.belegt(x, y) else B.hoehe(x, y) - tief, rng.uniform(0, 360), s)
    bm = lambda a: f"Baum_{a}_{int(rng.integers(0, arten[a]))}"
    stadt = Polygon(list(mauer.coords)); nah = mauer.buffer(5)
    for x0, y0, x1, y1, z in gaerten:
        for _ in range(4): pfl(bm(str(rng.choice(["olive", "feige", "mandel", "olive"]))), rng.uniform(x0 + 3, x1 - 3), rng.uniform(y0 + 3, y1 - 3), rng.uniform(.7, 1.05))
        for _ in range(8): pfl(f"Busch_{'Gras_' if rng.random() < .6 else ''}{int(rng.integers(0, 3))}", rng.uniform(x0 + 1, x1 - 1), rng.uniform(y0 + 1, y1 - 1), rng.uniform(.6, 1))
    for x, y, a in ((-96, -27, "olive"), (-75, -8, "zypresse"), (-140, -26, "olive"), (39, 40, "platane"), (-117, 114, "platane"), (-128, 126, "zypresse"), (126, -8, "olive"), (50, -140, "zypresse"), (-305, -128, "feige"), (232, 14, "platane"), (-341, -95, "platane"), (302, -170, "platane"), (308, -178, "weide")): pfl(bm(a), x, y)
    def streu(n, box, wahl, bed, gr):
        k_ = 0; v = 0
        while k_ < n and v < n * 30:
            v += 1; x, y = rng.uniform(box[0], box[1]), rng.uniform(box[2], box[3])
            if B.belegt(x, y) or nah.contains(Point(x, y)): continue
            z = float(B.gel(np.array([x]), np.array([y]))[0]); s_ = max(abs(float((cop(x + 8, y) - cop(x - 8, y))[0])), abs(float((cop(x, y + 8) - cop(x, y - 8))[0]))) / 16
            if bed(x, y, z, s_): pfl(wahl(), x, y, rng.uniform(*gr)); k_ += 1
    B3 = lambda p: f"{p}{int(rng.integers(0, 3))}"
    streu(260, (-480, 340, -340, 330), lambda: bm(str(rng.choice(["olive", "mandel", "feige", "olive"]))), lambda x, y, z, s: s < .55 and z > 8, (.6, 1.05))
    streu(900, (-480, 340, -340, 420), lambda: B3("Busch_"), lambda x, y, z, s: z > 7 and s < 1.0, (.6, 1.5))
    streu(1700, (-460, 330, -330, 260), lambda: B3("Busch_Gras_") if rng.random() < .8 else B3("Busch_Blume_"), lambda x, y, z, s: z > 5 and s < .9, (.7, 1.5))
    streu(200, (-450, 0, 350, 600), lambda: B3("Busch_"), lambda x, y, z, s: s < .8, (.7, 1.5))
    streu(170, (-1000, 900, -950, -250), lambda: bm(str(rng.choice(["pappel", "weide", "platane", "olive"]))), lambda x, y, z, s: 1.0 < z < 14, (.7, 1.15))
    streu(420, (-1000, 700, -700, 250), lambda: B3("Busch_Schilf_"), lambda x, y, z, s: .05 < z < 1.15, (.8, 1.4))
    streu(420, (-1300, 1300, 0, 1200), lambda: bm("olive") if rng.random() < .35 else B3("Busch_"), lambda x, y, z, s: s < .8 and z > 10, (1, 2.2))
