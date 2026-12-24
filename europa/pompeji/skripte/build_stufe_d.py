#!/usr/bin/env python3
"""Pompeii about AD 60, undamaged: builds modell/pompeji_stufe_d.glb and viewer/model.b64.txt.
Needs numpy, scipy, shapely, mapbox_earcut. Run: python3 build_stufe_d.py [--quick]"""
import base64, gzip, math, os, pickle, random, sys, time
import numpy as np
import shapely
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
import grundriss as G, haeuser as H, bauten as B
from kit import Kit, Frame, polys
t0 = time.time(); log = lambda *a: print(f"{time.time() - t0:6.0f}s", *a, flush=True)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "modell", "pompeji_stufe_d.glb"); K = Kit(); B.ebenen(); B.formen(K)
bl = [H.Block(b) for b in G.BLOCKS]; log(len(bl), "blocks,", sum(len(b.rooms) for b in bl), "rooms")
for b in bl: H.build(K, b)
log("houses")
if "--stat" in sys.argv:
    from collections import Counter
    c = Counter()
    for k, g in K.g.items(): c[k[0], k[1]] += sum(len(t) for t in g[3])
    print(sum(c.values()), c.most_common(45)); sys.exit()
for f in (B.forum, B.basilika, B.apollo, B.venus, B.fortuna, B.macellum, B.stabianer, B.theater, B.quadriporticus, B.triangular, B.tempelviertel, B.amphitheater, B.palaestra, B.stadtmauer, B.tore, B.vorstadtthermen, B.graeber): f(K); log(f.__name__)

# ---------- streets: carriageway in lava slabs, raised sidewalks with kerbs
blocks = unary_union([b.g for b in bl if b.id[0] != "V" or "." in b.id]).buffer(0); core = blocks.union(G.HANDALL)
S = core.buffer(5.6, join_style="mitre").buffer(-5.6, join_style="mitre").union(unary_union([w.buffer(2.6) for w in G.WEGE]).intersection(G.RING.buffer(-3))).difference(core.buffer(-.02)).intersection(G.RING.buffer(-1.5))
S = S.difference(G.HAND["T04"]).difference(G.HAND["A01"].buffer(-3))
wide = S.buffer(-2.3, quad_segs=2).buffer(2.4, quad_segs=2).intersection(S); narrow = S.difference(wide)
walkway = wide.intersection(blocks.buffer(1.45, join_style="mitre")).union(narrow.intersection(blocks.buffer(.55, join_style="mitre"))).buffer(-.05, quad_segs=1).buffer(.05, quad_segs=1); road = S.difference(walkway)
roadp = [p for p in polys(road.simplify(.08)) if p.area > 1]; walkp = [p for p in polys(walkway.simplify(.08)) if p.area > .5]
for p in roadp: K.drape("Strasse_Lava", "lava", p, B.gz(.03), "#a3a09a", 9)
for p in walkp: K.drape("Gehweg", "erde", p, B.gz(.25), "#b7a88c", 9)
RD = road.buffer(.3)
for p in walkp:                                      # kerb stones towards the carriageway
    for r in [p.exterior] + list(p.interiors):
        for q in H.polys_l(r.intersection(RD)):
            if q.length > .6: K.prism("Bordstein", "lava", q.buffer(.13, cap_style="flat", join_style="mitre"), B.gz(-.1), B.gz(.28), "#8d8a85")
log("streets")
# stepping stones: at the block corners across carriageways (318 are recorded; exact positions simplified)
n = 0; seen = []; clip = lambda o, l: shapely.clip_by_rect(road, o[0] - l, o[1] - l, o[0] + l, o[1] + l); WB = walkway.buffer(.4); shapely.prepare(WB); shapely.prepare(road)
for b in bl:
    if b.id[0] == "V" and "." not in b.id: continue
    c = list(b.g.simplify(2.5).exterior.coords)[:-1]
    for i in range(len(c)):
        p, a, q = np.array(c[i - 1]), np.array(c[i]), np.array(c[(i + 1) % len(c)])
        for d, side in ((a - p, q - a), (a - q, p - a)):
            l = np.linalg.norm(d); ls = np.linalg.norm(side)
            if l < 14 or ls < 14: continue
            d = d / l; s = side / ls; o = a + s * 1.6
            
            if any(math.dist(o, z.coords[0]) < 6 for z in seen): continue
            ray = LineString([o, o + d * 9.5]).intersection(clip(o, 12)); ray = max(H.polys_l(ray), key=lambda r: r.length, default=None)
            if ray is None or not 1.8 < ray.length < 5.6 or not WB.contains(Point(ray.coords[-1])): continue
            m = ray.interpolate(.5, normalized=True)
            if any(m.distance(z) < 7 for z in seen): continue
            seen.append(m); k = 1 if ray.length < 2.6 else 2 if ray.length < 3.8 else 3; rot = math.atan2(d[1], d[0]) + math.pi / 2
            for j in range(k): z = ray.interpolate((j + .5) / k, normalized=True) if k > 1 else m; K.put("trittstein", z.x, z.y, G.g1(z.x, z.y) + .03, rot + math.pi / 2); n += 1
