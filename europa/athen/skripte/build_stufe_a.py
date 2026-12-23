"""Athen, Stufe A: Gelände, Akropolis, Unterstadt und Straßen als vereinfachte Volumen.

Aufruf aus dem Repo-Wurzelordner:
    python3 europa/athen/skripte/build_stufe_a.py build     # erzeugt .blend und .glb
    python3 europa/athen/skripte/build_stufe_a.py render    # erzeugt Vorschaubilder

Daten: europa/athen/daten/athen_alles_komplett_v5.json (Datensatz v5, keine Befunde).
Gelände: Näherung aus Höhenpunkten, kein echtes DEM (siehe europa/athen/daten/README.md).
Längsachse eines Bauwerks = azimuth_deg (Grad von Nord im Uhrzeigersinn).
Koordinaten: x = Ost, y = Nord, z = m ü. NN, Nullpunkt = Parthenon-Zentrum.
"""
import bpy
import bmesh
import json
import math
import os
import sys

import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.normpath(os.path.join(HERE, ".."))
DATA = os.path.join(CITY, "daten", "athen_alles_komplett_v5.json")
MODEL_DIR = os.path.join(CITY, "modell")
RENDER_DIR = os.path.join(CITY, "renderings", "stufe_a")
BLEND = os.path.join(MODEL_DIR, "athen_stufe_a.blend")
GLB = os.path.join(MODEL_DIR, "athen_stufe_a.glb")

J = json.load(open(DATA, encoding="utf-8"))["ephesus_3d_master"]
S = {s["id"]: s for s in J["structures"]}
PBR = {m["id"]: m for m in J["pbr_materials"]}
MODE = sys.argv[1] if len(sys.argv) > 1 else "build"

BASE_Z = 78.0  # Grundniveau der Unterstadt (Agora 78 m)

# Gruppen-Schlüssel -> PBR-Material aus dem Datensatz
GROUP_MAT = {
    "marmor": "MAT_MARBLE_PENTELIC",
    "kalk": "MAT_LIMESTONE_ATHENS",
    "ziegel": "MAT_TERRACOTTA_ROOF",
    "kies": "MAT_GRAVEL_LIMESTONE_ATHENS",
    "dunkel": "MAT_ELEUSINIAN_LIMESTONE",
}
MATS = {}

# Lichtfarben je Voreinstellung (aus dem Datensatz übernommen, Farbtemperatur grob umgesetzt)
LIGHT_RGB = {
    "LIGHT_ATH_MORNING": (1.0, 0.95, 0.88),
    "LIGHT_ATH_GOLDEN": (1.0, 0.72, 0.45),
    "LIGHT_ATH_MIDDAY": (1.0, 0.97, 0.93),
}


def make_materials():
    for key, mid in GROUP_MAT.items():
        m = PBR[mid]
        mat = bpy.data.materials.new(mid)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*m["base_color_rgb"], 1.0)
        bsdf.inputs["Roughness"].default_value = m["roughness"]
        bsdf.inputs["Metallic"].default_value = m["metallic"]
        MATS[key] = mat


def theta_for(az_deg):
    """Drehwinkel, sodass die lokale X-Achse (Längsachse) in Richtung des Azimuts zeigt."""
    return math.radians(90.0 - az_deg)


def perimeter(L, W, m, n_long, n_short):
    """Säulenachsen am Umfang: n_long entlang der Längsseiten, n_short an den Stirnseiten."""
    pts = []
    xs = [-L / 2 + m + i * (L - 2 * m) / (n_long - 1) for i in range(n_long)]
    ys = [-W / 2 + m + j * (W - 2 * m) / (n_short - 1) for j in range(n_short)]
    for x in xs:
        pts += [(x, -W / 2 + m), (x, W / 2 - m)]
    for y in ys[1:-1]:
        pts += [(-L / 2 + m, y), (L / 2 - m, y)]
    return pts


