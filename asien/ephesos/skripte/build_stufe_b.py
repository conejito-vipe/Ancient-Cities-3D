import bpy, bmesh, math, json, sys, os
import numpy as np
from mathutils import Vector, Matrix

MODE, OUT = sys.argv[-2], sys.argv[-1]
SRC = os.path.join(OUT, "ephesos_stufe_a.blend"); DST = os.path.join(OUT, "ephesos_stufe_b.blend")
JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten", "ephesus_alles_komplett_v5.json")

# ============================================================ RENDER
if MODE == "render":
    bpy.ops.wm.open_mainfile(filepath=DST); sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("SAMPLES", 40))
    sc.cycles.use_denoising = True; sc.render.resolution_x = 1600; sc.render.resolution_y = 900
    sc.view_settings.exposure = -0.4
    only = os.environ.get("ONLY")
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = 0.45
        if n.type == "TEX_SKY":
            try: n.air_density = 0.5; n.dust_density = 0.3
            except Exception: pass
    views = json.loads(bpy.data.texts["views"].as_string())
    for tag, (cam, el, az, col) in views.items():
        if only and tag not in only.split(","): continue
        sc.camera = bpy.data.objects[cam]
        HIDE = {"Celsus": ["EP_11_L", "EP_11_R", "EP_12"], "Hadrian": ["EP_11_L", "EP_11_R", "EP_12", "EP_14"], "Trajan": ["EP_11_L", "EP_11_R", "EP_12", "EP_14"]}
        for o in bpy.data.objects: o.hide_render = False if o.type != "EMPTY" else o.hide_render
        for n in HIDE.get(tag, []):
            if n in bpy.data.objects: bpy.data.objects[n].hide_render = True
        sun = bpy.data.objects["Sonne"]
        d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
        sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sun.data.color = col; sun.data.energy = 2.6
        sc.render.filepath = os.path.join(OUT, f"detail_{tag}.png"); bpy.ops.render.render(write_still=True)
    sys.exit(0)

# ============================================================ BUILD
bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene
J = json.load(open(JSON))["ephesus_3d_master"]; S = {s["id"]: s for s in J["structures"]}
ROADS = {r["id"]: np.array([[p["x"], p["y"], p["z"]] for p in r["waypoints_local"]]) for r in J["road_axes"]}
for n in ("EP_01", "EP_13", "EP_15", "EP_05_cavea0", "EP_05_cavea1", "EP_05_cavea2", "EP_05_orchestra", "EP_05_scaenae", "EP_06_L", "EP_06_R"):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)

# ------------------------------------------------ Hafenbecken 290 x 280 m
terr = bpy.data.objects["Gelaende"]; me = terr.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
cx, cy, L, W = -660.0, 239.0, 290.0, 280.0
a = math.radians(90 - 262); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]])
dx, dy = co[:, 0] - cx, co[:, 1] - cy; pa, pb = dx * u[0] + dy * u[1], dx * v[0] + dy * v[1]
dist = np.hypot(np.maximum(np.abs(pa) - L / 2, 0), np.maximum(np.abs(pb) - W / 2, 0))
t = np.clip(dist / 20, 0, 1); t = t * t * (3 - 2 * t)
co[:, 2] = np.where(co[:, 2] > 1.1, co[:, 2] * t + 1.1 * (1 - t), co[:, 2])
me.vertices.foreach_set("co", co.ravel()); me.update()

# ------------------------------------------------ Materialien
MAT = {}
def mk(key, rgb, rough, kind=None, **kw):
    m = bpy.data.materials.new("D_" + key); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Base Color"].default_value = (*[c * 0.85 for c in rgb], 1)
    for k, val in kw.items(): b.inputs[k].default_value = val
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if kind == "marble":
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.4; nz.inputs["Detail"].default_value = 12
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.4; cr.color_ramp.elements[0].color = (0.62, 0.60, 0.55, 1)
        cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (*[c * 0.85 for c in rgb], 1)
        bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.1
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"]); nt.links.new(nz.outputs["Fac"], bm_.inputs["Height"])
        nt.links.new(bm_.outputs["Normal"], b.inputs["Normal"])
    elif kind == "tiles":
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 9; wv.inputs["Distortion"].default_value = 0.4
        bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.5
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"]); nt.links.new(wv.outputs["Fac"], bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"], b.inputs["Normal"])
    MAT[key] = m
