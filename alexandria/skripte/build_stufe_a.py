"""Alexandria – Stufe A (Grobmodell): Gelände, Wasser, Hauptbauten als Blöcke, Kanobos-Straße, Kolonnaden, Kameras, Licht.

Aufruf (aus dem Ordner alexandria/):
    python3 skripte/build_stufe_a.py build modell          # erzeugt .blend und .glb
    python3 skripte/build_stufe_a.py render modell          # Vorschauen nach renderings/stufe_a/
Umgebungsvariable SAMPLES (Cycles-Samples, Standard 24) und ONLY (Name eines Kamera-Tags) optional.

Koordinaten wie in der Projektdatei: +X Ost, +Y Nord, Z Höhe in m ü. NN.
Alle Maße stammen aus daten/alexandria_alles_komplett_v5.json bzw. sind unter
daten/korrekturen.md als offen oder korrigiert dokumentiert.
"""
import bpy
import bmesh
import json
import math
import os
import sys

import numpy as np
from mathutils import Vector

MODE = sys.argv[-2]
OUT = os.path.abspath(sys.argv[-1])
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "daten")
BLEND = os.path.join(OUT, "alexandria_stufe_a.blend")
GLB = os.path.join(OUT, "alexandria_stufe_a.glb")
RENDER_DIR = os.path.join(HERE, "..", "renderings", "stufe_a")

# ------------------------------------------------------------------ Render-Modus
def render():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = int(os.environ.get("SAMPLES", 24))
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    sc.render.resolution_x = 1600
    sc.render.resolution_y = 900
    os.makedirs(RENDER_DIR, exist_ok=True)
    only = os.environ.get("ONLY")
    sun = bpy.data.objects["Sonne"]
    for tag, cam_name, el, az, col, energy in CAMERA_RENDERS:
        if only and tag != only:
            continue
        sc.camera = bpy.data.objects[cam_name]
        set_sun(sun, el, az, col, energy)
        sc.render.filepath = os.path.join(RENDER_DIR, f"render_{tag}.png")
        bpy.ops.render.render(write_still=True)
        print("gerendert:", sc.render.filepath)


# ------------------------------------------------------------------ Daten
J = json.load(open(os.path.join(DATA, "alexandria_alles_komplett_v5.json"), encoding="utf-8"))["ephesus_3d_master"]
S = {s["id"]: s for s in J["structures"]}
MAT_RGB = {m["id"]: m["base_color_rgb"] for m in J["pbr_materials"]}
LIGHTS = {l["id"]: l for l in J["lighting_presets"]}
CAMS = {c["id"]: c for c in J["camera_presets"]}

# Gelände (aus daten/alexandria_10m_dem.asc, Zeile 0 = Norden)
DEM_PATH = os.path.join(DATA, "alexandria_10m_dem.asc")
dem = np.loadtxt(DEM_PATH, skiprows=6)
dem = np.flipud(dem)   # Zeile 0 = Süden, wie im Gitter unten
# Gitter für das Modell: 20 m statt 10 m, damit die glTF-Datei handhabbar bleibt (vgl. Ephesos ca. 17 MB)
DEC = int(os.environ.get("DEC", 2))
dem = dem[::DEC, ::DEC]
NY, NX = dem.shape
X0, Y0, STEP = -3500.0, -3000.0, 10.0 * DEC
GX, GY = np.meshgrid(X0 + STEP * np.arange(NX), Y0 + STEP * np.arange(NY))


def hz(x, y):
    """Geländehöhe an (x, y) durch bilineare Interpolation."""
    fj = min(max((x - X0) / STEP, 0), NX - 1.001)
    fi = min(max((y - Y0) / STEP, 0), NY - 1.001)
    j, i = int(fj), int(fi)
    tj, ti = fj - j, fi - i
    return (dem[i, j] * (1 - tj) * (1 - ti) + dem[i, j + 1] * tj * (1 - ti)
            + dem[i + 1, j] * (1 - tj) * ti + dem[i + 1, j + 1] * tj * ti)


def axis(az):
    r = math.radians(az)
    return np.array([math.sin(r), math.cos(r)])


