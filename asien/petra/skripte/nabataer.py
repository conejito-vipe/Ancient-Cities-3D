"""People of Petra in Nabataean dress: python3 nabataer.py <outdir> <names...> | pack | preview
Uses the shared figure tools in tools/figures (body, cloth, people, pack, inka helpers); nothing there is changed.
Needs FIG_SRC=<folder with MakeHuman files> (see tools/figures/README.md).
Dress: asien/petra/daten/trachten.md. Garment TYPES are sourced (tunic, himation/cloak, turban, veil over the head, diadem or wreath, earrings, lunula pendant);
cut, length and colours are assumptions. Colours are set per city in the viewer (AC_FIG_COLORS); here only the mask counts: 1 tunic, 2 outer cloth, 3 skin, 4 hair, 0 fixed."""
import os
import pickle
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "..", "..", "tools", "figures")
sys.path.insert(0, os.path.abspath(FIG))
import body as B          # noqa: E402
import cloth as C         # noqa: E402
import people as P        # noqa: E402
import inka as I          # noqa: E402  (band, tube, lathe, tree, grounded, hand: shared helpers)

cos, sin, pi = np.cos, np.sin, np.pi
GOLD, WOOD, LEAF, HAIR_D, HAIR_G = [.78, .62, .25], [.36, .24, .13], [.28, .40, .18], (.07, .05, .04), (.38, .37, .36)
TUN = dict(strong=.50)


def s_of(bd): return P.head_info(bd)[1] / .143


def head_world(bd, V): return np.asarray(V) @ bd.R["head"].T + bd.T["head"]


def shell(bd, prof, n=44, ob=1.25, fold=0.0, k=7, window=None, col=(1, 1, 1), mask=2, cy=.012):
    """rotation shell round the skull in head space (rest coordinates), then moved with the head bone. prof = [(r, z)] in units of s and head length"""
    (hx, hy, hz), L = P.head_info(bd); s = L / .143; th = np.linspace(0, 2 * pi, n, endpoint=False); V, M = [], []
    for r, zz in prof:
        z = hz + zz * L
        for a in th:
            f = 1 + fold * sin(k * a + 14 * zz); V.append([hx + r * s * f * cos(a), hy + cy * s + r * s * f * sin(a) * ob, z]); M.append(window(a, zz) if window else False)
    F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)]
    if window: F = [q for q in F if not all(M[i] for i in q)]
    V = head_world(bd, V); return V, F, np.tile(np.array(col, float), (len(V), 1)), np.full(len(V), mask)


def turban(bd, Q, kind="wickel"):
    """wound cloth: bulging ring over the brow, domed crown, folds; kind: wickel (merchant), tuch (headcloth: lower, flatter, hanging back flap)"""
    if kind == "wickel": prof = [(.094, .46), (.108, .52), (.119, .62), (.117, .76), (.112, .90), (.103, 1.03), (.088, 1.14), (.064, 1.23), (.034, 1.29), (.002, 1.32)]; fold = .06; k = 7
    else: prof = [(.090, .44), (.101, .50), (.104, .62), (.100, .78), (.088, .94), (.066, 1.06), (.036, 1.14), (.002, 1.18)]; fold = .04; k = 5
    out = [shell(bd, prof, fold=fold, k=k)]
    if kind == "tuch":                                               # flap over the nape and shoulders
        (hx, hy, hz), L = P.head_info(bd); s = L / .143; V, F = [], []; nx, nz = 9, 8
        for j in range(nz + 1):
            for i in range(nx + 1):
                u = i / nx * 2 - 1; V.append([hx + u * (.075 + .03 * j / nz) * s, hy + (.098 + .02 * j / nz - .04 * abs(u) ** 2) * s, hz + (.50 - .62 * j / nz) * L])
        F = [[j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1] for j in range(nz) for i in range(nx)]
        V = head_world(bd, V); out.append((V, F, np.ones((len(V), 3)), np.full(len(V), 2)))
    return out