mk("marble", (0.93, 0.89, 0.83), 0.35, "marble"); mk("blue", (0.55, 0.59, 0.62), 0.3, "marble")
mk("brick", (0.71, 0.42, 0.31), 0.8); mk("terra", (0.77, 0.43, 0.27), 0.7, "tiles")
mk("gold", (0.83, 0.69, 0.22), 0.25, Metallic=1.0); mk("dark", (0.05, 0.04, 0.035), 0.9)
mk("stone", (0.84, 0.81, 0.76), 0.45, "marble"); mk("water", (0.10, 0.36, 0.42), 0.03, IOR=1.333)

# ------------------------------------------------ Bauteil-Kit
def newB(): return {k: bmesh.new() for k in MAT}
def tf(*parts):
    m = Matrix.Identity(4)
    for p in parts: m = m @ p
    return m
T = lambda x, y, z: Matrix.Translation((x, y, z)); Rz = lambda a: Matrix.Rotation(a, 4, "Z"); Rx = lambda a: Matrix.Rotation(a, 4, "X"); Ry = lambda a: Matrix.Rotation(a, 4, "Y")
def Sc(x, y, z): return Matrix.Diagonal((x, y, z, 1))
def cube(bm, x, y, z, w, d, h): bmesh.ops.create_cube(bm, size=1, matrix=tf(T(x, y, z), Sc(w, d, h)))   # z = Mitte
def cyl(bm, x, y, z, r1, r2, h, seg=24, rot=Matrix.Identity(4)): bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h, matrix=tf(T(x, y, z), rot))
def ball(bm, x, y, z, rx, ry, rz, rot=Matrix.Identity(4), sub=1): bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1, matrix=tf(T(x, y, z), rot, Sc(rx, ry, rz)))
def poly(bm, pts, smooth=False):
    vs = [bm.verts.new(p) for p in pts]
    try:
        f = bm.faces.new(vs); f.smooth = smooth
    except ValueError: pass
def lathe(bm, prof, seg=36, x=0, y=0, z=0):
    rings = []
    for (r, h) in prof: rings.append([bm.verts.new((x + r * math.cos(2 * math.pi * s / seg), y + r * math.sin(2 * math.pi * s / seg), z + h)) for s in range(seg)])
    for i in range(len(prof) - 1):
        for s in range(seg):
            try: bm.faces.new((rings[i][s], rings[i][(s + 1) % seg], rings[i + 1][(s + 1) % seg], rings[i + 1][s])).smooth = True
            except ValueError: pass
def prism_xz(bm, pts, y0, y1):
    a = [bm.verts.new((p[0], y0, p[1])) for p in pts]; b = [bm.verts.new((p[0], y1, p[1])) for p in pts]; n = len(pts)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(a[::-1]); bm.faces.new(b)
def arcpts(r, a0, a1, n=14, cx=0, cz=0): return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

