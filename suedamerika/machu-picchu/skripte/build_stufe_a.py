"""Machu Picchu, stage A (framework). Builds the scene in Blender (bpy), saves the .blend and exports the .glb.

Contents: terrain (Copernicus GLO-30, resampled), 7 structures as blocks, 2 road axes, 8 terrace steps,
16 fountain basins, 5 PBR materials, 2 cameras, 1 sun.
NOT in stage A: trapezoidal walls, roofs, sculpted rock, vegetation, frescoes.

Input:  ../daten/machu_picchu_alles_komplett_v5.json, ../daten/machu_picchu_dem_cop30_10m.asc (Copernicus GLO-30, see lade_dem_copernicus.py)
Output: ../modell/machu_picchu_stufe_a.blend, ../modell/machu_picchu_stufe_a.glb
Run:    python3 -I build_stufe_a.py   (needs the bpy module)

Conventions: local metres, +X east, +Y north, Z = elevation minus Z0 (Z0 = 2020 m ü. NN).
Azimuth is compass degrees (0 = north, clockwise). Blocks run their length along the azimuth.
"""
import bpy, json, math, os
import numpy as np
from mathutils import Vector as Vec

HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.abspath(os.path.join(HERE, ".."))
DATA = os.path.join(MP, "daten")
MODELL = os.path.join(MP, "modell")
RENDER = os.path.join(MP, "renderings")
Z0 = 2020.0
STEP, X0, Y1 = 10.0, -800.0, 900.0

J = json.load(open(os.path.join(DATA, "machu_picchu_alles_komplett_v5.json")))["ephesus_3d_master"]
DEM = np.loadtxt(os.path.join(DATA, "machu_picchu_dem_cop30_10m.asc"), skiprows=6)
NY, NX = DEM.shape


def ground(x, y):
    """Nearest-cell terrain height relative to Z0."""
    j = min(max(int(round((x - X0) / STEP)), 0), NX - 1)
    i = min(max(int(round((Y1 - y) / STEP)), 0), NY - 1)
    return float(DEM[i, j]) - Z0


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def make_material(m):
    mt = bpy.data.materials.new(m["id"])
    mt.use_nodes = True
    b = mt.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*m["base_color_rgb"], 1.0)
    b.inputs["Roughness"].default_value = m["roughness"]
    b.inputs["Metallic"].default_value = m["metallic"]
    return mt


MAT = {m["id"]: make_material(m) for m in J["pbr_materials"]}


def link(obj):
    bpy.context.collection.objects.link(obj)
    return obj