class Part:
    """Sammelt Geometrie in lokalen Koordinaten (x = Längsachse) und setzt sie in die Welt.
    Geometrie wird nach Material gruppiert (sel)."""

    def __init__(self, cx=0.0, cy=0.0, z=0.0, theta=0.0):
        self.cx, self.cy, self.z = cx, cy, z
        self.c, self.s = math.cos(theta), math.sin(theta)
        self.groups = {}
        self.cur = "marmor"

    def sel(self, key):
        self.cur = key
        return self

    def _g(self):
        return self.groups.setdefault(self.cur, ([], []))

    def _w(self, x, y, zl):
        return (self.cx + self.c * x - self.s * y, self.cy + self.s * x + self.c * y, self.z + zl)

    def _add(self, pts):
        verts, _ = self._g()
        base = len(verts)
        verts.extend(self._w(*p) for p in pts)
        return base

    def _face(self, idx):
        self._g()[1].append(tuple(idx))

    def box(self, x0, x1, y0, y1, z0, z1):
        b = self._add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                       (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
        for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            self._face([b + i for i in q])

    def cyl(self, x, y, r, z0, z1, n=10):
        def ring(zl):
            return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), zl)
                    for k in range(n)]
        b = self._add(ring(z0) + ring(z1))
        for k in range(n):
            k2 = (k + 1) % n
            self._face([b + k, b + k2, b + n + k2, b + n + k])
        self._face([b + k for k in range(n)])
        self._face([b + n + k for k in reversed(range(n))])

    def gable(self, x0, x1, hw, z_eave, z_ridge, over=0.6):
        h = hw + over
        b = self._add([(x0, -h, z_eave), (x0, h, z_eave), (x0, 0, z_ridge),
                       (x1, -h, z_eave), (x1, h, z_eave), (x1, 0, z_ridge)])
        self._face([b + 0, b + 1, b + 2])
        self._face([b + 3, b + 5, b + 4])
        self._face([b + 0, b + 2, b + 5, b + 3])
        self._face([b + 1, b + 4, b + 5, b + 2])

    def arc(self, r0, r1, z0, z1, a0, a1, seg=24):
        """Ringsegment (Sitzstufe) zwischen Radien r0 und r1, Winkel a0..a1, Höhe z0..z1."""
        pts = []
        for k in range(seg + 1):
            a = a0 + (a1 - a0) * k / seg
            c, s = math.cos(a), math.sin(a)
            pts += [(r0 * c, r0 * s, z0), (r1 * c, r1 * s, z0),
                    (r0 * c, r0 * s, z1), (r1 * c, r1 * s, z1)]
        b = self._add(pts)
        for k in range(seg):
            i = b + 4 * k
            j = b + 4 * (k + 1)
            self._face([i + 2, i + 3, j + 3, j + 2])  # Oberseite
            self._face([i + 1, j + 1, j + 3, i + 3])  # außen
            self._face([i + 0, i + 2, j + 2, j + 0])  # innen
        last = b + 4 * seg
        self._face([b + 0, b + 1, b + 3, b + 2])
        self._face([last + 0, last + 2, last + 3, last + 1])

    def finish(self, name, coll):
        out = []
        for key, (verts, faces) in self.groups.items():
            if not verts:
                continue
            me = bpy.data.meshes.new(f"{name}_{key}")
            me.from_pydata(verts, [], faces)
            me.update()
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bm.to_mesh(me)
            bm.free()
            me.materials.append(MATS[key])
            ob = bpy.data.objects.new(me.name, me)
            coll.objects.link(ob)
            out.append(ob)
        return out


# ------------------------------------------------------------------ Gelände
def height(X, Y):
    """Näherung aus den Höhenpunkten des Datensatzes (kein echtes DEM)."""
    def bump(px, py, peak, sigma):
        d2 = (X - px) ** 2 + (Y - py) ** 2
        return BASE_Z + (peak - BASE_Z) * np.exp(-d2 / (2 * sigma ** 2))

    # Akropolis: flaches Plateau mit steiler Felskante (Abfall über ca. 45 m)
    d_akro = np.sqrt(X ** 2 + Y ** 2)
    akro = BASE_Z + (156.0 - BASE_Z) * np.exp(-(np.maximum(d_akro - 165.0, 0.0) / 45.0) ** 2)
    areo = bump(-280.82, 99.9, 115.0, 130.0)
    pnyx = bump(-544.08, -333.0, 147.0, 170.0)
    Z = np.maximum.reduce([np.full_like(X, BASE_Z), akro, areo, pnyx])
    return apply_pads(X, Y, Z)


