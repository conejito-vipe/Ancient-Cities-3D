"""Babylon, Stufe A: Gelände, Grundgerüst der Hauptbauwerke, Straßen, Brücke, Stadtmauer.

Aufruf (bpy-Python, Blender 5.x Modul):
    python3 asien/babylon/skripte/build_stufe_a.py build asien/babylon/modell
    python3 asien/babylon/skripte/build_stufe_a.py render asien/babylon/renderings/stufe_a

Quelle aller Maße und Koordinaten: asien/babylon/daten/babylon_alles_komplett_v5.json
Gelände: asien/babylon/daten/babylon_10m_dem.asc (synthetisch, siehe dem_synthetisch.py)

Stufe A ist Massenmodell: Gebäude als Körper mit Materialien aus der Datensatz-JSON.
Details (Reliefs, Tore, Innenräume, Pflaster-Muster, Vegetation) folgen in späteren Stufen.
Die Stadtmauer liegt an einer Annahme (siehe city.json und 99_OFFENE_PUNKTE in der Stufenbeschreibung).
"""
import bpy, bmesh, math, json, sys, os
import numpy as np
from mathutils import Vector

MODE = sys.argv[-2]     # build | render
OUT = os.path.abspath(sys.argv[-1])
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "daten")
MODELL = os.path.join(HERE, "..", "modell")   # .blend und .glb liegen immer in modell/
BLEND = os.path.join(MODELL, "babylon_stufe_a.blend")
GLB = os.path.join(MODELL, "babylon_stufe_a.glb")

J = json.load(open(os.path.join(DATA, "babylon_alles_komplett_v5.json"), encoding="utf-8"))["ephesus_3d_master"]
S = {s["id"]: s for s in J["structures"]}
MAT_SRC = {m["id"]: m for m in J["pbr_materials"]}

# Gelände-Raster (muss zu dem_synthetisch.py passen)
N, STEP, X0, Y1 = 201, 10.0, -1000.0, 1000.0
DEM = np.loadtxt(os.path.join(DATA, "babylon_10m_dem.asc"), skiprows=6)
WATER_Z = 22.0
from lage import RIVER_X, BRIDGE_X, SUEDBURG_XY   # Lagekorrekturen, siehe lage.py
WALL_NS = 1600.0   # Nord-Süd-Länge nach Koldewey Kap. XXV, wie Stufe C
CITY_WALL_CENTER = (-250.0, 615.0 - WALL_NS / 2)   # ANNAHME: Nordseite durch das Ischtar-Tor, wie Stufe C (siehe city.json)


def hz(x, y):
    """Bilineare Geländehöhe an (x, y)."""
    fj = min(max((x - X0) / STEP, 0.0), N - 1.001)
    fi = min(max((Y1 - y) / STEP, 0.0), N - 1.001)
    j, i = int(fj), int(fi)
    tj, ti = fj - j, fi - i
    return float(DEM[i, j] * (1 - tj) * (1 - ti) + DEM[i, j + 1] * tj * (1 - ti)
                 + DEM[i + 1, j] * (1 - tj) * ti + DEM[i + 1, j + 1] * tj * ti)


def axis(az):
    r = math.radians(az)
    return np.array([math.sin(r), math.cos(r)])


