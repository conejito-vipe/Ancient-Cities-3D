"""Assembles dressed figures: skin with painted face, hair, shoes, simulated clothes. Every part is (V, F, colour, mask).
mask: 0 fixed colour, 1 first cloth colour, 2 second cloth colour, 3 skin tone, 4 hair tone (tinted per person in the viewer)."""
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from scipy.spatial import cKDTree as KDTree

import body as B
import cloth as C

SKIN = np.array([.80, .58, .44])


def normals(V, F):
    N = np.zeros_like(V)
    for k in (3, 4):
        f = np.array([q for q in F if len(q) == k])
        if len(f):
            n = np.cross(V[f[:, 2]] - V[f[:, 0]], V[f[:, k - 1]] - V[f[:, 1]])
            for j in range(k): np.add.at(N, f[:, j], n)
    return N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]


def smooth(V, F, n=3, a=.5, b=-.52):
    E = np.unique(np.sort(np.array([(q[i], q[(i + 1) % len(q)]) for q in F for i in range(len(q))]), 1), axis=0); d = np.bincount(E.ravel(), minlength=len(V))[:, None]
    bd = np.zeros(len(V), bool); from collections import Counter
    c = Counter(tuple(sorted((q[i], q[(i + 1) % len(q)]))) for q in F for i in range(len(q)))
    for e, k in c.items():
        if k == 1: bd[list(e)] = True
    for _ in range(n):
        for w in (a, b):
            S = np.zeros_like(V); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(S, E[:, 1], V[E[:, 0]]); V = V + np.where(bd, w * .3, w)[:, None] * (S / np.maximum(d, 1) - V)
    return V


def relax_border(V, F, n=14):
    """Evens out the jagged rim of a cut surface"""
    from collections import Counter
    c = Counter(tuple(sorted((q[i], q[(i + 1) % len(q)]))) for q in F for i in range(len(q))); nb = {}
    for (a, b), k in c.items():
        if k == 1: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    i = np.array([a for a in nb if len(nb[a]) == 2]); j = np.array([nb[a] for a in i]); V = V.copy()
    for _ in range(n): V[i] = V[i] * .5 + V[j].mean(1) * .5
    return V


def take(V, F, ok):
    """Faces whose vertices are all in ok"""
    F = [q for q in F if all(ok[i] for i in q)]; u = np.unique([i for q in F for i in q]); m = {int(a): k for k, a in enumerate(u)}
    return V[u], [[m[i] for i in q] for q in F], u


def visible(V, F, cloths, zr=None, reach=.12):
    """Skin vertices not covered by cloth"""
    vis = np.zeros(len(V), bool)
    N = normals(V, F)
    trees = [BVHTree.FromPolygons([tuple(v) for v in c], [tuple(q) for q in f]) for c, f in cloths]
    for i in range(len(V)):
        p, n = Vector(V[i] - N[i] * .012), Vector(N[i]); vis[i] = not any(t.ray_cast(p, n, reach if zr is None else zr[i])[0] for t in trees)
    return vis


def grow(ok, F, n=1):
    ok = ok.copy()
    for _ in range(n):
        a = [i for q in F if any(ok[j] for j in q) for i in q]; ok[a] = True
    return ok


def head_info(bd):
    z0 = bd.head["head"]; top = bd.V[:B.NB, 2].max(); return z0, top - z0[2]


def noise(P, f, s=0):
    q = P * f; return (np.sin(q[:, 0] * 1.7 + 1.3 * np.sin(q[:, 1] + s) + s) + np.sin(q[:, 1] * 2.1 + 1.1 * np.sin(q[:, 2] * 1.3)) + np.sin(q[:, 2] * 1.9 + 1.7 * np.sin(q[:, 0] * .9 + 2 * s))) / 3