def apply_pads(X, Y, Z):
    """Jeder Bau bekommt eine ebene Fläche auf seiner Basishöhe (Radius ~ halbe Diagonale + 6 m,
    Übergang über 25 m). So liegen Gebäude und Gelände auf gleichem Niveau."""
    for s in S.values():
        R = 0.5 * math.hypot(s["length_m"], s["width_m"]) + 6.0
        d = np.sqrt((X - s["local_x_m"]) ** 2 + (Y - s["local_y_m"]) ** 2)
        w = np.clip((R + 25.0 - d) / 25.0, 0.0, 1.0)
        Z = Z * (1.0 - w) + s["elevation_m"] * w
    return Z


def terrain(coll, mat_key="kalk"):
    xs = np.arange(-1000, 1200 + 0.5, 10.0)   # 221 Spalten (Datensatz: 221)
    ys = np.arange(-900, 1000 + 0.5, 10.0)    # 191 Zeilen (Datensatz: 191)
    X, Y = np.meshgrid(xs, ys)
    Z = height(X, Y)
    nx, ny = len(xs), len(ys)
    verts = [(float(X[j, i]), float(Y[j, i]), float(Z[j, i])) for j in range(ny) for i in range(nx)]
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            faces.append((a, a + 1, a + nx + 1, a + nx))
    me = bpy.data.meshes.new("Gelaende")
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(MATS[mat_key])
    ob = bpy.data.objects.new("Gelaende", me)
    coll.objects.link(ob)
    return ob


def road(name, wps, width, coll):
    pts = [(w["x"], w["y"], w["z"]) for w in wps]
    n = len(pts)
    left, right = [], []
    for i, (x, y, z) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        hw = width / 2
        left.append((x + nx * hw, y + ny * hw, z + 0.25))
        right.append((x - nx * hw, y - ny * hw, z + 0.25))
    verts = left + right
    faces = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(MATS["kies"])
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


# ------------------------------------------------------------------ Bauten
def temple(key, name, coll, n_long, n_short, m, r, col_h, cella_inset, inner=None):
    """Peripteraler Tempel: dreistufiger Stylobat, Säulenumlauf, Gebälk, massive Cella, Satteldach."""
    s = S[key]
    L, W, H = s["length_m"], s["width_m"], s["height_m"]
    P = Part(s["local_x_m"], s["local_y_m"], s["elevation_m"], theta_for(s["azimuth_deg"]))
    P.sel("marmor")
    for k in range(3):
        d = 0.35 * k
        P.box(-L / 2 + d, L / 2 - d, -W / 2 + d, W / 2 - d, 0.35 * k, 0.35 * (k + 1))
    col_z = 1.05
    zc1 = col_z + col_h
    for x, y in perimeter(L, W, m, n_long, n_short):
        P.cyl(x, y, r, col_z, zc1)
    if inner is not None:
        for x, y in perimeter(L, W, inner, n_long, n_short):
            P.cyl(x, y, r, col_z, zc1)
    ext_x = L / 2 - m + r
    ext_y = W / 2 - m + r
    P.box(-ext_x, ext_x, -ext_y, ext_y, zc1, H)                       # Gebälk
    P.box(-(L / 2 - cella_inset), L / 2 - cella_inset,
          -(W / 2 - cella_inset), W / 2 - cella_inset, col_z, zc1)   # Cella (massiv vereinfacht)
    P.sel("ziegel")
    hw = W / 2 - 0.5
    P.gable(-ext_x, ext_x, hw, H, H + hw * 0.30)                      # Satteldach
    return P.finish(name, coll)


def propylaeen(coll):
    s = S["ATH_02"]
    L, W, H = s["length_m"], s["width_m"], s["height_m"]
    P = Part(s["local_x_m"], s["local_y_m"], s["elevation_m"], theta_for(s["azimuth_deg"]))
    P.sel("dunkel").box(-L / 2, L / 2, -W / 2, W / 2, 0, 1.0)          # Sockel
    P.sel("marmor").box(-L / 2, L / 2, -W / 2, W / 2, 1.0, H - 2.5)     # Hallenkörper (vereinfacht)
    for sx in (-1, 1):
        for y in np.linspace(-W / 2 + 1.5, W / 2 - 1.5, 6):
            P.cyl(sx * (L / 2 + 0.3), float(y), 0.7, 1.0, H - 2.5)     # Doppelsäulen-Fronten, je 6
    P.box(-L / 2 - 0.5, L / 2 + 0.5, -W / 2 - 0.5, W / 2 + 0.5, H - 2.5, H)  # Dachplatte
    return P.finish("ATH_02_Propylaeen", coll)


