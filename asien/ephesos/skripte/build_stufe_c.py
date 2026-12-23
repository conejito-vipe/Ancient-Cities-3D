import bpy, bmesh, math, json, sys, os, random
import numpy as np
from mathutils import Vector, Matrix

MODE, OUT = sys.argv[-2], sys.argv[-1]
SRC = os.path.join(OUT, "ephesos_stufe_b.blend"); DST = os.path.join(OUT, "ephesos_stufe_c.blend")
JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten", "ephesus_alles_komplett_v5.json")
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit_b.py")

# ============================================================ RENDER
if MODE == "render":
    bpy.ops.wm.open_mainfile(filepath=DST); sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("SAMPLES", 32))
    sc.cycles.use_denoising = True; sc.render.resolution_x = 1600; sc.render.resolution_y = 900
    sc.view_settings.exposure = -0.4; only = os.environ.get("ONLY")
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = 0.45
        if n.type == "TEX_SKY":
            try: n.air_density = 0.5; n.dust_density = 0.3
            except Exception: pass
    views = json.loads(bpy.data.texts["views_c"].as_string())
    for tag, (cam, el, az, col) in views.items():
        if only and tag not in only.split(","): continue
        for o in bpy.data.objects: o.hide_render = False if o.type != "EMPTY" else o.hide_render
        for nm in {"Hanghaus": ["EP_14", "EP_11_L", "EP_11_R", "EP_13", "EP_15"]}.get(tag, []):
            if nm in bpy.data.objects: bpy.data.objects[nm].hide_render = True
        sc.camera = bpy.data.objects[cam]; sun = bpy.data.objects["Sonne"]
        d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
        sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sun.data.color = col; sun.data.energy = 2.6
        sc.render.filepath = os.path.join(OUT, f"detail_{tag}.png"); bpy.ops.render.render(write_still=True)
    sys.exit(0)

# ============================================================ BUILD
bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene
J = json.load(open(JSON))["ephesus_3d_master"]; S = {s["id"]: s for s in J["structures"]}
ROADS = {r["id"]: np.array([[p["x"], p["y"], p["z"]] for p in r["waypoints_local"]]) for r in J["road_axes"]}
for o in list(bpy.data.objects):
    if o.name.startswith(("EP_18", "EP_07", "EP_21", "EP_12", "EP_03_")) and o.type == "MESH" and not o.name.startswith("Detail"):
        bpy.data.objects.remove(o, do_unlink=True)
exec(compile(open(KIT).read(), "kit", "exec"))
mk("plaster", (0.87, 0.80, 0.69), 0.8)

def resample(P, step):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; ds = np.arange(0, d[-1], step)
    return np.stack([np.interp(ds, d, P[:, k]) for k in range(3)], 1)
def put_mesh(name, parent, c, mesh, pts, z):
    for i, (x, y) in enumerate(pts):
        o = bpy.data.objects.new(f"{name}_s{i}", mesh); o.parent = parent; o.location = (x, y, z); c.objects.link(o)
def doric(D, H):
    key = ("dor", round(D, 3), round(H, 3))
    if key in COLS: return COLS[key]
    bm = bmesh.new(); R = D / 2; zs = H - 0.6 * D; rings = []
    for ri in range(7):
        t = ri / 6; r = R * (1 - 0.16 * t); rings.append([bm.verts.new(((r if k % 2 == 0 else r * 0.94) * math.cos(2 * math.pi * k / 40), (r if k % 2 == 0 else r * 0.94) * math.sin(2 * math.pi * k / 40), zs * t)) for k in range(40)])
    for ri in range(6):
        for k in range(40):
            try: bm.faces.new((rings[ri][k], rings[ri][(k + 1) % 40], rings[ri + 1][(k + 1) % 40], rings[ri + 1][k])).smooth = True
            except ValueError: pass
    lathe(bm, [(R * .84, zs), (R * .84, zs + .05 * D), (R * 1.2, zs + .2 * D), (R * 1.25, zs + .3 * D)], 32); cube(bm, 0, 0, zs + .375 * D, 1.5 * D, 1.5 * D, .15 * D)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); m = bpy.data.meshes.new(f"Dorisch_{D:.2f}"); bm.to_mesh(m); bm.free(); m.materials.append(MAT["marble"]); COLS[key] = m; return m