def skin_colour(bd):
    """Painted in the rest pose: lips, brows, cheeks, nails left out"""
    R = bd.V[:B.NB]; c = np.tile(SKIN, (B.NB, 1)); m = np.full(B.NB, 3); s = head_info(bd)[1] / .143
    ex, _, ez = bd.head["eye.L"]; x = np.abs(R[:, 0]); front = R[:, 1] < bd.head["eye.L"][1] - .003
    lip = C.limb_mask(bd, ["oris"]) & (np.abs(R[:, 2] - (ez - .062 * s)) < .0095 * s) & (x < .023 * s) & front; c[lip] = c[lip] * [.86, .62, .62]
    dz = R[:, 2] - ez - (.0205 - .10 * np.maximum(0, x - .035)) * s; brow = (np.abs(dz) < .0042 * s) & (x > .012 * s) & (x < .050 * s) & front; c[brow] = [.16, .10, .06]; m[brow] = 4
    lid = (np.hypot(x - ex, (R[:, 2] - ez) * 1.5) < .017 * s) & front; c[lid] *= [.86, .80, .78]
    return c, m


def eyes(bd, Q):
    u = sorted({i for q in B.EYES for i in q}); k = {a: n for n, a in enumerate(u)}; V = Q[u]; R = bd.V[u]; col = np.tile([.88, .86, .82], (len(u), 1))
    for sg in (1, -1):
        s = R[:, 0] * sg > 0; q = R[s]; c = q.mean(0); f = q[:, 1].min(); r = np.hypot(q[:, 0] - c[0], q[:, 2] - c[2]); h = np.ptp(q[:, 0]) / 2
        cc = col[s]; fr = q[:, 1] < c[1]; cc[fr & (r < h * .52)] = [.22, .13, .07]; cc[fr & (r < h * .22)] = [.02, .02, .02]; col[s] = cc
    return V, [[k[i] for i in q] for q in B.EYES], col, np.zeros(len(u), int)


def hair(bd, Q, style="short", col=(.10, .065, .04)):
    R = bd.V[:B.NB]; N = normals(Q[:B.NB], B.BODY_F); (hx, hy, hz), L = head_info(bd); s = L / .143; dz = (R[:, 2] - hz) / L; y = (R[:, 1] - hy) / s; x = np.abs(R[:, 0]) / s
    ear = (x > .0685) & (dz < .62) & (y < .035) & (y > -.035)
    low = {"short": .06, "bun": .10, "long": -.10, "bald": .06}[style]; brow = {"short": .56, "bun": .60, "long": .60, "bald": 9}[style]
    ok = (dz > low) & ((y > .004 - .050 * np.clip((dz - .12) / .30, 0, 1)) | (dz > brow - 4.5 * np.maximum(0, x - .048))) & ~ear
    if style == "bald": ok &= dz < .74
    V, F, u = take(Q[:B.NB], B.BODY_F, ok)
    if not F: return None
    bm = bmesh.new(); lr = bm.verts.layers.float_vector.new("r"); ln = bm.verts.layers.float_vector.new("n")
    vs = [bm.verts.new(v) for v in V]; [bm.faces.new([vs[i] for i in q]) for q in F]; bm.verts.index_update()
    for i, v in enumerate(vs): v[lr] = R[u[i]]; v[ln] = N[u[i]]
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); bm.verts.index_update()
    P = np.array([v.co for v in bm.verts]); r = np.array([v[lr] for v in bm.verts]); n = np.array([v[ln] for v in bm.verts]); n /= np.linalg.norm(n, axis=1)[:, None]; F = [[v.index for v in f.verts] for f in bm.faces]
    edge = np.array([v.is_boundary for v in bm.verts]); dist = np.where(edge, 0, 9)
    for _ in range(5):
        for e in bm.edges:
            a, b = e.verts[0].index, e.verts[1].index; dist[a] = min(dist[a], dist[b] + 1); dist[b] = min(dist[b], dist[a] + 1)
    q = r / s
    if style in ("short", "bald"): lock = np.abs(np.sin(q[:, 0] * 95 + 3 * np.sin(q[:, 2] * 60) + 60 * q[:, 1])) ; h = .0045 + .0055 * lock + .003 * noise(q, 120)
    else: lock = np.abs(np.sin(q[:, 1] * 150 + 40 * np.abs(q[:, 0]) + 2.0 * np.sin(q[:, 2] * 50))); h = .011 + .0045 * lock + .002 * noise(q, 90) - .006 * np.exp(-(q[:, 0] / .004) ** 2) * (q[:, 2] > hz / s + .09)
    P = relax_border(P, F, 6); P = P + n * (h * s * np.clip((dist + .15) / 2.2, 0, 1))[:, None]; c = np.array(col)[None] * (.62 + .6 * lock)[:, None]; parts = [(P, F, c)]
    bm.free()
    if style in ("bun", "long"):                              # knot at the back of the head
        Rh, Th = bd.R["head"], bd.T["head"]; ce = np.array([0, hy + (.098 if style == "bun" else .092) * s, hz + L * (.42 if style == "bun" else .16)]); V2, F2, c2 = [], [], []
        for i in range(17):
            for j in range(28):
                a, b = np.pi * i / 16, 2 * np.pi * j / 28; g = 1 + .10 * np.sin(4 * b + 3.5 * a * 2); V2.append(ce + np.array([.038 * np.sin(a) * np.cos(b) * g, .030 * np.cos(a), .036 * np.sin(a) * np.sin(b) * g]) * s); c2.append(np.array(col) * (.75 + 1.5 * (g - .9)))
        F2 = [[i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j] for i in range(16) for j in range(28)]; parts.append((np.array(V2) @ Rh.T + Th, F2, np.array(c2)))
    V, F, c = [], [], []; o = 0
    for a, f, k in parts: V.append(a); F += [[i + o for i in q] for q in f]; c.append(k); o += len(a)
    V = np.vstack(V); return V, F, np.vstack(c), np.full(len(V), 4)