log(n, "stepping stones")
# fountains and water towers
for r in G.rows("brunnen_wassertuerme.csv"):
    x, y = float(r["x_m"]), float(r["y_m"]); F = Frame(x, y, float(r["azimut_grad"] or 57)); z = G.g1(x, y) + .1
    if r["art"].startswith("Stra"):
        a, b = .85, .7; K.prism("Brunnen", "lava", F.rect(-a, a, -b, b).difference(F.rect(-a + .22, a - .22, -b + .22, b - .22)), z - .2, z + .72, "#a5a19a"); K.flat("Wasser_Brunnen", "wasser", F.rect(-a + .2, a - .2, -b + .2, b - .2), z + .6, "#2f6a70")
        K.prism("Brunnen", "lava", F.rect(-.25, .25, b, b + .25), z - .2, z + 1.35, "#99958e"); K.prism("Brunnen", "metall", F.rect(-.03, .03, b - .16, b), z + 1.02, z + 1.08, "#8a7a4c", bottom=True)
    elif "urm" in r["art"]: K.prism("Wasserturm", "ziegel", F.rect(-.8, .8, -.75, .75), z - .3, z + 5.7, "#b98568"); K.prism("Wasserturm", "tuff", F.rect(-.92, .92, -.87, .87), z + 5.7, z + 5.9, "#c9c1b0", bottom=True); K.prism("Wasserturm", "metall", F.rect(-.6, .6, -.55, .55), z + 5.9, z + 6.4, "#77787a"); K.prism("Wasserturm", "metall", F.rect(-.05, .05, .75, .85), z, z + 5.8, "#6d6e70")
# roads outside the gates (first stretch, simplified)
OUTR = [[(-425, 206), (-470, 214), (-520, 232), (-580, 262), (-640, 285), (-760, 330)], [(-158, 370), (-172, 398), (-200, 440), (-230, 520)], [(404, 418), (450, 446), (540, 500), (640, 560)], [(712, 318), (760, 346), (860, 400), (980, 460)], [(624, -58), (642, -88), (690, -150), (760, -260)], [(572, -138), (642, -88), (700, -62), (770, -20)], [(331, -192), (346, -226), (372, -290), (400, -380)], [(-256, -169), (-300, -186), (-360, -214), (-440, -240)], [(330, -205), (250, -240)]]
rd = unary_union([LineString(p).buffer(2.6) for p in OUTR]).difference(G.RING.buffer(1))
outside = unary_union([rd.buffer(3)] + [Polygon(t["p"]).buffer(2) for t in G.OSM["grab"] if len(t["p"]) > 3] + [a.buffer(3) for a in G.AUSSEN] + [G.fr("B04").rect(-34, 30, -26, 14)])
# ---------- trees: inside the free strip along the wall, outside fields and groves (assumption)
R = random.Random(60); free = G.RING.buffer(-13).difference(core.buffer(2.5)).difference(S.buffer(1)); OK = 0
import shapely
def scatter(poly, step, kinds, prob, sc=(.75, 1.15), grid=None):
    global OK
    x0, y0, x1, y1 = poly.bounds; shapely.prepare(poly)
    for i in range(int((x1 - x0) / step)):
        for j in range(int((y1 - y0) / step)):
            x, y = x0 + (i + (.5 if grid else R.random())) * step, y0 + (j + (.5 if grid else R.random())) * step
            if R.random() < prob and poly.contains(Point(x, y)): K.put(R.choice(kinds), x, y, G.g1(x, y) - .1, R.random() * 6.3, R.uniform(*sc)); OK += 1