def local(cx, cy, a, b, az):
    """Punkt im Rechteck-System (Achse az): a entlang, b quer."""
    u = axis(az)
    v = np.array([-u[1], u[0]])
    p = np.array([cx, cy]) + a * u + b * v
    return float(p[0]), float(p[1])


# ------------------------------------------------------------------ Blender-Hilfen
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def collection(name):
    c = bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c


C_T = collection("Gelaende")
C_W = collection("Wasser")
C_R = collection("Strassen")
C_B = collection("Bauwerke")
C_V = collection("Saeulen")
C_K = collection("Kameras_Licht")

_mats = {}


def material(name, rgb, rough=0.75):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb[:3], 1.0)
    b.inputs["Roughness"].default_value = rough
    _mats[name] = m
    return m


def make_obj(name, verts, faces, mat, coll, recalc=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    if recalc:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    me.update()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.data.materials.append(mat)
    return o


def prism(name, poly, z0, z1, mat, coll=None):
    """Konvexes Polygon (Liste (x, y)) von z0 bis z1 extrudieren."""
    coll = coll or C_B
    n = len(poly)
    v = [(p[0], p[1], z0) for p in poly] + [(p[0], p[1], z1) for p in poly]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    f += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    return make_obj(name, v, f, mat, coll)


def rect_prism(name, cx, cy, L, W, az, z0, z1, mat, coll=None):
    u = axis(az)
    v = np.array([-u[1], u[0]])
    c = np.array([cx, cy])
    corners = [c + sx * L / 2 * u + sy * W / 2 * v for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return prism(name, corners, z0, z1, mat, coll)


def polygon_circle(cx, cy, r, n=16):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def sector(name, cx, cy, r0, r1, phi0, phi1, z0, z1, mat, n=40):
    """Ringsegment (Radianten) als Körper, für Cavea."""
    v, f = [], []
    for k in range(n + 1):
        a = phi0 + (phi1 - phi0) * k / n
        for r in (r1, r0):
            for z in (z0, z1):
                v.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    for k in range(n):
        b = k * 4
        c = b + 4
        f += [(b, c, c + 1, b + 1), (b + 2, b + 3, c + 3, c + 2),
              (b + 1, c + 1, c + 3, b + 3), (b, b + 2, c + 2, c)]
    f += [(0, 1, 3, 2), (n * 4, n * 4 + 2, n * 4 + 3, n * 4 + 1)]
    return make_obj(name, v, f, mat, C_B, recalc=False)


def set_sun(sun, elevation, azimuth, color, energy):
    el, az = math.radians(elevation), math.radians(azimuth)
    d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sun.data.color = color
    sun.data.energy = energy


def kelvin_rgb(k):
    return {4000: (1.0, 0.80, 0.60), 4500: (1.0, 0.86, 0.70), 5500: (1.0, 0.95, 0.88)}.get(k, (1.0, 0.95, 0.88))


# ------------------------------------------------------------------ Gelände
# Höhenfeld aus DEM; Färbung nach Höhe und Steigung
terrain_mat = material("Alexandria_Gelaende", (0.6, 0.57, 0.48), 0.92)
verts = np.stack([GX.ravel(), GY.ravel(), dem.ravel()], axis=1)
idx = np.arange(NY * NX).reshape(NY, NX)
quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], axis=-1).reshape(-1, 4)
terrain = make_obj("Gelaende", verts, quads.tolist(), terrain_mat, C_T, recalc=False)

sand = np.array([0.66, 0.60, 0.46])
lime = np.array([0.40, 0.36, 0.27])
green = np.array([0.22, 0.28, 0.12])
rock = np.array([0.50, 0.47, 0.42])
slope = np.hypot(*np.gradient(dem, STEP))
wet = np.clip((1.5 - dem) / 1.0, 0, 1)[..., None]         # Küste und Ufer
vegetated = np.clip((dem - 3.0) / 10.0, 0, 1)[..., None]
steep = np.clip((slope - 0.25) / 0.45, 0, 1)[..., None]
base = lime * (1 - vegetated) + green * vegetated * 0.8
base = base * (1 - wet) + sand * wet
col = base * (1 - steep) + rock * steep
colors = np.concatenate([col, np.ones(col.shape[:2] + (1,))], axis=-1).reshape(-1, 4)
ca = terrain.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
ca.data.foreach_set("color", colors.reshape(-1))
nt = terrain_mat.node_tree
attr = nt.nodes.new("ShaderNodeAttribute")
attr.attribute_name = "Col"
nt.links.new(attr.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])