def revolve(bm, prof, a0, a1, seg):
    rings = [[bm.verts.new((r * math.cos(a0 + (a1 - a0) * i / seg), r * math.sin(a0 + (a1 - a0) * i / seg), z)) for (r, z) in prof] for i in range(seg + 1)]; n = len(prof)
    for i in range(seg):
        for j in range(n):
            try: bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % n], rings[i][(j + 1) % n]))
            except ValueError: pass
    for ring, fl in ((rings[0], 1), (rings[-1], -1)):
        try: bm.faces.new(ring[::fl])
        except ValueError: pass
def entab_ring(B, hx, hy, z0, h):
    entab(B, 0, 2 * hx + 1.5, hy, 1.8, z0, h); entab(B, 0, 2 * hx + 1.5, -hy, 1.8, z0, h)
    for sx in (-1, 1): cube(B["marble"], sx * hx, 0, z0 + .5 * h, 1.8, 2 * hy, h)

# ------------------------------------------------ Domitianstempel (Front nach 80°)
cD = C("Detail_Domitian"); s = S["EP_18"]; E = holder("Domitian", s["local_x_m"], s["local_y_m"], s["elevation_m"], 80, cD); B = newB()
cube(B["marble"], 0, -8, -4.5, 52, 100, 9); cube(B["marble"], 0, 0, 0.75, 28, 40, 1.5); steps(B, 0, 12, 20, 5, 0.3, 0.5)
for i in range(11):
    for sx in (-1, 1): cube(B["dark"], sx * 26.05, -50 + 9 * i, -4.0, 4.5, .12, 6.0)
cube(B["marble"], 0, -3, 1.5 + 5.75, 17, 24, 11.5); cube(B["dark"], 0, 9.05, 1.5 + 3, 3, .1, 6)
zc = 1.5 + 10.8; entab_ring(B, 12, 17, zc, 1.8); pediment(B, 0, 26, 17, 1.8, zc + 1.8, 3.0); pediment(B, 0, 26, -17, 1.8, zc + 1.8, 3.0)
roof(B, 0, 24, -17, 17, zc + 1.8, 3.0); emit("Domitian", B, E, cD)
pts = [(x, y) for x in np.linspace(-12, 12, 8) for y in (-17, 17)] + [(x, y) for x in (-12, 12) for y in np.linspace(-17, 17, 13)[1:-1]]
put_cols("Domitian", E, cD, pts, 1.1, 10.8, 1.5)

# ------------------------------------------------ Hafenthermen (Längsachse 262°)
cH = C("Detail_Hafenthermen"); s = S["EP_07"]; E = holder("Hafenthermen", s["local_x_m"], s["local_y_m"], s["elevation_m"], 262, cH); B = newB()
for i, xc in enumerate((-57, -28.5, 0, 28.5, 57)):
    key = "marble" if i == 2 else "brick"; hallw = 26.0; hh = 6.0
    cube(B[key], xc - hallw / 2, -52, hh / 2, 1.2, 60, hh); cube(B[key], xc + hallw / 2, -52, hh / 2, 1.2, 60, hh)
    prism_xz(B[key], [(xc + hallw / 2 * math.cos(t), hh + 11 * math.sin(t)) for t in np.linspace(0, math.pi, 16)], -82, -22)
cube(B["brick"], 0, -83, 9, 145, 1.5, 18); cube(B["brick"], 0, -22, 5, 145, 1.5, 10)
for sx in (-1, 1): cube(B["brick"], sx * 72.5, -52, 5, 1.5, 60, 10)
ring_in, ring_out = (80, 70), (100, 90)
for sg in (-1, 1):
    cube(B["marble"], sg * 45, 30, 4.0, 10, 90, 8); cube(B["marble"], 0, 30 + sg * 40, 4.0, 90, 10, 8)