scatter(free.buffer(-1.5), 9, ["obst", "olive", "obst", "zypresse", "pinie"], .35)
far = box(-900, -520, 1050, 760).difference(G.RING.buffer(9)).difference(outside); scatter(far, 34, ["pinie", "eiche", "eiche", "olive", "zypresse"], .28, (.8, 1.3))
for cx, cy, w, h, az, kind, st in ((-560, 60, 170, 120, 20, "olive", 9), (-330, 430, 200, 120, 33, "rebe", 3.6), (120, 560, 220, 110, 5, "olive", 9), (520, 480, 160, 90, -20, "obst", 7), (960, 200, 150, 200, 10, "olive", 9), (470, -260, 200, 100, 20, "obst", 7), (150, -330, 200, 90, 5, "rebe", 3.6), (-420, -60, 120, 140, -10, "obst", 8), (820, -120, 170, 120, 30, "rebe", 3.8), (-120, -340, 200, 90, 0, "olive", 9)):
    F = Frame(cx, cy, 90 - az); P = F.rect(-w / 2, w / 2, -h / 2, h / 2).difference(G.RING.buffer(16)).difference(outside); shapely.prepare(P)
    for i in range(int(w / st)):
        for j in range(int(h / st)):
            x, y = F.xy(-w / 2 + (i + .5) * st, -h / 2 + (j + .5) * st)
            if P.contains(Point(x, y)): K.put(kind, x, y, G.g1(x, y) - .05, F.rot if kind == "rebe" else R.random() * 6, R.uniform(.85, 1.1)); OK += 1
log(OK, "trees")
# ---------- terrain: 7.5 m mesh in and around the city, 30 m outside
def mesh(xs, ys, skip=None):
    X, Y = np.meshgrid(xs, ys); Z = G.ground(X, Y); return X, Y, Z
xs = np.arange(-660, 960.1, 7.5); ys = np.arange(-420, 630.1, 7.5); X, Y, Z = mesh(xs, ys)
ins = shapely.contains_xy(core.union(S).union(outside.intersection(G.RING.buffer(400))).buffer(-.2), X.ravel(), Y.ravel()).reshape(X.shape); Z = Z - np.where(ins, .18, .04)
for k in range(len(ys)):                             # border follows the coarse mesh, no gaps
    if k in (0, len(ys) - 1): z = Z[k]; z[:] = np.interp(xs, xs[::4], z[::4])
for k in (0, len(xs) - 1): Z[:, k] = np.interp(ys, ys[::4], Z[::4, k])
def color(X, Y, Z):
    n = np.sin(X * .021 + 3 * np.sin(Y * .013)) * .5 + np.sin(Y * .033 + X * .008) * .5; a = np.array([128, 124, 74.]); b = np.array([108, 116, 60.]); t = (n[..., None] + 1) / 2; c = a * t + b * (1 - t); return c
def add(X, Y, Z, hole=None):
    h, w = X.shape; C = color(X, Y, Z); V = np.c_[X.ravel(), Y.ravel(), Z.ravel()]; gy, gx = np.gradient(Z, Y[1, 0] - Y[0, 0], X[0, 1] - X[0, 0]); N = np.c_[-gx.ravel(), -gy.ravel(), np.ones(h * w)]; N /= np.linalg.norm(N, axis=1)[:, None]
    inn = shapely.contains_xy(G.RING, X.ravel(), Y.ravel()); C = C.reshape(-1, 3); C[inn] = [150, 135, 100]
    I = np.arange(h * w).reshape(h, w); a, b, c, d = I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]; keep = np.ones(a.shape, bool) if hole is None else ~hole(X[:-1, :-1], Y[:-1, :-1]); a, b, c, d = (v[keep] for v in (a, b, c, d))
    K.add("Gelaende", "Gelaende", V, N, np.array([(np.array(C) / 255) ** 2.2 * 255]).reshape(-1, 3), np.vstack([np.c_[a, b, c], np.c_[a, c, d]]))
