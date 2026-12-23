"""Machu Picchu, stage B. Builds the scene in Blender (bpy), saves the .blend, exports the .glb and renders 3 previews.

Compared with stage A:
- Walls lean inward (4 deg), so each block is a tapered prism.
- Gabled thatch roofs on MP_03 and on the kancha houses of MP_05 (66 houses, courtyards left open).
- 12 terrace steps for MP_04 instead of 8.
- Procedural surface colour (noise + colour ramp) on all materials, base colour and roughness from the data file.
- About 260 trees (trunk + crown, shared mesh) on the slopes outside the central area.
- World light, an overview camera (added here), and 3 lighting presets from the data file.

Still NOT in stage B: sculpted rock, trapezoidal openings, frescoes, fountain detail beyond stage A, viewer.

Input:  ../daten/machu_picchu_alles_komplett_v5.json, ../daten/machu_picchu_dem_cop30_10m.asc
Output: ../modell/machu_picchu_stufe_b.blend, ../modell/machu_picchu_stufe_b.glb, ../renderings/stufe_b_*.png
Run:    python3 -I build_stufe_b.py      (needs the bpy module; set SAMPLES=n to change render samples)

Conventions as in stage A: metres, +X east, +Y north, Z = elevation - 2020 m; azimuth = compass degrees.
"""
import bpy, bmesh, json, math, os, random
import numpy as np
from mathutils import Matrix, Vector as Vec

HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.abspath(os.path.join(HERE, ".."))
DATA = os.path.join(MP, "daten")
MODELL = os.path.join(MP, "modell")
RENDER = os.path.join(MP, "renderings")
Z0 = 2020.0
STEP, X0, Y1 = 10.0, -800.0, 900.0
LEAN = 4.0          # wall lean in degrees
TERRACE_STEPS = 12

J = json.load(open(os.path.join(DATA, "machu_picchu_alles_komplett_v5.json")))["ephesus_3d_master"]
DEM = np.loadtxt(os.path.join(DATA, "machu_picchu_dem_cop30_10m.asc"), skiprows=6)
NY, NX = DEM.shape
S = {s["id"]: s for s in J["structures"]}