def erechtheion(coll):
    s = S["ATH_03"]
    L, W, H = s["length_m"], s["width_m"], s["height_m"]
    P = Part(s["local_x_m"], s["local_y_m"], s["elevation_m"], theta_for(s["azimuth_deg"]))
    P.sel("marmor").box(-L / 2, L / 2, -W / 2, W / 2, 0, H - 2.5)
    for x in np.linspace(-L / 2 + 3.0, L / 2 - 3.0, 6):                # sechs Karyatiden (vereinfacht)
        P.cyl(float(x), -W / 2 - 0.8, 0.35, 0.0, 7.0)
    P.box(-L / 2, L / 2, -W / 2 - 1.6, -W / 2, 7.0, 7.6)                # Porticus-Gebälk
    P.sel("ziegel").gable(-L / 2, L / 2, W / 2, H - 2.5, H)           # Dach
    return P.finish("ATH_03_Erechtheion", coll)


def stoa_attalos(coll, agora_x, agora_y):
    """Zweigeschossige Stoa, Längsachse Nord-Süd, Säulenseite zur Agora (Westen)."""
    L, W, H = 116.5, 19.4, 11.0
    P = Part(agora_x + 66.0, agora_y, BASE_Z, theta_for(0.0))
    P.sel("marmor")
    P.box(-L / 2, L / 2, -W / 2, -W / 2 + 1.2, 0, H)                     # Rückwand
    P.box(-L / 2, L / 2, W / 2 - 1.7, W / 2 - 0.7, 5.2, 6.0)             # Gebälk EG
    xs = np.linspace(-L / 2 + 1.0, L / 2 - 1.0, 39)
    for x in xs:
        P.cyl(float(x), W / 2 - 1.2, 0.45, 0.0, 5.2)                    # dorisch, EG
        P.cyl(float(x), W / 2 - 1.2, 0.40, 6.0, 10.0)                   # ionisch, OG
    P.sel("ziegel").box(-L / 2, L / 2, -W / 2, W / 2, 10.0, 10.6)        # Dach (flach vereinfacht)
    return P.finish("ATH_04_Stoa_des_Attalos", coll)


def agora_platz(coll):
    s = S["ATH_04"]
    P = Part(s["local_x_m"], s["local_y_m"], s["elevation_m"], theta_for(s["azimuth_deg"]))
    P.sel("kies").box(-s["length_m"] / 2, s["length_m"] / 2, -s["width_m"] / 2, s["width_m"] / 2, 0, 0.3)
    return P.finish("ATH_04_Agora_Platz", coll)


def hadrianbibliothek(coll):
    s = S["ATH_08"]
    L, W = s["length_m"], s["width_m"]
    Hw, t = 11.0, 1.8
    P = Part(s["local_x_m"], s["local_y_m"], s["elevation_m"], theta_for(s["azimuth_deg"]))
    P.sel("marmor")
    P.box(-L / 2, L / 2, -W / 2, -W / 2 + t, 0, Hw)                      # Umfassungsmauer
    P.box(-L / 2, L / 2, W / 2 - t, W / 2, 0, Hw)
    P.box(-L / 2, -L / 2 + t, -W / 2, W / 2, 0, Hw)
    P.box(L / 2 - t, L / 2, -W / 2, W / 2, 0, Hw)
    P.box(-20, 20, -10, 10, 0, 0.5)                                       # Wasserbecken
    for y in np.linspace(-W / 2 + 6, W / 2 - 6, 14):                      # Säulenhalle Ost
        P.cyl(L / 2 - 10, float(y), 0.5, 0.0, 9.0)
    return P.finish("ATH_08_Hadrianbibliothek", coll)


def theater(coll):
    s = S["ATH_05"]
    P = Part(s["local_x_m"], s["local_y_m"], s["elevation_m"], 0.0)
    R_ORCH, R_OUT, STEP_R, STEP_H = 13.0, 41.0, 1.1, 0.9
    P.sel("marmor")
    rows = int((R_OUT - R_ORCH) / STEP_R)
    for i in range(rows):
        r0 = R_ORCH + STEP_R * i
        P.arc(r0, r0 + STEP_R, 0.0, STEP_H * (i + 1), 0.0, math.pi)     # Cavea, nach Norden ansteigend
    P.sel("kalk").cyl(0, 0, R_ORCH, -0.05, 0.05, n=24)                    # Orchestra (Fläche)
    P.box(-17, 17, -R_ORCH - 7, -R_ORCH - 1.0, 0, 11.0)                   # Skene im Süden
    return P.finish("ATH_05_Dionysostheater", coll)


