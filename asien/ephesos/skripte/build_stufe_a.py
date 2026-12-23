import bpy, bmesh, math, json, sys, os
import numpy as np
from mathutils import Vector

MODE = sys.argv[-2]          # build | render
OUT = sys.argv[-1]           # Ausgabeordner
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten")
BLEND = os.path.join(OUT, "ephesos_stufe_a.blend")

# ------------------------------------------------------------------ Render
def render():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    presets = {
        "CAM_06_STADTKERN": (42, 235, (1.0, 0.95, 0.88), "Stadtkern"),
        "CAM_05_UEBERSICHT": (40, 235, (1.0, 0.95, 0.88), "Uebersicht"),
        "CAM_04_HARBOUR_WEST": (30, 250, (1.0, 0.86, 0.68), "Hafen"),
        "CAM_02_ARCADIAN_GOLDEN_HOUR": (12.5, 265, (1.0, 0.72, 0.45), "Arkadiane"),
        "CAM_01_CELSUS_PLAZA": (38, 115, (1.0, 0.95, 0.88), "Celsus"),
    }
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.render.resolution_x = 1600; sc.render.resolution_y = 900
    sc.cycles.samples = int(os.environ.get("SAMPLES", 40)); ONLY = os.environ.get("ONLY")
    sc.view_settings.exposure = -0.7
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = 0.35
    c1 = bpy.data.objects["CAM_01_CELSUS_PLAZA"]; c1.location = (58, -12, 52); c1.data.lens = 35
    c1.rotation_euler = (Vector((0, 5, 10)) - c1.location).to_track_quat("-Z", "Y").to_euler()
    c2 = bpy.data.objects["CAM_02_ARCADIAN_GOLDEN_HOUR"]; c2.location = (-430, 262, 17.0)
    c2.rotation_euler = (Vector((120, 232, 26)) - c2.location).to_track_quat('-Z', 'Y').to_euler()
    for cname, (el, az, col, tag) in presets.items():
        if ONLY and tag != ONLY: continue
        sc.camera = bpy.data.objects[cname]
        sun = bpy.data.objects["Sonne"]
        d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)),
                    math.cos(math.radians(az)) * math.cos(math.radians(el)),
                    math.sin(math.radians(el))))
        sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sun.data.color = col; sun.data.energy = 2.4
        sc.render.filepath = os.path.join(OUT, f"render_{tag}.png")
        bpy.ops.render.render(write_still=True)
    return

if MODE == "render":
    render(); sys.exit(0)

# ------------------------------------------------------------------ Daten
J = json.load(open(os.path.join(DATA, "ephesus_alles_komplett_v5.json")))["ephesus_3d_master"]
dem = np.loadtxt(os.path.join(DATA, "ephesus_10m_dem.asc"), skiprows=6)
NY, NX = dem.shape
X0, Y1, STEP = -800.0, 1350.0, 10.0       # Knoten (i,j): x = X0+10j, y = Y1-10i
GX, GY = np.meshgrid(X0 + STEP * np.arange(NX), Y1 - STEP * np.arange(NY))
HEX = {m["id"]: m["base_color_rgb"] for m in J["pbr_materials"]}
S = {s["id"]: s for s in J["structures"]}

def hz(x, y, d=None):
    d = dem if d is None else d
    fj = (x - X0) / STEP; fi = (Y1 - y) / STEP
    fj = min(max(fj, 0), NX - 1.001); fi = min(max(fi, 0), NY - 1.001)
    j, i = int(fj), int(fi); tj, ti = fj - j, fi - i
    return (d[i, j] * (1 - tj) * (1 - ti) + d[i, j + 1] * tj * (1 - ti)
            + d[i + 1, j] * (1 - tj) * ti + d[i + 1, j + 1] * tj * ti)

def axis(az):
    r = math.radians(az); return np.array([math.sin(r), math.cos(r)])