def veil(bd, Q, ruck=.50):
    """cloth over the hair, falling to the shoulders and the back; front open at the face"""
    (hx, hy, hz), L = P.head_info(bd); s = L / .143; zs = bd.joint("upperarm01.L")[2]; zh = (zs - hz) / L
    zh = max(-1.05, min(-.70, zh)); prof = [(.001, 1.14), (.050, 1.12), (.084, 1.04), (.097, .90), (.100, .70), (.098, .40), (.100, .0), (.106, -.40), (.118, -.64), (.142, -.80), (.178, zh + .02), (.200, zh - .08)]
    def win(a, zz):
        d = ((a + pi) % (2 * pi)) - pi + pi / 2; return abs(d) < 1.0 and -.58 < zz < .52
    return [shell(bd, prof, n=48, ob=1.12, fold=.03, k=6, window=win, cy=.0)]


def diadem(bd, Q, hr_V, col=(.92, .90, .85), w=.010):
    (hx, hy, hz), L = P.head_info(bd); R = bd.R["head"]; c = R @ np.array([0, hy + .012, hz + L * .66]) + bd.T["head"]
    return [I.band(I.tree([(Q[:B.NB], B.BODY_F), (hr_V[0], hr_V[1])]), c, R @ np.array([1., 0, 0]), R @ np.array([0, 1., .16]), w, n=56, off=.006, col=col, mask=0)]


def wreath(bd, Q):
    (hx, hy, hz), L = P.head_info(bd); s = L / .143; pts = []
    for a in np.linspace(0, 2 * pi, 64, endpoint=False): pts.append([hx + .102 * s * cos(a), hy + .012 * s + .118 * s * sin(a), hz + L * (.70 + .02 * sin(7 * a))])
    pts.append(pts[0]); V, F, c, m = I.tube(head_world(bd, pts), .008, 6, LEAF, 0); return [(V, F, c, m)]


def earrings(bd, Q):
    (hx, hy, hz), L = P.head_info(bd); s = L / .143; out = []
    for sg in (1, -1):
        c = np.array([hx + sg * .079 * s, hy + .005 * s, hz - L * .14]); t = np.linspace(0, 2 * pi, 12)
        pts = np.array([c + [0, .011 * s * cos(a), -.011 * s * (1 + sin(a))] for a in t]); out.append(I.tube(head_world(bd, pts), .0022, 4, GOLD, 0))
    return out


def lunula(bd, Q, cloths):
    """gold cord round the neck with a crescent pendant (lunula) on the breast"""
    nk = bd.joint("neck01"); s = s_of(bd); t = I.tree([(Q[:B.NB], B.BODY_F)] + cloths); from mathutils import Vector
    hit = t.ray_cast(Vector((nk[0], nk[1] - 1, nk[2] - .075 * s)), Vector((0, 1, 0)), 2)[0]; p = np.array(hit if hit else nk) + [0, -.007, 0]
    cord = np.array([p + [sg * .07 * s * (1 - u) ** .8, .05 * s * (1 - u) ** 1.4 if False else 0, .075 * s * (1 - u) ** 1.2] for sg, u in [(-1, k / 8) for k in range(8)] + [(1, 1 - k / 8) for k in range(1, 9)]])
    arc = np.array([p + [.026 * sin(a), -.002, -.026 * cos(a) - .012] for a in np.linspace(-1.9, 1.9, 14)]); return [I.tube(cord, .0022, 4, GOLD, 0), I.tube(arc, .0045, 5, GOLD, 0)]


def figure(kind, pose, tun=None, over=None, cloak=False, head=None, style="short", haircol=HAIR_D, jewel=False, crown=None, prop=None, **kw):
    bd, parts = P.figure(kind, pose, tun=tun, over=over, cloak=cloak, style=style, haircol=haircol, belt=kw.pop("belt", 1.06), **kw)
    Q = bd.pose(B.pose(bd, **pose)); hr = next((p for p in parts if len(p) > 3 and len(p[3]) and (p[3] == 4).all()), None); cl = [(p[0], p[1]) for p in parts if len(p) > 3 and (p[3] == 1).any() | (p[3] == 2).any()]
    if head in ("wickel", "tuch"): parts = [p for p in parts if p is not hr] + turban(bd, Q, head)
    elif head == "schleier": parts += veil(bd, Q)
    if crown == "diadem" and hr: parts += diadem(bd, Q, hr)
    if crown == "kranz": parts += wreath(bd, Q)
    if jewel: parts += earrings(bd, Q) + lunula(bd, Q, cl)
    if prop: parts += prop(bd, Q, cl)
    return bd, parts