# ------------------------------------------------------------------ Kameras, Licht, Welt
def sun_direction(el, az):
    el, az = math.radians(el), math.radians(az)
    return Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))


def set_sun(ob, preset):
    d = sun_direction(preset["sun_elevation_deg"], preset["sun_azimuth_deg"])
    ob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    ob.data.color = LIGHT_RGB[preset["id"]]
    ob.data.energy = preset["sun_intensity_blender"]


def add_cameras(coll):
    for c in J["camera_presets"]:
        cd = bpy.data.cameras.new(c["id"])
        cd.lens = c["lens_mm"]
        ob = bpy.data.objects.new(c["id"], cd)
        coll.objects.link(ob)
        loc = Vector(c["location_local"])
        ob.location = loc
        ob.rotation_euler = (Vector(c["target_local"]) - loc).to_track_quat("-Z", "Y").to_euler()


def setup_world(sc):
    world = bpy.data.worlds.new("Himmel")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.55, 0.70, 0.90, 1.0)
    bg.inputs[1].default_value = 0.6
    sc.world = world


def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


# ------------------------------------------------------------------ Ablauf
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    make_materials()
    c_gel = coll("Gelaende")
    c_akr = coll("Akropolis")
    c_unt = coll("Unterstadt")
    c_str = coll("Strassen")
    c_cam = coll("Kameras")
    c_lic = coll("Licht")

    terrain(c_gel)
    temple("ATH_01", "ATH_01_Parthenon", c_akr, n_long=17, n_short=8, m=2.1, r=0.95,
           col_h=10.4, cella_inset=6.1)
    propylaeen(c_akr)
    erechtheion(c_akr)
    theater(c_akr)
    temple("ATH_06", "ATH_06_Olympieion", c_unt, n_long=20, n_short=8, m=2.0, r=1.1,
           col_h=15.0, cella_inset=11.0, inner=8.0)
    temple("ATH_07", "ATH_07_Hephaisteion", c_unt, n_long=13, n_short=6, m=1.3, r=0.6,
           col_h=6.4, cella_inset=3.8)
    agora_platz(c_unt)
    agora = S["ATH_04"]
    stoa_attalos(c_unt, agora["local_x_m"], agora["local_y_m"])
    hadrianbibliothek(c_unt)
    for ra in J["road_axes"]:
        road(ra["id"], ra["waypoints_local"], ra["width_m"], c_str)
    add_cameras(c_cam)
    sun = bpy.data.lights.new("Sonne", "SUN")
    sun_ob = bpy.data.objects.new("Sonne", sun)
    c_lic.objects.link(sun_ob)
    set_sun(sun_ob, {p["id"]: p for p in J["lighting_presets"]}["LIGHT_ATH_MORNING"])
    setup_world(sc)

    os.makedirs(MODEL_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB")
    print("Stufe A gebaut:", BLEND, GLB)


def render_all():
    os.makedirs(RENDER_DIR, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = int(os.environ.get("SAMPLES", 32))
    sc.cycles.use_denoising = True
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.view_settings.view_transform = "AgX"
    presets = {p["id"]: p for p in J["lighting_presets"]}
    jobs = [
        ("CAM_ATH_01_ACROPOLIS_PANORAMA", "LIGHT_ATH_MORNING", "Akropolis"),
        ("CAM_ATH_02_AGORA_TO_ACROPOLIS", "LIGHT_ATH_GOLDEN", "Agora"),
        ("CAM_ATH_03_SOUTH_SLOPE_THEATER", "LIGHT_ATH_MIDDAY", "Suedhang"),
    ]
    sun = bpy.data.objects["Sonne"]
    for cam, light, tag in jobs:
        set_sun(sun, presets[light])
        sc.camera = bpy.data.objects[cam]
        sc.render.filepath = os.path.join(RENDER_DIR, f"render_{tag}.png")
        bpy.ops.render.render(write_still=True)
        print("gerendert:", sc.render.filepath)


if MODE == "build":
    build()
elif MODE == "render":
    render_all()
else:
    raise SystemExit("Modus: build | render")
