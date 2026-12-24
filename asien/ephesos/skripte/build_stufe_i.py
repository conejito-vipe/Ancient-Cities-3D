"""Ephesos, stage I: the whole city in the detail standard (tools/DETAIL_STANDARD.md), about AD 150, on the real plan and terrain.
Usage: python3 build_stufe_i.py     Output: modell/ephesos_stufe_i.blend, viewer/model.b64.txt, viewer/tex/boden.png. Sources, assumptions: daten/stufe_i.md"""
import base64, gzip, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..")); sys.path[:0] = [HERE, os.path.normpath(os.path.join(ROOT, "..", "..", "tools"))]
import detail_city as DC
from haeuser_i import *
from hanghaeuser_i import *
from mathutils import Vector as Vec
from mathutils.bvhtree import BVHTree
sc = DC.start(21); COLL = sc.collection; DEM = T.terrain(); X0, X1, Y0, Y1, ST, NX, NY = T.X0, T.X1, T.Y0, T.Y1, T.ST, T.NX, T.NY; GX, GY = T.GX, T.GY
def hz(x, y):
    if -150 < x < 200 and -210 < y < 30:                        # around the Terrace Houses the finer slope counts
        u_, v_ = T.L(x, y, HP.O)
        if -27 < u_ < 133 and -28 < v_ < 104 and not T.in_schnitt(u_, v_): return T.nat(x, y)
    fj = min(max((x - X0) / ST, 0), NX - 1.001); fi = min(max((Y1 - y) / ST, 0), NY - 1.001); j, i = int(fj), int(fi); a, b = fj - j, fi - i
    p, q = DEM[i, j], DEM[i + 1, j + 1]                          # the two triangles of the cell, as drawn
    return float(p + b * (DEM[i + 1, j] - p) + a * (q - DEM[i + 1, j]) if a <= b else p + a * (DEM[i, j + 1] - p) + b * (q - DEM[i, j + 1]))