def himation(t): return .36 + .10 * cos(t)
def palla(t): return .45 + .10 * cos(t)


def stab(h=1.45):
    def f(bd, Q, cl): a = I.hand(bd, "R"); return [I.tube([[a[0], a[1], .01], [a[0], a[1], a[2] + .10]], .013, 8, WOOD)]
    return f


def hammer(bd, Q, cl):
    h = I.hand(bd, "R"); return [I.tube([h + [0, 0, -.12], h + [0, -.02, .06]], .012, 6, WOOD), I.tube([h + [-.05, -.02, .075], h + [.05, -.02, .075]], .028, 7, [.45, .45, .47], 0)]


def krug(bd, Q, cl):
    """plain clay jug with two handles (shape assumed; colour = fired clay)"""
    h = I.hand(bd, "L"); clay = [.62, .36, .22]; pr = [(.001, 0), (.07, .0), (.13, .08), (.16, .20), (.14, .32), (.08, .40), (.06, .46), (.075, .52), (.001, .52)]; pr = [(r * .78, z * .78) for r, z in pr]
    out = [I.lathe(pr, 22, at=h + [0, -.02, .02], col=clay)]
    for sg in (1, -1): out.append(I.tube([h + [sg * .05, -.02, .02 + .36 - k * .04] + np.array([sg * (.03 + .055 * sin(k * .6)), 0, 0]) for k in range(6)], .012, 6, clay))
    return out


def korb(bd, Q, cl):
    h = I.hand(bd, "R"); v = I.lathe([(.07, -.05), (.12, 0), (.14, .07), (.13, .10)], 18, at=h + [0, -.05, .05], col=[.62, .46, .25]); return [v]


SIT = dict(legL=(84, 8), legR=(84, 7), kneeL=84, kneeR=84, at=(0, 0, -.43))
STAND = {
    "haendler": ("man", dict(legL=(-6, 5), legR=(8, 5), kneeR=6, armL=(10, -4, 0), elbL=22, armR=(48, 62, 0), elbR=14, curlR=6, spine=(0, 0, -8), head=(-3, 0, -14)), dict(tun=.40, cloak=True, head="wickel", style="bald")),
    "buerger": ("man", dict(legL=(5, 5), legR=(-3, 4), armL=(14, 8, 20), elbL=88, armR=(10, 8, 0), elbR=25, head=(0, 0, -12)), dict(tun=.28, over=himation, style="short", crown="diadem")),
    "priester": ("man", dict(legL=(3, 5), legR=(-2, 5), armL=(14, 10, 20), elbL=84, armR=(12, 14, 0), elbR=40, spine=(4, 0, 0), head=(-2, 0, 8)), dict(tun=.14, over=himation, style="short", crown="kranz", haircol=HAIR_D)),
    "steinmetz": ("strong", dict(legL=(-4, 5), legR=(6, 5), kneeR=8, armL=(12, 4, 0), elbL=40, armR=(40, 30, 0), elbR=70, curlR=40, spine=(5, 0, 0), head=(4, 0, 6)), dict(tun=.52, head="tuch", style="bald", prop=hammer, belt=1.02)),
    "alter": ("old", dict(legL=(3, 5), legR=(-2, 5), armL=(14, 10, 20), elbL=78, armR=(14, 24, 0), elbR=58, curlR=46, spine=(13, 0, 0), head=(-4, 0, 12)), dict(tun=.28, cloak=True, head="tuch", style="bald", haircol=HAIR_G, prop=stab())),
    "frau_schleier": ("woman", dict(armL=(12, 22, 20), elbL=72, armR=(12, 20, 20), elbR=80, legR=(4, 4), kneeR=6, head=(4, 0, -20)), dict(tun=.05, over=palla, head="schleier", style="bun", jewel=True)),
    "frau_krug": ("woman", dict(armL=(14, 40, 10), elbL=70, armR=(12, 12, 20), elbR=40, legL=(-4, 4), legR=(5, 4), kneeR=8, head=(2, 0, 8)), dict(tun=.05, head="schleier", style="bun", prop=krug)),
    "frau_markt": ("woman", dict(armL=(12, 22, 20), elbL=72, armR=(12, 18, 20), elbR=96, legR=(5, 4), kneeR=8, head=(6, 0, 15)), dict(tun=.05, over=palla, head="schleier", style="bun", prop=korb, jewel=True)),
    "kind": ("child", dict(legL=(8, 5), legR=(-8, 4), kneeR=8, armL=(14, 25, 0), elbL=35, armR=(20, -10, 0), elbR=20, head=(-10, 0, 10)), dict(tun=.52, style="short", haircol=(.12, .08, .05))),
    "sitz_haendler": ("man", dict(SIT, armL=(14, 28, 10), elbL=48, armR=(14, 26, 10), elbR=52, spine=(10, 0, 0), head=(-6, 0, 8)), dict(tun=.40, head="wickel", style="bald")),
    "sitz_frau": ("woman", dict(SIT, at=(0, 0, -.40), armL=(12, 26, 20), elbL=58, armR=(12, 30, 20), elbR=50, spine=(6, 0, 0), head=(-4, 0, -10)), dict(tun=.05, over=palla, head="schleier", style="bun", jewel=True)),
}