COLS = {}
def column(D, H):
    """Korinthische Säule: Basis, 24 Kanneluren (Entasis), Astragal, Kapitell. Rückgabe Mesh (gecacht)."""
    key = (round(D, 3), round(H, 3))
    if key in COLS: return COLS[key]
    bm = bmesh.new(); k = D; R = D / 2
    cube(bm, 0, 0, 0.11 * k, 1.45 * k, 1.45 * k, 0.22 * k)
    prof = [(0.66, .22), (0.66, .26), (0.64, .32), (0.60, .40), (0.60, .40), (0.55, .43), (0.53, .50), (0.55, .57), (0.60, .60), (0.62, .62), (0.62, .64), (0.60, .66), (0.55, .69), (0.53, .76), (0.55, .83), (0.58, .86), (0.56, .94), (0.53, 1.0), (0.50, 1.04)]
    lathe(bm, [(r * k, h * k) for r, h in prof], 32)
    zb = 1.04 * k; zs_h = H - 1.04 * k - 1.06 * k; N, K, rings = 24, 6, 8; vs = []
    for ri in range(rings + 1):
        tt = ri / rings; z = zb + zs_h * tt; r = R * (1 - 0.15 * tt) + 0.02 * k * math.sin(math.pi * tt); dep = 0.045 * k * (1 - 0.15 * tt); row = []
        for f in range(N):
            for q in range(K):
                u = (q + 0.5) / K; ang = 2 * math.pi * (f + u) / N
                rr = r - dep * math.sqrt(max(0, 1 - (2 * (u - 0.08) / 0.84 - 1) ** 2)) if 0.08 < u < 0.92 else r
                row.append(bm.verts.new((rr * math.cos(ang), rr * math.sin(ang), z)))
        vs.append(row)
    M = N * K
    for ri in range(rings):
        for s in range(M):
            try: bm.faces.new((vs[ri][s], vs[ri][(s + 1) % M], vs[ri + 1][(s + 1) % M], vs[ri + 1][s])).smooth = True
            except ValueError: pass
    zs = zb + zs_h; lathe(bm, [(0.43 * k, 0), (0.46 * k, .04 * k), (0.46 * k, .09 * k), (0.43 * k, .13 * k)], 32, z=zs - 0.02 * k)
    zc = zs + 0.11 * k; Hc = 0.82 * k; rb, rt = 0.42 * k, 0.60 * k
    lathe(bm, [(rb + (rt - rb) * (i / 10) ** 1.7, zc + Hc * i / 10) for i in range(11)], 32)
    for row, (h0, ln, wd) in enumerate([(0.04, 0.42, 0.15), (0.32, 0.40, 0.13)]):
        for q in range(8):
            ang = 2 * math.pi * (q + 0.5 * row) / 8; rr = rb + (rt - rb) * ((h0 + 0.18) * k / Hc) ** 1.7 + 0.05 * k
            ball(bm, rr * math.cos(ang), rr * math.sin(ang), zc + (h0 + ln / 2) * k, 0.04 * k, wd * k, ln / 2 * k, tf(Rz(ang), Ry(math.radians(-14))))
    za = zc + Hc
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(bm, sx * 0.46 * k, sy * 0.46 * k, za - 0.12 * k, 0.13 * k, 0.13 * k, 0.09 * k, 12, tf(Rz(math.radians(45) * sx * sy), Rx(math.pi / 2)))
    cube(bm, 0, 0, za + 0.065 * k, 1.28 * k, 1.28 * k, 0.13 * k)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"Saeule_{D:.2f}x{H:.1f}"); bm.to_mesh(mesh); bm.free(); mesh.materials.append(MAT["marble"]); COLS[key] = mesh; return mesh

def entab(B, xc, w, yc, d, z0, h, dent=True):
    cube(B["marble"], xc, yc, z0 + .17 * h, w, d, .34 * h); cube(B["marble"], xc, yc, z0 + .49 * h, w + .02 * h, d, .30 * h)
    if dent:
        n = int(w / (.18 * h)); s = w / n
        for i in range(n):
            for yy in (yc + d / 2 - .02 * h, yc - d / 2 + .02 * h): cube(B["marble"], xc - w / 2 + s * (i + .5), yy, z0 + .68 * h, .10 * h, .10 * h, .09 * h)
    cube(B["marble"], xc, yc, z0 + .72 * h + .14 * h, w + .2 * h, d + .2 * h, .28 * h)