def ground(x, y):
    j = min(max(int(round((x - X0) / STEP)), 0), NX - 1)
    i = min(max(int(round((Y1 - y) / STEP)), 0), NY - 1)
    return float(DEM[i, j]) - Z0


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def make_material(m):
    """PBR material from the data file. Base colour is modulated by noise (procedural, no image textures)."""
    mt = bpy.data.materials.new(m["id"])
    mt.use_nodes = True
    nt = mt.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = m["roughness"]
    b.inputs["Metallic"].default_value = m["metallic"]
    r, g, bl = m["base_color_rgb"]
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e0, e1 = ramp.color_ramp.elements[0], ramp.color_ramp.elements[1]
    e0.position, e0.color = 0.35, (r * 0.7, g * 0.7, bl * 0.7, 1.0)
    e1.position, e1.color = 0.65, (min(r * 1.15, 1), min(g * 1.15, 1), min(bl * 1.15, 1), 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return mt


MAT = {m["id"]: make_material(m) for m in J["pbr_materials"]}


def link(obj):
    bpy.context.collection.objects.link(obj)
    return obj


def tapered_block(name, cx, cy, base_z, sx, sy, h, az, mat):
    """Box with inward-leaning walls: base sx x sy at base_z, top inset by h*tan(LEAN)."""
    hx, hy = sx / 2, sy / 2
    inset = h * math.tan(math.radians(LEAN))
    tx, ty = max(hx - inset, 0.2), max(hy - inset, 0.2)
    verts = [(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0),
             (-tx, -ty, h), (tx, -ty, h), (tx, ty, h), (-tx, ty, h)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.location = (cx, cy, base_z)
    o.rotation_euler = (0.0, 0.0, math.radians(-az))
    return o


def gable_roof(name, cx, cy, top_z, sx, sy, az, mat):
    """Thatch gable roof on top of a block, ridge along the block's length (azimuth)."""
    hx, hy = sx / 2 * 1.08, sy / 2 * 1.05
    rh = sx / 2 * math.tan(math.radians(40))
    verts = [(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0), (0, -hy, rh), (0, hy, rh)]
    faces = [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (3, 5, 2)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.location = (cx, cy, top_z)
    o.rotation_euler = (0.0, 0.0, math.radians(-az))
    return o


def along(cx, cy, az, t):
    return cx + t * math.sin(math.radians(az)), cy + t * math.cos(math.radians(az))


# ---------------------------------------------------------------- terrain
verts = [(X0 + STEP * j, Y1 - STEP * i, float(DEM[i, j]) - Z0) for i in range(NY) for j in range(NX)]
faces = []
for i in range(NY - 1):
    for j in range(NX - 1):
        a = i * NX + j
        faces.append((a, a + 1, a + NX + 1, a + NX))
me = bpy.data.meshes.new("Gelaende")
me.from_pydata(verts, [], faces)
me.update()
for p in me.polygons:
    p.use_smooth = True
me.materials.append(MAT["MAT_GRANITE_BEDROCK_MP"])
link(bpy.data.objects.new("Gelaende", me))

# ---------------------------------------------------------------- structures (tapered; roofs where accent is thatch)
for s in J["structures"]:
    sid = s["id"]
    x, y, h = s["local_x_m"], s["local_y_m"], s["height_m"]
    primary = MAT[s["material_primary"]]
    base = ground(x, y)
    tapered_block(f"{sid}_{s['name'][:24].replace(' ', '_')}", x, y, base,
                  s["width_m"], s["length_m"], h, s["azimuth_deg"], primary)
    if s["material_accent"] == "MAT_THATCH_GRASS_ROOF":
        gable_roof(f"{sid}_Dach", x, y, base + h, s["width_m"], s["length_m"], s["azimuth_deg"],
                   MAT["MAT_THATCH_GRASS_ROOF"])

# ---------------------------------------------------------------- kancha houses (MP_05), courtyards left open
k = S["MP_05"]
a = math.radians(k["azimuth_deg"])
house_n = 0
for iu in range(-5, 6):
    for iv in range(-4, 5):
        if (iu + iv) % 3 == 0:
            continue
        u, v = iu * 13.0, iv * 10.0
        x = k["local_x_m"] + u * math.cos(a) + v * math.sin(a)
        y = k["local_y_m"] - u * math.sin(a) + v * math.cos(a)
        base = ground(x, y)
        tapered_block(f"Haus_{house_n:02d}", x, y, base, 6.0, 9.0, 2.8, k["azimuth_deg"], MAT["MAT_GRANITE_RUBBLE_MORTAR"])
        gable_roof(f"Haus_{house_n:02d}_Dach", x, y, base + 2.8, 6.0, 9.0, k["azimuth_deg"], MAT["MAT_THATCH_GRASS_ROOF"])
        house_n += 1

# ---------------------------------------------------------------- terraces (MP_04, 12 steps)
t = S["MP_04"]
row = t["length_m"] / TERRACE_STEPS
for kk in range(TERRACE_STEPS):
    off = -t["length_m"] / 2 + row * (kk + 0.5)
    cx, cy = along(t["local_x_m"], t["local_y_m"], t["azimuth_deg"], off)
    thick = t["height_m"] / TERRACE_STEPS
    top = ground(cx, cy) + (kk + 1) * thick
    tapered_block(f"MP_04_Terrasse_{kk+1:02d}", cx, cy, top - thick, t["width_m"], row, thick,
                  t["azimuth_deg"], MAT["MAT_GRANITE_RUBBLE_MORTAR"])

# ---------------------------------------------------------------- fountain basins (MP_06, 16)
f = S["MP_06"]
for kk in range(16):
    off = -f["length_m"] / 2 + f["length_m"] / 15 * kk
    cx, cy = along(f["local_x_m"], f["local_y_m"], f["azimuth_deg"], off)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, ground(cx, cy) + 0.6))
    o = bpy.context.active_object
    o.name = f"MP_06_Brunnen_{kk+1:02d}"
    o.scale = (2.0, 2.0, 1.2)
    o.rotation_euler = (0.0, 0.0, math.radians(-f["azimuth_deg"]))
    o.data.materials.append(MAT["MAT_GRANITE_ASHLAR_INCA"])

# ---------------------------------------------------------------- roads
for r in J["road_axes"]:
    wp = r["waypoints_local"]
    for kk in range(len(wp) - 1):
        p, q = wp[kk], wp[kk + 1]
        dx, dy = q["x"] - p["x"], q["y"] - p["y"]
        length = math.hypot(dx, dy)
        az = math.degrees(math.atan2(dx, dy)) % 360
        cx, cy = (p["x"] + q["x"]) / 2, (p["y"] + q["y"]) / 2
        cz = (p["z"] + q["z"]) / 2 - Z0 + 0.12
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz))
        o = bpy.context.active_object
        o.name = f"{r['id']}_{kk+1:02d}"
        o.scale = (r["width_m"], length, 0.25)
        o.rotation_euler = (0.0, 0.0, math.radians(-az))
        o.data.materials.append(MAT[r["material"]])

