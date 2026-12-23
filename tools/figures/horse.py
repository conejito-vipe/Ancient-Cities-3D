"""Horse for riders, chariots and statues: Poly Haven "Horse Statue 01" (CC0), a rearing horse. The base and tail are cut off,
a simple rig is laid through trunk, neck and legs, and the horse is posed standing, walking or galloping. Faces -y, z up, metres."""
import os

import bpy
import numpy as np

import body as B

J = {  # joints in the side plane of the source (x to the back, z up; unit = height of the statue)
    "fn": [(-.150, .600), (-.255, .625), (-.305, .540), (-.300, .455)],
    "ff": [(-.150, .625), (-.270, .675), (-.350, .605), (-.372, .558)],
    "hn": [(.190, .430), (.080, .345), (.170, .205), (.090, .140), (.035, .088)],
    "hf": [(.190, .430), (.080, .345), (.128, .205), (.020, .163), (-.035, .100)],
}
RHO = 41                                                         # turns the rearing trunk level
POSES = {  # directions of the leg segments in degrees (facing -x: 180 = forward, -90 = down); trunk, neck, head turns
    "stand": dict(fn=(-90, -89, -125), ff=(-88, -90, -125), hn=(-112, -60, -89, -125), hf=(-106, -56, -86, -122), trunk=0, long=1.3, neck=-6, head=8, tail=0),
    "walk": dict(fn=(-116, -108, -140), ff=(-72, -62, -85), hn=(-100, -44, -76, -100), hf=(-126, -76, -104, -135), trunk=0, long=1.3, neck=0, head=4, tail=10),
    "gallop": dict(fn=(-158, -122, -110), ff=(-140, -88, -60), hn=(-96, -42, -58, -70), hf=(-104, -34, -48, -60), trunk=-9, long=1.12, neck=8, head=-6, tail=45),
    "rear": dict(fn=None, ff=None, hn=None, hf=None, trunk=-41, neck=0, head=0, tail=5),
}