# footprint of every building part above 0.5 m, for collision checks: name -> centre, half sizes, turn
FP = {}; _put = Bld.put
def put(s, x, y, z, rot=0.0):
    v = np.concatenate([np.concatenate(m.v) for m in (s.m, s.r) if m.v]); v = v[v[:, 2] > .5]
    if hasattr(s, "fp"):
        for i, (a, c, d, e) in enumerate(s.fp): FP["%s#%d" % (s.name, i)] = (*T.W((a + c) / 2, (d + e) / 2, (x, y), rot), (c - a) / 2, (e - d) / 2, rot)
    elif len(v) and s.name not in ("Stadtmauer", "Hafen"): lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; FP[s.name] = (*T.W(c[0], c[1], (x, y), rot), (hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2, rot)
    _put(s, x, y, z, rot)
Bld.put = put
def ecken(r, m=0.0): return [T.W(sx * (r[2] + m), sy * (r[3] + m), r[:2], r[4]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def schnitt(a, b, m=0.0):
    """do two turned rectangles overlap (separating axes)?"""
    if math.hypot(a[0] - b[0], a[1] - b[1]) > math.hypot(a[2], a[3]) + math.hypot(b[2], b[3]) + 2 * abs(m): return False
    A, B = ecken(a, m), ecken(b)
    for r in (a[4], b[4]):
        for t in (r, r + g90):
            u = (math.cos(t), math.sin(t)); p = [q[0] * u[0] + q[1] * u[1] for q in A]; s = [q[0] * u[0] + q[1] * u[1] for q in B]
            if max(p) <= min(s) or max(s) <= min(p): return False
    return True
for f in (celsus, mazeus, platz, agora, nerohalle, theater, odeon, stadion, thermen, varius, hadrian, brunnen_trajan, kleinmonumente, memmius, pollio, nymphaeum, staatsagora, rathaus, domitian, heiligtuemer, artemision, tore, hafen, hanghaeuser): f()
stadtmauer(hz)

# ================================================================= streets: marble paving that follows the ground
sm = Mesh(); AX = {}; WALKS = DC.WALKS
def strasse(name, P, w, side):
    pts = P[:, :2]; t = np.gradient(pts, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); e = w / 2 + (2.4 if side else .5)
    top = np.array([max(hz(*(p + q * o + d * s)) for o in np.linspace(-e, e, 7) for s in (-1.7, -.8, 0, .8, 1.7)) + .08 for p, q, d in zip(pts, n, t)]); h = np.maximum(P[:, 2], top)
    for _ in range(3): h[1:-1] = np.maximum((h[:-2] + 2 * h[1:-1] + h[2:]) / 4, top[1:-1])
    mt = SL if not side else "E_slab_1"; sec = ([(-w / 2 - 2.6, -6), (-w / 2 - 2.4, .2), (-w / 2 - .3, .2), (-w / 2, .2), (-w / 2, .02), (0, .10), (w / 2, .02), (w / 2, .2), (w / 2 + .3, .2), (w / 2 + 2.4, .2), (w / 2 + 2.6, -6)] if side else [(-w / 2 - .5, -6), (-w / 2 - .5, .03), (0, .10), (w / 2 + .5, .03), (w / 2 + .5, -6)])
    for (o0, h0), (o1, h1) in zip(sec[:-1], sec[1:]): sm.grid([[(p[0] + q[0] * o, p[1] + q[1] * o, z + dh) for o, dh in ((o0, h0), (o1, h1))] for p, q, z in zip(pts, n, h)], ST1 if abs(h0 - h1) > .1 or abs(o0 - o1) < .4 else ("E_slab_1" if side and abs(o0 + o1) / 2 > w / 2 else mt))
    AX[name] = (pts, t, n, h, w); run = []
    for p, q, z in zip(pts, n, h): run.append((p[0], p[1], q[0], q[1], z + (.21 if side else .06), w / 2 + (1.3 if side else -1.6)))
    WALKS.append(run)
SEITE = {"Kuretenstrasse": 0, "Marmorstrasse": 0, "Arkadiane": 0, "Koressosstrasse": 1, "Prozessionsstrasse": 1, "Suedstrasse": 1, "Hafenstrasse": 1}
for k, (P, w) in T.STREET.items(): strasse(k, P, w, SEITE[k])
for k, (v, q) in enumerate(zip(sm.v, sm.q)):                      # paving looks up, kerbs look outwards
    o = q.min(); P_ = v[q - o]; nz = np.cross(P_[:, 2] - P_[:, 0], P_[:, 3] - P_[:, 1])[:, 2]; q[nz < 0] = q[nz < 0][:, ::-1]
to_blender("Strassen", sm, mat, COLL, False)
def road_check():
    V = [Vec((X0 + ST * j, Y1 - ST * i, float(DEM[i, j]))) for i in range(NY) for j in range(NX)]; tr = BVHTree.FromPolygons(V, [f for i in range(NY - 1) for j in range(NX - 1) for f in ((i * NX + j, (i + 1) * NX + j, (i + 1) * NX + j + 1), (i * NX + j, (i + 1) * NX + j + 1, i * NX + j + 1))]); lo, hi, gap = 9, -9, -9
    hoch = {}
    for name, (pts, t, n, h, w) in AX.items():
        e = w / 2 + (2.4 if SEITE[name] else .5)
        for p, q, z in zip(pts, n, h):
            for o in np.linspace(-e, e, 7):
                g = tr.ray_cast(Vec((p[0] + q[0] * o, p[1] + q[1] * o, 900)), Vec((0, 0, -1)))[0]
                if g is not None: d = z + .02 - g.z; lo, hi, gap = min(lo, d), max(hi, d), max(gap, d - 6); (d > 1.6) and hoch.setdefault(name, []).append((round(float(p[0])), round(float(p[1])), round(d, 1)))
    print("hoch:", {k: (len(v), max(v, key=lambda q: q[2])) for k, v in hoch.items()})
    print("Strassen: Oberflaeche %.2f bis %.2f m ueber Gelaende; Unterkante hoechstens %.2f m" % (lo, hi, gap)); assert lo > -.02 and gap < 0, "road floats or sinks"; return tr
TERR = road_check()
def strassenabstand(x, y, ohne=()): return min([float(np.min(np.hypot(p[:, 0] - x, p[:, 1] - y))) - w / 2 for k, (p, *_, w) in AX.items() if k not in ohne])

# ================================================================= colonnades along the streets, bay by bay
KOLL, BAYS, HM, JOCHE = [], 0, Mesh(), []
def kolonnade(name, kind, sides=(-1, 1), u0=2.0, u1=1e9):
    """rows of bays that share their edges: floors, beams and roofs follow the street without steps or gaps"""
    global BAYS
    pts, t, n, h, w = AX[name]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; at = lambda u, a: np.array([np.interp(u, d, a[:, k]) for k in range(a.shape[1])]); N = int((min(u1, d[-1] - 2) - u0) / JW); hs = np.interp(u0 + JW * np.arange(N + 1), d, h); top = hs.copy()
    for _ in range(6): hs[1:-1] = np.maximum((hs[:-2] + 2 * hs[1:-1] + hs[2:]) / 4, top[1:-1])
    for sg in sides:
        F = []                                                    # frames at the bay edges: point on the front line, outward direction, floor level
        for k in range(N + 1): u = u0 + JW * k; nr = at(u, n) * sg; nr /= np.linalg.norm(nr); F.append((at(u, pts) + nr * (w / 2 + .5), nr, hs[k] + .28))
        typ, rects, lage = [], [], []
        for k in range(N):
            (p0, n0, z0), (p1, n1, z1) = F[k], F[k + 1]; f = (p0 + p1) / 2; nr = (n0 + n1) / np.linalg.norm(n0 + n1); dv = np.array((-nr[1], nr[0])) * -1; rot = math.atan2(dv[1], dv[0]) + pi; ok = None
            rot = math.atan2(nr[1], nr[0]) - g90
            for ty, dep in (("s", JD + SD + .4), ("p", JD + .7)):
                q = f + nr * dep / 2; r_ = (q[0], q[1], JW / 2 - .02, dep / 2, rot)
                if any(schnitt(r_, b) for b in FP.values()) or any(schnitt(r_, b, -.25) for b in KOLL): continue
                if min(strassenabstand(*c, ohne=(name,)) for c in ecken(r_)) < .4 or (ty == "s" and max(hz(*c) for c in ecken(r_)) > (z0 + z1) / 2 + 3.5): continue
                ok = ty; break
            typ.append(ok); rects.append((f, nr, rot)); lage.append((z0 + z1) / 2)
        for k in range(N):                                        # a single shop between plain bays becomes a plain bay
            if typ[k] == "s" and (k == 0 or typ[k - 1] != "s") and (k == N - 1 or typ[k + 1] != "s"): typ[k] = "p"
        for k in range(N):
            if not typ[k]: continue
            lf, rt = (typ[k - 1] if k else None), (typ[k + 1] if k < N - 1 else None); f, nr, rot = rects[k]; s = int(rng.integers(0, 6)); en = lambda v: "e" if not v else "w" if v != typ[k] else ""
            A, B, el, er = (F[k], F[k + 1], en(lf), en(rt)) if sg > 0 else (F[k + 1], F[k], en(rt), en(lf))
            if (B[0] - A[0]) @ np.array((math.cos(rot), math.sin(rot))) < 0: A, B, el, er = B, A, er, el
            j = joch(kind + typ[k], s, el, er); dep = JD + (SD + .4 if typ[k] == "s" else .7); q = f + nr * dep / 2; KOLL.append((q[0], q[1], JW / 2 - .02, dep / 2, rot)); BAYS += 1
            for v, qd, mt, sm in zip(j.v, j.q, j.m, j.sm):       # bend the bay between its two frames
                a = (v[:, 0] / JW + .5)[:, None]; nn = A[1] * (1 - a) + B[1] * a; nn = nn / np.linalg.norm(nn, axis=1)[:, None]; P = A[0] * (1 - a) + B[0] * a + nn * v[:, 1:2]; Z = A[2] * (1 - a) + B[2] * a + v[:, 2:3]
                HM.v.append(np.hstack([P, Z])); HM.q.append(qd - qd.min() + HM.n); HM.m.append(mt); HM.sm.append(sm); HM.h.append(None); HM.n += len(v)
            cor, H, r, *_ = halle_masse(kind); c = f + nr * .5; z = lage[k]; JOCHE.append((*(f + nr * 2.4), z, *(f + nr * 4.4)))
            INST.setdefault("S_" + (("cm", "cg")[k % 2] if cor else "im"), []).append([c[0], c[1], z - .01, rot, r / .5, r / .5, H / 10 + .001])
            if typ[k] == "s" and s % 4 != 3: INST.setdefault("Joch_ware%d" % (s % 3), []).append([f[0], f[1], z, rot, 1, 1, 1])
            if typ[k] == "p" and k % 3 == 1 and rng.random() < .25: INST.setdefault("Fig_" + rng.choice(["st_toga", "st_goettin"]), []).append([*(f + nr * 3.7), z + .02, rot, .98, .98, .98])
kolonnade("Arkadiane", "a", u0=26, u1=590); kolonnade("Kuretenstrasse", "k", u0=14); kolonnade("Marmorstrasse", "k", u0=20, u1=262)
to_blender("Kolonnaden", HM, mat, COLL, False)
print("Kolonnadenjoche", BAYS)
# statue bases along Curetes Street, in front of the columns
pts, t, n, h, w = AX["Kuretenstrasse"]
for i in range(6, len(pts) - 4, 3):
    for sg in (-1, 1):
        p = pts[i] + n[i] * sg * (w / 2 - .7)
        if any(math.hypot(p[0] - q[0], p[1] - q[1]) < 11 for q in (FP["Hadrianstempel"], FP["Trajansbrunnen"])): continue
        INST.setdefault("Sockel", []).append([p[0], p[1], h[i] + .02, math.atan2(t[i][1], t[i][0]), 1, 1, 1]); INST.setdefault("Fig_" + rng.choice(["st_toga", "st_goettin", "st_panzer"]), []).append([p[0], p[1], h[i] + 1.52, math.atan2(-sg * n[i][0], sg * n[i][1]), 1.02, 1.02, 1.02])

# ================================================================= houses on the city grid, every house on its own terrace with the door uphill
STADT = [(x, y) for x, y in T.WALL_PTS if x > -640][::1]; mauer = [np.array([p for p in T.dens(q, 9)]) for q in (T.WALL, T.WALL_E, T.WALL_N, T.WALL_NW)]
INNEN = [(-520, 330), (-560, 250), (-620, 60), (-560, -120), (-330, -330), (-60, -470), (140, -560), (330, -640), (560, -640), (700, -560), (820, -560), (900, -300), (820, 60), (780, 480), (690, 640), (600, 700), (600, 900), (500, 990), (340, 1000), (60, 960), (-180, 860), (-420, 720), (-440, 560)]
HAUS, TUER = [], []
def vor_tuer(cx, cy, s): return (*T.W(0, s * (HD + 1.35), (cx, cy)), 1.2, 1.2, G)          # free space in front of a house door
def tuer_frei(cx, cy, s): return not any(schnitt(vor_tuer(cx, cy, s), b) for l in (KOLL, FP.values(), HAUS) for b in l)
def haus(cx, cy, seed=None, zwang=False, lim=5.2):
    r = (cx, cy, HW, HD, G); q = [hz(*T.W(a * HW, b * HD, (cx, cy))) for a in (-1, -.5, 0, .5, 1) for b in (-1, -.5, 0, .5, 1)]; lo, hi = min(q), max(q)
    if lo < 2.6 or hi - lo > lim: return False
    if any(schnitt(r, b, 1.2) for b in FP.values()) or any(schnitt(r, b, .6) for b in KOLL) or any(schnitt(r, b, .8) for b in HAUS): return False
    if min(strassenabstand(*p) for p in ecken(r) + [(cx, cy)] + [T.W(a * HW, b * HD, (cx, cy)) for a, b in ((0, 1), (0, -1), (.5, 1), (-.5, 1), (.5, -1), (-.5, -1))]) < 3.4: return False
    if min(float(np.min(np.hypot(m[:, 0] - cx, m[:, 1] - cy))) for m in mauer) < 20: return False
    z = hi + .12; v = [hz(*T.W(0, s * (HD + 1.6), (cx, cy))) for s in (-1, 1)]; s = -1 if v[0] >= v[1] else 1
    if not tuer_frei(cx, cy, s): s = -s
    if not tuer_frei(cx, cy, s): return False
    rot = G + (0 if s < 0 else pi); drop = z - v[(s + 1) // 2]
    if drop > 3.0: return False
    HAUS.append(r); k = int(rng.integers(0, 6)) if seed is None else seed; INST.setdefault("Haus_%d" % k, []).append([cx, cy, z, rot, 1, 1, 1]); TUER.append((*T.W(0, s * HD, (cx, cy)), z, drop, vor_tuer(cx, cy, s)))
    if drop > .22: i = next(i for i, e in enumerate(STUFEN) if e >= drop - .12); INST.setdefault("Stufen_%d" % i, []).append([*T.W(0, s * (HD - .12), (cx, cy)), z + .02, rot, 1, 1, 1])
    return True
px_, py_ = 28.6, 23.6
for j in range(-45, 46):
    for i in range(-32, 36):
        x, y = T.W(i * px_ + 9, j * py_ + 4, (0, 0))
        if T.inside(np.array(x), np.array(y), INNEN) and rng.random() < .93: haus(x, y)
print("Haeuser", len(HAUS), "Stufen", {k: len(v) for k, v in INST.items() if k.startswith("Stufen")}, "groesste Tuerhoehe %.2f" % max(t_[3] for t_ in TUER))

# ================================================================= ships, plants
SCH = [(-585, 420, .35, 0), (-600, 470, .3, 1), (-560, 545, 1.1, 0), (-700, 520, 2.5, 1), (-820, 600, .5, 1), (-650, 640, 1.9, 0), (-980, 640, 2.6, 1), (-740, 420, -.3, 0)]
for x, y, a, k in SCH: INST.setdefault("Schiff_%d" % k, []).append([x, y, T.WATER, a, 1, 1, 1])
BM = []
def frei(x, y, m): return hz(x, y) > 2.6 and strassenabstand(x, y) > 2.6 + m and not any(schnitt((x, y, m, m, 0), b) for b in FP.values()) and not any(math.hypot(b[0] - x, b[1] - y) < 9 + m and schnitt((x, y, m, m, 0), b) for b in KOLL) and not any(math.hypot(b[0] - x, b[1] - y) < 17 + m and schnitt((x, y, m, m, 0), b) for b in HAUS) and min(float(np.min(np.hypot(q[:, 0] - x, q[:, 1] - y))) for q in mauer) > 4.5 + m
KR = {"zypresse": 1.2, "olive": 2.4, "eiche": 3.6, "pinie": 6.0}
def baum(k, x, y, s=1.0, z=None, pruefen=True):
    if pruefen and not frei(x, y, KR[k] * s): return False
    BM.append((x, y)); INST.setdefault("Baum_" + k, []).append([x, y, hz(x, y) if z is None else z, rng.uniform(0, 6.28), s, s, s]); return True
sl = np.hypot(*np.gradient(DEM, ST)); n_ = 0
for _ in range(9000):
    x, y = rng.uniform(X0 + 20, X1 - 20), rng.uniform(Y0 + 20, Y1 - 20); z = hz(x, y); s_ = sl[min(NY - 1, int((Y1 - y) / ST)), min(NX - 1, int((x - X0) / ST))]; st = T.inside(np.array(x), np.array(y), INNEN)
    p = .75 if st else .5 if z > 25 else .16
    if z < 3 or s_ > .75 or rng.random() > p: continue
    n_ += baum(rng.choice(["zypresse", "olive", "eiche", "pinie"], p=[.25, .4, .25, .1] if z > 20 else [.15, .65, .15, .05]), x, y, rng.uniform(.75, 1.2))
    if n_ > 2500: break
n_ = 0                                                            # macchia: low shrubs on the slopes and in open ground
for _ in range(9000):
    x, y = rng.uniform(-700, 1100), rng.uniform(-760, 1050); s_ = sl[min(NY - 1, int((Y1 - y) / ST)), min(NX - 1, int((x - X0) / ST))]
    if s_ < 1.0 and rng.random() < (.9 if hz(x, y) > 22 else .25) and frei(x, y, .8): INST.setdefault("Strauch_%d" % rng.integers(0, 2), []).append([x, y, hz(x, y) - .05, rng.uniform(0, 6.28)] + [rng.uniform(.6, 1.6)] * 3); n_ += 1
    if n_ > 3200: break
P, t_, n__, *_ = AX["Prozessionsstrasse"]
for i in range(4, len(P) - 4, 4): [baum("zypresse", *(P[i] + n__[i] * sg * 8), rng.uniform(.8, 1.1)) for sg in (-1, 1)]
lv = T.LEVEL; [baum("eiche" if (i + j) % 2 else "pinie", *T.W(*T.L(*T.W(i, j, (0, 0), G + g90), (0, 0)), T.PADS["Xystoi"][0]), .75, lv["Xystoi"] + .05, False) for i in (-50, 50) for j in (-45, -15, 15, 45)]
print("Baeume", sum(len(v) for k, v in INST.items() if k.startswith("Baum")))
# ground map (2 m per pixel): red = paved lanes between houses, green = lush, blue = bare earth
from PIL import Image, ImageDraw, ImageFilter
gw, gh = int((X1 - X0) / 2), int((Y1 - Y0) / 2); px = lambda x, y: ((x - X0) / 2, (Y1 - y) / 2); chan = [Image.new("L", (gw, gh), 0) for _ in range(3)]; dr = [ImageDraw.Draw(c) for c in chan]
for r in HAUS: dr[2].polygon([px(*p) for p in ecken(r, 6)], fill=170); dr[0].polygon([px(*p) for p in ecken(r, 3.2)], fill=215)
for k, r in FP.items(): dr[2].polygon([px(*p) for p in ecken(r, 7)], fill=190)
for k in ("Domitianplatz", "Celsusplatz", "MagnesischesTor", "Memmius"): c, wx, wy, *_ = T.PADS[k]; dr[0].polygon([px(*p) for p in ecken((*c, wx / 2 + 2, wy / 2 + 2, G))], fill=235)
for p, *_, w in AX.values(): dr[2].line([px(*q) for q in p], fill=220, width=int(w / 2 + 6))
dr[1].line([px(*q) for q in T.HARBOUR + T.HARBOUR[:1]], fill=200, width=26)
Image.merge("RGB", [c.filter(ImageFilter.GaussianBlur(1.4 if i == 0 else 3)) for i, c in enumerate(chan)]).save(os.path.join(ROOT, "viewer", "tex_i", "boden.png"), optimize=True)

# ================================================================= terrain, sea and mountains (Copernicus DEM up to 15 km)
def plain(name, v, f, m): me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(f)); me.update(); o = bpy.data.objects.new(name, me); COLL.objects.link(o)
COLOR["GELAENDE_GROUND"] = (.4, .4, .3); to_blender("Boeschung", hang_boden(), mat, COLL, False); plain("Gelaende", [(X0 + ST * j, Y1 - ST * i, float(DEM[i, j])) for i in range(NY) for j in range(NX)], [(i * NX + j, (i + 1) * NX + j, (i + 1) * NX + j + 1, i * NX + j + 1) for i in range(NY - 1) for j in range(NX - 1)], mat("GELAENDE_GROUND"))
UM = np.loadtxt(os.path.join(T.DATA, "ephesos_umland_200m.asc"), skiprows=6)
def uz(x, y): fj, fi = min(max((x + 15000) / 200, 0), 149.99), min(max((15000 - y) / 200, 0), 149.99); j, i = int(fj), int(fi); a, b = fj - j, fi - i; return (UM[i, j] * (1 - a) + UM[i, j + 1] * a) * (1 - b) + (UM[i + 1, j] * (1 - a) + UM[i + 1, j + 1] * a) * b
ed = [(X0 + ST * j, Y0) for j in range(0, NX - 1, 5)] + [(X1, Y0 + ST * i) for i in range(0, NY - 1, 5)] + [(X1 - ST * j, Y1) for j in range(0, NX - 1, 5)] + [(X0, Y1 - ST * i) for i in range(0, NY - 1, 5)]
rings = [0, 70, 180, 340, 560, 850, 1200, 1650, 2200, 2900, 3700, 4700, 5900, 7300, 9000, 11000, 13200]; V, F = [], []; n = len(ed)
for k, d in enumerate(rings):
    for x, y in ed:
        a = math.atan2(y - 50, x - 500); u, v = x + math.cos(a) * d, y + math.sin(a) * d; z = uz(u, v); q = T.inside(np.array(u), np.array(v), T.HARBOUR) or float(T.pdist(np.array(u), np.array(v), T.HARBOUR, True)) < 45
        if q: z = -2.5
        elif u < -2600 and z < 5: z = -2.0                          # the shore lay further inland than today (assumption)
        else: z = max(z, 1.4)
        t = min(1, d / 180); V.append((u, v, hz(x, y) * (1 - t) + z * t if k else hz(x, y)))
for k in range(len(rings) - 1):
    for i in range(n): j = (i + 1) % n; F.append((k * n + i, (k + 1) * n + i, (k + 1) * n + j, k * n + j))
plain("Umland", V, F, mat("GELAENDE_GROUND")); wv = Mesh(); wv.grid([[(x, y, T.WATER) for y in np.linspace(1500, 100, 8)] for x in np.linspace(-2700, -440, 10)], "E_water_0"); wv.grid([[(x, y, T.WATER) for y in np.linspace(14000, -14000, 9)] for x in np.linspace(-14500, -2700, 5)], "E_water_0"); to_blender("Wasser", wv, mat, COLL, False)

# ================================================================= prototypes
PRO = []
def proto(name, *ms):
    for lod, m_ in enumerate(ms): o = to_blender("P_%s__%d" % (name, lod), m_, mat, COLL, not name.startswith(("Baum", "Strauch"))); o["proto"] = name; o["lod"] = lod; PRO.append(o)
for k, (o_, c_, s_) in CK.items():
    if "S_" + k in INST: proto("S_" + k, column(o_, c_, s_), column(o_, c_, s_, 1))
for i in range(6): proto("Haus_%d" % i, domus(i), domus(i, 1), domus(i, 2))
for k in sorted(k for k in INST if k.startswith("Joch_")): proto(k, tisch() if k == "Joch_tisch" else bett(int(k[-1])) if "bett" in k else ware(int(k[-1])))
for i, e in enumerate(STUFEN): ("Stufen_%d" % i in INST) and proto("Stufen_%d" % i, stufen(e))
so = Mesh(); so.box(-.45, .45, -.45, .45, 0, .25, M0); so.box(-.36, .36, -.36, .36, .25, 1.3, M0); so.box(-.45, .45, -.45, .45, 1.3, 1.5, M0); [so.box(-.26, .26, s * .37 - .01, s * .37 + .01, z, z + .08, "E_bronze_0") for s in (-1, 1) for z in (.6, .78, .96)]; proto("Sockel", so)
for k in (0, 1): proto("Schiff_%d" % k, schiff(k))
def strauch(seed, lod=0):
    m = Mesh(); r = np.random.default_rng(seed); c = ("olive", "oak")[seed]
    for i in range(5 if not lod else 2):
        a, q = 2.4 * i, .32 * math.sqrt(i); x, y, z_, R = q * math.cos(a), q * math.sin(a), .34 + .1 * (i % 2), r.uniform(.3, .45) * (1 if not lod else 1.4)
        m.grid([[(x + R * w * math.cos(t) * math.cos(b), y + R * w * math.cos(t) * math.sin(b), z_ + .8 * R * w * math.sin(t)) for t, w in zip(np.linspace(-1.3, 1.57, 4), r.uniform(.8, 1.2, 4))] for b in np.linspace(0, 2 * pi, 6, endpoint=False)], "E_leaf_" + c, True, cu=True)
        if not lod:
            d = r.normal(size=(9, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d[:, 2] = abs(d[:, 2]); p = np.array((x, y, z_)) + d * R * 1.05; e = np.cross(d, r.normal(size=(9, 3))); e /= np.linalg.norm(e, axis=1)[:, None]; h_ = .17; m.add(np.stack([p - e * h_ - d * h_, p + e * h_ - d * h_, p + e * h_ + d * h_, p - e * h_ + d * h_], 1).reshape(-1, 3), np.arange(36).reshape(-1, 4), "E_foliage_" + c)
    return m
for k in (0, 1): proto("Strauch_%d" % k, strauch(k), strauch(k, 1))
for k in ("pinie", "zypresse", "eiche", "olive"): proto("Baum_" + k, tree(k), tree(k, 1))

# ================================================================= people (tools/figures/)
for o in PRO: o.hide_viewport = True; o.hide_set(True)
bpy.context.view_layer.update(); DG = bpy.context.evaluated_depsgraph_get(); SPERR = [(v[0], v[1], v[2], .9 if k[:2] == "S_" else 1.3 * v[4]) for k, l in INST.items() if k[:2] in ("S_", "So") or "st_" in k for v in l]; SG = {}
for s in SPERR: SG.setdefault((int(s[0] // 6), int(s[1] // 6)), []).append(s)
MEN = []
def stand(x, y, z, joch_=False):
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if any(math.hypot(x - s[0], y - s[1]) < s[3] and abs(s[2] - z) < 5 for s in SG.get((int(x // 6) + a, int(y // 6) + b), [])): return None
    if any(math.hypot(x - q[0], y - q[1]) < .7 for q in MEN[-60:]): return None
    if any(schnitt((x, y, .3, .3, 0), b) for b in HAUS) or (not joch_ and any(math.hypot(b[0] - x, b[1] - y) < 7 and schnitt((x, y, .3, .3, 0), b) for b in KOLL)): return None
    h = sc.ray_cast(DG, Vec((x, y, z + 1.5)), Vec((0, 0, -1)), distance=2.2)
    if not h[0] or h[2].z < .9 and h[2].z > -.9: return None
    for a in range(6):
        if sc.ray_cast(DG, Vec((x, y, h[1].z + .9)), Vec((math.cos(a * pi / 3), math.sin(a * pi / 3), 0)), distance=.55)[0]: return None
    if sc.ray_cast(DG, Vec((x, y, h[1].z + .3)), Vec((0, 0, 1)), distance=1.7)[0]: return None
    return h[1].z + .012
def gruppe(x, y, z, n, toga=.2):
    for i in range(n):
        a = 2 * pi * i / n + rng.uniform(-.3, .3); r_ = 0 if n == 1 else .62 + .12 * n; p, q = x + r_ * math.cos(a), y + r_ * math.sin(a); f = stand(p, q, z)
        if f is None: continue
        k = rng.choice(["mann_toga", "alter_toga"]) if rng.random() < toga else rng.choice(["mann_tunika", "mann_tunika", "mann_zeigt", "frau_palla", "frau_stola", "frau_stola", "kind"]); MEN.append((p, q)); INST.setdefault("Fig_" + k, []).append([p, q, f, a - pi / 2 + rng.uniform(-.35, .35) if n > 1 else rng.uniform(0, 6.28)] + [rng.uniform(.95, 1.05)] * 3)
def platzvolk(name, x0, x1, y0, y1, dz, n, toga=.2, rot=G):
    c = T.PADS[name][0]
    for _ in range(n): gruppe(*T.W(rng.uniform(x0, x1), rng.uniform(y0, y1), c, rot), T.LEVEL[name] + dz, int(rng.choice([1, 2, 2, 3, 3, 4])), toga)
platzvolk("Celsusplatz", -7, 9, -11, 10, 0, 12); platzvolk("Tetragonos", -52, 52, -52, 52, 0, 70, .15); platzvolk("Staatsagora", -74, 74, -40, 26, 0, 46, .4); platzvolk("Hafengymnasium", -36, 36, -56, 56, 0, 16, .05, G); platzvolk("Xystoi", -75, 75, -95, 95, 0, 22, .1); platzvolk("Olympieion", -74, 74, -115, 110, 0, 22, .3); platzvolk("Macellum", -19, 19, -18, 18, 0, 12, .1); platzvolk("Serapeion", -18, 18, -5, 34, 0, 8, .3); platzvolk("Artemision", -80, 80, -55, 55, 0, 30, .2, math.radians(-12)); platzvolk("Domitianplatz", -14, 14, -16, 16, 0, 10, .3); platzvolk("Horrea", -18, 18, -30, 26, 0, 10, .02); platzvolk("Celsus", -2, 6, -6, 6, 1.8, 6, .4); platzvolk("Prytaneion", -11, 11, -16, -4, 0, 4, .5); platzvolk("Stadion", -120, 90, -12, 12, 0, 12, 0)
for p in HP.PLAENE:                                              # residents in the courts and larger rooms of the Terrace Houses
    for n_, r in list(p["peri"].items()) * 2 + [(k, q) for k, q in p["rooms"].items() if (q[1] - q[0]) * (q[3] - q[2]) > 32]: gruppe(*T.W(rng.uniform(r[0] + .9, r[1] - .9), rng.uniform(r[2] + .9, r[3] - .9), HP.O), p["z"] + .02, int(rng.choice([1, 2, 2])), .25)
for x, y in ((-556, 380), (-550, 430), (-535, 470), (-512, 505)): [gruppe(x + 14 + rng.uniform(-6, 6), y + rng.uniform(-14, 14), 2.95, 3, .02) for _ in range(4)]
for run in WALKS:
    L_ = np.r_[0, np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(run[:-1], run[1:])])]; dicht = 26 if run is WALKS[0] or run is WALKS[1] or run is WALKS[2] else 60
    for sd in (-1, 1):
        line = [(p[0] + sd * p[2] * p[5], p[1] + sd * p[3] * p[5], p[4]) for p in run]
        for _ in range(int(L_[-1] / dicht)):
            u0 = rng.uniform(0, max(1, L_[-1] - 90)); seg = [[round(float(c), 2) for c in q] for q, l in zip(line, L_) if u0 <= l <= u0 + 90]
            if len(seg) > 1: DC.WAYS[rng.choice(["geht_mann", "geht_frau", "geht_mann2"])].append(seg)
        for _ in range(int(L_[-1] / (dicht * 1.8))): i = int(rng.integers(2, len(line) - 2)); gruppe(line[i][0] - sd * run[i][2] * .8, line[i][1] - sd * run[i][3] * .8, line[i][2], int(rng.choice([2, 2, 3])), .15)
for r in HAUS[::3]: gruppe(*T.W(rng.uniform(-9, 9), rng.choice([-1, 1]) * (HD + 1.7), r[:2]), hz(*r[:2]), int(rng.choice([1, 1, 2])), .05)
for (cx, cy, cz, cr), R, a0, a1, n, top in PUBLIKUM:             # audience on the lower rows, away from the stairways
    st = [a0 - .1 + (a1 - a0 + .2) * i / 10 for i in range(11)] if top > 25 else [pi * i / 6 for i in range(7)]; done = set()
    for _ in range(n):
        k = int(min(rng.integers(0, top), rng.integers(0, top))); r_, h_ = R[k + 1]; a = rng.uniform(a0, a1); key = (k, round(a * r_ / .75))
        if key in done or min(abs(a - q) * r_ for q in st) < 1.1: continue
        done.add(key); x, y = T.W((r_ + .22) * math.cos(a), (r_ + .22) * math.sin(a), (cx, cy), cr); INST.setdefault("Fig_" + rng.choice(["sitz_mann", "sitz_mann", "sitz_frau"]), []).append([x, y, cz + h_ + .01, cr + a - g90] + [rng.uniform(.95, 1.04)] * 3)
print("Menschen", sum(len(v) for k, v in INST.items() if k.startswith("Fig_") and "st_" not in k), "Gehende", sum(map(len, DC.WAYS.values())), "Statuen", sum(len(v) for k, v in INST.items() if "st_" in k))

# ================================================================= plausibility check
import pruefung_i
pruefung_i.pruefe(globals())
for o in PRO: o.hide_viewport = False; o.hide_set(False)
sc["stadt"] = json.dumps({"inst": {k: [[round(float(c), 3) for c in t] for t in v] for k, v in INST.items()}, "ways": DC.WAYS, "ground": [X0, X1, Y0, Y1], "dry": .15, "walkin": "^(Haus|Joch|Stufen|Sockel)_?"}, separators=(",", ":"))
VIEW = os.path.join(ROOT, "viewer"); tmp = os.path.join(os.environ.get("TMPDIR", "/tmp"), "ephesos_stufe_i.glb"); bpy.ops.export_scene.gltf(filepath=tmp, export_format="GLB", export_extras=True, export_texcoords=False)
json.dump([[round(c, 2) for c in v] for k, l in INST.items() if k.startswith("Haus_") for v in l], open(os.path.join(ROOT, "viewer", "haeuser.json"), "w"));  raw = open(tmp, "rb").read(); open(os.path.join(VIEW, "model.b64.txt"), "w").write(base64.b64encode(gzip.compress(raw, 9)).decode()); print("GLB %.1f MB, Paket %.1f MB" % (len(raw) / 1e6, os.path.getsize(os.path.join(VIEW, "model.b64.txt")) / 1e6))
fs = {o["proto"] + "/" + str(o["lod"]): len(o.data.polygons) for o in PRO}; print(fs); print("statisch", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH") - sum(fs.values()))
for o in PRO: o.location = (0, 0, -500)
P0 = {o["proto"]: o for o in PRO if o["lod"] == 0}
for k, v in INST.items():
    if k not in P0: continue
    cn = bpy.data.collections.new(k); COLL.children.link(cn)
    for i, (x, y, z, a, sx, sy, sz) in enumerate(v): o = bpy.data.objects.new("%s_%04d" % (k, i), P0[k].data); o.location = (x, y, z); o.rotation_euler = (0, 0, a); o.scale = (sx, sy, sz); cn.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "modell", "ephesos_stufe_i.blend"), compress=True); print("fertig")