# ------------------------------------------------------------------ Wasser
x_min, x_max = X0, X0 + STEP * (NX - 1)
y_min, y_max = Y0, Y0 + STEP * (NY - 1)
water_mat = material("Mittelmeer_Wasser", MAT_RGB["MAT_MEDITERRANEAN_SEA_WATER"], 0.12)
water = make_obj("Wasser", [(x_min, y_min, 0.5), (x_max, y_min, 0.5), (x_max, y_max, 0.5), (x_min, y_max, 0.5)],
                 [(0, 1, 2, 3)], water_mat, C_W, recalc=False)

# ------------------------------------------------------------------ Bauwerke
lime_mat = material("Mat_Kalkstein", MAT_RGB["MAT_LIMESTONE_ALEXANDRIA"], 0.72)
marble_mat = material("Mat_Marmor", MAT_RGB["MAT_MARBLE_ALEXANDRIA"], 0.36)
granite_mat = material("Mat_Granit", MAT_RGB["MAT_GRANITE_ASWAN_ALEXANDRIA"], 0.42)
pave_mat = material("Mat_Pflaster", MAT_RGB["MAT_LIMESTONE_PAVING_ALEXANDRIA"], 0.64)

# ALX_01 Pharos: quadratischer Sockel, achteckiges Mittelgeschoss, rundes Obergeschoss, Laterne
p = S["ALX_01"]
px, py, pg = p["local_x_m"], p["local_y_m"], p["elevation_m"]
rect_prism("ALX_01_Pharos_Sockel", px, py, 30, 30, 0, pg, pg + 35, lime_mat)
prism("ALX_01_Pharos_Mitte", polygon_circle(px, py, 10.5, 8), pg + 35, pg + 80, lime_mat)
prism("ALX_01_Pharos_Oben", polygon_circle(px, py, 7.0, 16), pg + 80, pg + 110, lime_mat)
prism("ALX_01_Pharos_Laterne", polygon_circle(px, py, 3.0, 12), pg + 110, pg + 116, granite_mat)

# ALX_02 Heptastadion: zwei Dammabschnitte entlang der Projektpunkte
for i, (a, b) in enumerate([((-1923.42, -11.1), (-2351.91, 599.4)), ((-2351.91, 599.4), (-2875.62, 1265.4))]):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    az = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360
    rect_prism(f"ALX_02_Heptastadion_{i + 1}", mx, my, L, S["ALX_02"]["width_m"], az, -2.0, S["ALX_02"]["elevation_m"] + 0.5, lime_mat)

# ALX_03 Königsviertel: Terrasse und vier Hallenblöcke mit Höfen zwischen den Blöcken
k = S["ALX_03"]
kx, ky = k["local_x_m"], k["local_y_m"]
rect_prism("ALX_03_Koenigsviertel_Terrasse", kx, ky, k["length_m"], k["width_m"], k["azimuth_deg"], 7.0, 9.0, marble_mat)
for n, (a, b) in enumerate([(-70, -40), (70, -40), (-70, 40), (70, 40)], start=1):
    cx_, cy_ = local(kx, ky, a, b, k["azimuth_deg"])
    rect_prism(f"ALX_03_Halle_{n}", cx_, cy_, 80, 50, k["azimuth_deg"], 9.0, 16.0, marble_mat)

# ALX_04 Serapeion: Podest, Tempel, zwei Obelisken
sp = S["ALX_04"]
sx, sy, sg = sp["local_x_m"], sp["local_y_m"], sp["elevation_m"]
rect_prism("ALX_04_Serapeion_Podest", sx, sy, sp["length_m"], sp["width_m"], 0, sg, sg + 4, lime_mat)
rect_prism("ALX_04_Serapeion_Tempel", sx, sy + 10, 60, 40, 0, sg + 4, sg + sp["height_m"], marble_mat)
for n, dx in enumerate((-45, 45), start=1):
    rect_prism(f"ALX_04_Obelisk_{n}", sx + dx, sy - 30, 3, 3, 0, sg + 4, sg + 22, granite_mat)