def pediment(B, xc, w, yc, d, z0, rise, seg=False):
    if seg:
        pts = [(xc - w / 2, z0), (xc + w / 2, z0)] + [(xc + (w / 2) * math.cos(t), z0 + rise * math.sin(t)) for t in np.linspace(0, math.pi, 16)[1:-1]]
        pts = [(xc + (w / 2) * math.cos(t), z0 + rise * math.sin(t)) for t in np.linspace(0, math.pi, 18)]
    else: pts = [(xc - w / 2, z0), (xc + w / 2, z0), (xc, z0 + rise)]
    prism_xz(B["marble"], pts, yc - d / 2, yc + d / 2)
    sh = .16 * rise; inner = [(p[0] * 0.8 + xc * 0.2, z0 + (p[1] - z0) * 0.72 + 0.06) for p in pts]
    prism_xz(B["blue"], inner, yc + d / 2 - 0.02, yc + d / 2 + 0.05)
def statue(B, x, y, z, hgt=2.0):
    cyl(B["marble"], x, y, z + hgt * .35, hgt * .12, hgt * .09, hgt * .7, 10); ball(B["marble"], x, y, z + hgt * .86, hgt * .08, hgt * .08, hgt * .1); cube(B["marble"], x, y, z + 0.1, hgt * .3, hgt * .3, 0.2)
def steps(B, xc, w, y_front, n, rise, tread, z0=0):
    for i in range(n): top = z0 + (n - i) * rise; cube(B["marble"], xc, y_front + tread * (i + .5), top / 2 + z0 / 2, w, tread, top - z0 if z0 else top) if z0 == 0 else cube(B["marble"], xc, y_front + tread * (i + .5), (z0 + top) / 2, w, tread, top - z0)
def roof(B, xc, w, y0, y1, z0, rise):
    prism_xz(B["terra"], [(xc - w / 2 - .3, z0), (xc + w / 2 + .3, z0), (xc, z0 + rise)], y0, y1)

coll = {}
def C(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); coll[name] = c; return c
def holder(name, x, y, z, az_front, c):
    e = bpy.data.objects.new(name, None); e.location = (x, y, z); e.rotation_euler = (0, 0, -math.radians(az_front)); c.objects.link(e); return e
def emit(name, B, parent, c):
    for k, bm in B.items():
        if len(bm.faces) == 0: bm.free(); continue
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); m = bpy.data.meshes.new(f"{name}_{k}"); bm.to_mesh(m); bm.free()
        o = bpy.data.objects.new(f"{name}_{k}", m); o.parent = parent; c.objects.link(o); m.materials.append(MAT[k])
def put_cols(name, parent, c, pts, D, H, z):
    me_ = column(D, H)
    for i, (x, y) in enumerate(pts):
        o = bpy.data.objects.new(f"{name}_s{i}", me_); o.parent = parent; o.location = (x, y, z); c.objects.link(o)

# ------------------------------------------------ Celsus-Bibliothek (Fassade nach 72°)
c1 = C("Detail_Celsus"); s = S["EP_01"]; E1 = holder("Celsus", s["local_x_m"], s["local_y_m"], s["elevation_m"] - 1.8, s["azimuth_deg"], c1); B = newB()
cube(B["marble"], 0, -1.175, 1.8 + 6.9, 21.0, 14.35, 13.8 - 1.8); cube(B["marble"], 0, -1.175, 14.5, 21.4, 14.7, 1.4)   # Baukörper, Attika
steps(B, 0, 21.4, 6.4, 9, 0.2, 0.47)
roof(B, 0, 21.4, -8.4, 5.5, 14.8, 1.5)
NX = [-8.0, -2.65, 2.65, 8.0]; colx = [x + d for x in NX for d in (-1.1, 1.1)]
entab(B, 0, 21.0, 7.0, 2.0, 7.4, .9); entab(B, 0, 21.0, 6.9, 1.8, 12.7, .9)
for x in (-5.3, 5.3): cube(B["dark"], x, 6.03, 1.8 + 1.7, 1.8, .1, 3.4)
cube(B["dark"], 0, 6.03, 1.8 + 2.15, 2.4, .1, 4.3)
for x in NX: cube(B["dark"], x, 6.03, 1.8 + 1.4 + 1.3 + .2, 1.5, .1, 2.8); statue(B, x, 6.35, 1.8 + 0.5, 2.1)
for x in (-5.3, 0, 5.3): cube(B["dark"], x, 6.03, 10.3, 1.3, .1, 2.1)
for x in NX:
    seg = abs(x) < 5
    pediment(B, x, 3.4, 7.0, 1.9, 13.6, 1.3 if not seg else 0.9, seg)