def stand(name):
    kind, pose, o = STAND[name]; bd = B.make(kind); pose = pose if name.startswith("sitz") else I.grounded(bd, pose); return figure(kind, pose, **o)[1]


N = 28
WALK = {"geht_mann": ("man", dict(tun=.40, head="wickel", style="bald")), "geht_frau": ("woman", dict(tun=.06, head="schleier", style="bun", belt=1.2)), "geht_mann2": ("strong", dict(tun=.50, head="tuch", style="bald"))}


def gait(ph, k=1.0):
    p = {}
    for S, q in (("L", ph), ("R", ph + pi)):
        A = 21 * k; p["leg" + S] = (A * cos(q) + 2, 3); p["knee" + S] = 5 + 50 * k * max(0, -sin(q - .35)) ** 1.4 + 9 * max(0, sin(q + .2)) ** 3; p["foot" + S] = -14 * max(0, -cos(q)) ** 2 * (sin(q) > -.6) + 10
        p["arm" + S] = (8, -20 * k * cos(q) + 2, 0); p["elb" + S] = 18 + 12 * max(0, -cos(q))
    p["spine"] = (3, 0, 5 * cos(ph)); p["head"] = (-2, 0, -4 * cos(ph)); return p


def walk(name):
    kind, o = WALK[name]; bd = B.make(kind); f = P.head_info(bd)[0][2] / 1.557; k = 1.0 if kind != "woman" else .85; move = 34; total = move + 2 * N
    path = lambda fr: I.grounded(bd, gait(2 * pi * (fr - move) / N, k)); belt = o.get("belt", 1.06)
    g = C.tunic(bd, o["tun"] * f); out = C.sim(bd, None, g, belt=(belt * f, .045 * f, .6), frames=total, move=move, path=path, friction=10)
    cm = np.full(len(g[0]), 1); cc = np.ones((len(g[0]), 3)); b = np.abs(g[0][:, 2] - belt * f) < .016 * f; cc[b] = [.25, .13, .07]; cm[b] = 0
    fr = list(range(total - N + 1, total + 1, 2)); poses = [bd.pose(B.pose(bd, **path(i))) for i in fr]; cl = [P.smooth(out[i], g[1], 4) for i in fr]
    zr = np.where(bd.V[:B.NB, 2] > bd.head["neck01"][2] - .06, .03, .12); c, m = P.skin_colour(bd); vis = np.zeros(B.NB, bool); allp = []
    for i, Q in enumerate(poses):
        bd.pose(B.pose(bd, **path(fr[i]))); c2, m2 = c.copy(), m.copy(); sh = P.shoes(bd, Q, c2, m2); vis |= P.visible(Q[:B.NB], B.BODY_F, [(cl[i], g[1])], zr=zr)
        gear = turban(bd, Q, o["head"]) if o["head"] in ("wickel", "tuch") else veil(bd, Q, .38)
        allp.append((Q, sh, P.eyes(bd, Q), gear))
    vis = P.grow(vis, B.BODY_F, 1); _, Fb, u = P.take(poses[0][:B.NB], B.BODY_F, vis); st = lambda get: np.stack([get(i) for i in range(len(fr))])
    parts = [(st(lambda i: cl[i]), g[1], cc, cm), (st(lambda i: allp[i][0][u]), Fb, c2[u], m2[u])]; e = allp[0][2]; parts.append((st(lambda i: allp[i][2][0]), e[1], e[2], e[3]))
    for j, gp in enumerate(allp[0][3]): parts.append((st(lambda i: allp[i][3][j][0]), gp[1], gp[2], gp[3]))
    for j in (0, 1): s = allp[0][1][j]; parts.append((st(lambda i: allp[i][1][j][0]), s[1], s[2], s[3]))
    return parts