cube(B["stone"], 0, 30, 0.05, 80, 70, 0.1)
cube(B["terra"], 0, 30 + 45 + 0.001, 0, 0.01, 0.01, 0.01)
for sg in (-1, 1): prism_xz(B["terra"], [(sg * 40, 8), (sg * 50, 8), (sg * 40, 8)] if False else [(sg * 40 - 0.3 * sg, 8), (sg * 50.3, 8), (sg * 50.3, 8.2), (sg * 40 - 0.3 * sg, 9.4)] if sg > 0 else [(-50.3, 8), (-39.7, 8), (-39.7, 9.4), (-50.3, 8.2)], -15, 75)
emit("Hafenthermen", B, E, cH)
perim = [(x, y) for x in np.arange(-38, 38.1, 4) for y in (-5, 65)] + [(x, y) for x in (-38, 38) for y in np.arange(-1, 65, 4)]
put_cols("Hafenthermen", E, cH, perim, 0.55, 5.2, 0.1)

# ------------------------------------------------ Odeon (Bühne nach 170°)
cO = C("Detail_Odeon"); s = S["EP_21"]; E = holder("Odeon", s["local_x_m"], s["local_y_m"], s["elevation_m"], 170, cO); B = newB()
rows, r0, r1, dz = 22, 4.0, 16.5, 0.42; P = [(r0, -2), (r0, 0)]; zc = 0
for k in range(rows):
    ra, rb = r0 + (r1 - r0) * k / rows, r0 + (r1 - r0) * (k + 1) / rows; P += [(ra, zc + dz), (rb, zc + dz)]; zc += dz
P += [(r1, -2)]; revolve(B["marble"], P, -math.pi, 0, 18)
revolve(B["marble"], [(r1, -1), (r1 + 0.8, -1), (r1 + 0.8, 10.5), (r1, 10.5)], -math.pi, 0, 18)
lathe(B["stone"], [(0.1, 0.02), (r0, 0.02)], 32); cube(B["marble"], 0, 9.5, 5.0, 34, 2.0, 10)
for ti, (z0, hc, Dc) in enumerate(((0.0, 4.4, 0.45), (5.0, 3.6, 0.40))):
    entab(B, 0, 34, 8.2, 1.8, z0 + hc, 0.7 if ti == 0 else 0.6)
    for xx in np.linspace(-14, 14, 8): cube(B["dark"], xx, 8.45, z0 + hc / 2, 2.0, .1, hc * .75)
roof(B, 0, 34, -17.5, 11, 10.6, 3.6); emit("Odeon", B, E, cO)
for ti, (z0, hc, Dc) in enumerate(((0.0, 4.4, 0.45), (5.0, 3.6, 0.40))): put_cols(f"Odeon_t{ti}", E, cO, [(x, 7.6) for x in np.linspace(-14, 14, 8)], Dc, hc, z0)

# ------------------------------------------------ Tetragonos-Agora (Stoen, 4 Seiten)
cT = C("Detail_Tetragonos"); s = S["EP_03"]; EA = holder("Tetragonos", s["local_x_m"], s["local_y_m"], s["elevation_m"], 162, cT)
sides = []; B = newB()
cube(B["stone"], 0, 0, 0.02, 75, 75, 0.04)
emit("Tetragonos_Hof", B, EA, cT)
B = newB(); xin, xmid, xout = 37.5, 47.0, 55.5
cube(B["marble"], xout, 0, 4.25, 1.0, 112, 8.5)
for i in range(-14, 15): cube(B["dark"], xout - 0.55, i * 3.8, 1.7, .1, 2.6, 3.4)
for xx in (xin, xmid):
    entab(B, 0, 1.0, 0, 1.0, 5.6, 1.2, False) if False else None