emit("Celsus_Fassade", B, E1, c1)
put_cols("Celsus_u", E1, c1, [(x, 7.2) for x in colx], 0.64, 5.6, 1.8); put_cols("Celsus_o", E1, c1, [(x, 7.2) for x in colx], 0.50, 4.4, 8.3)

# ------------------------------------------------ Großes Theater (Bühne nach 265°)
c2 = C("Detail_Theater"); s = S["EP_05"]; E2 = holder("Theater", s["local_x_m"], s["local_y_m"], s["elevation_m"], s["azimuth_deg"], c2); B = newB()
rows, r0, r1, dz = 66, 14.0, 72.5, 0.45
rs = [r0 + (r1 - r0) * k / rows for k in range(rows + 1)]
def cav_profile(ramp=False):
    if ramp: return [(r0, -0.1), (r1, rows * dz - 0.1), (r1, -3), (r0, -3)]
    P = [(r0, -3), (r0, 0)]; zc = 0; extra = 0
    for k in range(rows):
        if k in (22, 44): extra += 2.0; P.append((rs[k] + extra - 2.0 + (r1 - r0) / rows * 0, zc)); P.append((rs[k] + extra, zc))
        P.append((rs[k] + extra, zc + dz)); zc += dz; P.append((rs[k + 1] + extra, zc))
    scale = (r1 - r0) / (P[-1][0] - r0)
    P = [(r0 + (r - r0) * scale, z) for r, z in P] + [(r1, -3)]; return P
def revolve(bm, prof, a0, a1, seg):
    rings = [[bm.verts.new((r * math.cos(a0 + (a1 - a0) * i / seg), r * math.sin(a0 + (a1 - a0) * i / seg), z)) for (r, z) in prof] for i in range(seg + 1)]
    n = len(prof)
    for i in range(seg):
        for j in range(n):
            try: bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % n], rings[i][(j + 1) % n]))
            except ValueError: pass
    for ring, flip in ((rings[0], 1), (rings[-1], -1)):
        try: bm.faces.new(ring[::flip])
        except ValueError: pass
st = [(-math.pi + math.pi * (i + 0.5) / 10) for i in range(10)]; hw = math.radians(1.1)
edges = [-math.pi] + sum([[a - hw, a + hw] for a in st], []) + [0.0]
P, PR = cav_profile(), cav_profile(True)
for i in range(11): revolve(B["marble"], P, edges[2 * i], edges[2 * i + 1], 8)
for i in range(10): revolve(B["stone"], PR, edges[2 * i + 1], edges[2 * i + 2], 1)
lathe(B["stone"], [(0.1, 0), (r0, 0), (r0, -0.05)], 48, z=0.02)
cube(B["marble"], 0, 18.5, 0.8, 44, 3.2, 1.6)                                    # Proskenion
cube(B["marble"], 0, 24.0, 8.4, 44, 2.0, 15.6 + 1.6 - 1.6)                         # Wand
tiers = [(1.6, 4.8, 0.7, 0.9), (7.3, 4.2, 0.6, 0.8), (12.4, 3.6, 0.5, 0.8)]
for ti, (z0, hc, Dc, eh) in enumerate(tiers):
    entab(B, 0, 44.0 - ti * 1.2, 22.6, 2.8, z0 + hc, eh)
    xs = [-19.2 + 3.2 * i for i in range(13)]
    for x in xs[:-1]: cube(B["dark"], x + 1.6, 23.0, z0 + hc / 2 + (0.3 if ti else 0), 1.5, .1, hc * .8)
    put_cols(f"Theater_t{ti}", E2, c2, [(x, 22.0) for x in xs], Dc, hc, z0)
