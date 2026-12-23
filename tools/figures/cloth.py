"""Clothes as real cloth: panels are sewn round the body in a T pose, then the body moves into its pose while Blender simulates the fabric."""
import bpy
import numpy as np

import body as B

TPOSE = dict(armL=(86, 0, 0), armR=(86, 0, 0), elbL=4, elbR=4, curl=8, legL=(0, 5), legR=(0, 5))


def lerp_pose(a, b, t):
    o = {}
    for k in set(a) | set(b):
        d = 0.0 if k not in ("curl", "elbL", "elbR") else 12
        x, y = a.get(k, 0 if not isinstance(b.get(k), tuple) else tuple([0] * len(b[k]))), b.get(k, d if not isinstance(a.get(k), tuple) else ((8, 0, 0) if k.startswith("arm") else (0, 3)))
        o[k] = tuple(p + (q - p) * t for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * t
    return o


def tunic(bd, bottom, half=0.50, arm=0.25, neck=0.098, nx=46, nz=54, loose=0.19, top=None):
    """Two rectangles sewn at the sides and shoulders, open for neck, arms and hem. Returns V, F, waist rows"""
    V0 = bd.pose(B.pose(bd, **TPOSE)); sh = bd.joint("upperarm01.L")[2]; s = sh / 1.40
    half *= s; arm *= s; neck *= s; loose *= s; zt = sh + 0.085 * s; yc = V0[:B.NB][np.abs(V0[:B.NB, 2] - sh) < .1][:, 1].mean() * .4
    V, idx = [], {}
    xs = np.linspace(-half, half, nx + 1); zs = np.linspace(zt, bottom, nz + 1)
    for side in (0, 1):
        for j, z in enumerate(zs):
            for i, x in enumerate(xs):
                key = (side, j, i)
                shoulder = j == 0 and abs(x) >= neck; seam = i in (0, nx) and z < zt - arm
                if side and (shoulder or seam): idx[key] = idx[(0, j, i)]; continue
                y = loose * np.sqrt(max(0, 1 - (x / half) ** 2)) * min(1, .45 + (zt - z) / (.12 * s))
                if shoulder: y = 0
                elif i in (0, nx) and not seam: y = .05 * s
                zz = z - (0.05 * s * max(0, 1 - abs(x) / neck) ** .5 * max(0, 1 - j / 4) if abs(x) < neck and not side else 0)
                if abs(x) > neck: zz -= 0.0
                idx[key] = len(V); V.append([x, yc + (-y if side == 0 else y), zz])
    F = []
    for side in (0, 1):
        for j in range(nz):
            for i in range(nx):
                q = [idx[(side, j, i)], idx[(side, j + 1, i)], idx[(side, j + 1, i + 1)], idx[(side, j, i + 1)]]
                F.append(q if side == 0 else q[::-1])
    return np.array(V), F


def sim(bd, target, garment, belt=None, frames=95, move=34, extra=None, seatz=None, friction=12, mass=.25, bend=.08, thick=.006, path=None, keep=None, gravity=1.0, seg=6):
    """Moves the body from T pose to `target` and drapes garment=(V,F). belt=(height, half width, shrink). extra=[(V,F)] static colliders. path = function frame -> pose dict after `move`"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames; sc.gravity = (0, 0, -9.81 * gravity)
    keys = sorted(set([1] + list(range(1, move + 1, 3)) + [move] + (list(range(move, frames + 1, 1)) if path else [])))
    me = bpy.data.meshes.new("b"); P0 = bd.pose(B.pose(bd, **TPOSE))[:B.NB]; me.from_pydata([tuple(v) for v in P0], [], B.BODY_F); bo = bpy.data.objects.new("b", me); sc.collection.objects.link(bo)
    bo.shape_key_add(name="Basis")
    for n, f in enumerate(keys):
        if f == 1: continue
        t = min(1, (f - 1) / (move - 1)); t = t * t * (3 - 2 * t)
        p = path(f) if path and f > move else lerp_pose(TPOSE, target if not path else path(move), t)
        k = bo.shape_key_add(name=f"k{f}"); k.data.foreach_set("co", bd.pose(B.pose(bd, **p))[:B.NB].astype(np.float32).ravel())
        prev = keys[n - 1]; nxt = keys[n + 1] if n + 1 < len(keys) else None
        k.value = 0; k.keyframe_insert("value", frame=prev); k.value = 1; k.keyframe_insert("value", frame=f)
        if nxt: k.value = 0; k.keyframe_insert("value", frame=nxt)
    ad = me.shape_keys.animation_data
    if ad:
        act = ad.action
        try: cur = act.fcurves
        except AttributeError: cur = [c for l in act.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves]
        for c in cur:
            for kp in c.keyframe_points: kp.interpolation = "LINEAR"

    def collider(o, off=.004):
        o.modifiers.new("c", "COLLISION"); c = o.collision; c.thickness_outer = off; c.thickness_inner = .03; c.cloth_friction = friction; c.use_culling = False if o.name != "b" else True
    collider(bo)
    for n, (Ve, Fe) in enumerate(extra or []):
        m = bpy.data.meshes.new("x"); m.from_pydata([tuple(v) for v in Ve], [], [tuple(f) for f in Fe]); o = bpy.data.objects.new("x", m); sc.collection.objects.link(o); collider(o)
    V, F = garment; cm = bpy.data.meshes.new("t"); cm.from_pydata([tuple(v) for v in V], [], F); co = bpy.data.objects.new("t", cm); sc.collection.objects.link(co)
    md = co.modifiers.new("cloth", "CLOTH"); s = md.settings; s.quality = seg; s.mass = mass; s.tension_stiffness = 40; s.compression_stiffness = 25; s.shear_stiffness = 6; s.bending_stiffness = bend; s.air_damping = 1.2
    s.tension_damping = 8; s.compression_damping = 8; s.shear_damping = 6; s.bending_damping = .6
    c = md.collision_settings; c.distance_min = thick; c.collision_quality = 3; c.use_self_collision = False; c.friction = friction
    if belt:
        g = co.vertex_groups.new(name="belt")
        for i, v in enumerate(V):
            w = max(0, 1 - abs(v[2] - belt[0]) / belt[1])
            if w > 0: g.add([i], w, "REPLACE")
        s.vertex_group_shrink = "belt"; s.shrink_min = 0; s.shrink_max = 0
        s.keyframe_insert("shrink_max", frame=8); s.shrink_max = belt[2]; s.keyframe_insert("shrink_max", frame=move)
    if keep is not None:
        g = co.vertex_groups.new(name="pin"); g.add([int(i) for i in keep], 1, "REPLACE"); s.vertex_group_mass = "pin"
    md.point_cache.frame_start = 1; md.point_cache.frame_end = frames
    out = {}
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if f == frames or path:
            dg = bpy.context.evaluated_depsgraph_get(); q = co.evaluated_get(dg).data; a = np.empty(len(q.vertices) * 3, np.float32); q.vertices.foreach_get("co", a); out[f] = a.reshape(-1, 3).astype(float)
    return out if path else out[frames]


def limb_mask(bd, pats):
    """Skin vertices that mainly belong to bones whose name contains one of pats"""
    w = np.zeros(len(bd.V))
    for b, (i, x) in bd.W.items():
        if any(p in b for p in pats): w[i] += x
    return (w / np.maximum(bd.sum, 1e-6))[:B.NB] > .5


def _hull_r(P, c, th):
    """Radius of the convex hull of 2D points P seen from c in the directions th"""
    from mathutils.geometry import convex_hull_2d
    H = np.array([P[i] for i in convex_hull_2d([tuple(p) for p in P])]) - c; A, D = H, np.roll(H, -1, 0) - H
    out = np.zeros(len(th))
    for k, t in enumerate(th):
        d = np.array([np.cos(t), np.sin(t)]); den = d[0] * D[:, 1] - d[1] * D[:, 0]; den = np.where(abs(den) < 1e-9, 1e-9, den)
        r = (A[:, 0] * D[:, 1] - A[:, 1] * D[:, 0]) / den; u = (A[:, 0] * d[1] - A[:, 1] * d[0]) / den
        ok = (r > 0) & (u >= -1e-6) & (u <= 1 + 1e-6); out[k] = r[ok].max() if ok.any() else .05
    return out


def wrap(bd, Q, layers, hem, nth=120, ns=64, margin=.03, waves=17, amp=.030, slope=1.1, shoulder=True):
    """Toga or palla: a loop from the left shoulder under the right arm, falling to hem(theta). Q = posed skin, layers = other garments (vertices).
    theta 0 = the figure's left, -90 deg = front. Returns V, F"""
    keep = ~limb_mask(bd, ["shoulder01.R", "upperarm01.R", "upperarm02.R", "lowerarm01.R", "lowerarm02.R", "wrist.R", "finger", "metacarpal"])
    pts = np.concatenate([Q[:B.NB][keep]] + [np.asarray(l) for l in layers]); sh = bd.joint("upperarm01.L"); s = sh[2] / 1.40
    base = Q[:B.NB][keep]; th = np.linspace(-np.pi, np.pi, nth, endpoint=False); c = np.array([0.0, base[:, 1].mean()])
    zs = np.arange(0.0, sh[2] + .16 * s, .03); R = np.zeros((len(zs), nth))
    for k, z in enumerate(zs):
        src = pts if z < sh[2] - .22 * s else base[base[:, 0] > -.17 * s]
        q = src[abs(src[:, 2] - z) < .035][:, :2]
        R[k] = _hull_r(q, c, th) if len(q) > 5 else R[k - 1]
    for k in range(len(zs) - 2, -1, -1): R[k] = np.maximum(R[k], R[k + 1] * (.93 if zs[k] < sh[2] - .1 else 0))   # cloth hangs down from the widest place
    for _ in range(3): R = (np.roll(R, 1, 1) + R + np.roll(R, -1, 1)) / 3
    left = .5 + .5 * np.cos(th)                                                      # 1 at the left side
    zt = 1.17 * s + (sh[2] + .125 * s - 1.17 * s) * left ** 1.5
    V = np.zeros((ns + 1, nth, 3)); hm = np.array([hem(t) for t in th]) * s
    for i, t in enumerate(th):
        d = np.array([np.cos(t), np.sin(t)]); rin = .085 * s
        # profile from the top edge outwards over the shoulder, then down
        prof = []; zz = zt[i]; a = left[i] ** 3 if shoulder else 0
        r0 = np.interp(min(zz, sh[2] - .02), zs, R[:, i]) + margin; r1 = np.interp(sh[2] - .10 * s, zs, R[:, i]) + margin
        if a > .02:
            for u in np.linspace(0, 1, 14):
                rr = rin + (r1 - rin) * u; prof.append([(1 - a) * r0 + a * rr, (1 - a) * (zz - u * .12 * s) + a * (zz - .17 * s * u ** 2.2)])
            z0 = prof[-1][1]
        else: z0 = zz
        for z in np.linspace(z0, hm[i], 60)[(1 if prof else 0):]: prof.append([np.interp(z, zs, R[:, i]) + margin, z])
        prof = np.array(prof); L = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]; u = np.linspace(0, L[-1], ns + 1)
        r, z = np.interp(u, L, prof[:, 0]), np.interp(u, L, prof[:, 1])
        fall = np.minimum(1, u / (.25 * s)); ph = waves * t + slope * 6 * (z - 1.2 * s)
        r = r - (margin - .010) * np.maximum(0, 1 - u / (.10 * s)) + amp * np.minimum(1, u / (.08 * s) + .12) * (.35 + .65 * fall) * (1 + np.sin(ph) + .35 * np.sin(2.3 * ph + 1 + 3 * t))
        V[:, i] = np.stack([c[0] + r * d[0], c[1] + r * d[1], z], 1)
    F = [[j * nth + i, (j + 1) * nth + i, (j + 1) * nth + (i + 1) % nth, j * nth + (i + 1) % nth] for j in range(ns) for i in range(nth)]
    return V.reshape(-1, 3), F