def block(name, cx, cy, cz, sx, sy, sz, azimuth, mat):
    """Box with width sx, length sy (along azimuth), height sz; centre at (cx, cy, cz)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz))
    o = bpy.context.active_object
    o.name = name
    o.scale = (sx, sy, sz)
    o.rotation_euler = (0.0, 0.0, math.radians(-azimuth))   # local +Y -> compass azimuth
    o.data.materials.append(mat)
    return o


def along(cx, cy, az, t):
    """Point t metres from (cx, cy) along compass azimuth az."""
    return cx + t * math.sin(math.radians(az)), cy + t * math.cos(math.radians(az))


# ---------------------------------------------------------------- terrain
verts = [(X0 + STEP * j, Y1 - STEP * i, float(DEM[i, j]) - Z0) for i in range(NY) for j in range(NX)]
faces = []
for i in range(NY - 1):
    for j in range(NX - 1):
        a = i * NX + j
        faces.append((a, a + 1, a + NX + 1, a + NX))
me = bpy.data.meshes.new("Gelaende_Naeherung")
me.from_pydata(verts, [], faces)
me.update()
for p in me.polygons:
    p.use_smooth = True
    p.material_index = 0
me.materials.append(MAT["MAT_GRANITE_BEDROCK_MP"])
terrain = link(bpy.data.objects.new("Gelaende_Naeherung", me))

# ---------------------------------------------------------------- structures
for s in J["structures"]:
    sid = s["id"]
    x, y = s["local_x_m"], s["local_y_m"]
    h = s["height_m"]
    primary = MAT[s["material_primary"]]
    base = ground(x, y)
    block(f"{sid}_{s['name'][:24].replace(' ', '_')}", x, y, base + h / 2,
          s["width_m"], s["length_m"], h, s["azimuth_deg"], primary)

# ---------------------------------------------------------------- terraces (MP_04, simplified)
t = next(s for s in J["structures"] if s["id"] == "MP_04")
N_STEPS = 8
row = t["length_m"] / N_STEPS
for k in range(N_STEPS):
    off = -t["length_m"] / 2 + row * (k + 0.5)
    cx, cy = along(t["local_x_m"], t["local_y_m"], t["azimuth_deg"], off)
    top = ground(cx, cy) + (k + 1) * t["height_m"] / N_STEPS
    thickness = t["height_m"] / N_STEPS
    block(f"MP_04_Terrasse_{k+1:02d}", cx, cy, top - thickness / 2,
          t["width_m"], row, thickness, t["azimuth_deg"], MAT["MAT_GRANITE_RUBBLE_MORTAR"])

# ---------------------------------------------------------------- fountain basins (MP_06, 16 units)
f = next(s for s in J["structures"] if s["id"] == "MP_06")
for k in range(16):
    off = -f["length_m"] / 2 + f["length_m"] / 15 * k
    cx, cy = along(f["local_x_m"], f["local_y_m"], f["azimuth_deg"], off)
    block(f"MP_06_Brunnen_{k+1:02d}", cx, cy, ground(cx, cy) + 0.6, 2.0, 2.0, 1.2,
          f["azimuth_deg"], MAT["MAT_GRANITE_ASHLAR_INCA"])

# ---------------------------------------------------------------- roads (segments between waypoints)
for r in J["road_axes"]:
    wp = r["waypoints_local"]
    for k in range(len(wp) - 1):
        a, b = wp[k], wp[k + 1]
        dx, dy = b["x"] - a["x"], b["y"] - a["y"]
        length = math.hypot(dx, dy)
        az = math.degrees(math.atan2(dx, dy)) % 360
        cx, cy = (a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2
        cz = (a["z"] + b["z"]) / 2 - Z0 + 0.12
        block(f"{r['id']}_{k+1:02d}", cx, cy, cz, r["width_m"], length, 0.25, az,
              MAT[r["material"]])

# ---------------------------------------------------------------- sun and cameras
def aim(obj, origin, target):
    d = (Vec(target) - Vec(origin)).normalized()
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


LIGHT = {"el": 56.0, "az": 315.0}                       # LIGHT_MP_CLEAR_AFTERNOON (14:30)
el, az = math.radians(LIGHT["el"]), math.radians(LIGHT["az"])
sun_dir = Vec((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
sun_data = bpy.data.lights.new("Sonne", type="SUN")
sun_data.energy = 4.0
sun_data.color = (1.0, 0.95, 0.88)
sun = link(bpy.data.objects.new("Sonne", sun_data))
sun.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()

cams = {}
for c in J["camera_presets"]:
    loc = (c["location_local"][0], c["location_local"][1], c["location_local"][2] - Z0)
    tgt = (c["target_local"][0], c["target_local"][1], c["target_local"][2] - Z0)
    cd = bpy.data.cameras.new(c["id"])
    cd.lens = c["lens_mm"]
    cam = link(bpy.data.objects.new(c["id"], cd))
    cam.location = loc
    aim(cam, loc, tgt)
    cams[c["id"]] = cam

scene.camera = cams["CAM_MP_02_INTIHUATANA_PLAZA"]

# ---------------------------------------------------------------- render preview
os.makedirs(RENDER, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = int(os.environ.get("SAMPLES", 24))
scene.render.resolution_x, scene.render.resolution_y = 960, 540
scene.render.filepath = os.path.join(RENDER, "vorschau_stufe_a_kamera02.png")
if os.environ.get("RENDER", "1") == "1":
    bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- save and export
os.makedirs(MODELL, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MODELL, "machu_picchu_stufe_a.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(MODELL, "machu_picchu_stufe_a.glb"),
                          export_format="GLB", export_cameras=False)
print("fertig:", MODELL)