def _load():
    f = os.path.join(B.SRC, "horse.npz")
    if not os.path.exists(f):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(B.SRC, "horse_statue_01/horse_statue_01.gltf"))
        import bmesh
        o = [o for o in bpy.data.objects if o.type == "MESH"][0]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.verts.ensure_lookup_table()
        V = np.array([o.matrix_world @ v.co for v in bm.verts]) / .22; F = [[v.index for v in p.verts] for p in bm.faces]
        keep = (V[:, 2] > .095) & ~((V[:, 0] > .285) & (V[:, 2] > .33) & (V[:, 2] < .40)); par = list(range(len(V)))

        def fd(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        F = [f for f in F if all(keep[i] for i in f)]
        for q in F:
            for a in q[1:]: par[fd(a)] = fd(q[0])
        r = np.array([fd(i) for i in range(len(V))]); u, n = np.unique(r, return_counts=True); k = r == u[n.argmax()]
        bm2 = bmesh.new(); m = {i: bm2.verts.new(V[i]) for i in np.nonzero(k)[0]}
        for q in F:
            if k[q[0]]: bm2.faces.new([m[i] for i in q])
        bmesh.ops.holes_fill(bm2, edges=[e for e in bm2.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(bm2, faces=[p for p in bm2.faces if len(p.verts) > 4]); bm2.verts.index_update()
        np.savez(f, V=np.array([v.co for v in bm2.verts]), F=np.array([[v.index for v in p.verts] + ([p.verts[2].index] if len(p.verts) == 3 else []) for p in bm2.faces]))
    d = np.load(f); return d["V"], [list(dict.fromkeys(q)) for q in d["F"].tolist()]


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def rot2(P, c, deg):
    a = np.radians(deg); c = np.asarray(c, float); d = P - c
    return np.stack([d[:, 0] * np.cos(a) - d[:, 1] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 1] * np.cos(a)], 1) + c


def horse(pose="stand", withers=1.42, tail=True):
    """Returns V, F, part (0 coat, 1 mane, 2 hoof, 3 tail, 4 muzzle/eye) and the saddle point"""
    V, F = _load(); V = V.copy(); K = POSES[pose]; P = V[:, [0, 2]]; y = V[:, 1]
    # mane: spikes that flare off the neck are laid closer to it
    ax0, ax1 = np.array([.035, .66]), np.array([-.09, .90]); t = np.clip(((P - ax0) @ (ax1 - ax0)) / ((ax1 - ax0) @ (ax1 - ax0)), 0, 1.0); near = ax0 + t[:, None] * (ax1 - ax0)
    mane = (((P - near) @ np.array([.89, .46])) > .012 + .045 * (1 - t)) & (P[:, 1] > .70) & (P[:, 0] > -.21)
    d = np.concatenate([P - near, (y + .035 * t)[:, None]], 1); r = np.linalg.norm(d, axis=1); lim = .062 - .012 * t; f = np.where(mane & (r > lim), (lim + (r - lim) * .42) / np.maximum(r, 1e-6), 1)
    P = np.where(mane[:, None], near + d[:, :2] * f[:, None], P); over = P[:, 1] - (.905 + .5 * (P[:, 0] + .12)); lock = (P[:, 0] < -.085) & (over > 0); P[lock] -= np.array([.45, 1])[None] / 1.1 * (over[lock] * .72)[:, None];  y = np.where(mane, -.035 * t + d[:, 2] * f, y); y[lock] = -.06 + (y[lock] + .06) * .55; mane = mane | lock
    Q = P.copy(); hoof = np.zeros(len(V), bool); info = {}
    # trunk first, legs follow it; everything below in the turned frame
    c0 = np.array([.12, .45]); turn = RHO + K["trunk"]; T = rot2(P, c0, turn)
    # neck and head
    nw = ss(.64, .80, P[:, 1] + .25 * P[:, 0]); neckp = rot2(np.array([[-.02, .66]]), c0, turn)[0]; T = T + nw[:, None] * (rot2(T, neckp, K["neck"]) - T)
    headp = np.array([-.115, .885]); hw = ss(-.085, -.15, P[:, 0]) * (P[:, 1] > .72); hp = rot2(rot2(headp[None], c0, turn), neckp, K["neck"])[0]; T = T + hw[:, None] * (rot2(T, hp, K["head"]) - T)
    Q = T
    for leg, j in J.items():
        j = np.array(j); side = (V[:, 1] < 0) if leg[1] == "n" else (V[:, 1] >= 0)
        if leg[0] == "f": m = ss(-.118, -.178, P[:, 0]) * (P[:, 1] < .715) * (P[:, 1] > .43) * side; root = 0
        else:
            u = (j[1] - j[0]) / np.linalg.norm(j[1] - j[0]); m = np.maximum(ss(.41, .30, P[:, 1]) * (P[:, 0] < .215), 0) * side; root = 1
        if K[leg] is None:
            tip = np.linalg.norm(P - j[-1], axis=1) < .035; hoof |= side & tip; continue
        # position of every vertex along the chain
        seg = j if leg[0] == "f" else j[1:]; ang = K[leg] if leg[0] == "f" else K[leg][1:]
        jt = rot2(j, c0, turn)
        if leg[0] == "h":                                        # thigh: turns with the hip, fading into the croup
            a0 = np.degrees(np.arctan2(*(jt[1] - jt[0])[::-1])); dh = (K[leg][0] - a0 + 180) % 360 - 180
            th = ss(.485, .30, P[:, 1] - .15 * (P[:, 0] - .08)) * side; T2 = rot2(Q, jt[0], dh); Q = Q + th[:, None] * (T2 - Q); jt = np.vstack([jt[:1], rot2(jt[1:], jt[0], dh)])
        jj = jt if leg[0] == "f" else jt[1:]; D = np.array([np.linalg.norm(P - (seg[i] + np.clip(((P - seg[i]) @ (seg[i + 1] - seg[i])) / ((seg[i + 1] - seg[i]) @ (seg[i + 1] - seg[i])), 0, 1)[:, None] * (seg[i + 1] - seg[i])), axis=1) for i in range(3)])
        w = np.exp(-(D / .013) ** 2 + (D.min(0) / .013) ** 2); w /= w.sum(0)
        new = np.zeros_like(Q); p0 = jj[0].copy(); long = (K.get('long', 1.0) if leg[0] == 'f' else 1.0); base = T if leg[0] == "f" else rot2(T, jt[0], dh)
        for i in range(3):
            a0 = np.degrees(np.arctan2(*(jj[i + 1] - jj[i])[::-1])); da = (ang[i] - a0 + 180) % 360 - 180
            u = np.array([np.cos(np.radians(ang[i])), np.sin(np.radians(ang[i]))]); lo = long if i < 2 else 1; e = rot2(base, jj[i], da) - jj[i]; e = e + np.outer((e @ u) * (lo - 1), u)
            new += w[i][:, None] * (e + p0); L = np.linalg.norm(jj[i + 1] - jj[i]) * lo; p0 = p0 + L * np.array([np.cos(np.radians(ang[i])), np.sin(np.radians(ang[i]))])
        Q = Q + m[:, None] * (new - Q)
        hoof |= (m > .9) & (((P - seg[3]) @ (seg[2] - seg[3])) / np.linalg.norm(seg[2] - seg[3]) < .026)
    wz = rot2(np.array([[.035, .655]]), c0, turn)[0]; zmin = Q[:, 1].min(); s = withers / ((wz[1] - zmin) if pose in ("stand", "walk") else .60)
    O = np.stack([(y + .005) * s, (Q[:, 0] - .06) * s, (Q[:, 1] - zmin) * s], 1); part = np.where(mane, 1, np.where(hoof, 2, 0))
    sad = rot2(np.array([[.085, .60]]), c0, turn)[0]; sad = np.array([0, (sad[0] - .06) * s, (sad[1] - zmin) * s])
    if tail:
        r = rot2(np.array([[.288, .425]]), c0, turn)[0]; r = np.array([0, (r[0] - .06) * s, (r[1] - zmin) * s]); V2, F2 = _tail(r, K["tail"], s / 1.42 * .62 if False else withers / 1.42); F = F + [[i + len(O) for i in q] for q in F2]; O = np.vstack([O, V2]); part = np.r_[part, np.full(len(V2), 3)]
    return O, F, part, sad


def _tail(r, lift, k, n=22, m=20):
    """Tail of twisted strands, hanging or streaming"""
    V, F = [], []; p = r + np.array([0, -.06, -.01]) * k; a = np.radians(-28 + lift)
    for i in range(n + 1):
        t = i / n; a += (np.radians(-86 + lift * .9) - a) * .22; d = np.array([0, np.cos(a), np.sin(a)]); e = np.array([0, -np.sin(a), np.cos(a)])
        w = (.030 + .062 * np.sin(np.pi * min(1, t * 1.15) ** .8) * (1 - t * .35)) * k * (1 if i < n else .45)
        for j in range(m):
            b = 2 * np.pi * j / m; g = 1 + .20 * np.sin(5 * b + 5 * t) * min(1, 3 * t) + .10 * np.sin(8 * b - 7 * t) * t
            V.append(p + np.array([1, 0, 0]) * w * g * np.cos(b) + e * w * .8 * g * np.sin(b))
        p = p + d * .042 * k
    for i in range(n):
        for j in range(m): F.append([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j])
    F += [[(n) * m + j for j in range(m)]]
    return np.array(V), F