# ---------------------------------------------------------------- trees (shared mesh: trunk = material 0, crown = material 1)
tree_me = bpy.data.meshes.new("Baum")
tbm = bmesh.new()
bmesh.ops.create_cone(tbm, cap_ends=True, segments=6, radius1=0.25, radius2=0.15, depth=3.0,
                      matrix=Matrix.Translation((0, 0, 1.5)))
crown = bmesh.ops.create_icosphere(tbm, subdivisions=2, radius=1.6,
                                   matrix=Matrix.Translation((0, 0, 4.2)))
for fc in tbm.faces:
    fc.material_index = 0 if fc.calc_center_median().z < 3.0 else 1
tbm.to_mesh(tree_me)
tbm.free()
tree_me.materials.append(MAT["MAT_THATCH_GRASS_ROOF"])
tree_me.materials.append(MAT["MAT_ANDEAN_TERRACE_GRASS"])
rnd = random.Random(42)
n_trees = 0
while n_trees < 260:
    x, y = rnd.uniform(-800, 800), rnd.uniform(-900, 900)
    g = ground(x, y)
    if abs(x) < 200 and abs(y) < 200:
        continue
    if not (150 < g < 800):
        continue
    o = link(bpy.data.objects.new(f"Baum_{n_trees:03d}", tree_me))
    o.location = (x, y, g)
    o.rotation_euler = (0.0, 0.0, rnd.uniform(0, 2 * math.pi))
    sc = rnd.uniform(0.8, 1.3)
    o.scale = (sc, sc, sc)
    n_trees += 1

# ---------------------------------------------------------------- world, sun, cameras
world = bpy.data.worlds.new("Welt")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.45, 0.55, 0.65, 1.0)
bg.inputs["Strength"].default_value = 0.8
scene.world = world

sun_data = bpy.data.lights.new("Sonne", type="SUN")
sun_data.energy = 4.0
sun_data.color = (1.0, 0.95, 0.88)
sun = link(bpy.data.objects.new("Sonne", sun_data))


def set_sun(el_deg, az_deg):
    el, az = math.radians(el_deg), math.radians(az_deg)
    d = Vec((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()


def aim(obj, origin, target):
    obj.rotation_euler = (Vec(target) - Vec(origin)).normalized().to_track_quat("-Z", "Y").to_euler()


cams = {}
for c in J["camera_presets"]:
    loc = (c["location_local"][0], c["location_local"][1], c["location_local"][2] - Z0)
    tgt = (c["target_local"][0], c["target_local"][1], c["target_local"][2] - Z0)
    cd = bpy.data.cameras.new(c["id"])
    cd.lens = c["lens_mm"]
    cd.clip_end = 10000.0
    cam = link(bpy.data.objects.new(c["id"], cd))
    loc = (loc[0], loc[1], loc[2] + 3.0)   # lift 3 m: stage A camera 02 sat inside the roof/terrain
    cam.location = loc
    aim(cam, loc, tgt)
    cams[c["id"]] = cam

# overview camera (added in stage B): south-north view over the whole citadel
ov_d = bpy.data.cameras.new("CAM_UEBERSICHT_B")
ov_d.lens = 50
ov_d.clip_end = 10000.0
ov = link(bpy.data.objects.new("CAM_UEBERSICHT_B", ov_d))
ov.location = (120.0, -1200.0, 1500.0)
aim(ov, ov.location, (0.0, 0.0, 420.0))

# ---------------------------------------------------------------- renders (3 lighting presets from the data file)
os.makedirs(RENDER, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = int(os.environ.get("SAMPLES", 32))
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 960, 540
PRESETS = [
    ("CAM_MP_01_CLASSIC_RIDGE_VIEW", 22.0, 75.0, "stufe_b_kamera01_morgen.png"),       # LIGHT_MP_MORNING_MIST
    ("CAM_MP_02_INTIHUATANA_PLAZA", 56.0, 315.0, "stufe_b_kamera02_nachmittag.png"),    # LIGHT_MP_CLEAR_AFTERNOON
    ("CAM_UEBERSICHT_B", 18.0, 285.0, "stufe_b_uebersicht_abend.png"),                  # LIGHT_MP_GOLDEN_RIDGE
]
if os.environ.get("RENDER", "1") == "1":
    for cam_name, el, az, fn in PRESETS:
        scene.camera = cams.get(cam_name, ov) if cam_name != "CAM_UEBERSICHT_B" else ov
        set_sun(el, az)
        scene.render.filepath = os.path.join(RENDER, fn)
        bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- save and export
os.makedirs(MODELL, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MODELL, "machu_picchu_stufe_b.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(MODELL, "machu_picchu_stufe_b.glb"),
                          export_format="GLB", export_cameras=False)
print("fertig: Stufe B,", house_n, "Haeuser,", n_trees, "Baeume")