roof(B, 0, 40.0, 21.0, 27.0, 18.0, 1.8)
emit("Theater", B, E2, c2)

# ------------------------------------------------ Hadrianstempel (Syrischer Giebel)
c3 = C("Detail_Hadrian"); s = S["EP_13"]; E3 = holder("Hadrian", s["local_x_m"], s["local_y_m"], s["elevation_m"] - 0.9, s["azimuth_deg"], c3); B = newB()
cube(B["marble"], 0, 0, 0.45, 8.6, 12.4, 0.9); steps(B, 0, 6.2, 6.2, 3, 0.3, 0.4, 0)
cube(B["marble"], 0, -1.6, 0.9 + 3.0, 6.2, 8.0, 6.0)                              # Cella
cube(B["dark"], 0, 2.43, 0.9 + 1.6, 1.6, .12, 3.2)
hx = [-2.7, -0.9, 0.9, 2.7]; zc = 0.9 + 5.0
cube(B["marble"], -2.0, 4.4, zc + 0.45, 2.9, 1.9, 0.9); cube(B["marble"], 2.0, 4.4, zc + 0.45, 2.9, 1.9, 0.9)
cube(B["marble"], -2.0, 4.4, zc + 1.0, 3.2, 2.1, 0.2); cube(B["marble"], 2.0, 4.4, zc + 1.0, 3.2, 2.1, 0.2)
for sg in (-1, 1): prism_xz(B["marble"], [(sg * 0.9, zc + 1.1), (sg * 3.7, zc + 1.1), (sg * 0.9, zc + 2.5)] if sg > 0 else [(-3.7, zc + 1.1), (-0.9, zc + 1.1), (-0.9, zc + 2.5)], 3.5, 5.3)
ring_o, ring_i = arcpts(1.35, 0, math.pi, 18, 0, zc + 0.9), arcpts(0.9, 0, math.pi, 18, 0, zc + 0.9)
prism_xz(B["marble"], ring_o + ring_i[::-1], 3.4, 5.5)
prism_xz(B["dark"], arcpts(0.9, 0, math.pi, 18, 0, zc + 0.9) + [(-0.9, zc + 0.9)], 4.3, 5.2)
roof(B, 0, 6.4, -4.6, 3.6, zc + 1.0, 2.2)
emit("Hadrian", B, E3, c3); put_cols("Hadrian", E3, c3, [(x, 5.0) for x in hx], 0.52, 5.0, 0.9)

# ------------------------------------------------ Trajansbrunnen
c4 = C("Detail_Trajan"); s = S["EP_15"]; E4 = holder("Trajan", s["local_x_m"], s["local_y_m"], s["elevation_m"] - 0.6, s["azimuth_deg"], c4); B = newB()
cube(B["marble"], 0, -1.0, 4.9, 12.0, 1.2, 9.5); cube(B["marble"], -5.6, 0.7, 2.5, 0.8, 3.0, 5.0); cube(B["marble"], 5.6, 0.7, 2.5, 0.8, 3.0, 5.0)
cube(B["marble"], 0, 0.9, 0.5, 12.0, 3.2, 1.0)
tx = [-4.8, -3.0, -1.0, 1.0, 3.0, 4.8]
entab(B, 0, 12.0, 0.2, 2.2, 5.2, .7); entab(B, 0, 12.0, 0.1, 2.0, 8.2, .6)
for x in (-3.9, 0, 3.9): cube(B["dark"], x, -0.37, 3.6, 1.5, .1, 3.0); statue(B, x, 0.0, 1.0, 2.4)
pediment(B, 0, 4.6, 0.1, 2.0, 8.8, 1.0); roof(B, 0, 12.0, -1.6, 1.0, 8.8, 0.6)
for sgn in (-1, 1):
    cube(B["marble"], sgn * 6.0, 4.0, 0.45, 0.5, 5.4, 0.9)