# ------------------------------------------------------------------ Materialien
def pbr(name, rgb, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0
    return m


if MODE == "build":
    bpy.ops.wm.read_factory_settings(use_empty=True)   # leere Szene, vor dem Anlegen der Materialien
MATS = {k: pbr(k, v["base_color_rgb"], v["roughness"]) for k, v in MAT_SRC.items()}
MATS["BODEN"] = pbr("BODEN", (0.54, 0.48, 0.36), 0.9)


# ------------------------------------------------------------------ Geometrie-Helfer
def mesh_obj(name, bm, mat):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def rect_pts(cx, cy, L, W, az):
    """Vier Ecken eines Rechtecks; L entlang der Richtung az, W quer dazu."""
    u = axis(az)
    v = np.array([-u[1], u[0]])
    c = np.array([cx, cy], float)
    return [c + sx * L / 2 * u + sy * W / 2 * v for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def prism(name, pts, z0, H, mat):
    bm = bmesh.new()
    bot = [bm.verts.new((p[0], p[1], z0)) for p in pts]
    top = [bm.verts.new((p[0], p[1], z0 + H)) for p in pts]
    bm.faces.new(bot[::-1])
    bm.faces.new(top)
    for k in range(4):
        a, b = k, (k + 1) % 4
        bm.faces.new((bot[a], bot[b], top[b], top[a]))
    return mesh_obj(name, bm, mat)


def box(name, cx, cy, z0, L, W, H, az, mat):
    return prism(name, rect_pts(cx, cy, L, W, az), z0, H, mat)


def ring(name, cx, cy, L, W, t, H, az, mat, seg=40.0, sink=0.5):
    """Hohler Rechteckring (Mauer). Lange Seiten entlang L, Stücke höchstens seg lang, je auf dem Gelände."""
    u = axis(az)
    v = np.array([-u[1], u[0]])
    c = np.array([cx, cy], float)
    out = []
    n = max(1, math.ceil(L / seg)); part = L / n
    for side in (-1, 1):
        for k in range(n):
            s = -L / 2 + part * (k + 0.5)
            p = c + s * u + side * (W / 2 - t / 2) * v
            out.append(box(f"{name}_lang{side}_{k}", p[0], p[1], hz(p[0], p[1]) - sink, part, t, H, az, mat))
    n = max(1, math.ceil((W - 2 * t) / seg)); part = (W - 2 * t) / n
    for side in (-1, 1):
        for k in range(n):
            s = -(W - 2 * t) / 2 + part * (k + 0.5)
            p = c + side * (L / 2 - t / 2) * u + s * v
            out.append(box(f"{name}_quer{side}_{k}", p[0], p[1], hz(p[0], p[1]) - sink, t, part, H, az, mat))
    return out


# ------------------------------------------------------------------ Gelände und Wasser
def build_terrain():
    bm = bmesh.new()
    for i in range(N):
        for j in range(N):
            bm.verts.new((X0 + STEP * j, Y1 - STEP * i, float(DEM[i, j])))
    bm.verts.ensure_lookup_table()
    for i in range(N - 1):
        for j in range(N - 1):
            a = bm.verts[i * N + j]; b = bm.verts[i * N + j + 1]
            c = bm.verts[(i + 1) * N + j + 1]; d = bm.verts[(i + 1) * N + j]
            bm.faces.new((a, b, c, d))
    mesh_obj("Gelaende", bm, MATS["BODEN"])


def build_water():
    # Flussbett: Wasser auf 22 m, Breite entspricht dem Bereich unter 22 m
    cx = RIVER_X
    box("Euphrat_Wasser", cx, 0.0, WATER_Z - 0.05, 2000.0, 156.0, 0.1, 0,   # L entlang Nord-Süd (Fehler bis 17.12.2026: Ost-West)
        MATS["MAT_EUPHRATES_WATER"])


# ------------------------------------------------------------------ Bauwerke
def build_structures():
    # BAB_01 Etemenanki: 7 Stufen, Glasur-Band je Stufe
    e = S["BAB_01"]; cx, cy = e["local_x_m"], e["local_y_m"]; z0 = hz(cx, cy)
    stages = 7; h = e["height_m"] / stages; s_base = e["length_m"]; s_top = 40.0
    for i in range(stages):
        sz = s_base - i * (s_base - s_top) / (stages - 1)
        zb = z0 + i * h
        box(f"BAB_01_stufe{i}", cx, cy, zb, sz, sz, h - 1.0, e["azimuth_deg"], MATS[e["material_primary"]])
        box(f"BAB_01_glasur{i}", cx, cy, zb + h - 1.0, sz + 0.1, sz + 0.1, 1.0, e["azimuth_deg"], MATS[e["material_accent"]])

    # BAB_02 Esagila: Ummauerung (Putz) und Cella (Lehmziegel)
    e = S["BAB_02"]; cx, cy = e["local_x_m"], e["local_y_m"]
    ring("BAB_02_mauer", cx, cy, e["length_m"], e["width_m"], 6.0, e["height_m"], e["azimuth_deg"], MATS[e["material_accent"]], seg=1e9)
    box("BAB_02_cella", cx, cy, hz(cx, cy) - 0.5, 40.0, 24.0, e["height_m"], e["azimuth_deg"], MATS[e["material_primary"]])

    # BAB_03 Ischtar-Tor: zwei glasierte Türme, Mittelteil
    g = S["BAB_03"]; cx, cy = g["local_x_m"], g["local_y_m"]; az = g["azimuth_deg"]
    L, W, H = g["length_m"], g["width_m"], g["height_m"]
    u = axis(az); tw = 10.0
    for side in (-1, 1):
        p = np.array([cx, cy]) + side * (L / 2 - tw / 2) * u
        box(f"BAB_03_turm{side}", p[0], p[1], hz(p[0], p[1]) - 0.5, tw, W, H, az, MATS[g["material_primary"]])
    box("BAB_03_mitte", cx, cy, hz(cx, cy) - 0.5, L - 2 * tw, W, 16.0, az, MATS[g["material_accent"]])

    # BAB_04 Südburg: Ringmauer und Thronsaal-Block
    p = S["BAB_04"]; cx, cy = SUEDBURG_XY   # Lage verschoben, siehe lage.py
    ring("BAB_04_mauer", cx, cy, p["length_m"], p["width_m"], 10.0, p["height_m"], p["azimuth_deg"], MATS[p["material_primary"]], seg=20.0)
    box("BAB_04_thronsaal", cx, cy, hz(cx, cy) - 0.5, 60.0, 30.0, 16.0, p["azimuth_deg"], MATS[p["material_primary"]])

    # BAB_05 Stadtbefestigung: innere Hauptmauer und äußere Vormauer (Lage ANNAHME)
    w = S["BAB_05"]; cx, cy = CITY_WALL_CENTER
    ring("BAB_05_innen", cx, cy, w["length_m"], WALL_NS, 6.5, w["height_m"], 90, MATS[w["material_primary"]], seg=40.0)
    ring("BAB_05_aussen", cx, cy, w["length_m"] + 21.84, WALL_NS + 21.84, 3.72, 10.0, 90, MATS[w["material_accent"]], seg=40.0)

    # BAB_06 Euphrat-Brücke: Pfeiler an den Ufern und in der Mitte, Fahrbahn
    b = S["BAB_06"]; cx, cy = BRIDGE_X, b["local_y_m"]; mat = MATS[b["material_primary"]]
    for dx in (-60.0, 0.0, 60.0):
        box(f"BAB_06_pfeiler{dx:+.0f}", cx + dx, cy, 21.0 - 0.5, 6.0, b["width_m"], 26.0 - 21.0 + 0.5, 90, mat)
    box("BAB_06_fahrbahn", cx, cy, 25.0, b["length_m"], b["width_m"], 1.0, 90, mat)


def road(name, pts, width, mat):
    for k in range(len(pts) - 1):
        p = np.array(pts[k][:2], float); q = np.array(pts[k + 1][:2], float)
        d = q - p; L = float(np.linalg.norm(d))
        az = math.degrees(math.atan2(d[0], d[1]))
        m = (p + q) / 2
        z = (pts[k][2] + pts[k + 1][2]) / 2
        box(f"{name}_{k}", m[0], m[1], z - 0.3, L, width, 0.3, az, mat)


def build_roads():
    ax = J["road_axes"]
    for r in ax:
        pts = [(w["x"], w["y"], w["z"]) for w in r["waypoints_local"]]
        mat = MATS[r["material"]]
        road(r["id"], pts, r["width_m"], mat)


# ------------------------------------------------------------------ Licht und Kameras
def make_world():
    w = bpy.data.worlds.new("Welt")
    w.use_nodes = True
    bpy.context.scene.world = w
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.6, 0.7, 0.85, 1.0)
    bg.inputs[1].default_value = 0.35


def build_cameras_and_sun():
    for c in J["camera_presets"]:
        loc = Vector(c["location_local"]); tgt = Vector(c["target_local"])
        cd = bpy.data.cameras.new(c["id"]); cd.lens = c["lens_mm"]
        ob = bpy.data.objects.new(c["id"], cd)
        bpy.context.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sd = bpy.data.lights.new("Sonne", "SUN")
    so = bpy.data.objects.new("Sonne", sd)
    bpy.context.collection.objects.link(so)


def sun_direction(el, az):
    return Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)),
                   math.cos(math.radians(az)) * math.cos(math.radians(el)),
                   math.sin(math.radians(el))))