cube(B["marble"], xin, 0, 6.2, 1.6, 75, 1.2); cube(B["marble"], xmid, 0, 6.2, 1.6, 75, 1.2)
cube(B["stone"], (xin + xout) / 2, 0, 0.05, xout - xin, 112, 0.1)
prism_xz(B["terra"], [(xin - 0.4, 6.8), (xout + 0.4, 8.7), (xout + 0.4, 8.9), (xin - 0.4, 7.0)], -56, 56)
emit("Tetragonos_Seite", B, EA, cT)
ys = np.arange(-37.5, 37.6, 3.75)
mD = doric(0.7, 5.6); mI = doric(0.55, 5.6)
put_mesh("Tetragonos_a", EA, cT, mD, [(xin, y) for y in ys], 0.0); put_mesh("Tetragonos_b", EA, cT, mI, [(xmid, y) for y in ys], 0.0)
base_objs = [o for o in cT.objects if o.name.startswith("Tetragonos_") and o.type == "MESH" and o.parent == EA and "Hof" not in o.name]
for k in (1, 2, 3):
    ek = holder(f"Tetragonos_r{k}", s["local_x_m"], s["local_y_m"], s["elevation_m"], 162 - 90 * k, cT)
    for o in base_objs:
        n = bpy.data.objects.new(o.name + f"_r{k}", o.data); n.parent = ek; n.location = o.location; n.rotation_euler = o.rotation_euler; n.scale = o.scale; cT.objects.link(n)

# ------------------------------------------------ Hanghäuser 1+2 (gestaffelte Terrassen)
cX = C("Detail_Hanghaus"); s = S["EP_12"]; E = holder("Hanghaus", s["local_x_m"], s["local_y_m"], s["elevation_m"] - 8, 215, cX); B = newB()
random.seed(3); colpts = []
for k in range(4):
    zt = 3.0 * k + 1.0; y0 = -26 + 16 * k
    cube(B["marble"], 0, y0, (zt - 8) / 2 + 0.0, 95, 16, zt + 8)
    for h in range(3):
        xc = -32 + 32 * h; w, d = 28.0, 14.0
        for sx in (-1, 1): cube(B["plaster"], xc + sx * w / 2, y0, zt + 1.6, .6, d, 3.2)
        cube(B["plaster"], xc, y0 - d / 2, zt + 1.6, w, .6, 3.2); cube(B["plaster"], xc, y0 + d / 2, zt + 1.6, w, .6, 3.2)
        cube(B["stone"], xc - 4, y0, zt + .06, 11, 8, .12)
        roof(B, xc + 9, 10.0, y0 - d / 2 + .3, y0 + d / 2 - .3, zt + 3.2, 1.6) if False else prism_xz(B["terra"], [(xc + 4.5, zt + 3.0), (xc + 14.3, zt + 3.0), (xc + 9.4, zt + 4.9)], y0 - 6.7, y0 + 6.7)
        colpts += [(xc - 4 + dx, y0 + dy, zt) for dx in (-5, -1.7, 1.7, 5) for dy in (-3.5, 3.5)]
emit("Hanghaus", B, E, cX)
mS = column(0.34, 3.0)
for i, (x, y, z) in enumerate(colpts):
    o = bpy.data.objects.new(f"Hanghaus_s{i}", mS); o.parent = E; o.location = (x, y, z); cX.objects.link(o)

# ------------------------------------------------ Stadtgefüge (schematische Wohnhäuser)
cW = C("Stadtgefuege_schematisch")
fps = [(q["local_x_m"], q["local_y_m"], q["length_m"], q["width_m"], q["azimuth_deg"]) for q in J["structures"] if q["id"] not in ("EP_27", "EP_29", "EP_28")]
dens = np.vstack([np.array([[p[0], p[1]] for p in resample(P, 8.0)]) for P in ROADS.values()]); terr = bpy.data.objects["Gelaende"]
tm = terr.data; tc = np.empty(len(tm.vertices) * 3); tm.vertices.foreach_get("co", tc); tc = tc.reshape(-1, 3); nx, ny = 301, 231
def zat(x, y):
    j = int(round((x + 800) / 10)); i = int(round((1350 - y) / 10)); j = min(max(j, 0), nx - 1); i = min(max(i, 0), ny - 1); return tc[i * nx + j, 2]