def preview(out, names):
    """one PNG of the given pickles side by side (Workbench render, vertex colours: tunic ochre, cloak red-brown, skin, hair)"""
    import bpy
    pal = {0: None, 1: (.80, .68, .42), 2: (.62, .30, .20), 3: (.78, .56, .42), 4: (.12, .08, .06)}
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "VERTEX"
    sc.render.resolution_x, sc.render.resolution_y = 380 * len(names), 640; sc.render.film_transparent = False; sc.world = bpy.data.worlds.new("w"); sc.world.color = (.85, .88, .92)
    for k, n in enumerate(names):
        for t, part in enumerate(pickle.load(open(f"{out}/{n}.pkl", "rb"))):
            V, F, c, m = part[:4]; V = np.asarray(V); V = V[0] if V.ndim == 3 else V; V = V + [k * 1.0, 0, 0]; col = np.array(c, float).copy()
            for mk, pc in pal.items():
                if pc: col[np.asarray(m) == mk] = col[np.asarray(m) == mk] * pc
            me = bpy.data.meshes.new(f"{n}{t}"); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.update(); at = me.color_attributes.new("c", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.c_[col, np.ones(len(col))].ravel())
            ob = bpy.data.objects.new(f"{n}{t}", me); sc.collection.objects.link(ob)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.9 * max(1, len(names) * .62)
    cam.location = ((len(names) - 1) * .5, -6, .92); cam.rotation_euler = (pi / 2, 0, 0); sc.render.filepath = f"{out}/preview.png"; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    out, names = sys.argv[1], sys.argv[2:]
    if names[:1] == ["preview"]: preview(out, names[1:])
    elif names == ["pack"]:
        D = os.path.abspath(os.path.join(FIG, "data")); sys.argv = [sys.argv[0], out, D, "none"]; import pack as K
        ld = lambda n: pickle.load(open(f"{out}/{n}.pkl", "rb")); p = K.Pack(); p.add("geht_mann", ld("geht_mann"), [11000, 2600, 550]); p.save(f"{D}/nabataer_walker.bin"); p = K.Pack()
        for n in ("geht_frau", "geht_mann2"): p.add(n, ld(n), [4200, 1400, 380])
        for n in STAND: p.add(n, ld(n), [9000, 2300, 380])
        p.save(f"{D}/nabataer_people.bin")
    else:
        for n in names or list(STAND) + list(WALK):
            q = walk(n) if n in WALK else stand(n); pickle.dump(q, open(f"{out}/{n}.pkl", "wb")); print(n, sum(len(x[2]) for x in q), flush=True)