def apply_light(preset_id):
    p = next(x for x in J["lighting_presets"] if x["id"] == preset_id)
    sun = bpy.data.objects["Sonne"]
    d = sun_direction(p["sun_elevation_deg"], p["sun_azimuth_deg"])
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    k = p["color_temp_kelvin"]
    # grobe Farbtemperatur-Näherung für das Sonnenlicht
    sun.data.color = (1.0, 0.85 + 0.0001 * (k - 4000), 0.7 + 0.00006 * (k - 3000))
    sun.data.energy = p["sun_intensity_blender"]


# ------------------------------------------------------------------ Lauf
def build():
    make_world()
    build_terrain()
    build_water()
    build_structures()
    build_roads()
    build_cameras_and_sun()
    apply_light("LIGHT_BAB_HIGH_SUN")
    os.makedirs(MODELL, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", export_cameras=False, export_lights=False)
    print("Stufe A gebaut:", len(bpy.data.objects), "Objekte")


def render():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = int(os.environ.get("SAMPLES", 32))
    sc.cycles.use_denoising = True
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.view_settings.exposure = -0.5
    os.makedirs(OUT, exist_ok=True)
    jobs = [
        ("CAM_BAB_01_ETEMENANKI_ESAGILA", "LIGHT_BAB_MORNING_EAST", "01_Etemenanki_Morgen"),
        ("CAM_BAB_02_ISHTAR_GATE_PROCESSION", "LIGHT_BAB_GOLDEN_WEST", "02_Ischtar_Abend"),
        ("CAM_BAB_03_EUPHRATES_PALACE_OVERVIEW", "LIGHT_BAB_HIGH_SUN", "03_Euphrat_Uebersicht"),
    ]
    only = os.environ.get("ONLY")
    for cam, light, tag in jobs:
        if only and only not in tag:
            continue
        sc.camera = bpy.data.objects[cam]
        apply_light(light)
        sc.render.filepath = os.path.join(OUT, f"stufe_a_{tag}.png")
        bpy.ops.render.render(write_still=True)
        print("gerendert:", sc.render.filepath)


if MODE == "render":
    render()
else:
    build()