def settle(cols, garment, frames=60, friction=25, mass=.3, bend=.15, thick=.007, seg=7, tension=30, damp=2.0, pin=None):
    """Drapes a garment over things that do not move: cols = [(V,F)]"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames
    for V, F in cols:
        m = bpy.data.meshes.new("x"); m.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); o = bpy.data.objects.new("x", m); sc.collection.objects.link(o)
        o.modifiers.new("c", "COLLISION"); c = o.collision; c.thickness_outer = .004; c.thickness_inner = .02; c.cloth_friction = friction; c.use_culling = True
    V, F = garment; m = bpy.data.meshes.new("t"); m.from_pydata([tuple(v) for v in V], [], F); co = bpy.data.objects.new("t", m); sc.collection.objects.link(co)
    md = co.modifiers.new("cloth", "CLOTH"); s = md.settings; s.quality = seg; s.mass = mass; s.tension_stiffness = tension; s.compression_stiffness = tension * .7; s.shear_stiffness = 6; s.bending_stiffness = bend; s.air_damping = damp
    s.tension_damping = 8; s.compression_damping = 8; s.shear_damping = 6; s.bending_damping = .8
    if pin: g = co.vertex_groups.new(name='pin'); g.add([int(i) for i in pin], 1, 'REPLACE'); s.vertex_group_mass = 'pin'
    c = md.collision_settings; c.distance_min = thick; c.collision_quality = 3; c.friction = friction; md.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    q = co.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; a = np.empty(len(q.vertices) * 3, np.float32); q.vertices.foreach_get("co", a)
    return a.reshape(-1, 3).astype(float)