cube(B["marble"], 0, 6.9, 0.45, 12.5, 0.5, 0.9); cube(B["water"], 0, 3.9, 0.65, 11.4, 5.9, 0.04)
emit("Trajan", B, E4, c4); put_cols("Trajan_u", E4, c4, [(x, 0.1) for x in tx], 0.5, 4.2, 1.0); put_cols("Trajan_o", E4, c4, [(x, 0.0) for x in tx], 0.38, 2.4, 5.9)

# ------------------------------------------------ Arkadiane: Kolonnaden entlang des Pfades
def resample(P, step):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; ds = np.arange(0, d[-1], step)
    return np.stack([np.interp(ds, d, P[:, k]) for k in range(3)], 1)
def sweep(name, path, section, key, parent, c):
    B = newB(); bm = B[key]; n = len(path); m = len(section); vs = []
    for k in range(n):
        tg = path[min(k + 1, n - 1), :2] - path[max(k - 1, 0), :2]; tg = tg / (np.hypot(*tg) + 1e-9); nl = np.array([-tg[1], tg[0]])
        vs.append([bm.verts.new((path[k, 0] + nl[0] * o, path[k, 1] + nl[1] * o, path[k, 2] + dz)) for o, dz in section])
    for k in range(n - 1):
        for q in range(m):
            try: bm.faces.new((vs[k][q], vs[k][(q + 1) % m], vs[k + 1][(q + 1) % m], vs[k + 1][q]))
            except ValueError: pass
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1]); emit(name, B, parent, c)
c5 = C("Detail_Arkadiane"); E5 = holder("Arkadiane", 0, 0, 0, 0, c5)
P = ROADS["ROAD_ARCADIAN_WAY"]; hw = 5.5; zbase = 0.08; path = resample(P, 4.0); path[:, 2] += zbase
cols_pts = []; cp = resample(P, 3.3)
for i, p in enumerate(cp):
    q = cp[min(i + 1, len(cp) - 1), :2] - cp[max(i - 1, 0), :2]; q = q / (np.hypot(*q) + 1e-9); nl = np.array([-q[1], q[0]])
    for sg in (-1, 1): cols_pts.append((p[0] + sg * nl[0] * (hw + 0.7), p[1] + sg * nl[1] * (hw + 0.7), p[2] + zbase))
me_ = column(0.62, 5.4)
for i, (x, y, z) in enumerate(cols_pts):
    o = bpy.data.objects.new(f"Arkadiane_s{i}", me_); o.location = (x, y, z); o.parent = E5; c5.objects.link(o)
for sg in (-1, 1):
    a_, b_ = (hw + 0.2, hw + 1.2) if sg > 0 else (-hw - 1.2, -hw - 0.2); sgn = sg
    sec = lambda a, b: [(a, 5.4), (b, 5.4), (b, 6.3), (a, 6.3)]
    sweep(f"Arkadiane_Gebaelk{sg}", path, [(o * 1, z) for o, z in ([(sg * (hw + 0.2), 5.4), (sg * (hw + 1.3), 5.4), (sg * (hw + 1.3), 6.4), (sg * (hw + 0.2), 6.4)] if sg > 0 else [(sg * (hw + 1.3), 5.4), (sg * (hw + 0.2), 5.4), (sg * (hw + 0.2), 6.4), (sg * (hw + 1.3), 6.4)])], "marble", E5, c5) if False else None