add(X, Y, Z); xf = np.arange(-1500, 1500.1, 30); X2, Y2, Z2 = mesh(xf, xf); Z2 -= .04
for k in (0, len(xf) - 1): Z2[k] = np.interp(xf, xf[::5], Z2[k, ::5]); Z2[:, k] = np.interp(xf, xf[::5], Z2[::5, k])
add(X2, Y2, Z2, lambda x, y: (x >= -660) & (x < 960) & (y >= -420) & (y < 630))
# horizon: Vesuvius, Monti Lattari and the bay (present-day relief)
U = np.load(os.path.join(G.D, "umland_cop30.npz")); u1 = np.arange(-6000, 6001, 150); u2 = np.arange(-25000, 25001, 500); A1, A2 = U["fein"].copy(), U["grob"].copy()
from scipy.interpolate import RegularGridInterpolator as RGI
i0, i1 = 30, 50; inner = RGI((xf, xf), Z2); A1[i0:i1 + 1, i0:i1 + 1] = inner(np.stack(np.meshgrid(u1[i0:i1 + 1], u1[i0:i1 + 1], indexing="ij"), -1)); q = RGI((u2, u2), A2)
for k in (0, len(u1) - 1): A1[k] = q(np.c_[np.full(81, u1[k]), u1]); A1[:, k] = q(np.c_[u1, np.full(81, u1[k])])
def far_mesh(u, Z, r):
    X, Y = np.meshgrid(u, u); st = u[1] - u[0]; gy, gx = np.gradient(Z, st); N = np.stack([-gx, -gy, np.ones_like(Z)], -1); N /= np.linalg.norm(N, axis=2)[..., None]; sl = 1 - N[..., 2]; w = np.clip((Z - 60) / 250, 0, 1)[..., None]; h = np.clip((Z - 850) / 250, 0, 1)[..., None]; s_ = np.clip(sl * 6, 0, 1)[..., None]
    nz = (np.sin(X * .0031 + 2 * np.sin(Y * .0023)) * np.sin(Y * .0041 + X * .0011))[..., None] * .5 + .5; C = (np.array([128, 124, 74.]) * nz + np.array([104, 114, 60.]) * (1 - nz)) * (1 - w) + np.array([74, 92, 54.]) * w; C = C * (1 - h) + np.array([112, 100, 88.]) * h; C = C * (1 - .35 * s_) + np.array([96, 88, 74.]) * .35 * s_; C[Z < .6] = [150, 140, 108]
    I = np.arange(Z.size).reshape(Z.shape); a, b, c, d = I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]; keep = ~((np.abs(X[:-1, :-1] + st / 2) < r) & (np.abs(Y[:-1, :-1] + st / 2) < r)); a, b, c, d = (v[keep] for v in (a, b, c, d)); K.add("Umland", "Umland", np.c_[X.ravel(), Y.ravel(), Z.ravel()], N.reshape(-1, 3), (C.reshape(-1, 3) / 255) ** 2.2 * 255, np.vstack([np.c_[a, b, c], np.c_[a, c, d]]))
far_mesh(u1, A1, 1500); far_mesh(u2, A2, 6000)
K.add("Umland_Meer", "Meer", [(-25000, -25000, .4), (9000, -25000, .4), (9000, 25000, .4), (-25000, 25000, .4)], (0, 0, 1), "#2b5d72", [(0, 1, 2), (0, 2, 3)])
# nothing floats: ground of trees and roads against the terrain mesh
T1 = RGI((ys, xs), Z, bounds_error=False); T2 = RGI((xf, xf), Z2, bounds_error=False); TR = [(i, x, y, z) for i, (k, nm, x, y, z, r_, sc) in enumerate(K.nodes) if nm.startswith("Baum") and not G.RING.contains(Point(x, y))]
Q = np.array([(y, x) for _, x, y, _ in TR]); h = T1(Q); h = np.where(np.isnan(h), T2(Q), h)
for (i, x, y, z), v in zip(TR, h): K.nodes[i] = (*K.nodes[i][:4], float(v) - .08, *K.nodes[i][5:])
def TM(x, y):
    p = np.c_[np.ravel(y), np.ravel(x)]; h = T1(p); return np.where(np.isnan(h), T2(p), h).reshape(np.shape(x)) + .1
K.drape("Strasse_Land", "lava", rd, TM, "#a7a398", 3.75)   # country roads lie on the terrain mesh
log("terrain"); pickle.dump((K.g, K.shared, K.nodes), open("/tmp/pompeji_kit.pkl", "wb")) if "--keep" in sys.argv else None; K.export(OUT); log("glb")
z = gzip.compress(K.packed, 9, mtime=0); open(os.path.join(HERE, "..", "viewer", "model.b64.txt"), "wb").write(base64.b64encode(z)); log(f"viewer payload {len(z) * 4 / 3 / 1e6:.1f} MB")
from collections import Counter
print(Counter(k[0].split("_")[0] for k in K.g).most_common(12)); tr = Counter()
for k, b in K.g.items(): tr[k[0].split("_")[0]] += sum(len(t) for t in b[3])
print(tr.most_common(25))