def inside(x, y, m):
    for cx_, cy_, L_, W_, az_ in fps:
        u = np.array([math.sin(math.radians(az_)), math.cos(math.radians(az_))]); a_ = (x - cx_) * u[0] + (y - cy_) * u[1]; b_ = -(x - cx_) * u[1] + (y - cy_) * u[0]
        if abs(a_) < L_ / 2 + m and abs(b_) < W_ / 2 + m: return True
    return False
tmpl = {}
for nme, (w, d, h) in {"A": (8, 10, 3.4), "B": (10, 12, 5.8), "C": (7, 7, 3.2)}.items():
    bw = bmesh.new(); cube(bw, 0, 0, h / 2, w, d, h); mw = bpy.data.meshes.new("HausW" + nme); bw.to_mesh(mw); bw.free(); mw.materials.append(MAT["plaster"])
    br = bmesh.new(); prism_xz(br, [(-w / 2 - .4, h), (w / 2 + .4, h), (0, h + 1.8)], -d / 2 - .4, d / 2 + .4); mr = bpy.data.meshes.new("HausR" + nme); br.to_mesh(mr); br.free(); mr.materials.append(MAT["terra"])
    tmpl[nme] = (mw, mr)
random.seed(21); n = 0; tries = 0
while n < 320 and tries < 40000:
    tries += 1; x = random.uniform(-380, 560); y = random.uniform(-320, 520); z = zat(x, y)
    if z < 4.5 or z > 48: continue
    if inside(x, y, 14): continue
    if (np.hypot(dens[:, 0] - x, dens[:, 1] - y) < 12).any(): continue
    if abs(zat(x + 8, y) - zat(x - 8, y)) > 4 or abs(zat(x, y + 8) - zat(x, y - 8)) > 4: continue
    k = random.choice("AAABC"); mw, mr = tmpl[k]; rz = random.choice((0, math.pi / 2)) + random.uniform(-.1, .1)
    for me_ in (mw, mr):
        o = bpy.data.objects.new(f"Haus{n}", me_); o.location = (x, y, z - 0.5); o.rotation_euler[2] = rz; cW.objects.link(o)
    n += 1
print("Häuser:", n)

# ------------------------------------------------ Kameras
bpy.context.view_layer.update()
def cam(name, h, loc, tgt, lens):
    wl = h.matrix_world @ Vector(loc) if h else Vector(loc); wt = h.matrix_world @ Vector(tgt) if h else Vector(tgt)
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 8000; co_ = bpy.data.objects.new(name, cd); co_.location = wl
    co_.rotation_euler = (wt - wl).to_track_quat('-Z', 'Y').to_euler(); bpy.data.collections["Kameras_Licht"].objects.link(co_)
H_ = bpy.data.objects
cam("D_DOMITIAN", H_["Domitian"], (30, 48, 14), (0, 0, 8), 30); cam("D_HAFENTHERMEN", H_["Hafenthermen"], (-150, -150, 90), (0, -10, 4), 30)
cam("D_ODEON", H_["Odeon"], (-24, 22, 16), (0, -2, 4), 30); cam("D_TETRAGONOS", H_["Tetragonos"], (-110, -130, 85), (0, 0, 0), 30)
cam("D_HANGHAUS", H_["Hanghaus"], (-45, -70, 48), (0, 2, 8), 30); cam("D_STADT", None, (-380, -140, 170), (120, 160, 15), 28)
views = {"Domitian": ("D_DOMITIAN", 38, 80 - 35, (1.0, .95, .88)), "Hafenthermen": ("D_HAFENTHERMEN", 40, 230, (1, .95, .88)), "Odeon": ("D_ODEON", 38, 150, (1, .95, .88)),
         "Tetragonos": ("D_TETRAGONOS", 40, 230, (1, .95, .88)), "Hanghaus": ("D_HANGHAUS", 38, 215 - 30, (1, .95, .88)), "Stadt": ("D_STADT", 38, 235, (1, .95, .88))}
tx = bpy.data.texts.new("views_c"); tx.write(json.dumps(views))
bpy.ops.wm.save_as_mainfile(filepath=DST)
try: bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_c.glb"), export_format="GLB", export_cameras=False)
except Exception as ex: print("GLTF-Fehler:", ex)
print("Objekte:", len(bpy.data.objects))