def shoes(bd, Q, c, m, kind="sandal"):
    """Soles as solids; straps or leather painted on the foot"""
    R = bd.V[:B.NB]; parts = []; L = np.array([.27, .15, .08])
    for S, sg in (("L", 1), ("R", -1)):
        f = C.limb_mask(bd, ["foot." + S, "toe"]) & (R[:, 0] * sg > 0) & (R[:, 2] < .16); sole = f & (R[:, 2] < .012); foot = np.nonzero(f)[0]
        y = R[foot, 1]; t = (y - y.min()) / np.ptp(y); z = R[foot, 2]
        strap = ((np.abs(t - .20) < .035) | (np.abs(t - .42) < .03) | (np.abs(z - .078) < .008) | ((np.abs(R[foot, 0] - R[foot, 0].mean()) < .007) & (t < .55))) if kind == "sandal" else z < .115
        i = foot[strap]; c[i] = L * (1 if kind == "sandal" else [1.25, .8, .7]); m[i] = 0
        RR, TT = bd.R["foot." + S], bd.T["foot." + S]; from mathutils.geometry import convex_hull_2d
        P = R[f & (R[:, 2] < .05)][:, :2]; h = P[convex_hull_2d([tuple(p) for p in P])]; ce = h.mean(0); h = ce + (h - ce) * 1.06; n = len(h)
        V = np.vstack([np.c_[h, np.full(n, .006)], np.c_[h, np.full(n, -.012)]]); F = [[k, k + n, (k + 1) % n + n, (k + 1) % n] for k in range(n)] + [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
        parts.append((V @ RR.T + TT, F, np.tile(L * .7, (2 * n, 1)), np.zeros(2 * n, int)))
    return parts


def figure(kind, pose, tun=None, over=None, over2=None, cloak=False, armour=False, style="short", shoe="sandal", haircol=(.10, .065, .04), static=None, bust=None, belt=1.06, beltw=.60, frames=95, stripe=False):
    """tun = hem height of the tunic (at 1.70 m body height); over/over2 = hem functions of toga or palla"""
    bd = B.make(kind); P = B.pose(bd, **pose); Q = bd.pose(P); body = (Q[:B.NB], B.BODY_F); f = head_info(bd)[0][2] / 1.557; cl = []; parts = []
    if tun is not None:
        g = C.tunic(bd, tun * f, half=.40 if armour else .50); V = C.sim(bd, pose, g, belt=(belt * f, .045 * f, beltw), extra=static, frames=frames); V = smooth(V, g[1], 4)
        c = np.ones((len(V), 3)); m = np.full(len(V), 1); b = np.abs(g[0][:, 2] - belt * f) < .016 * f; c[b] = [.25, .13, .07]; m[b] = 0
        if stripe: q = np.abs(np.abs(g[0][:, 0]) - .11 * f) < .016; c[q] = [.45, .05, .10]; m[q] = 0
        cl.append((V, g[1])); parts.append((V, g[1], c, m))
    for k, hem in enumerate(h for h in (over, over2) if h):
        w = C.wrap(bd, Q, [v for v, _ in cl], hem, margin=.025 + .012 * k, waves=[19, 13][k], amp=[.020, .026][k], slope=[.25, .9][k], ns=[64, 40][k])
        W = C.settle([body] + cl[-1:], w, frames=70, friction=14, bend=.6, tension=25, damp=1.2, pin=list(range(120))); W = smooth(W, w[1], 5); cl.append((W, w[1])); parts.append((W, w[1], np.ones((len(W), 3)), np.full(len(W), 2)))
    if armour:
        a = cuirass(bd, Q); tV, tF = cl[0]; g0 = g[0]; arm = C.limb_mask(bd, ['shoulder', 'upperarm', 'lowerarm']); near = KDTree(Q[:B.NB]).query(tV)[1]; hide = (g0[:, 2] > 1.0 * f) & ~arm[near]; k = [q for q in tF if not all(hide[i] for i in q)]; parts[0] = (relax_border(tV, k, 8), k, parts[0][2], parts[0][3]); parts += a; cl.append((a[0][0], a[0][1]))
    if cloak:
        W, F = mantle(bd, Q, cl); cl.append((W, F)); parts.append((W, F, np.ones((len(W), 3)), np.full(len(W), 2)))
    c, m = skin_colour(bd); sh = shoes(bd, Q, c, m, shoe) if shoe else []
    if bust is None:
        h = hair(bd, Q, style, haircol)
        if h: parts.append(h)
        parts.append(eyes(bd, Q))
    vis = grow(visible(*body, cl, zr=np.where(bd.V[:B.NB, 2] > bd.head['neck01'][2] - .06, .03, .12)), B.BODY_F, 1) if cl else np.ones(B.NB, bool)
    if bust is not None:
        cut = bd.V[:B.NB, 2] > bd.head["neck02"][2] + .012; vis &= ~cut; parts.append(bust_head(bd, bust))
    V, F, u = take(Q[:B.NB], B.BODY_F, vis); parts.append((V, F, c[u], m[u])); parts += sh
    return bd, parts


def bust_head(bd, bust):
    """Marble portrait head (Poly Haven "Marble Bust 01", CC0) set on the neck of a statue"""
    V, F = bust; V2 = place_head(bd, V) @ bd.R["head"].T + bd.T["head"]; return V2, F, np.ones((len(V), 3)), np.zeros(len(V), int)


def place_head(bd, V):
    """V comes normalised: crown at z = 1, chin at 0, centred on the skull"""
    R = bd.V[:B.NB]; (hx, hy, hz), L = head_info(bd); top = hz + L; face = R[(R[:, 2] > hz - .05) & (np.abs(R[:, 0]) < .012)]; chin = bd.tail["jaw"][2] - .012; H = (top - chin) * .98
    sk = R[(R[:, 2] > hz + .5 * L)]; yc = (sk[:, 1].min() + sk[:, 1].max()) / 2
    return V * H + np.array([0, yc, chin - .003])


def cuirass(bd, Q):
    """Muscle cuirass from the torso itself, with two rows of leather strips and shoulder strips"""
    f = head_info(bd)[0][2] / 1.557; R = bd.V[:B.NB]; arm = C.limb_mask(bd, ["upperarm", "lowerarm", "wrist", "finger", "metacarpal"]); hipl = lambda P: (.985 - .05 * np.maximum(0, 1 - np.abs(P[:, 0]) / .12)) * f
    ok = ~arm & (R[:, 2] > hipl(R)) & (R[:, 2] < bd.head["neck01"][2] - .01) & (np.abs(R[:, 0]) < .19 * f); N = normals(Q[:B.NB], B.BODY_F); V, F, u = take(Q[:B.NB] + N * .017, B.BODY_F, ok); V = relax_border(smooth(V, F, 1), F); r = R[u]
    c = np.tile([.75, .75, .75], (len(V), 1)); belt = np.abs(r[:, 2] - 1.10 * f) < .02; c[belt] = [.5, .12, .10]; parts = [(V, F, c, np.zeros(len(V), int))]
    pel = Q[:B.NB][(np.abs(R[:, 2] - .97 * f) < .03) & ~arm]; ce = pel[:, :2].mean(0); th = np.linspace(-np.pi, np.pi, 26, endpoint=False); rad = C._hull_r(pel[:, :2], ce, th) + .022
    Vs, Fs, cs = [], [], []
    for row, (z0, z1, dr) in enumerate(((1.00, .80, .012), (.985, .72, 0))):
        for k, t in enumerate(th + row * np.pi / 26):
            d = np.array([np.cos(t), np.sin(t)]); e = np.array([-d[1], d[0]]); rr = np.interp(t, th, rad, period=2 * np.pi) + dr; w = rr * np.pi / 26 * .93; o = len(Vs)
            for j in range(6):
                q = j / 5; z = (z0 + (z1 - z0) * q) * f; ww = w * (1 if j < 5 else .55); ro = rr + .035 * q
                for sx, off in ((-1, 0), (0, .006), (1, 0)): p = ce + d * (ro + off) + e * sx * ww; Vs.append([p[0], p[1], z]); cs.append([.52, .26, .16] if j < 4 else [.72, .58, .30])
            for j in range(5):
                for i in range(2): a = o + j * 3 + i; Fs.append([a, a + 3, a + 4, a + 1])
    for S, sg in (("L", 1), ("R", -1)):                        # strips over the upper arm
        j0, j1 = bd.joint("upperarm01." + S), bd.joint("upperarm02." + S, end="tail"); ax = (j1 - j0) / np.linalg.norm(j1 - j0); e1 = np.cross(ax, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
        for k in range(11):
            t = 2 * np.pi * k / 11; o = len(Vs)
            for j in range(5):
                q = j / 4; ww = .30 * (1 if j < 4 else .5)
                for i in (-1, 0, 1): b = t + i * ww * .95; p = j0 + ax * (.02 + .15 * q) * f + (e1 * np.cos(b) + e2 * np.sin(b)) * (.068 + .012 * q + .004 * (i == 0)) * f; Vs.append(p); cs.append([.52, .26, .16] if j < 3 else [.72, .58, .30])
            for j in range(4):
                for i in range(2): a = o + j * 3 + i; Fs.append([a, a + 3, a + 4, a + 1])
    parts.append((np.array(Vs), Fs, np.array(cs), np.zeros(len(Vs), int))); return parts


def mantle(bd, Q, cl, nx=44, nz=60, length=1.02):
    """Cloak: hangs from both shoulders down the back"""
    f = head_info(bd)[0][2] / 1.557; a, b = bd.joint("upperarm01.L"), bd.joint("upperarm01.R"); mid = (a + b) / 2; V = []; keep = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u = i / nx * 2 - 1; w = .20 + .10 * min(1, j / 20); x = u * w; back = .125 + .02 * np.sin(u * 22) * min(1, j / 6) - .16 * abs(u) ** 3 * (1 if j < 8 else .6)
            z = .055 - .02 * abs(u) if j == 0 else .055 - j / nz * length; y = back * min(1, .35 + j / 5)
            if j == 0: keep.append(len(V))
            V.append(mid + np.array([x, y, z]) * f)
    F = [[j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1] for j in range(nz) for i in range(nx)]
    W = C.settle([(Q[:B.NB], B.BODY_F)] + cl, (np.array(V), F), frames=60, friction=5, bend=.5, tension=25, pin=keep); return smooth(W, F, 3), F


def bust():
    """Head and neck of the bust, chin at z = 0, crown at z = 1, facing -y"""
    import os
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(B.SRC, "marble_bust_01/marble_bust_01.gltf")); o = [o for o in bpy.data.objects if o.type == "MESH"][0]
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.transform(o.matrix_world); bm.verts.index_update()
    V = np.array([v.co for v in bm.verts]); F = [[v.index for v in p.verts] for p in bm.faces]; V, F, _ = take(V, F, V[:, 2] > BUST[1]); th = np.radians(BUST[3]); R = np.array([[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1]])
    sk = V[V[:, 2] > BUST[0] + .6 * (V[:, 2].max() - BUST[0])]; c = (sk.min(0) + sk.max(0)) / 2; V = (V - [c[0], c[1], BUST[0]]) @ R.T; return V / V[:, 2].max(), F


BUST = (.283, .228, 0, 0)                                      # chin height, cut height, -, turn in degrees (measured on the file)