# ALX_05 Theater Kom el-Dikka: Cavea als Halbring (spätantik, siehe daten/korrekturen.md)
th = S["ALX_05"]
tx, ty, tg = th["local_x_m"], th["local_y_m"], th["elevation_m"]
sector("ALX_05_Theater_Cavea_SPAETANTIK", tx, ty, 8.0, 32.0, math.pi, 2 * math.pi, tg, tg + th["height_m"], marble_mat)

# ------------------------------------------------------------------ Kanobos-Straße & Kolonnaden
ks = S["ALX_06"]
kx6, ky6 = ks["local_x_m"], ks["local_y_m"]
road_w = 24.0
rect_prism("ALX_06_Kanobos_Strasse", kx6, ky6, ks["length_m"], road_w, ks["azimuth_deg"], 6.0, 6.2, pave_mat, C_R)

# Säulen als eine Vorlage, vielfach verknüpft (gemeinsames Mesh)
proto = prism("Saeule_Vorlage", polygon_circle(0, 0, 0.6, 8), 0, 8.0, marble_mat, C_V)
col_mesh = proto.data
bpy.data.objects.remove(proto, do_unlink=True)
COL_SPACING = 6.0
COL_OFFSET = road_w / 2 + 1.5
half = ks["length_m"] / 2
n_cols = 0
for s_pos in np.arange(-half + COL_SPACING / 2, half, COL_SPACING):
    for side in (-1, 1):
        x, y = local(kx6, ky6, s_pos, side * COL_OFFSET, ks["azimuth_deg"])
        o = bpy.data.objects.new(f"Saeule_{n_cols:03d}", col_mesh)
        o.location = (x, y, hz(x, y))
        C_V.objects.link(o)
        n_cols += 1
print("Säulen:", n_cols)

# ------------------------------------------------------------------ Kameras & Licht
cam_tags = {
    "CAM_ALX_01_PHAROS_AND_HARBOR": ("Pharos", "Hafen"),
    "CAM_ALX_02_ROYAL_QUARTER_COAST": ("Koenigsviertel", "Kueste"),
    "CAM_ALX_03_THEATER_KOM_EL_DIKKA": ("Theater", "Zentrum"),
}
CAMERA_RENDERS = []
for cid, (tag, _) in cam_tags.items():
    c = CAMS[cid]
    cam_data = bpy.data.cameras.new(cid)
    cam_data.lens = c["lens_mm"]
    cam = bpy.data.objects.new(cid, cam_data)
    loc = Vector(c["location_local"])
    tgt = Vector(c["target_local"])
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    C_K.objects.link(cam)
    light_id = {"Pharos": "LIGHT_ALX_MORNING_HARBOR", "Koenigsviertel": "LIGHT_ALX_MEDITERRANEAN_NOON",
                "Theater": "LIGHT_ALX_GOLDEN_WEST_SEA"}[tag]
    lp = LIGHTS[light_id]
    CAMERA_RENDERS.append((tag, cid, lp["sun_elevation_deg"], lp["sun_azimuth_deg"],
                           kelvin_rgb(lp["color_temp_kelvin"]), lp["sun_intensity_blender"]))

sun_data = bpy.data.lights.new("Sonne", "SUN")
sun = bpy.data.objects.new("Sonne", sun_data)
C_K.objects.link(sun)
set_sun(sun, 61.0, 180.0, (1.0, 0.95, 0.88), 5.5)

world = bpy.data.worlds.new("Himmel")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.55, 0.7, 0.85, 1.0)
bg.inputs[1].default_value = 0.35
sc.world = world

# ------------------------------------------------------------------ Speichern
if MODE == "build":
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB")
    print("gespeichert:", BLEND, GLB)
elif MODE == "render":
    render()
else:
    raise SystemExit(f"Unbekannter Modus: {MODE}")