for sg in (-1, 1):
    o1, o2 = sg * (hw + 0.1), sg * (hw + 1.3); lo, hi = sorted((o1, o2))
    sweep(f"Arkadiane_Gebaelk{sg}", path, [(lo, 5.4), (hi, 5.4), (hi, 6.4), (lo, 6.4)], "marble", E5, c5)
    o3, o4 = sg * (hw + 5.2), sg * (hw + 5.7); lo, hi = sorted((o3, o4))
    sweep(f"Arkadiane_Wand{sg}", path, [(lo, -0.2), (hi, -0.2), (hi, 7.6), (lo, 7.6)], "marble", E5, c5)
    a, b = sorted((sg * (hw + 0.1), sg * (hw + 5.5))); sec = [(a, 6.0), (b, 7.6), (b, 7.75), (a, 6.15)]
    sweep(f"Arkadiane_Dach{sg}", path, sec if sg > 0 else sec[::-1], "terra", E5, c5)
    a, b = sorted((sg * hw, sg * (hw + 5.2))); sweep(f"Arkadiane_Boden{sg}", path, [(a, -0.1), (b, -0.1), (b, 0.1), (a, 0.1)], "stone", E5, c5)
# Tetrakionion in der Mitte
mid = path[len(path) // 2]; B = newB(); cube(B["marble"], 0, 0, 0.5, 7.5, 7.5, 1.0)
for sx in (-1, 1):
    for sy in (-1, 1): cube(B["marble"], sx * 2.7, sy * 2.7, 1.6, 1.8, 1.8, 1.2)
cube(B["marble"], 0, 0, 12.4, 7.5, 7.5, 1.2); cube(B["marble"], 0, 0, 13.4, 5.0, 5.0, 1.0)
E6 = holder("Tetrakionion", mid[0], mid[1], mid[2], 0, c5); emit("Tetrakionion", B, E6, c5)
put_cols("Tetrakionion", E6, c5, [(sx * 2.7, sy * 2.7) for sx in (-1, 1) for sy in (-1, 1)], 1.0, 9.6, 2.2)

# ------------------------------------------------ Kameras, Ansichten, Welt
bpy.context.view_layer.update()
def cam(name, holder_obj, loc, tgt, lens):
    wl = holder_obj.matrix_world @ Vector(loc) if holder_obj else Vector(loc); wt = holder_obj.matrix_world @ Vector(tgt) if holder_obj else Vector(tgt)
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 8000; co_ = bpy.data.objects.new(name, cd); co_.location = wl
    co_.rotation_euler = (wt - wl).to_track_quat('-Z', 'Y').to_euler(); bpy.data.collections["Kameras_Licht"].objects.link(co_)
cam("D_CELSUS", E1, (13, 34, 8), (0, 2, 7.5), 36); cam("D_THEATER_CAVEA", E2, (42, -80, 62), (0, -5, 6), 28); cam("D_THEATER_BUEHNE", E2, (0, -7, 4.5), (0, 22, 9), 24)
cam("D_HADRIAN", E3, (6.5, 15, 3.4), (0, 1.5, 5.2), 40); cam("D_TRAJAN", E4, (8.5, 13, 3.8), (0, 0.5, 4.8), 34)
e5 = E6.matrix_world.translation; cam("D_ARKADIANE", None, (e5.x + 150, e5.y + 4, e5.z + 4.5), (e5.x, e5.y, e5.z + 6), 28)
views = {"Celsus": ("D_CELSUS", 36, 72 + 38, (1.0, 0.95, 0.88)), "Theater_Cavea": ("D_THEATER_CAVEA", 40, 205, (1.0, 0.93, 0.82)),
         "Theater_Buehne": ("D_THEATER_BUEHNE", 36, 265 - 38, (1.0, 0.93, 0.82)), "Hadrian": ("D_HADRIAN", 38, 215 - 40, (1.0, 0.95, 0.88)),
         "Trajan": ("D_TRAJAN", 38, 215 + 35, (1.0, 0.95, 0.88)), "Arkadiane": ("D_ARKADIANE", 13, 262, (1.0, 0.74, 0.48))}
tx = bpy.data.texts.new("views"); tx.write(json.dumps(views))
bpy.ops.wm.save_as_mainfile(filepath=DST)
try: bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_b.glb"), export_format="GLB", export_cameras=False)
except Exception as ex: print("GLTF-Fehler:", ex)
print("Objekte:", len(bpy.data.objects), "Saeulen-Meshes:", len(COLS))
