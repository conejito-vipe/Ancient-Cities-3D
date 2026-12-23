"""Colosseum, high-detail stand-alone model in its ancient state (c. AD 100-200), with Cycles stills.
DE: Kolosseum als hochdetailliertes Einzelmodell im antiken Zustand, mit Cycles-Standbildern.

Usage: python3 -I kolosseum_detail.py -- <texdir> <sky.hdr> <outdir> [view ...] [--w 1920] [--spp 64] [--save]
Sourced sizes (Platner & Ashby 1929; the-colosseum.net; Wikipedia) and assumptions: europa/rom/daten/kolosseum_detail.md
Local frame of a bay: u along the facade, d outwards (0 = outer wall face), z up (0 = pavement).
"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector

A = sys.argv[sys.argv.index("--") + 1:]
def opt(k, dflt):
    if k in A:
        i = A.index(k); v = A[i + 1]; del A[i:i + 2]; return type(dflt)(v)
    return dflt
RW = opt("--w", 1920); SPP = opt("--spp", 64)
SAVE = "--save" in A
if SAVE: A.remove("--save")
WEB = "--web" in A                               # light version for the browser: one unbent bay per part, repeated by kolosseum_viewer.js
if WEB: A.remove("--web")
def Q(hi, lo): return lo if WEB else hi
TEX, SKY, OUT = A[:3]; VIEWS = A[3:]
rng = np.random.default_rng(80)

# ---------------------------------------------------------------- plan: parallel curves of the outer ellipse
AX, BX, N = 94.5, 78.0, 80                       # 189 x 156 m, 80 bays
_t = np.linspace(0, 2 * np.pi, 40001)
_x, _y = AX * np.cos(_t), BX * np.sin(_t)
_s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_x), np.diff(_y)))])
PER = _s[-1]; W = PER / N
def plan(s, d):
    t = np.interp(np.mod(s, PER), _s, _t)
    nx, ny = np.cos(t) / AX, np.sin(t) / BX
    l = np.hypot(nx, ny); nx /= l; ny /= l
    return AX * np.cos(t) + nx * d, BX * np.sin(t) + ny * d, nx, ny

# ---------------------------------------------------------------- heights
Z0 = 0.55                                        # two steps
LV = [  # attic(pedestal), arch height, spandrel above crown, entablature
    (0.00, 7.05, 1.00, 2.35), (2.35, 6.45, 0.95, 2.10), (1.95, 6.40, 0.95, 2.10)]
TOP = 48.5
MATS = ["trav", "trav_dark", "brick", "marble", "bronze", "wood", "plaster", "sand", "tile", "cloth", "rope", "granite", "gold", "dark", "pave", "red"]
MI = {m: i for i, m in enumerate(MATS)}

class MB:
    """Mesh collector in local coordinates (u, d, z)."""
    def __init__(s): s.v = []; s.q = []; s.m = []; s.sm = []; s.n = 0
    def add(s, v, q, mat, smooth=False):
        v = np.asarray(v, float).reshape(-1, 3); q = np.asarray(q, int).reshape(-1, 4)
        s.v.append(v); s.q.append(q + s.n); s.n += len(v)
        s.m.append(np.full(len(q), MI[mat])); s.sm.append(np.full(len(q), smooth))
    def grid(s, P, mat, smooth=False, cu=False, cv=False):
        """P[i][j] grid of points -> quads"""
        P = np.asarray(P, float); a, b = P.shape[:2]
        I, J = np.meshgrid(np.arange(a if cu else a - 1), np.arange(b if cv else b - 1), indexing="ij")
        I, J = I.ravel(), J.ravel(); i2, j2 = (I + 1) % a, (J + 1) % b
        s.add(P.reshape(-1, 3), np.stack([I * b + J, i2 * b + J, i2 * b + j2, I * b + j2], 1), mat, smooth)
    def box(s, u0, u1, d0, d1, z0, z1, mat, nu=1):
        us = np.linspace(u0, u1, nu + 1)
        ring = np.array([(d0, z0), (d1, z0), (d1, z1), (d0, z1)])
        s.grid([[(u, d, z) for d, z in ring] for u in us], mat, cv=True)
        for u, o in ((u0, 1), (u1, -1)): s.add([(u, d, z) for d, z in ring[::o]], [[0, 1, 2, 3]], mat)
    def prof(s, pts, u0, u1, mat, nu=4, closed=True, smooth=False):
        """extrude a (d,z) profile along u"""
        us = np.linspace(u0, u1, nu + 1)
        s.grid([[(u, d, z) for d, z in pts] for u in us], mat, smooth, cv=closed)
    def lathe(s, c, rz, mat, n=20, a0=0, a1=2 * np.pi, sq=1.0):
        full = abs(a1 - a0 - 2 * np.pi) < 1e-6
        an = np.linspace(a0, a1, n, endpoint=not full)
        s.grid([[(c[0] + r * np.cos(a), c[1] + sq * r * np.sin(a), z) for r, z in rz] for a in an], mat, True, cu=full)
    def merged(s):
        return np.concatenate(s.v), np.concatenate(s.q), np.concatenate(s.m), np.concatenate(s.sm)

def emit(name, mb, s0s=None, mapped=True, ugrow=True):
    if WEB: return emit_web(name, mb, s0s, mapped)
    """Repeat a local mesh at arc positions s0s, bend it along the plan curve, write UVs in metres."""
    v, q, m, sm = mb.merged()
    e1, e2 = v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]]
    ax = np.abs(np.cross(e1, e2)).argmax(1)       # dominant local axis per face
    lv = v[q]                                     # F,4,3
    uv = np.where((ax == 0)[:, None, None], lv[..., [1, 2]], np.where((ax == 1)[:, None, None], lv[..., [0, 2]], lv[..., [0, 1]]))
    s0s = np.array([0.0] if s0s is None else s0s); k = len(s0s)
    if mapped:
        S = (v[None, :, 0] + s0s[:, None]).ravel(); D = np.tile(v[:, 1], k)
        X, Y, _, _ = plan(S, D); co = np.stack([X, Y, np.tile(v[:, 2], k)], 1)
    else: co = np.tile(v, (k, 1))
    Q = (q[None] + (np.arange(k) * len(v))[:, None, None]).reshape(-1, 4)
    UV = (np.tile(uv, (k, 1, 1)) + np.repeat(np.stack([s0s * 1.0, s0s * 0], 1), len(q), 0)[:, None, :]).reshape(-1, 2)
    if mapped: Q = Q[:, ::-1]; UV = UV.reshape(-1, 4, 2)[:, ::-1].reshape(-1, 2)
    me = bpy.data.meshes.new(name); F = len(Q)
    me.vertices.add(len(co)); me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    me.loops.add(F * 4); me.loops.foreach_set("vertex_index", Q.astype(np.int32).ravel())
    me.polygons.add(F); me.polygons.foreach_set("loop_start", (np.arange(F) * 4).astype(np.int32))
    M = np.tile(m, k); used = np.unique(M); lut = np.zeros(len(MATS), int); lut[used] = np.arange(len(used))
    for i in used: me.materials.append(MAT[MATS[i]])
    me.polygons.foreach_set("material_index", lut[M].astype(np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.tile(sm, k))
    l = me.uv_layers.new(name="UV"); l.data.foreach_set("uv", UV.astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    global NF; NF += F; print("%-26s %9d Flaechen" % (name, F), flush=True); return o
NF = 0
def emit_web(name, mb, s0s, mapped):
    v, q, m, sm = mb.merged(); q = q.copy()
    # orient every sheet towards the open side (rays to both sides), otherwise the browser shadow offset goes inwards
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(i) for i in f) for f in q]); rg = np.random.default_rng(1); st_ = 0
    for part in mb.q:
        n_ = len(part); vote = 0.0
        for f in rg.choice(n_, min(n_, 24), replace=False) + st_:
            P_ = v[q[f]]; nn = np.cross(P_[2] - P_[0], P_[3] - P_[1]); l_ = np.linalg.norm(nn)
            if l_ < 1e-9: continue
            nn = nn / l_; c_ = P_.mean(0)
            for d_ in rg.normal(size=(8, 3)):
                d_ = d_ / np.linalg.norm(d_); d_ = d_ if d_ @ nn > 0 else -d_
                for sg in (1, -1):
                    h_ = bv.ray_cast(Vector(c_ + nn * sg * .004), Vector(d_ * sg), 12.0); vote += sg * (h_[3] if h_[0] is not None else 12.0)
        if vote < 0: q[st_:st_ + n_] = q[st_:st_ + n_, ::-1]
        st_ += n_
    e1, e2 = v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]]; ax = np.abs(np.cross(e1, e2)).argmax(1); s0s = np.array([0.0] if s0s is None else s0s)
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], q.tolist()); used = np.unique(m); lut = {i: k for k, i in enumerate(used)}
    for i in used: me.materials.append(MAT[MATS[i]])
    uv = me.uv_layers.new(name="UV").data
    for f, p in enumerate(me.polygons):
        p.material_index = lut[m[f]]; p.use_smooth = bool(sm[f])
        for li, vi in zip(p.loop_indices, p.vertices): uv[li].uv = v[vi][[[1, 2], [0, 2], [0, 1]][ax[f]]]
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o["s0"] = [float(x) for x in s0s]; o["bend"] = int(mapped)
    global NF; NF += len(q) * len(s0s); print("%-26s %9d Flaechen (%d x %d)" % (name, len(q) * len(s0s), len(q), len(s0s)), flush=True); return o

# ---------------------------------------------------------------- materials
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
MAT = {}
def material(name, *a, **k):
    if WEB: MAT[name] = bpy.data.materials.new("K_" + name); return
    return material_full(name, *a, **k)
def material_full(name, tex=None, scale=1.0, tint=(1, 1, 1), mix=0.0, rough=None, metal=0.0, blocks=None, dirt=0.0, nstr=0.6, rnd=None, bump=0.0, transl=0.0):
    mt = bpy.data.materials.new(name); mt.use_nodes = True; nt = mt.node_tree; n, L = nt.nodes, nt.links
    bs = n["Principled BSDF"]; uvn = n.new("ShaderNodeUVMap"); uvn.uv_map = "UV"
    def rgb(c): r = n.new("ShaderNodeRGB"); r.outputs[0].default_value = (*c, 1); return r.outputs[0]
    def mixc(a, b, f, mode="MIX"):
        x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = mode
        if hasattr(f, "links"): L.new(f, x.inputs[0])
        else: x.inputs[0].default_value = f
        L.new(a, x.inputs[6]); L.new(b, x.inputs[7]); return x.outputs[2]
    def noise(scale, vec, detail=4, rough_=0.6):
        x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail
        x.inputs["Roughness"].default_value = rough_; L.new(vec, x.inputs["Vector"]); return x.outputs[0]
    def ramp(f, a, b, c0=0.0, c1=1.0):
        x = n.new("ShaderNodeMapRange"); L.new(f, x.inputs[0])
        for i, val in zip((1, 2, 3, 4), (a, b, c0, c1)): x.inputs[i].default_value = val
        return x.outputs[0]
    geo = n.new("ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    col = rgb(tint); height = None
    if tex:
        mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale); L.new(uvn.outputs[0], mp.inputs[0])
        def img(kind, cs):
            i = n.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(TEX, f"{tex}_2K-JPG_{kind}.jpg"), check_existing=True)
            i.image.colorspace_settings.name = cs; L.new(mp.outputs[0], i.inputs[0]); return i.outputs[0]
        c = img("Color", "sRGB"); col = mixc(c, col, mix) if mix else c
        nm = n.new("ShaderNodeNormalMap"); nm.uv_map = "UV"; nm.inputs[0].default_value = nstr; L.new(img("NormalGL", "Non-Color"), nm.inputs[1])
        nout = nm.outputs[0]
        if rough is None: L.new(img("Roughness", "Non-Color"), bs.inputs["Roughness"])
    else: nout = None
    if rough is not None: bs.inputs["Roughness"].default_value = rough
    if blocks:                                    # ashlar courses: own tint per block and recessed joints
        b = n.new("ShaderNodeTexBrick"); L.new(uvn.outputs[0], b.inputs["Vector"])
        for k_, v_ in (("Scale", 1.0), ("Mortar Size", blocks[2]), ("Mortar Smooth", 0.3), ("Bias", 0.0), ("Brick Width", blocks[0]), ("Row Height", blocks[1])): b.inputs[k_].default_value = v_
        b.inputs["Color1"].default_value = (.66, .63, .58, 1); b.inputs["Color2"].default_value = (1.12, 1.09, 1.04, 1); b.inputs["Mortar"].default_value = (.36, .31, .25, 1)
        col = mixc(col, b.outputs[0], 0.8, "MULTIPLY"); height = b.outputs[1]
    if dirt:
        sep = n.new("ShaderNodeVectorMath"); sep.operation = "MULTIPLY"; sep.inputs[1].default_value = (1, 1, 0.10); L.new(pos, sep.inputs[0])
        streak = ramp(noise(1.6, sep.outputs[0], 5, .65), .48, .74); big = ramp(noise(.09, pos, 5, .6), .42, .68)
        col = mixc(col, rgb((.42, .35, .26)), ramp(streak, 0, 1, 0, dirt), "MULTIPLY")
        col = mixc(col, rgb((.95, .74, .50)), ramp(big, 0, 1, 0, dirt), "MULTIPLY")
    if rnd:                                       # one of several colours per instance
        oi = n.new("ShaderNodeObjectInfo"); cr = n.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"
        e = cr.color_ramp.elements; e[0].color = (*rnd[0], 1); e[1].position = 1 / len(rnd); e[1].color = (*rnd[1], 1)
        for i, c in enumerate(rnd[2:], 2): x = e.new(i / len(rnd)); x.color = (*c, 1)
        L.new(oi.outputs["Random"], cr.inputs[0]); col = cr.outputs[0]
    if bump or height is not None:
        bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = bump or 0.03
        if height is not None: bp.invert = True; L.new(height, bp.inputs["Height"])
        else: L.new(noise(3.0, pos, 6), bp.inputs["Height"])
        if nout is not None: L.new(nout, bp.inputs["Normal"])
        nout = bp.outputs[0]
    if nout is not None: L.new(nout, bs.inputs["Normal"])
    L.new(col, bs.inputs["Base Color"]); bs.inputs["Metallic"].default_value = metal
    if transl:
        tr = n.new("ShaderNodeBsdfTranslucent"); L.new(col, tr.inputs[0]); ms = n.new("ShaderNodeMixShader"); ms.inputs[0].default_value = transl
        L.new(bs.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], n["Material Output"].inputs[0])
    MAT[name] = mt; return mt
TRV = (.70, .62, .50)
material("trav", "Travertine009", .45, TRV, .55, .78, blocks=(1.55, .62, .022), dirt=.8)
material("trav_dark", "Travertine009", .45, (.50, .42, .32), .6, .85, blocks=(1.4, .6, .014), dirt=.7)
material("brick", "Bricks060", .5, (.42, .22, .14), .35, .9, dirt=.4)
material("marble", "Travertine013", .3, (.80, .77, .71), .75, .42, blocks=(1.9, .9, .006), dirt=.22, nstr=.2)
material("bronze", None, 1, (.52, .33, .13), rough=.32, metal=1.0, bump=.01)
material("gold", None, 1, (.85, .58, .20), rough=.28, metal=1.0)
material("wood", "Wood051", .5, (.30, .19, .10), .35, .8)
material("plaster", "Plaster001", .4, (.72, .62, .48), .6, .9, dirt=.35)
material("sand", "Ground080", .30, (.62, .47, .29), .6, .95, nstr=1.0, dirt=.18)
material("tile", None, 1, (.46, .20, .11), rough=.85, dirt=.4, blocks=(.45, .6, .03))
material("cloth", "Fabric030", .5, (.80, .70, .54), .85, .95, transl=.45, dirt=.12)
material("rope", None, 1, (.33, .25, .15), rough=.95)
material("granite", None, 1, (.40, .37, .35), rough=.35, dirt=.25)
material("dark", None, 1, (.02, .016, .012), rough=1.0)
material("pave", "Travertine013", .25, (.42, .37, .30), .6, .8, nstr=.8, dirt=.8, blocks=(1.7, 1.15, .03))
material("earth", "Ground054", .12, (.40, .32, .22), .5, .95, nstr=1.0, dirt=.7)
material("needle", None, 1, (.045, .075, .02), rough=.8, transl=.25)
material("bark", None, 1, (.16, .09, .055), rough=.95, bump=.05)
material("red", None, 1, (.24, .02, .025), rough=.8, transl=.25)
CL = [(.78, .74, .66), (.70, .64, .54), (.82, .79, .73), (.55, .44, .30), (.42, .30, .20), (.76, .70, .60), (.40, .10, .08), (.62, .50, .30), (.20, .24, .30), (.74, .72, .68), (.50, .20, .12), (.35, .33, .22)]
material("tunic", rnd=CL, rough=.92); material("skin", rnd=[(.50, .30, .20), (.58, .37, .26), (.40, .23, .15), (.62, .42, .31)], rough=.6)
material("hair", rnd=[(.03, .02, .015), (.06, .035, .02), (.12, .07, .04), (.25, .23, .21)], rough=.7)
MATS += ["tunic", "skin", "hair", "earth", "needle", "bark"]; MI.update({m: i for i, m in enumerate(MATS)})

# ---------------------------------------------------------------- building parts (local)
R = 2.10                                          # half arch width (4.20 m)
def arch_wall(mb, z0, spring, ztop, d0, d1, mat, r=R, n=20, back=True, soffit=None):
    n = Q(n, 10)
    th = np.linspace(np.pi, 0, n + 1); a = [(r * math.cos(t), spring + r * math.sin(t)) for t in th]
    for d in ((d1, d0) if back else (d1,)):
        mb.grid([[(x, d, z), (x, d, ztop)] for x, z in a], mat)
        for sg in (-1, 1):
            u0, u1 = sorted((sg * r, sg * W / 2)); mb.add([(u0, d, z0), (u1, d, z0), (u1, d, ztop), (u0, d, ztop)], [[0, 1, 2, 3]], mat)
    mb.grid([[(x, d0, z), (x, d1, z)] for x, z in [(-r, z0)] + a + [(r, z0)]], soffit or mat)
def archivolt(mb, z0, spring, d, mat, r=R, w=.55):
    pf = Q([(0, 0), (0, .05), (.16, .05), (.17, .09), (.34, .09), (.35, .13), (.46, .15), (w, .20), (w, 0)], [(0, 0), (0, .07), (.36, .09), (w, .20), (w, 0)])   # (radial, projection)
    th = np.linspace(np.pi, 0, Q(25, 11))
    mb.grid([[((r + p) * math.cos(t), d + q, spring + (r + p) * math.sin(t)) for p, q in pf] for t in th], mat)
    ip = [(0, -.38), (.05, -.36), (.05, -.22), (.12, -.14), (.17, -.12), (.17, 0), (0, 0)]                  # impost moulding on pier and reveal
    for sg in (-1, 1):
        e = W / 2
        P = [[(sg * (r - q), d - 2.7, spring + z) for q, z in ip], [(sg * (r - q), d + q, spring + z) for q, z in ip], [(sg * (e), d + q, spring + z) for q, z in ip]]
        mb.grid(P if sg > 0 else P[::-1], mat)
def entab(mb, z, h, mat, dent=None, proj=.95, base=.40):
    a, f = .36 * h, .28 * h; c = h - a - f
    p = [(0, z), (base, z), (base, z + a * .45), (base + .05, z + a * .46), (base + .05, z + a * .88), (base + .13, z + a * .93), (base + .13, z + a), (base + .02, z + a + .02), (base + .02, z + a + f),
         (base + .10, z + a + f + .05), (base + .14, z + a + f + .10), (base + .14, z + a + f + c * .32), (proj - .12, z + a + f + c * .40), (proj - .10, z + a + f + c * .70), (proj, z + a + f + c * .86), (proj, z + h - .05), (proj - .25, z + h), (0, z + h + .06)]
    if WEB: p = [p[i] for i in (0, 1, 4, 6, 7, 8, 11, 12, 15, 17)]
    mb.prof(p, -W / 2, W / 2, mat, Q(4, 2))
    if dent and not WEB:
        k = int(W / dent); g = W / k
        for i in range(k):
            u = -W / 2 + (i + .5) * g; mb.box(u - g * .3, u + g * .3, base + .13, base + .13 + g * .55, z + a + f + c * .10, z + a + f + c * .34, mat)
def attic_ped(mb, z, h, mat, pw):
    mb.prof([(0, z), (.30, z), (.30, z + .22), (.20, z + .30), (.12, z + .32), (.12, z + h - .26), (.20, z + h - .22), (.27, z + h - .10), (.27, z + h), (0, z + h)], -W / 2, W / 2, mat)
    for sg in (-1, 1):
        u0, u1 = sorted((sg * (W / 2 - pw), sg * W / 2))
        mb.box(u0, u1, 0, .66, z, z + .26, mat); mb.box(u0 + (.05 if sg > 0 else 0), u1 - (.05 if sg < 0 else 0), 0, .58, z + .26, z + h - .20, mat); mb.box(u0, u1, 0, .66, z + h - .20, z + h, mat)
def leaf(mb, c, a, r0, z0, h, w, mat, sq=1.0, curl=.13):
    pts = []
    for t in Q(np.linspace(0, 1, 6), (0, .6, .85, 1)):
        rr = r0 + .02 + curl * t ** 3 * 1.6; z = z0 + h * (t if t < .82 else .82 + (t - .82) * -.6); ww = w * (1 - .55 * t ** 2.2)
        pts.append([(c[0] + rr * math.cos(a) - k * ww * math.sin(a), c[1] + sq * (rr * math.sin(a) + k * ww * math.cos(a)), z) for k in Q((-.5, -.2, 0, .2, .5), (-.5, 0, .5))])
        for j, dr in enumerate(Q((-.02, .012, .03, .012, -.02), (-.02, .03, -.02))):
            x, y, zz = pts[-1][j]; pts[-1][j] = (x + dr * math.cos(a), y + sq * dr * math.sin(a), zz)
    mb.grid(pts, mat, True)
def spiral(mb, c, r, d0, d1, mat, sg=1):
    t = np.linspace(0, 4.4 * np.pi, Q(46, 18)); rr = r * np.exp(-.16 * t)
    mb.grid([[(c[0] + sg * q * math.cos(a), d, c[1] + q * math.sin(a)) for q, d in ((k, d0), (k, d1), (k * .80, d1), (k * .80, d1 - .05))] for a, k in zip(t + np.pi / 2, rr)], mat, True)
    mb.lathe_disc = None
    th = np.linspace(0, 2 * np.pi, 20); mb.grid([[(c[0] + q * math.cos(a), d1 - .05, c[1] + q * math.sin(a)) for a in th] for q in (0.001, r * .95)], mat)
def column(mb, u, z0, z1, r, order, mat, d=0.0, a0=0, a1=np.pi, n=18, sq=1.0, shaft=None):
    """engaged column (a0..a1 = visible arc) with base and capital"""
    n = Q(n, 10 if a1 > 4 else 7)
    ch = {"tuscan": .62, "ionic": .62, "corinth": 1.15}[order]; H = z1 - z0; p = r * 1.38
    mb.box(u - p, u + p, d - (p * sq if a1 > 4 else 0), d + p * sq, z0, z0 + .20, mat)
    b = Q([(p * .98, z0 + .20), (p * 1.0, z0 + .27), (p * .96, z0 + .34), (r * 1.10, z0 + .36), (r * 1.08, z0 + .42), (r * 1.20, z0 + .46), (r * 1.18, z0 + .53), (r * 1.03, z0 + .58)], [(p, z0 + .20), (p, z0 + .34), (r * 1.09, z0 + .39), (r * 1.19, z0 + .5), (r * 1.03, z0 + .58)])
    mb.lathe((u, d), b, mat, n, a0, a1, sq)
    zz = np.linspace(z0 + .58, z1 - ch, Q(8, 4)); tt = np.linspace(0, 1, Q(8, 4)); mb.lathe((u, d), [(r * (1 - .15 * t ** 1.8), z) for t, z in zip(tt, zz)], shaft or mat, n, a0, a1, sq)
    rt = r * .85; zc = z1 - ch
    mb.lathe((u, d), [(rt, zc), (rt * 1.09, zc + .02), (rt * 1.09, zc + .07), (rt, zc + .09)], mat, n, a0, a1, sq)
    if order == "tuscan":
        mb.lathe((u, d), [(rt, zc + .09), (rt, zc + .24), (rt * 1.08, zc + .26), (rt * 1.30, zc + .38), (rt * 1.34, zc + .42)], mat, n, a0, a1, sq); q = rt * 1.45
        mb.box(u - q, u + q, d - (q if a1 > 4 else 0), d + q, z1 - .20, z1, mat)
    elif order == "ionic":
        mb.lathe((u, d), [(rt, zc + .09), (rt * 1.02, zc + .16), (rt * 1.28, zc + .30), (rt * 1.28, zc + .36)], mat, n, a0, a1, sq); q = rt * 1.35
        mb.box(u - q, u + q, d, d + rt * 1.18, z1 - .27, z1 - .12, mat); mb.box(u - q * 1.05, u + q * 1.05, d, d + rt * 1.36, z1 - .12, z1, mat)
        for sg in (-1, 1): spiral(mb, (u + sg * rt * 1.18, z1 - .38), .255, d, d + rt * 1.26, mat, sg)
    else:
        mb.lathe((u, d), [(rt * .95, zc + .09), (rt * .98, zc + .5), (rt * 1.12, zc + .85), (rt * 1.30, zc + 1.0)], mat, n, a0, a1, sq)
        k = 8 if a1 > 4 else 4; st = (a1 - a0) / k
        for i in range(k + (0 if a1 > 4 else 1)): leaf(mb, (u, d), a0 + i * st, rt, zc + .10, .42, .36, mat, sq)
        for i in range(k): leaf(mb, (u, d), a0 + (i + .5) * st, rt * 1.0, zc + .16, .74, .36, mat, sq, .17)
        q = rt * 1.62
        for i in range(4 if a1 > 4 else 2):
            a = np.pi / 4 + i * np.pi / 2; leaf(mb, (u, d), a, rt * 1.05, zc + .55, .52, .17, mat, sq, .30)
        mb.box(u - q, u + q, d - (q * sq if a1 > 4 else 0), d + q * sq, z1 - .15, z1, mat); mb.box(u - .12, u + .12, d, d + q * sq * 1.05, z1 - .20, z1 - .01, mat)

# ---------------------------------------------------------------- facade
S80 = (np.arange(N) + .5) * W                      # arches 0/20/40/60 lie next to the axes; shift so they are centred
S80 = np.arange(N) * W
z = Z0; FLOORS = []
for li, (ped, ah, sp, en) in enumerate(LV):
    mb = MB(); r = (.47, .45, .43)[li]; order = ("tuscan", "ionic", "corinth")[li]
    if ped: attic_ped(mb, z, ped, "trav", .70)
    FLOORS.append(z); zb = z + ped; spring = zb + ah - R; ztop = zb + ah + sp
    arch_wall(mb, zb, spring, ztop, -2.7, 0, "trav", soffit="trav")
    if ped: mb.box(-W / 2, W / 2, -2.7, 0, z, zb, "trav")
    archivolt(mb, zb, spring, 0, "trav")
    column(mb, W / 2, zb, ztop, r, order, "trav")
    entab(mb, ztop, en, "trav", dent=(None, .42, .36)[li])
    mb.box(-W / 2, W / 2, -2.7, 0, ztop, ztop + en, "trav")
    emit("Fassade_%d" % (li + 1), mb, S80)
    # ambulatory behind: floor, annular barrel vault, second wall with arches (5.80 m further in)
    mb = MB(); D2 = -2.7 - 5.8; vz = ztop - .3
    mb.prof([(-2.7, vz - 1.7)] + [(-2.7 - 2.9 + 2.9 * math.cos(t), vz - 1.7 + 2.2 * math.sin(t)) for t in np.linspace(0, np.pi, 12)], -W / 2, W / 2, "plaster", 2, False, True)
    mb.box(-W / 2, W / 2, D2, 0, (z if ped else 0) - .0, zb if not ped else z + .9, "trav_dark")
    arch_wall(mb, z, spring - .4, ztop + .3, D2 - 2.0, D2, "trav_dark", r=1.9, n=12)
    mb.box(-W / 2, W / 2, D2 - 2.0 - 4.5 - .6, D2 - 2.0 - 4.5, z, ztop + .3, "brick")
    mb.box(-W / 2 - .5, -W / 2 + .5, D2 - 6.5, D2 - 2.0, z, ztop + .3, "brick")
    emit("Umgang_%d" % (li + 1), mb, S80)
    z = ztop + en
Z4 = z
# attic storey: pilasters, window in every second bay, bronze shields between, three corbels per bay, mast holes in the cornice
def attic(win):
    mb = MB(); h0 = 2.10; ent = 2.20; zb = Z4 + h0; zt = TOP - ent
    attic_ped(mb, Z4, h0, "trav", .62); mb.box(-W / 2, W / 2, -2.4, 0, Z4, zb, "trav")
    if win:
        w, a, b = .85, zb + 2.6, zb + 4.9
        for x0, x1, za, z_b in ((-W / 2, -w, zb, zt), (w, W / 2, zb, zt), (-w, w, zb, a), (-w, w, b, zt)): mb.box(x0, x1, -2.4, 0, za, z_b, "trav", 2)
        for x0, x1, za, z_b in ((-w - .22, -w, a - .2, b + .2), (w, w + .22, a - .2, b + .2), (-w, w, a - .2, a), (-w, w, b, b + .2)): mb.box(x0, x1, 0, .12, za, z_b, "trav")
        mb.box(-w, w, -2.3, -2.2, a, b, "dark")
        mb.box(-.55, .55, -.35, .02, Z4 + .65, Z4 + 1.55, "dark")            # small window in the pedestal zone
    else:
        mb.box(-W / 2, W / 2, -2.4, 0, zb, zt, "trav", 4)
        rz = [(1.42, 0), (1.42, .10), (1.28, .16), (1.22, .10), (.9, .20), (.45, .30), (.42, .38), (.2, .46), (.001, .48)]
        th = np.linspace(0, 2 * np.pi, Q(40, 18), endpoint=False); zc = zb + 3.75
        mb.grid([[(q * math.cos(t), .02 + e, zc + q * math.sin(t)) for q, e in rz] for t in th], "bronze", True, cu=True)
    pw = .46
    mb.box(W / 2 - pw * 1.2, W / 2 + pw * 1.2, 0, .36, zb, zb + .24, "trav"); mb.box(W / 2 - pw * 1.1, W / 2 + pw * 1.1, 0, .31, zb + .24, zb + .46, "trav")
    mb.box(W / 2 - pw, W / 2 + pw, 0, .24, zb + .46, zt - 1.1, "trav")
    for row, (hh, pr) in enumerate(((.45, .30), (.78, .34))):
        for k in range(4 if row else 3):
            u = W / 2 + (k - (1.5 if row else 1)) * .30
            mb.grid([[(u + x, .24 + .02 + pr * .5 * t ** 3 - abs(x) * .3, zt - 1.05 + hh * min(t, 1.7 - t)) for x in (-.15, 0, .15)] for t in np.linspace(0, 1, 6)], "trav", True)
    mb.box(W / 2 - pw, W / 2 + pw, 0, .26, zt - 1.1, zt - .16, "trav"); mb.box(W / 2 - pw * 1.35, W / 2 + pw * 1.35, 0, .52, zt - .16, zt, "trav")
    entab(mb, zt, ent, "trav", dent=.55, proj=1.15, base=.36); mb.box(-W / 2, W / 2, -2.4, 0, zt, TOP, "trav")
    zc = zb + 6.9
    for k in (-1, 0, 1):
        u = k * W / 3
        mb.prof([(0, zc - .75), (.18, zc - .70), (.30, zc - .40), (.62, zc - .22), (.70, zc), (0, zc)], u - .30, u + .30, "trav", 1)
        for x in (u - .30, u + .30): mb.add([(x, 0, zc - .75), (x, .30, zc - .40), (x, .70, zc), (x, 0, zc)], [[0, 1, 2, 3]], "trav")
        mb.lathe((u, .84), [(.17, zc), (.165, zc + 4), (.13, TOP + 5.2), (.001, TOP + 5.25)], "wood", 10)
        mb.box(u - .22, u + .22, .64, 1.06, zc + .02, zc + .10, "bronze")
    return mb
emit("Attika_Fenster", attic(True), S80[::2]); emit("Attika_Schilde", attic(False), S80[1::2])
# steps, 17.5 m travertine pavement, boundary stones
mb = MB(); mb.prof([(-9, 0), (1.55, 0), (1.55, .28), (1.10, .28), (1.10, .55), (-9, .55)], -W / 2, W / 2, "trav", 3, False)
mb.grid([[(u, 1.5, .012), (u, 9, .012), (u, 17.5, .012)] for u in np.linspace(-W / 2, W / 2, 4)], "pave")
mb.lathe((W / 2, 17.3), [(.30, 0), (.30, 1.0), (.26, 1.12), (.16, 1.2), (.001, 1.24)], "trav_dark", 14, sq=.8)
emit("Stufen_Pflaster", mb, S80)

# ---------------------------------------------------------------- cavea (d measured from the arena edge: d = -51 + x)
IN = -51.0; NS = Q(8, 2); mb = MB(); SEATS = []
def row(x, z, dx, h):
    if WEB: return [(IN + x, z), (IN + x - .03, z + h)], (x + dx, z + h)
    return [(IN + x, z), (IN + x, z + h - .13), (IN + x - .05, z + h - .11), (IN + x - .05, z + h)], (x + dx, z + h)
P = [(IN, 0), (IN, 3.62), (IN - .10, 3.70), (IN - .10, 3.92), (IN + .35, 3.95)]
x, zz = .9, 3.95
for i in range(4): q, (x, zz) = row(x, zz, 1.05, .30); P += q; SEATS.append((x - .62, zz, 0))
mb.prof(P + [(IN + x + .1, zz)], -W / 2, W / 2, "marble", NS, False); xp, zp = x, zz
P = [(IN + x, zz), (IN + x, zz + 1.15), (IN + x + .28, zz + 1.15), (IN + x + .28, zz), (IN + x + 1.7, zz), (IN + x + 1.7, zz + 1.0)]; mb.prof(P, -W / 2, W / 2, "marble", NS, False)
x += 1.7; zz += 1.0
AISLE = []
def rows(n, dx, h, mat, cls):
    global x, zz
    P = []
    for i in range(n):
        AISLE.append((x, zz, dx, h, cls)); q, (x, zz) = row(x, zz, dx, h); P += q; SEATS.append((x - dx * .5, zz, cls))
    mb.prof(P + [(IN + x + .05, zz)], -W / 2, W / 2, mat, NS, False)
def girdle(h, w, mat, door):
    """praecinctio: walkway, wall with doors"""
    global x, zz
    mb.prof([(IN + x, zz), (IN + x + w, zz), (IN + x + w, zz + h - .3), (IN + x + w - .16, zz + h - .22), (IN + x + w - .16, zz + h), (IN + x + w + .6, zz + h)], -W / 2, W / 2, mat, NS, False)
    f = IN + x + w; dh = min(2.3, h - .5)
    if door:
        mb.box(-.75, .75, f - .02, f + .3, zz, zz + dh, "dark")
        for a, b, c, e in ((-.98, -.75, 0, dh + .2), (.75, .98, 0, dh + .2), (-.75, .75, dh, dh + .2)): mb.box(a, b, f - .12, f + .1, zz + c, zz + e, "marble")
    x += w + .3; zz += h
rows(20, .66, .48, "trav", 1); girdle(2.6, 1.9, "trav", True)
rows(16, .66, .48, "trav", 2); girdle(5.0, 1.9, "plaster", True)
rows(6, .64, .52, "trav", 3)
XC, ZC = x, zz + .3                                # colonnade floor
mb.prof([(IN + XC, zz), (IN + XC, ZC), (IN + 48.4, ZC)], -W / 2, W / 2, "trav", NS, False)
wx, wz = XC + 1.8, ZC
for i in range(7): mb.box(-W / 2, W / 2, IN + wx, IN + 48.3, wz, wz + .5, "wood", 3); SEATS.append((wx + .45, wz + .5, 4)); wx += .85; wz += .5
HC = TOP - 5.4 - ZC                                # column height under the portico roof
column(mb, 0, ZC, ZC + HC, .40, "corinth", "marble", d=IN + XC + .55, a0=0, a1=2 * np.pi, n=16, shaft="granite")
e0 = ZC + HC; f = IN + XC + .55
mb.prof([(f - .36, e0), (f - .36, e0 + .5), (f - .42, e0 + .52), (f - .42, e0 + .95), (f - .85, e0 + 1.15), (f - .85, e0 + 1.35), (f + .4, e0 + 1.35), (f + .4, e0)], -W / 2, W / 2, "marble", 4)
mb.prof([(f - .95, e0 + 1.35), (IN + 48.6, TOP - 1.7), (IN + 48.6, TOP - 1.95), (f - .95, e0 + 1.2)], -W / 2, W / 2, "tile", 4)
for k in range(5): u = -W / 2 + (k + .5) * W / 5; mb.prof([(f, e0 + .95), (f, e0 + 1.25), (IN + 48.6, TOP - 1.95), (IN + 48.6, TOP - 2.25)], u - .12, u + .12, "wood", 1)
mb.prof([(IN + 48.6, ZC), (IN + 48.6, TOP)], -W / 2, W / 2, "plaster", 4, False)
# bronze balustrade on the podium, with uprights
mb.box(-W / 2, W / 2, IN + .02, IN + .10, 4.92, 5.0, "bronze", NS); mb.box(-W / 2, W / 2, IN + .02, IN + .10, 4.02, 4.08, "bronze", NS)
for k in range(Q(24, 8)): u = -W / 2 + (k + .5) * W / Q(24, 8); mb.box(u - .02, u + .02, IN + .04, IN + .08, 4.05, 4.95, "bronze")
for k in range(3): u = -W / 2 + (k + .5) * W / 3; mb.box(u - W / 6 + .14, u + W / 6 - .14, IN - .05, IN + .05, .55, 3.2, "granite" if k == 1 else "marble", 3)
mb.box(-W / 2, W / 2, IN - .14, IN, 0, .38, "marble", NS)
emit("Cavea", mb, S80)
print("Cavea: Saeulengang-Boden z=%.2f x=%.2f, Saeulenhoehe %.2f" % (ZC, XC, HC))
# stairs between the wedges
mb = MB()
for x_, z_, dx, h, c in AISLE:
    if c < 3: mb.box(-.55, .55, IN + x_ - dx / 2, IN + x_, z_, z_ + h / 2, "trav"); mb.box(-.55, .55, IN + x_ - .06, IN + x_ + .02, z_, z_ + h + .004, "trav")
ST = (np.arange(16) * 5 + 2.5) * W; emit("Treppen", mb, ST)
# arena gates on the long axis, boxes on the short axis
for i, s0 in enumerate((0, PER / 2)):
    mb = MB(); mb.box(-2.1, 2.1, IN - .25, IN + .2, 0, 3.55, "marble", 6); mb.box(-1.55, 1.55, IN - .30, IN + .1, 0, 3.1, "wood", 6)
    for k in range(6): mb.box(-1.5, 1.5, IN - .33, IN - .29, .25 + k * .5, .33 + k * .5, "bronze", 6)
    emit("Arenator_%d" % i, mb, [s0])
for i, s0 in enumerate((PER / 4, 3 * PER / 4)):
    mb = MB(); mb.box(-5, 5, IN - .4, IN + 5.0, 3.9, 5.1, "marble", 8)
    for u in (-4.3, 4.3):
        for d in (.4, 4.4): column(mb, u, 5.1, 9.9, .24, "corinth", "gold", d=IN + d, a0=0, a1=2 * np.pi, n=14, shaft="red")
    mb.box(-4.9, 4.9, IN - .1, IN + 4.9, 9.9, 10.35, "gold", 8)
    mb.grid([[(u, IN + d, 10.35 + 1.7 * (1 - abs(u) / 4.9)) for d in (-.1, 4.9)] for u in np.linspace(-4.9, 4.9, 11)], "red")
    for sg in (-1, 1): mb.grid([[(sg * 4.6 + .10 * math.sin(d * 9), IN + d, zz_) for zz_ in (6.2, 9.9)] for d in np.linspace(.6, 4.2, Q(40, 14))], "red", True)
    mb.box(-.6, .6, IN + 2.4, IN + 3.3, 5.1, 5.75, "gold"); mb.box(-.6, .6, IN + 3.2, IN + 3.35, 5.1, 6.9, "gold")
    emit("Loge_%d" % i, mb, [s0])
# arena sand
mb = MB(); NA = Q(160, 80); ss = np.arange(NA) * PER / NA; X, Y, _, _ = plan(ss, np.full(NA, IN))
g = np.linspace(0, 1, Q(60, 6)); H = lambda a, b: .05 * np.sin(a * .7 + b * .3) * np.sin(b * .9) + .03 * np.sin(a * 2.1 - b * 1.3)
mb.grid([[(X[i] * k, Y[i] * k, .16 + H(X[i] * k, Y[i] * k) * (1 - k ** 8)) for k in g] for i in range(NA)], "sand", True, cu=True); emit("Arena_Sand", mb, mapped=False)

# ---------------------------------------------------------------- velarium: ropes from the masts to a ring, cloth strips between them
mb = MB(); st = np.linspace(0, 1, Q(14, 9)); RING = -38.0; ZR = TOP - 6.5
def sag(t): return (TOP + 4.6) * (1 - t) + ZR * t - 4 * 2.6 * t * (1 - t)
for k in range(3):
    u = (k - 1) * W / 3
    ring = [(math.cos(a) * .05, math.sin(a) * .05) for a in np.linspace(0, 2 * np.pi, Q(5, 3), endpoint=False)]
    mb.grid([[(u + a, .84 + (RING - .84) * t, sag(t) + b) for a, b in ring] for t in st], "rope", True, cv=True)
mb.grid([[(u, RING + .12 * math.cos(a), ZR + .12 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 6, endpoint=False)] for u in np.linspace(-W / 2, W / 2, 5)], "rope", True, cv=True)
emit("Velarium_Seile", mb, S80)
for v in range(4):                                  # strips drawn out to differing lengths
    mb = MB(); end = (.97, .90, .95, .80)[v]; w = W / 3
    tt = np.linspace(.09, end, Q(34, 10))
    mb.grid([[(-w / 2 + w * a, .84 + (RING - .84) * t, sag(t) - .06 - .55 * 4 * a * (1 - a) * (1 + .3 * math.sin(t * 19 + v)) - Q(.10, 0) * abs(math.sin(t * 60))) for a in np.linspace(.02, .98, Q(7, 4))] for t in tt], "cloth", True)
    pos = [(i + .5) * w for i in range(240) if (i * 7 + i // 3) % 4 == v]
    emit("Velarium_Bahn_%d" % v, mb, pos)

# ---------------------------------------------------------------- people and statues (instanced on faces)
def figure(name, seated, mats=("tunic", "skin", "hair"), seed=0, hi=False, statue=False):
    r = np.random.default_rng(seed); mb = MB(); cl, sk, ha = mats; na, nz = (56, 40) if hi else (18, 9); ph = r.uniform(0, 6)
    folds = lambda a, t: 1 + (.10 * np.sin(a * 9 + ph + 2.5 * t) + .05 * np.sin(a * 17 - 4 * t)) * (1 - t) ** .5
    def lathe(prof, sx, sy, cx=0, cy=0):
        zs = np.array([p[0] for p in prof]); rs = np.array([p[1] for p in prof]); zz_ = np.linspace(zs[0], zs[-1], nz); rr = np.interp(zz_, zs, rs)
        mb.grid([[(cx + sx * q * folds(a, (h - zs[0]) / (zs[-1] - zs[0])) * math.cos(a), cy + sy * q * folds(a, (h - zs[0]) / (zs[-1] - zs[0])) * math.sin(a), h) for q, h in zip(rr, zz_)] for a in np.linspace(0, 2 * np.pi, na, endpoint=False)], cl, True, cu=True)
    def limb(p0, p1, r0, r1, m, n=8):
        p0, p1 = np.array(p0, float), np.array(p1, float); ax_ = (p1 - p0) / np.linalg.norm(p1 - p0); e = np.cross(ax_, (0.3, .2, .9)); e /= np.linalg.norm(e); f_ = np.cross(ax_, e)
        mb.grid([[p0 + (p1 - p0) * t + (r0 + (r1 - r0) * t) * (e * math.cos(a) + f_ * math.sin(a)) for t in Q((0, .5, 1), (0, 1))] for a in np.linspace(0, 2 * np.pi, Q(n, 4), endpoint=False)], m, True, cu=True)
    def ball(c, rx, ry, rz, m, n=12, lo=-1.0):
        if WEB and not hi and rx < .06: return      # hands
        n = Q(n, 8 if hi else 5)
        mb.grid([[(c[0] + rx * math.cos(b) * math.cos(a), c[1] + ry * math.cos(b) * math.sin(a), c[2] + rz * math.sin(b)) for b in np.linspace(lo * np.pi / 2, np.pi / 2, n // 2 + 1)] for a in np.linspace(0, 2 * np.pi, n, endpoint=False)], m, True, cu=True)
    if WEB: na, nz = (12, 9) if hi else (6, 3)
    b = 0 if not seated else -.38                    # facing +y
    if seated:
        lathe([(0, .17), (.10, .22), (.30, .20), (.48, .21), (.58, .10)], 1.05, .72, 0, -.05)
        for sg in (-1, 1): limb((sg * .10, 0, .08), (sg * .12, .42, .10), .11, .085, cl); limb((sg * .12, .42, .10), (sg * .12, .44, -.36), .075, .055, cl if r.random() < .5 else sk)
    else: 
        lo_ = .05 if statue or seed % 2 else .52
        lathe([(lo_, .25), (.55, .225), (.92, .175), (1.0, .165), (1.12, .19), (1.36, .235), (1.43, .20), (1.50, .08)], 1.05, .66)
    if not seated:
        for sg in (-1, 1): limb((sg * .09, .02 + sg * .09, .03), (sg * .09, 0, .62), .042, .075, sk); ball((sg * .09, .08 + sg * .09, .035), .05, .13, .04, sk, 8)
    hz = 1.64 + b - (.60 if seated else 0) + (.0 if not seated else .16)
    limb((0, 0, hz - .22), (0, 0, hz - .06), .055, .05, sk); ball((0, .015, hz), .078, .095, .115, sk, 20 if hi else 10); ball((0, -.012, hz + .022), .086, .098, .112, ha, 20 if hi else 10, -.15)
    up = .8 if statue else r.random() * (1 if seated else .8) + (0 if seated else .2)
    for sg in (-1, 1):
        sh = np.array((sg * .21, 0, hz - .27))
        if up < .22 or (up < .4 and sg > 0): el, hd = sh + (sg * .10, .06, .20), sh + (sg * .05, .10, .48)
        elif seated: el, hd = sh + (sg * .06, .06, -.26), sh + (-sg * .06, .30, -.26)
        else: el, hd = sh + (sg * .06, -.02, -.28), sh + (sg * .02, .20 if up > .7 else .04, -.36 if up > .7 else -.55)
        limb(sh, el, .062, .052, cl); limb(el, hd, .042, .032, sk); ball(hd, .04, .04, .05, sk, 6)
    if not seated and (statue or seed % 2):        # toga: diagonal wrap
        P_ = []
        for a in np.linspace(0, 2 * np.pi, na, endpoint=False):
            top = 1.18 + .26 * math.cos(a - .3) ; P_.append([((.225 + .045 * math.sin(k * 2.6) + .012 * math.sin(k * 26 + a * 4)) * math.cos(a), (.155 + .04 * math.sin(k * 2.6) + .012 * math.sin(k * 26 + a * 4)) * math.sin(a), top - k * (.62 + .30 * math.cos(a - .3))) for k in np.linspace(0, 1, nz)])
        mb.grid(P_, cl, True, cu=True)
    o = emit(name, mb, mapped=False); return o
def scatter(name, fig, pts, dirs, scale):
    """one small quad per figure; Blender instances the child on each face (normal = up, first edge = facing)"""
    pts, dirs, scale = np.asarray(pts, float), np.asarray(dirs, float), np.asarray(scale, float); n_ = len(pts)
    if not n_: bpy.data.objects.remove(fig); return
    f_ = np.c_[dirs, np.zeros(n_)]; r_ = np.c_[dirs[:, 1], -dirs[:, 0], np.zeros(n_)]; h_ = (scale / 2)[:, None]
    co = np.stack([pts - r_ * h_ - f_ * h_, pts + r_ * h_ - f_ * h_, pts + r_ * h_ + f_ * h_, pts - r_ * h_ + f_ * h_], 1).reshape(-1, 3)
    me = bpy.data.meshes.new(name); me.from_pydata(co.tolist(), [], np.arange(n_ * 4).reshape(-1, 4).tolist())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.instance_type = "FACES"; o.use_instance_faces_scale = True; o.show_instancer_for_render = False; fig.parent = o
    print("%-26s %9d Instanzen" % (name, n_), flush=True)
if WEB:
    mb = MB()
    # collision shapes: outer piers, floor, inner wall, stepped cavea, one mesh per bay (never drawn)
    for sg in (-1, 1): u0, u1 = sorted((sg * R, sg * W / 2)); mb.box(u0, u1, -2.7, 0, 0, 9, "dark"); mb.box(u0, u1, -10.5, -8.5, 0, 9, "dark")
    mb.box(-W / 2, W / 2, -15.6, -15.0, 0, 9, "dark"); mb.prof([(1.55, 0), (1.55, .28), (1.1, .28), (1.1, .55), (-15, .55)], -W / 2, W / 2, "dark", 1, False)
    pr = [(IN, -.5), (IN, 3.95)]
    for x_, z_, c in SEATS: pr += [(IN + x_ - .33, pr[-1][1]), (IN + x_ - .33, z_)]
    mb.prof(pr + [(-3, pr[-1][1])], -W / 2, W / 2, "dark", 1, False); emit("KP_Bucht", mb, S80)
    figure("KF_Zuschauer_0", True, seed=1); figure("KF_Zuschauer_1", True, seed=7); figure("KF_Statue", False, ("marble",) * 3, seed=71, hi=True, statue=True)
    v, q, m, sm = (lambda b: (b.box(-.62, .62, -1.75, -.55, 0, .16, "marble"), b.box(-.52, .52, -1.65, -.65, .16, .95, "marble"), b.box(-.62, .62, -1.75, -.55, .95, 1.10, "marble"), b.merged())[3])(MB())
    for li in (1, 2): b = MB(); b.add(v + (0, 0, FLOORS[li] + LV[li][0]), q, "marble"); emit("Statuensockel_%d" % li, b, S80)
    import json, gzip, base64
    sc["kolosseum"] = json.dumps({"ax": AX, "bx": BX, "seats": [[round(float(c_), 3) for c_ in t] for t in SEATS], "in": IN, "stairs": [float(x_) for x_ in ST], "statues": [float(FLOORS[l] + LV[l][0] + 1.08) for l in (1, 2)]})
    print("WEB Flaechen gesamt", NF); g_ = os.path.join(OUT, "kolosseum_web.glb"); bpy.ops.export_scene.gltf(filepath=g_, export_format="GLB", export_extras=True, export_materials="EXPORT", export_normals=True)
    raw = open(g_, "rb").read(); open(os.path.join(OUT, "kolosseum.b64.txt"), "w").write(base64.b64encode(gzip.compress(raw, 9)).decode()); print("WEB", len(raw), os.path.getsize(os.path.join(OUT, "kolosseum.b64.txt"))); sys.exit(0)
NV = 14; seat = [[] for _ in range(NV)]
for x_, z_, c in SEATS:
    s = np.arange(0, PER, .1); X, Y, nx, ny = plan(s, np.full(len(s), IN + x_)); L_ = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))])
    gap = (.95, .56, .54, .56, .60)[c]; s = np.interp(np.arange(0, L_[-1], gap), L_, s) + rng.normal(0, .03, int(np.ceil(L_[-1] / gap)))
    keep = rng.random(len(s)) < (.86, .93, .93, .90, .88)[c]
    if c in (1, 2): dst = np.abs((s[:, None] - ST[None] + PER / 2) % PER - PER / 2).min(1); keep &= dst > .72
    if c == 0: dst = np.abs((s[:, None] - np.array([PER / 4, 3 * PER / 4])[None] + PER / 2) % PER - PER / 2).min(1); keep &= dst > 5.4
    s = s[keep]; X, Y, nx, ny = plan(s, IN + x_ + rng.normal(0, .03, len(s))); an = np.arctan2(-ny, -nx) + rng.normal(0, .16, len(s)); v_ = rng.integers(0, NV, len(s))
    for i in range(NV): k = v_ == i; seat[i].append(np.c_[X[k], Y[k], np.full(k.sum(), z_), np.cos(an[k]), np.sin(an[k]), rng.normal(1, .05, k.sum())])
TOTAL = 0
for i in range(NV):
    a = np.concatenate(seat[i]); TOTAL += len(a); scatter("Zuschauer_%02d" % i, figure("Person_sitzend_%02d" % i, i % 7 != 0, seed=i), a[:, :3], a[:, 3:5], a[:, 5])
print("Zuschauer gesamt", TOTAL)
walk = [[] for _ in range(6)]
for i in range(700):
    s = rng.uniform(0, PER); d = rng.choice([rng.uniform(2.2, 17), rng.uniform(17, 85)])
    for j in range(rng.integers(1, 4)):
        X, Y, nx, ny = plan(np.array([s + j * .7]), np.array([d + rng.normal(0, .3)]))
        if min(math.hypot(X[0] - 66, Y[0] + 100), math.hypot(X[0] - 139, Y[0] + 131)) < 13: continue
        a = rng.uniform(0, 6.28); walk[rng.integers(0, 6)].append((X[0], Y[0], .02, math.cos(a), math.sin(a), rng.normal(1, .05)))
for i in range(6): a = np.array(walk[i]); scatter("Passanten_%d" % i, figure("Person_stehend_%d" % i, False, seed=40 + i, hi=True), a[:, :3], a[:, 3:5], a[:, 5])
ped = MB(); ped.box(-.62, .62, -1.75, -.55, 0, .16, "marble"); ped.box(-.52, .52, -1.65, -.65, .16, .95, "marble"); ped.box(-.62, .62, -1.75, -.55, .95, 1.10, "marble")
P4 = [[] for _ in range(4)]
for li in (1, 2):
    zf = FLOORS[li] + LV[li][0]; b = MB(); v, q, m, sm = ped.merged(); b.add(v + (0, 0, zf), q, "marble"); emit("Statuensockel_%d" % (li + 1), b, S80)
    X, Y, nx, ny = plan(S80, np.full(N, -1.15))
    for i in range(N): P4[(i * 3 + li) % 4].append((X[i], Y[i], zf + 1.08, nx[i], ny[i], 1.95))
for i in range(4): a = np.array(P4[i]); scatter("Statuen_%d" % i, figure("Statue_%d" % i, False, ("marble",) * 3, seed=71 + i * 2, hi=True, statue=True), a[:, :3], a[:, 3:5], a[:, 5])

# ---------------------------------------------------------------- surroundings (simplified setting, not a reconstruction)
mb = MB(); mb.box(-1500, 1500, -1500, 1500, -.5, -.02, "earth"); mb.box(-190, 190, -175, 175, -.4, .004, "pave"); emit("Boden", mb, mapped=False)
def pine(name, seed):
    r = np.random.default_rng(seed); mb = MB(); H_ = r.uniform(11, 14); RC = r.uniform(5, 6.5)
    def limb(p0, p1, r0, r1, n=9):
        p0, p1 = np.array(p0, float), np.array(p1, float); a_ = (p1 - p0) / np.linalg.norm(p1 - p0); e = np.cross(a_, (.9, .3, .1)); e /= np.linalg.norm(e); f_ = np.cross(a_, e)
        mb.grid([[p0 + (p1 - p0) * t + (r0 + (r1 - r0) * t) * (e * math.cos(q) + f_ * math.sin(q)) for t in (0, .5, 1)] for q in np.linspace(0, 2 * np.pi, n, endpoint=False)], "bark", True, cu=True)
    k = np.array((r.normal(0, .5), r.normal(0, .5), H_ - 2.6)); limb((0, 0, 0), k, .42, .26)
    for i in range(26):
        a = r.uniform(0, 6.28); q = RC * math.sqrt(r.uniform(.02, 1)) * .92; c = np.array((q * math.cos(a), q * math.sin(a), H_ + 1.3 * (1 - (q / RC) ** 2) - .3)) + (k[0], k[1], 0)
        limb(k - (0, 0, r.uniform(0, 1.2)), c - (0, 0, .5), .11, .03, 5); m = 900; d = r.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
        P = c + d * (r.uniform(.55, 1, (m, 1))) * np.array((1.65, 1.65, .85)); ax_ = d + r.normal(0, .5, (m, 3)); ax_ /= np.linalg.norm(ax_, axis=1)[:, None]; sd_ = np.cross(ax_, r.normal(size=(m, 3))); sd_ /= np.linalg.norm(sd_, axis=1)[:, None]
        v = np.stack([P - sd_ * .045, P + sd_ * .045, P + ax_ * .42 + sd_ * .02, P + ax_ * .42 - sd_ * .02], 1).reshape(-1, 3); mb.add(v, np.arange(m * 4).reshape(-1, 4), "needle")
    return emit(name, mb, mapped=False)
TR = [[], [], []]
for x_, y_ in [(112, -125), (126, -70), (140, -44), (152, 30), (-120, -90)]: TR[rng.integers(0, 3)].append((x_, y_, 0))
for i in range(120): a = rng.uniform(0, 6.28); q = rng.uniform(185, 420); TR[i % 3].append((q * math.cos(a), q * math.sin(a), 0))
for i in range(3): a = np.array(TR[i], float); an = rng.uniform(0, 6.28, len(a)); scatter("Pinien_%d" % i, pine("Pinie_%d" % i, i), a, np.c_[np.cos(an), np.sin(an)], rng.uniform(.85, 1.25, len(a)))
mb = MB()
for i in range(900):
    a = rng.uniform(0, 2 * np.pi); rr = rng.uniform(215, 700); cx, cy = rr * math.cos(a), rr * .95 * math.sin(a); w, l, h = rng.uniform(9, 20), rng.uniform(12, 34), rng.uniform(6, 19) + max(0, rr - 300) * .045
    b = MB(); m_ = ["plaster", "plaster", "brick"][rng.integers(0, 3)]
    b.box(-w / 2, w / 2, -l / 2, l / 2, 0, h, m_)
    e = .7; rh = w * .20; b.grid([[(-w / 2 - e, y, h), (0, y, h + rh), (w / 2 + e, y, h)] for y in (-l / 2 - e, l / 2 + e)], "tile"); b.add([(-w / 2, y, h) for y in ()] or [(-w / 2, -l / 2, h), (0, -l / 2, h + rh), (w / 2, -l / 2, h), (w / 2, -l / 2, h)], [[0, 1, 2, 3]], m_); b.add([(-w / 2, l / 2, h), (0, l / 2, h + rh), (w / 2, l / 2, h), (w / 2, l / 2, h)], [[0, 1, 2, 3]], m_)
    if rr < 480:
        for f_ in range(int(h // 3.2)):
            for y in np.arange(-l / 2 + 1.5, l / 2 - 1, 2.6):
                for sx in (-1, 1): b.box(*sorted((sx * w / 2 - .03 * sx, sx * w / 2 + .05 * sx)), y, y + 1.0, 1.0 + f_ * 3.2, 2.5 + f_ * 3.2, "dark")
            for x_ in np.arange(-w / 2 + 1.5, w / 2 - 1, 2.6):
                for sy in (-1, 1): b.box(x_, x_ + 1.0, *sorted((sy * l / 2 - .03 * sy, sy * l / 2 + .05 * sy)), 1.0 + f_ * 3.2, 2.5 + f_ * 3.2, "dark")
    v, q, m, sm = b.merged(); t = rng.uniform(0, np.pi); c_, s_ = math.cos(t), math.sin(t)
    mb.v.append(np.c_[v[:, 0] * c_ - v[:, 1] * s_ + cx, v[:, 0] * s_ + v[:, 1] * c_ + cy, v[:, 2]]); mb.q.append(q + mb.n); mb.n += len(v); mb.m.append(m); mb.sm.append(sm)
emit("Umgebung_Haeuser", mb, mapped=False)
print("FLAECHEN GESAMT (ohne Instanzen):", NF, flush=True)

# ---------------------------------------------------------------- light, camera, render
wd = bpy.data.worlds.new("Himmel"); sc.world = wd; wd.use_nodes = True; n, L = wd.node_tree.nodes, wd.node_tree.links
env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(SKY); tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping")
L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0]); L.new(env.outputs[0], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = .55
sun = bpy.data.objects.new("Sonne", bpy.data.lights.new("Sonne", "SUN")); sun.data.angle = .009; sun.data.color = (1, .86, .68); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 5000; cam.data.clip_start = .1
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = SPP; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 6; cy.diffuse_bounces = 4; cy.sample_clamp_indirect = 6; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
sc.render.use_persistent_data = True; sc.render.resolution_x = RW; sc.render.resolution_y = RW * 9 // 16; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.image_settings.file_format = "PNG"
# view: position, target, lens, sun azimuth (deg, towards the sun), sun height, energy, exposure
V = {"aussen": ((139, -131, 2.6), (8, 2, 21.5), 25, -112, 27, 5.2, -.25),
     "innen": ((-71.5, -9, 33.2), (28, 6, 17.5), 17, 128, 46, 5.2, .0),
     "fassade": ((66, -100, 1.75), (36, -62, 19), 24, -138, 36, 5.2, -.2)}
if SAVE: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "kolosseum_detail.blend"), compress=True)
for k in VIEWS:
    p, t, lens, az, el, en, ex = V[k]; cam.location = p; cam.data.lens = lens; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    a, e = math.radians(az), math.radians(el); sd = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); sun.rotation_euler = sd.to_track_quat("Z", "Y").to_euler(); sun.data.energy = en; sc.view_settings.exposure = ex
    mp.inputs["Rotation"].default_value[2] = -a + math.radians(20)
    sc.render.filepath = os.path.join(OUT, "kolosseum_%s.png" % k); bpy.ops.render.render(write_still=True); print("BILD", k, flush=True)