def rect_corners(cx, cy, L, W, az):
    u = axis(az); v = np.array([-u[1], u[0]]); c = np.array([cx, cy])
    return [c + sx * L / 2 * u + sy * W / 2 * v for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

def long_az(s):
    if s["id"] == "EP_01": return s["azimuth_deg"] + 90
    if s["id"] == "EP_02": return s["azimuth_deg"] + 90
    return s["azimuth_deg"]

# ------------------------------------------------------------------ Gelände modellieren
W_ = np.zeros_like(dem); Z_ = np.zeros_like(dem)
def blend(weights, ztarget):
    m = weights > W_
    W_[m] = weights[m]; Z_[m] = ztarget[m] if isinstance(ztarget, np.ndarray) else ztarget

def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

FLAT = ["EP_01", "EP_02", "EP_03", "EP_07", "EP_08", "EP_10", "EP_13", "EP_14", "EP_15", "EP_16",
        "EP_17", "EP_19", "EP_20", "EP_21", "EP_22", "EP_23", "EP_24", "EP_25", "EP_26", "EP_30"]
for sid in FLAT:
    s = S[sid]; u = axis(long_az(s)); v = np.array([-u[1], u[0]])
    dx = GX - s["local_x_m"]; dy = GY - s["local_y_m"]
    a = dx * u[0] + dy * u[1]; b = dx * v[0] + dy * v[1]
    ex = np.maximum(np.abs(a) - s["length_m"] / 2 - 3, 0); ey = np.maximum(np.abs(b) - s["width_m"] / 2 - 3, 0)
    dist = np.hypot(ex, ey)
    blend(1 - smooth(dist / 14), np.full_like(dem, s["elevation_m"]))

s5 = S["EP_05"]   # Orchestra und Bühne: ebene Fläche, Cavea schneidet in den Hang
blend(1 - smooth((np.hypot(GX - s5["local_x_m"], GY - s5["local_y_m"]) - 42) / 16), np.full_like(dem, s5["elevation_m"]))
roads = []
for r in J["road_axes"]:
    pts = np.array([[p["x"], p["y"], p["z"]] for p in r["waypoints_local"]])
    dense = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(int(np.hypot(*(b[:2] - a[:2])) / 4), 1)
        for k in range(1, n + 1): dense.append(a + (b - a) * k / n)
    roads.append((r, np.array(dense)))
for r, dense in roads:
    hw = r["width_m"] / 2 + 8
    for p in dense:
        j0 = int((p[0] - hw - 16 - X0) / STEP); j1 = int((p[0] + hw + 16 - X0) / STEP) + 2
        i0 = int((Y1 - p[1] - hw - 16) / STEP); i1 = int((Y1 - p[1] + hw + 16) / STEP) + 2
        j0, i0 = max(j0, 0), max(i0, 0); j1, i1 = min(j1, NX), min(i1, NY)
        if j0 >= j1 or i0 >= i1: continue
        dist = np.hypot(GX[i0:i1, j0:j1] - p[0], GY[i0:i1, j0:j1] - p[1])
        w = 1 - smooth((dist - hw) / 14)
        sub = W_[i0:i1, j0:j1]; m = w > sub
        sub[m] = w[m]; Z_[i0:i1, j0:j1][m] = p[2]
dem_o = dem.copy()
dem = dem * (1 - W_) + Z_ * W_

# ------------------------------------------------------------------ Hilfsfunktionen Blender
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
cols = {}
def collection(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c
C_T, C_W, C_R, C_B, C_V, C_K = (collection(n) for n in ("Gelaende", "Wasser", "Strassen", "Bauwerke", "Vegetation", "Kameras_Licht"))

def material(name, rgb, rough=0.75, **kw):
    if name in cols: return cols[name]
    if name.startswith(("Mat_", "Strasse_", "Pflaster", "Orchestra")): rgb = [c * 0.78 for c in rgb[:3]]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb[:3], 1); b.inputs["Roughness"].default_value = rough
    for k, v in kw.items(): b.inputs[k].default_value = v
    cols[name] = m; return m

def make_obj(name, verts, faces, mat, coll, smooth_=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.update()
    if smooth_:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.data.materials.append(mat); return o

def prism(name, poly, z0, z1, mat, coll=None):
    coll = coll or C_B; n = len(poly)
    v = [(p[0], p[1], z0) for p in poly] + [(p[0], p[1], z1) for p in poly]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    return make_obj(name, v, f, mat, coll)

def rect_prism(name, cx, cy, L, W, az, z0, z1, mat):
    return prism(name, rect_corners(cx, cy, L, W, az), z0, z1, mat)

def sector(name, cx, cy, r0, r1, phi0, phi1, z0, z1, mat, n=40):
    v, f = [], []
    for k in range(n + 1):
        a = phi0 + (phi1 - phi0) * k / n
        for r in (r1, r0):
            for z in (z0, z1): v.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    for k in range(n):
        b = k * 4; c = b + 4
        f += [(b, c, c + 1, b + 1), (b + 2, b + 3, c + 3, c + 2), (b + 1, c + 1, c + 3, b + 3), (b, b + 2, c + 2, c)]
    f += [(0, 1, 3, 2), (n * 4, n * 4 + 2, n * 4 + 3, n * 4 + 1)]
    return make_obj(name, v, f, mat, C_B)

def sweep(name, path, section, mat, coll):
    """Profil (Seitenversatz, Höhe) entlang 3D-Pfad extrudieren. Versatz positiv = links."""
    path = np.array(path); n = len(path); m = len(section); v = []
    for k in range(n):
        t = path[min(k + 1, n - 1), :2] - path[max(k - 1, 0), :2]
        t = t / (np.hypot(*t) + 1e-9); nl = np.array([-t[1], t[0]])
        for off, dz in section: v.append((path[k, 0] + nl[0] * off, path[k, 1] + nl[1] * off, path[k, 2] + dz))
    f = []
    for k in range(n - 1):
        for q in range(m):
            a = k * m + q; b = k * m + (q + 1) % m
            f.append((a, b, b + m, a + m))
    f.append(tuple(range(m - 1, -1, -1))); f.append(tuple(range((n - 1) * m, n * m)))
    return make_obj(name, v, f, mat, coll)

# ------------------------------------------------------------------ Gelände
slope = np.hypot(*np.gradient(dem, STEP))
rng = np.random.default_rng(7)
noise = rng.random(dem.shape)
verts = np.stack([GX.ravel(), GY.ravel(), dem.ravel()], axis=1)
faces = [(i * NX + j, i * NX + j + 1, (i + 1) * NX + j + 1, (i + 1) * NX + j) for i in range(NY - 1) for j in range(NX - 1)]
terrain = make_obj("Gelaende", verts, faces, material("Gelaende_Mat", (0.6, 0.57, 0.48), 0.92), C_T, True)
lime = np.array([0.40, 0.36, 0.27]); green = np.array([0.22, 0.28, 0.12]); rock = np.array([0.50, 0.47, 0.42]); dry = np.array([0.34, 0.30, 0.18])
tcol = np.zeros(dem.shape + (4,)); tcol[..., 3] = 1
low = np.clip((22 - dem) / 14, 0, 1)[..., None]
sl = np.clip((slope - 0.25) / 0.45, 0, 1)[..., None]
base = lime * (1 - low) + green * low
mac = np.clip(0.35 * np.sin(GX / 53.0) * np.sin(GY / 41.0) + 0.3 * (noise - 0.5), -0.3, 0.3)[..., None]
base = base * (1 - 0.35 * (dem > 40)[..., None] * np.clip(mac + 0.3, 0, 1)) + dry * 0.35 * (dem > 40)[..., None] * np.clip(mac + 0.3, 0, 1)
tcol[..., :3] = base * (1 - sl) + rock * sl
ca = terrain.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
ca.data.foreach_set("color", tcol.reshape(-1))
tm = terrain.data.materials[0]; nt = tm.node_tree
at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"
nt.links.new(at.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])

# Wasser (Hafenbecken, Ägäis-Rand): Ebene knapp über dem tiefsten Punkt
wv = [(X0, Y1 - 10 * (NY - 1), 2.0), (X0 + 10 * (NX - 1), Y1 - 10 * (NY - 1), 2.0), (X0 + 10 * (NX - 1), Y1, 2.0), (X0, Y1, 2.0)]
make_obj("Wasser", wv, [(0, 1, 2, 3)], material("Wasser_Mat", (0.07, 0.30, 0.36), 0.04, IOR=1.333), C_W)

make_obj("Umland", [(-12000, -12000, 1.9), (12000, -12000, 1.9), (12000, 12000, 1.9), (-12000, 12000, 1.9)], [(0, 1, 2, 3)], material("Umland_Mat", (0.26, 0.30, 0.15), 0.95), C_T)
# ------------------------------------------------------------------ Straßen
road_by_id = {r["id"]: (r, d) for r, d in roads}
colon = {"EP_04": ("ROAD_MARBLE_STREET", [(-1, 5.0, 6.5)]),
         "EP_06": ("ROAD_ARCADIAN_WAY", [(1, 5.0, 7.5), (-1, 5.0, 7.5)]),
         "EP_11": ("ROAD_EMBOLOS_KURETEN", [(1, 4.0, 7.0), (-1, 4.0, 7.0)])}
stone = material("Pflaster", HEX["MAT_MARBLE_PAVEMENT"], 0.45)
for r, d in roads:
    hw = r["width_m"] / 2
    for sid, (rid, _) in colon.items():
        if rid == r["id"]: hw = {"EP_04": 4.75, "EP_06": 5.5, "EP_11": 5.25}[sid]
    mat = material("Strasse_" + r["material"], HEX.get(r["material"], (0.8, 0.8, 0.75)), 0.5)
    dz = d.copy(); dz[:, 2] += 0.08
    sweep(r["id"], dz, [(-hw, -0.4), (hw, -0.4), (hw, 0.08), (-hw, 0.08)], mat, C_R)
for sid, (rid, sides) in colon.items():
    r, d = road_by_id[rid]; s = S[sid]
    hw = {"EP_04": 4.75, "EP_06": 5.5, "EP_11": 5.25}[sid]
    mat = material("Mat_" + s["material_primary"], HEX[s["material_primary"]], 0.7)
    for sgn, depth, h in sides:
        a, b = (hw, hw + depth) if sgn > 0 else (-hw - depth, -hw)
        sweep(sid + ("_L" if sgn > 0 else "_R"), d, [(a, -0.4), (b, -0.4), (b, h), (a, h)], mat, C_B)

# ------------------------------------------------------------------ Bauwerke
diag = []
footprints = []      # für Baumausschluss
def mat_for(s): return material("Mat_" + s["material_primary"], HEX[s["material_primary"]], 0.7)
SKIP = {"EP_04", "EP_06", "EP_11", "EP_27", "EP_29", "EP_05", "EP_28", "EP_03", "EP_23"}
for s in J["structures"]:
    sid = s["id"]
    if sid in SKIP: continue
    cx, cy, e, h = s["local_x_m"], s["local_y_m"], s["elevation_m"], s["height_m"]
    az = long_az(s)
    cs = rect_corners(cx, cy, s["length_m"], s["width_m"], az)
    zs = [hz(*p) for p in cs] + [hz(cx, cy)]
    z0 = min(e, min(zs)) - 0.6
    diag.append((sid, s["name"][:28], e, round(min(zs), 1), round(max(zs), 1)))
    rect_prism(sid, cx, cy, s["length_m"], s["width_m"], az, z0, e + h, mat_for(s))
    footprints.append((cx, cy, s["length_m"], s["width_m"], az))

# Ringförmige Agoren (Stoen als Volumen, Innenhof offen)
def ring(sid, inner_L, inner_W, az=None):
    s = S[sid]; cx, cy, e = s["local_x_m"], s["local_y_m"], s["elevation_m"]
    az = s["azimuth_deg"] if az is None else az
    L, W, h = s["length_m"], s["width_m"], s["height_m"]
    u = axis(az); v = np.array([-u[1], u[0]]); m = mat_for(s)
    dl, dw = (L - inner_L) / 2, (W - inner_W) / 2
    for sg in (-1, 1):
        c = np.array([cx, cy]) + sg * (inner_L / 2 + dl / 2) * u
        rect_prism(f"{sid}_a{sg}", c[0], c[1], dl, W, az, e - 0.6, e + h, m)
        c = np.array([cx, cy]) + sg * (inner_W / 2 + dw / 2) * v
        rect_prism(f"{sid}_b{sg}", c[0], c[1], inner_L, dw, az, e - 0.6, e + h, m)
    footprints.append((cx, cy, L, W, az))
ring("EP_03", 75, 75)
ring("EP_23", 160 - 2 * 9, 58 - 2 * 9)

# Großes Theater: gestufte Cavea + Orchestra + dreigeschossige Bühnenwand
s = S["EP_05"]; cx, cy, e = s["local_x_m"], s["local_y_m"], s["elevation_m"]
m = mat_for(s); phi = math.radians(90 - (s["azimuth_deg"] + 180))
for k, (r0, r1, hh) in enumerate([(14, 36, 8), (36, 55, 17), (55, 72.5, 28)]):
    sector(f"EP_05_cavea{k}", cx, cy, r0, r1, phi - math.pi / 2, phi + math.pi / 2, e - 2.0, e + hh, m)
sector("EP_05_orchestra", cx, cy, 0.1, 14, 0, 2 * math.pi, e - 2.0, e + 0.15, material("Orchestra", HEX["MAT_MARBLE_PAVEMENT"], 0.5), 48)
stage = np.array([cx, cy]) + axis(s["azimuth_deg"]) * 21
rect_prism("EP_05_scaenae", stage[0], stage[1], 42, 7, s["azimuth_deg"] + 90, e - 0.6, e + 18, material("Mat_" + s["material_accent"], HEX[s["material_accent"]], 0.7))
footprints.append((cx, cy, 145, 145, 0))
diag.append(("EP_05", "Grosses Theater", e, round(hz(cx, cy), 1), round(hz(*(np.array([cx, cy]) + axis(85) * 60)), 1)))

# Artemision: Podium + Cella + doppelter Säulenkranz (127 Säulen)
s = S["EP_28"]; cx, cy, e = s["local_x_m"], s["local_y_m"], s["elevation_m"]
m = mat_for(s); az = s["azimuth_deg"]
rect_prism("EP_28_krepis", cx, cy, 131, 79, az, e - 1.5, e + 2.9, m)
rect_prism("EP_28_cella", cx, cy, 70, 22, az, e + 2.9, e + 17, m)
cyl = bmesh.new(); bmesh.ops.create_cone(cyl, cap_ends=True, segments=12, radius1=0.92, radius2=0.8, depth=18.4)
cm = bpy.data.meshes.new("Saeule"); cyl.to_mesh(cm); cyl.free()
u = axis(az); v = np.array([-u[1], u[0]]); cnt = 0
for ring_off, (nl, nw) in ((0, (21, 9)), (6.5, (17, 5))):
    L_, W_ = 115 - 2 * ring_off, 55 - 2 * ring_off
    pos = []
    for i in range(nl): pos += [(-L_ / 2 + L_ * i / (nl - 1), -W_ / 2), (-L_ / 2 + L_ * i / (nl - 1), W_ / 2)]
    for j in range(1, nw - 1): pos += [(-L_ / 2, -W_ / 2 + W_ * j / (nw - 1)), (L_ / 2, -W_ / 2 + W_ * j / (nw - 1))]
    for a, b in pos:
        p = np.array([cx, cy]) + a * u + b * v
        o = bpy.data.objects.new(f"Saeule_{cnt}", cm); o.location = (p[0], p[1], e + 2.9 + 9.2)
        C_B.objects.link(o); o.data.materials.append(m) if not o.data.materials else None; cnt += 1
footprints.append((cx, cy, 131, 79, az)); diag.append(("EP_28", "Artemision", e, round(hz(cx, cy), 1), cnt))

# ------------------------------------------------------------------ Vegetation (Kulisse)
def tree_mesh(name, kind):
    bm = bmesh.new()
    if kind == "cypress":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=1.3, radius2=0.05, depth=10, matrix=__import__("mathutils").Matrix.Translation((0, 0, 5)))
    elif kind == "pine":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.35, radius2=0.25, depth=6, matrix=__import__("mathutils").Matrix.Translation((0, 0, 3)))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=3.4, matrix=__import__("mathutils").Matrix.Translation((0, 0, 7.4)) @ __import__("mathutils").Matrix.Diagonal((1, 1, 0.55, 1)))
    else:
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=2.3, matrix=__import__("mathutils").Matrix.Translation((0, 0, 2.4)) @ __import__("mathutils").Matrix.Diagonal((1, 1, 0.8, 1)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = False
    return me
tm_ = {"cypress": (tree_mesh("Zypresse", "cypress"), material("Zypresse", (0.08, 0.20, 0.10), 0.9)),
       "pine": (tree_mesh("Pinie", "pine"), material("Pinie", (0.14, 0.27, 0.13), 0.9)),
       "olive": (tree_mesh("Olive", "olive"), material("Olive", (0.34, 0.42, 0.27), 0.9))}
for me, mt in tm_.values(): me.materials.append(mt)

def inside_any(x, y, margin):
    for (cx, cy, L, W, az) in footprints:
        u = axis(az); a = (x - cx) * u[0] + (y - cy) * u[1]; b = -(x - cx) * u[1] + (y - cy) * u[0]
        if abs(a) < L / 2 + margin and abs(b) < W / 2 + margin: return True
    return False
roadpts = np.vstack([d[:, :2] for _, d in roads]); roadhw = np.concatenate([np.full(len(d), r["width_m"] / 2 + 9) for r, d in roads])
rng = np.random.default_rng(11); placed = 0; target = 2200; tries = 0
while placed < target and tries < 60000:
    tries += 1
    x = rng.uniform(X0 + 20, X0 + 10 * (NX - 1) - 20); y = rng.uniform(Y1 - 10 * (NY - 1) + 20, Y1 - 20)
    z = hz(x, y); i = int((Y1 - y) / STEP); j = int((x - X0) / STEP)
    sl_ = slope[min(i, NY - 1), min(j, NX - 1)]
    if z < 3.5 or sl_ > 1.0: continue
    p = 0.18 + 0.5 * min(max((z - 25) / 120, 0), 1) + 0.35 * min(sl_ / 0.5, 1) if z > 25 else 0.12
    if rng.random() > p: continue
    if inside_any(x, y, 12): continue
    if (np.hypot(roadpts[:, 0] - x, roadpts[:, 1] - y) < roadhw).any(): continue
    kind = "cypress" if rng.random() < (0.4 if z > 25 else 0.2) else ("pine" if rng.random() < 0.55 and z > 20 else "olive")
    o = bpy.data.objects.new(f"Baum_{placed}", tm_[kind][0]); o.location = (x, y, z - 0.2)
    sc_ = rng.uniform(0.7, 1.35); o.scale = (sc_, sc_, sc_ * rng.uniform(0.9, 1.2)); o.rotation_euler[2] = rng.uniform(0, 6.28)
    C_V.objects.link(o); placed += 1

# ------------------------------------------------------------------ Licht, Welt, Kameras
sun = bpy.data.lights.new("Sonne", "SUN"); sun.energy = 4.0; sun.angle = math.radians(0.8)
so = bpy.data.objects.new("Sonne", sun); C_K.objects.link(so)
d = Vector((math.sin(math.radians(235)) * math.cos(math.radians(42)), math.cos(math.radians(235)) * math.cos(math.radians(42)), math.sin(math.radians(42))))
so.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new("Welt"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.52, 0.68, 0.92, 1); bg.inputs[1].default_value = 0.8
try:
    sk = w.node_tree.nodes.new("ShaderNodeTexSky")
    for t in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING"):
        try: sk.sky_type = t; break
        except Exception: pass
    sk.sun_elevation = math.radians(42); sk.sun_rotation = math.radians(180 - 235 % 360); sk.sun_disc = False
    w.node_tree.links.new(sk.outputs["Color"], bg.inputs[0]); bg.inputs[1].default_value = 0.7
except Exception as ex:
    print("Sky-Fallback:", ex)

cams = [(c["id"], c["location_local"], c["target_local"], c["lens_mm"]) for c in J["camera_presets"]]
cams.append(("CAM_06_STADTKERN", [-420.0, -120.0, 230.0], [230.0, 60.0, 25.0], 30.0))
cams.append(("CAM_05_UEBERSICHT", [-900.0, -1100.0, 950.0], [250.0, 120.0, 20.0], 30.0))
cams.append(("CAM_04_HARBOUR_WEST", [-900.0, -150.0, 260.0], [-100.0, 230.0, 20.0], 28.0))
for cid, loc, tgt, lens in cams:
    cd = bpy.data.cameras.new(cid); cd.lens = lens; cd.clip_end = 8000
    co = bpy.data.objects.new(cid, cd); co.location = loc; C_K.objects.link(co)
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
sc.camera = bpy.data.objects["CAM_03_AERIAL_CITY_OVERVIEW"]
sc.view_settings.view_transform = "AgX"

os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
for row in diag: print("DIAG", row)
print("Bäume:", placed, "Objekte:", len(bpy.data.objects))
try:
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_a.glb"), export_format="GLB",
                              export_apply=False, export_yup=True)
except Exception as ex:
    print("GLTF-Fehler:", ex)
