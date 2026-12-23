"""Rom, Stufe D (Innenräume: Pantheon-Kuppel, Kolosseum-Ränge und Arena, Basilica Ulpia), auf Stufe C aufgebaut.

Stufe C: Texturen CC0, Pantheon-Innenraum.: Gelände, 8 Bauwerke als Volumen, Straßen, Wasser, Materialien, Sonne, Kameras.

Daten:  europa/rom/daten/rom_daten_v6.json, europa/rom/daten/rom_dem_antik_stuetzpunkte_10m.asc
Aufruf: blender -b --python europa/rom/skripte/build_stufe_a.py   (oder: python3 build_stufe_a.py)
Ausgabe: europa/rom/modell/rom_stufe_d.blend, europa/rom/modell/rom_stufe_d.glb

Hinweis: Blockout. Volumen mit Richtmaßen aus rom_daten_v6.json. Innenräume sind Richtwerte mit _RW.
Unbelegte Höhen sind mit Richtwerten gefüllt und im Objektnamen mit "_RW" markiert.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "daten"))
OUT = os.path.normpath(os.path.join(HERE, "..", "modell"))

J = json.load(open(os.path.join(DATA, "rom_daten_v6.json"), encoding="utf-8"))["ephesus_3d_master"]
DEM = np.loadtxt(os.path.join(DATA, "rom_dem_antik_stuetzpunkte_10m.asc"), skiprows=6)
sys.path.insert(0, HERE)
from planum import planiere
DEM = planiere(DEM)   # Bauterrassen, siehe planum.py
NY, NX = DEM.shape
X0, Y1, STEP = -1200.0, 1100.0, 10.0
S = {s["id"]: s for s in J["structures"]}
MATS = {m["id"]: m["base_color_rgb"] + [1.0] for m in J["pbr_materials"]}
ROUGH = {m["id"]: m["roughness"] for m in J["pbr_materials"]}
MATS["GELAENDE_GROUND"], ROUGH["GELAENDE_GROUND"] = [0.36, 0.31, 0.20, 1.0], 1.0


def hz(x, y):
    """Geländehöhe (bilinear) aus dem Stützpunkt-DEM."""
    fj = min(max((x - X0) / STEP, 0), NX - 1.001)
    fi = min(max((Y1 - y) / STEP, 0), NY - 1.001)
    j, i = int(fj), int(fi)
    tj, ti = fj - j, fi - i
    return float((DEM[i, j] * (1 - tj) + DEM[i, j + 1] * tj) * (1 - ti)
                 + (DEM[i + 1, j] * (1 - tj) + DEM[i + 1, j + 1] * tj) * ti)


def fz(cx, cy, wx, wy):
    """Höchste Geländehöhe unter dem Fußabdruck (Gebäude sitzen auf dem höchsten Punkt, damit nichts im Gelände versinkt)."""
    gx = np.linspace(cx - wx / 2, cx + wx / 2, 9)
    gy = np.linspace(cy - wy / 2, cy + wy / 2, 9)
    return max(hz(a, b) for a in gx for b in gy)


def fz_min(cx, cy, wx, wy):
    """Niedrigste Geländehöhe unter dem Fußabdruck (Talboden, für die Rennbahn)."""
    gx = np.linspace(cx - wx / 2, cx + wx / 2, 9)
    gy = np.linspace(cy - wy / 2, cy + wy / 2, 9)
    return min(hz(a, b) for a in gx for b in gy)


TEX_DIR = os.path.join(OUT, "textures")


# Farbfaktoren (linear, multipliziert mit der Farbtextur) aus Fotoproben; Richtwerte
# Travertin: Kolosseum (Grauwelt-korrigiert), Carrara: Trajanssäule, Buntmarmor/Granit: Pantheon-Vorhalle
TINT = {
    "MAT_TRAVERTINE_ROMAN": (1.22, 0.94, 0.92),
    "MAT_MARBLE_WHITE_CARRARA": (0.85, 0.86, 0.82),
    "MAT_MARBLE_COLORED_IMPERIAL": (0.51, 0.57, 0.49),
}


def _sock(sockets, ident):
    return next(x for x in sockets if x.identifier == ident)


def material(mid):
    """Material mit CC0-Textur (ambientCG, 512 px), falls vorhanden; sonst Richtwert-Farbe."""
    m = bpy.data.materials.new(mid)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = ROUGH[mid]
    color = os.path.join(TEX_DIR, f"{mid}_color.jpg")
    if not os.path.exists(color):
        bsdf.inputs["Base Color"].default_value = MATS[mid]
        return m
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1 / 6.0, 1 / 6.0, 1 / 6.0)  # eine Kachel etwa 6 m
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    for key, sock, colorspace in [("color", "Base Color", "sRGB"), ("rough", "Roughness", "Non-Color")]:
        img = bpy.data.images.load(os.path.join(TEX_DIR, f"{mid}_{key}.jpg"))
        img.colorspace_settings.name = colorspace
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = img
        nt.links.new(mapping.outputs["Vector"], tn.inputs["Vector"])
        if key == "color" and mid in TINT:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            _sock(mix.inputs, "Factor_Float").default_value = 1.0
            _sock(mix.inputs, "B_Color").default_value = (*TINT[mid], 1.0)
            nt.links.new(tn.outputs["Color"], _sock(mix.inputs, "A_Color"))
            nt.links.new(_sock(mix.outputs, "Result_Color"), bsdf.inputs[sock])
        else:
            nt.links.new(tn.outputs["Color"], bsdf.inputs[sock])
    nimg = bpy.data.images.load(os.path.join(TEX_DIR, f"{mid}_normal.jpg"))
    nimg.colorspace_settings.name = "Non-Color"
    ntex = nt.nodes.new("ShaderNodeTexImage")
    ntex.image = nimg
    nt.links.new(mapping.outputs["Vector"], ntex.inputs["Vector"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return m


MAT_CACHE = {}


def mat(mid):
    if mid not in MAT_CACHE:
        MAT_CACHE[mid] = material(mid)
    return MAT_CACHE[mid]


COL = bpy.context.scene.collection


def mesh_obj(name, verts, faces, mid):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    ob.data.materials.append(mat(mid))
    return ob


def box(name, cx, cy, z0, w, d, h, mid, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    pts = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    base = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]
    v = [(x, y, z0) for x, y in base] + [(x, y, z0 + h) for x, y in base]
    f = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return mesh_obj(name, v, f, mid)


def ring(name, cx, cy, z0, rxo, ryo, rxi, ryi, h, mid, n=160, rot=0.0):
    """Elliptischer Ring (Außen- und Innenkontur), Höhe h. Innenradius 0 = Zylinder mit kleinem Kern."""
    c, s = math.cos(rot), math.sin(rot)
    def loop(rx, ry, z):
        out = []
        for k in range(n):
            t = 2 * math.pi * k / n
            x, y = rx * math.cos(t), ry * math.sin(t)
            out.append((cx + x * c - y * s, cy + x * s + y * c, z))
        return out
    o0, o1 = loop(rxo, ryo, z0), loop(rxo, ryo, z0 + h)
    i0, i1 = loop(rxi, ryi, z0), loop(rxi, ryi, z0 + h)
    v = o0 + o1 + i0 + i1
    f = []
    for k in range(n):
        k2 = (k + 1) % n
        f.append((k, k2, n + k2, n + k))                       # Außenwand
        f.append((2 * n + k, 2 * n + k2, 3 * n + k2, 3 * n + k))  # Innenwand
        f.append((n + k, n + k2, 3 * n + k2, 3 * n + k))       # Oberkante
        f.append((k, k2, 2 * n + k2, 2 * n + k))               # Unterkante
    return mesh_obj(name, v, f, mid)


def stadium(name, cx, cy, z0, length, width, wall, h, mid, n=48):
    """Stadionform (Rennbahn) als Ring mit Wandstärke wall, Höhe h. Achse entlang x."""
    def outline(L, W):
        r = W / 2
        pts = []
        for k in range(n):  # Ostende (Sphendone), Halbkreis
            t = -math.pi / 2 + math.pi * k / n
            pts.append((L / 2 - r + r * math.cos(t), r * math.sin(t)))
        for k in range(n):  # Westende
            t = math.pi / 2 + math.pi * k / n
            pts.append((-L / 2 + r + r * math.cos(t), r * math.sin(t)))
        return pts
    o = outline(length, width)
    i = outline(length - 2 * wall, width - 2 * wall)
    v = [(cx + x, cy + y, z0) for x, y in o] + [(cx + x, cy + y, z0 + h) for x, y in o] \
        + [(cx + x, cy + y, z0) for x, y in i] + [(cx + x, cy + y, z0 + h) for x, y in i]
    m = len(o)
    f = []
    for k in range(m):
        k2 = (k + 1) % m
        f.append((k, k2, m + k2, m + k))
        f.append((2 * m + k, 2 * m + k2, 3 * m + k2, 3 * m + k))
        f.append((m + k, m + k2, 3 * m + k2, 3 * m + k))
        f.append((k, k2, 2 * m + k2, 2 * m + k))
    return mesh_obj(name, v, f, mid)


def terrain():
    xs = X0 + STEP * np.arange(NX)
    ys = Y1 - STEP * np.arange(NY)
    v = [(float(xs[j]), float(ys[i]), float(DEM[i, j])) for i in range(NY) for j in range(NX)]
    f = []
    for i in range(NY - 1):
        for j in range(NX - 1):
            a = i * NX + j
            f.append((a, a + NX, a + NX + 1, a + 1))  # Normale nach oben
    return mesh_obj("Gelaende", v, f, "GELAENDE_GROUND")


def strip(name, pts, width, lift, mid):
    """Straßen- oder Wasserband entlang eines Polygons, auf Geländehöhe + lift."""
    v, f = [], []
    h = width / 2
    for k in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * h, dx / L * h
        for (x, y) in [(x0 + nx, y0 + ny), (x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny)]:
            v.append((x, y, hz(x, y) + lift))
        b = len(v) - 4
        f.append((b, b + 1, b + 2, b + 3))
    return mesh_obj(name, v, f, mid)


def local(sid):
    s = S[sid]
    return s["local_x_m"], s["local_y_m"]


# ----------------------------------------------------------- Aufbau
bpy.ops.wm.read_factory_settings(use_empty=True)
COL = bpy.context.scene.collection

terrain()

# Straßen (Stützpunkte aus der JSON)
for road in J["road_axes"]:
    pts = [(w["x"], w["y"]) for w in road["waypoints_local"]]
    strip(road["id"], pts, road["width_m"], 0.25, road["material"])

# Tiber als Wasserband (Niveau 6,5 m)
tiber = [(w["x"], w["y"]) for w in J["road_axes"][1]["waypoints_local"]]
strip("Tiber_Wasser", tiber, 40.0, -0.5, "MAT_TIBER_WATER")

# Kolosseum: Ring 189 × 156 m, Arena 87 × 55 m, Höhe 48 m
x, y = local("ROM_01")
zk = fz(x, y, 189, 156)
for g in range(4):   # Ränge: je 12 m hoch, Innenkontur 8 m nach außen pro Rang (Richtwert)
    ring(f"Kolosseum_Rang{g+1}_RW", x, y, zk + 12.0 * g, 94.5, 78.0, 43.5 + 8.0 * g, 27.5 + 8.0 * g, 12.0, "MAT_TRAVERTINE_ROMAN")

# Pantheon: Rotunde Ø 43,3 m, Höhe 43,3 m; Portikus 34 × 13,6 m, Höhe 14 m (Säulen)
x, y = local("ROM_02")
ring("Pantheon_Rotunde", x, y, fz(x, y, 55.3, 55.3), 27.65, 27.65, 21.65, 21.65, 43.3, "MAT_BRICK_OPUS_LATERICIUM")
box("Pantheon_Portikus_RW", x, y - 27.65 - 6.8, fz(x, y - 34, 34.0, 13.6), 34.0, 13.6, 14.0, "MAT_MARBLE_WHITE_CARRARA")

# Forum Romanum: Platz 240 × 90 m, Niveau 14 m
x, y = local("ROM_03")
box("Forum_Platz", x, y, 14.0, 240.0, 90.0, 0.2, "MAT_TRAVERTINE_ROMAN")

# Trajansforum: Platz 300 × 185 m, Säule 38 m, Basilika 117 × 55 m (RW: Höhe 20 m)
x, y = local("ROM_04")
box("Trajansforum_Platz", x, y, fz(x, y, 300, 185), 300.0, 185.0, 0.2, "MAT_MARBLE_WHITE_CARRARA")
ring("Trajanssaeule", x, y + 60, fz(x, y + 60, 4, 4), 1.8, 1.8, 0.5, 0.5, 38.0, "MAT_MARBLE_WHITE_CARRARA")
bx, by, bz = x, y + 92, fz(x, y + 92, 117, 55)
T = 3.0   # Wandstärke, Richtwert
box("Basilica_Wand_N_RW", bx, by + 55 / 2 - T / 2, bz, 117.0, T, 20.0, "MAT_MARBLE_WHITE_CARRARA")
box("Basilica_Wand_S_RW", bx, by - 55 / 2 + T / 2, bz, 117.0, T, 20.0, "MAT_MARBLE_WHITE_CARRARA")
box("Basilica_Wand_W_RW", bx - 117 / 2 + T / 2, by, bz, T, 55.0 - 2 * T, 20.0, "MAT_MARBLE_WHITE_CARRARA")
box("Basilica_Wand_O_RW", bx + 117 / 2 - T / 2, by, bz, T, 55.0 - 2 * T, 20.0, "MAT_MARBLE_WHITE_CARRARA")
box("Basilica_Boden_RW", bx, by, bz, 117.0 - 2 * T, 55.0 - 2 * T, 0.3, "MAT_MARBLE_WHITE_CARRARA")

# Circus Maximus: 621 × 118 m, Wandhöhe 28 m, Wandstärke 20 m
x, y = local("ROM_05")
stadium("Circus_Maximus", x, y, fz_min(x, y, 621, 118), 621.0, 118.0, 20.0, 28.0, "MAT_TRAVERTINE_ROMAN")

# Palatin: Palastkomplex 210 × 160 m, Höhe 24 m (aus JSON, nicht belegt)
x, y = local("ROM_06")
zp = fz(x, y, 210, 160)
HX, HY = 22.0, 18.0   # halber Hof um die Aula Regia (40 × 32 m plus 2 m Rand), Annahme
box("Palatin_Palaeste_N", x, y + (80 + HY) / 2, zp, 210.0, 80 - HY, 24.0, "MAT_BRICK_OPUS_LATERICIUM")
box("Palatin_Palaeste_S", x, y - (80 + HY) / 2, zp, 210.0, 80 - HY, 24.0, "MAT_BRICK_OPUS_LATERICIUM")
box("Palatin_Palaeste_W", x - (105 + HX) / 2, y, zp, 105 - HX, 2 * HY, 24.0, "MAT_BRICK_OPUS_LATERICIUM")
box("Palatin_Palaeste_O", x + (105 + HX) / 2, y, zp, 105 - HX, 2 * HY, 24.0, "MAT_BRICK_OPUS_LATERICIUM")

# Titusbogen: 13,5 m breit, 4,75 m tief, 15,4 m hoch, Bogen 5,36 × 8,3 m
x, y = local("ROM_07")
h0 = fz(x, y, 13.5, 4.75)
box("Titusbogen_Pfeiler_W", x - 4.1, y, h0, 3.1, 4.75, 15.4, "MAT_MARBLE_WHITE_CARRARA")
box("Titusbogen_Pfeiler_O", x + 4.1, y, h0, 3.1, 4.75, 15.4, "MAT_MARBLE_WHITE_CARRARA")
box("Titusbogen_Attika", x, y, h0 + 8.3, 13.5, 4.75, 7.1, "MAT_MARBLE_WHITE_CARRARA")

# Trajansthermen: 330 × 340 m, Saalwand-Richtwert 12 m (Gesamthöhe nicht belegt, RW)
x, y = local("ROM_08")
# Trajansthermen: Außenwand 4 m, Innenhalle mit Säulenraster (30 m, Höhe 10 m, RW); Gesamthöhe nicht belegt
x, y = local("ROM_08")
tz = fz(x, y, 330, 340)
TW = 4.0
box("Trajansthermen_Wand_N_RW", x, y + 170 - TW / 2, tz, 330.0, TW, 12.0, "MAT_BRICK_OPUS_LATERICIUM")
box("Trajansthermen_Wand_S_RW", x, y - 170 + TW / 2, tz, 330.0, TW, 12.0, "MAT_BRICK_OPUS_LATERICIUM")
box("Trajansthermen_Wand_W_RW", x - 165 + TW / 2, y, tz, TW, 340.0 - 2 * TW, 12.0, "MAT_BRICK_OPUS_LATERICIUM")
box("Trajansthermen_Wand_O_RW", x + 165 - TW / 2, y, tz, TW, 340.0 - 2 * TW, 12.0, "MAT_BRICK_OPUS_LATERICIUM")
box("Trajansthermen_Boden_RW", x, y, tz, 330.0 - 2 * TW, 340.0 - 2 * TW, 0.3, "MAT_BRICK_OPUS_LATERICIUM")


# Kameras und Sonne aus der JSON
for cam in J["camera_presets"]:
    lx, ly, lz = cam["location_local"]
    tx, ty, tz = cam["target_local"]
    c = bpy.data.cameras.new(cam["id"])
    c.lens = cam["lens_mm"]
    ob = bpy.data.objects.new(cam["id"], c)
    COL.objects.link(ob)
    ob.location = (lx, ly, lz)
    ob.rotation_euler = (Vector((tx, ty, tz)) - ob.location).to_track_quat("-Z", "Y").to_euler()

sun_data = bpy.data.lights.new("Sonne", type="SUN")
sun_data.energy = 4.8
sun = bpy.data.objects.new("Sonne", sun_data)
COL.objects.link(sun)
el, az = 40.0, 230.0   # Preset LIGHT_ROM_AFTERNOON
d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)),
            math.cos(math.radians(az)) * math.cos(math.radians(el)),
            math.sin(math.radians(el))))
sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()


# ----------------------------------------------------------- Stufe B: Details (Richtwerte, mit _RW markiert)
def cyl(name, x, y, z0, r, h, mid, n=12):
    v, f = [], []
    for k in range(n):
        t = 2 * math.pi * k / n
        v.append((x + r * math.cos(t), y + r * math.sin(t), z0))
    for k in range(n):
        t = 2 * math.pi * k / n
        v.append((x + r * math.cos(t), y + r * math.sin(t), z0 + h))
    for k in range(n):
        k2 = (k + 1) % n
        f.append((k, k2, n + k2, n + k))
    f.append(tuple(range(n)))
    f.append(tuple(range(n, 2 * n)))
    return mesh_obj(name, v, f, mid)


def cone(name, x, y, z0, r, h, mid, n=10):
    v = [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z0) for k in range(n)]
    v.append((x, y, z0 + h))
    f = [(k, (k + 1) % n, n) for k in range(n)]
    f.append(tuple(range(n)))
    return mesh_obj(name, v, f, mid)


cyl("Pantheon_Innenboden_RW", local("ROM_02")[0], local("ROM_02")[1], fz(local("ROM_02")[0], local("ROM_02")[1], 55.3, 55.3), 21.65, 0.3, "MAT_MARBLE_COLORED_IMPERIAL", n=48)

# Kolosseum: vier Geschosse als Bänder und 80 Pilaster je Geschoss (Richtwert)
x, y = local("ROM_01")
z0 = fz(x, y, 189, 156)
for g, (h_lo, h_hi) in enumerate([(0, 12), (12, 24), (24, 36), (36, 48)]):
    for k in range(80):
        t = 2 * math.pi * k / 80
        px = x + 94.5 * math.cos(t)
        py = y + 78.0 * math.sin(t)
        cyl(f"Kolosseum_Pilaster_G{g+1}_{k:02d}_RW", px, py, z0 + h_lo, 0.6, h_hi - h_lo, "MAT_TRAVERTINE_ROMAN", n=6)

# Pantheon: 16 Granitsäulen, Höhe 14 m (MIT), Ø 1,5 m; Anordnung 8 vorn, je 4 seitlich
x, y = local("ROM_02")
px0, py0 = x, y - 27.65 - 6.8 - 6.8
for k in range(8):
    cyl(f"Pantheon_Saeule_vorn_{k}_RW", px0 - 15.2 + k * 4.35, py0 - 6.0, fz(x, y - 34, 34, 13.6), 0.75, 14.0, "MAT_MARBLE_COLORED_IMPERIAL")
for k in range(8):
    cyl(f"Pantheon_Saeule_hinten_{k}_RW", px0 - 15.2 + k * 4.35, py0 + 6.0, fz(x, y - 34, 34, 13.6), 0.75, 14.0, "MAT_MARBLE_COLORED_IMPERIAL")

# Circus Maximus: Spina (Richtwert Breite 10 m, Länge 344 m), 2 Metae je Ende, Obelisk
x, y = local("ROM_05")
zc = fz_min(x, y, 621, 118)
box("Circus_Spina_RW", x, y, zc, 344.0, 10.0, 3.0, "MAT_TRAVERTINE_ROMAN")
for sx in (-160.0, 160.0):
    for k in range(3):
        cone(f"Circus_Meta_{sx:+.0f}_{k}_RW", x + sx + (k - 1) * 4, y, zc + 3.0, 1.8, 10.0, "MAT_MARBLE_WHITE_CARRARA")
ring("Circus_Obelisk_RW", x, y, zc + 3.0, 1.25, 1.25, 0.3, 0.3, 25.0, "MAT_MARBLE_COLORED_IMPERIAL", n=8)

# Trajansforum: Säulenhallen an den Längsseiten (Abstand 10 m, Höhe 12 m, RW)
x, y = local("ROM_04")
zf = fz(x, y, 300, 185)
for k in range(30):
    for side in (-1, 1):
        cyl(f"Trajansforum_Halle_{side:+d}_{k:02d}_RW", x - 145 + k * 10, y + side * 80, zf, 0.8, 12.0, "MAT_MARBLE_WHITE_CARRARA", n=8)

# Forum Romanum: Säulenreihen an beiden Längsseiten der Via Sacra (Abstand 10 m, Höhe 10 m, RW)
x, y = local("ROM_03")
for k in range(24):
    for side in (-1, 1):
        cyl(f"Forum_Saeule_{side:+d}_{k:02d}_RW", x - 115 + k * 10, y + side * 40, 14.0, 0.6, 10.0, "MAT_MARBLE_WHITE_CARRARA", n=8)

# Palatin: Aula Regia 40 × 32 m, Höhe 20 m (RW) als Volumen im Palastkomplex
x, y = local("ROM_06")
pz = fz(x, y, 210, 160)   # Boden auf Höhe des Palastes (gleiche Basis wie die Flügel)
PT = 2.0   # Aula Regia: Wände 2 m, Boden, zwei Säulenreihen (RW)
box("AulaRegia_Wand_N_RW", x, y + 16 - PT / 2, pz, 40.0, PT, 20.0, "MAT_PLASTER_ROMAN")
box("AulaRegia_Wand_S_RW", x, y - 16 + PT / 2, pz, 40.0, PT, 20.0, "MAT_PLASTER_ROMAN")
box("AulaRegia_Wand_W_RW", x - 20 + PT / 2, y, pz, PT, 32.0 - 2 * PT, 20.0, "MAT_PLASTER_ROMAN")
box("AulaRegia_Wand_O_RW", x + 20 - PT / 2, y, pz, PT, 32.0 - 2 * PT, 20.0, "MAT_PLASTER_ROMAN")
box("AulaRegia_Boden_RW", x, y, pz, 40.0 - 2 * PT, 32.0 - 2 * PT, 0.3, "MAT_PLASTER_ROMAN")
for k in range(6):
    for side in (-1, 1):
        cyl(f"AulaRegia_Saeule_{side:+d}_{k}_RW", x - 12.5 + k * 5.0, y + side * 8.0, pz + 0.3, 0.5, 14.0, "MAT_MARBLE_WHITE_CARRARA", n=8)

# Bäume: Pinien (Kegel) entlang Palatin und Circus (Platzierung Richtwert)
import random
random.seed(7)
def pinie():
    """Schirmpinie: Stamm, Äste und flache Kronenballen; ein gemeinsames Mesh für alle Bäume."""
    rnd = random.Random(5); v, f, m = [], [], []
    def rohr(p, q, r0, r1, n=6):
        b = len(v)
        for (x, y, z), r in ((p, r0), (q, r1)):
            for k in range(n): v.append((x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z))
        for k in range(n): f.append((b + k, b + (k + 1) % n, b + n + (k + 1) % n, b + n + k)); m.append(0)
    rohr((0, 0, -0.8), (0.3, 0.1, 9.0), 0.42, 0.26)
    for k in range(11):
        a, q = 2.4 * k, 4.3 * math.sqrt((k + 0.3) / 11); cx, cy, cz = 0.3 + q * math.cos(a), 0.1 + q * math.sin(a), 12.6 - 0.075 * q * q + rnd.uniform(-.3, .3)
        rohr((0.3, 0.1, 8.6), (cx, cy, cz - .4), 0.13, 0.05, 4)
        b, R, nu, nv = len(v), rnd.uniform(1.7, 2.3), 9, 5
        for i in range(nv + 1):
            t = math.pi * i / nv - math.pi / 2
            for j in range(nu):
                w = 1 + rnd.uniform(-.16, .16); v.append((cx + R * w * math.cos(t) * math.cos(2 * math.pi * j / nu), cy + R * w * math.cos(t) * math.sin(2 * math.pi * j / nu), cz + R * .5 * w * math.sin(t)))
        for i in range(nv):
            for j in range(nu): f.append((b + i * nu + j, b + i * nu + (j + 1) % nu, b + (i + 1) * nu + (j + 1) % nu, b + (i + 1) * nu + j)); m.append(1)
    me = bpy.data.meshes.new("Baum_Pinie"); me.from_pydata(v, [], f)
    for name, c in (("Pinie_Stamm", (0.16, 0.09, 0.05, 1)), ("Pinie_Laub", (0.055, 0.095, 0.03, 1))):
        mt = bpy.data.materials.new(name); mt.use_nodes = True; b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = 0.95; me.materials.append(mt)
    for p, mi in zip(me.polygons, m): p.material_index = mi
    return me


PINIE = pinie()
for k in range(40):
    tx = random.uniform(-300, 500); ty = random.uniform(-900, -150)
    if abs(tx - 182) < 115 and abs(ty + 377) < 90 or abs(tx - 33) < 330 and abs(ty + 710) < 68 or abs(tx - 265) < 18 and abs(ty + 200) < 18:
        continue                                    # nicht im Palast, im Circus oder am Titusbogen
    ob = bpy.data.objects.new(f"Baum_{k:02d}_RW", PINIE); ob.location = (tx, ty, hz(tx, ty)); ob.rotation_euler[2] = k * 1.7; ob.scale = [0.85 + 0.4 * ((k * 37) % 10) / 10] * 3; COL.objects.link(ob)

# ----------------------------------------------------------- Stufe D: Innenräume (Richtwerte, _RW)
def disc(name, cx, cy, z, rx, ry, mid, n=96):
    """Ellipsenfläche (Boden), Mittelpunkt plus Rand."""
    v = [(cx, cy, z)] + [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    f = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    return mesh_obj(name, v, f, mid)


def dome_inside(name, cx, cy, zc, R, oculus_r, mid, nt=14, np_=48):
    """Halbkugel-Innenfläche mit Oculus oben. Normalen zeigen zum Mittelpunkt (Blick von innen)."""
    th0 = math.asin(oculus_r / R)
    v, f = [], []
    for i in range(nt + 1):
        th = th0 + (math.pi / 2 - th0) * i / nt
        for k in range(np_):
            ph = 2 * math.pi * k / np_
            v.append((cx + R * math.sin(th) * math.cos(ph), cy + R * math.sin(th) * math.sin(ph), zc + R * math.cos(th)))
    for i in range(nt):
        for k in range(np_):
            a = i * np_ + k
            b = i * np_ + (k + 1) % np_
            c, d = b + np_, a + np_
            quad = (a, b, c, d)
            p = [Vector(v[q]) for q in quad]
            nrm = (p[2] - p[0]).cross(p[3] - p[1])
            centre = Vector((cx, cy, zc))
            mid_p = (p[0] + p[1] + p[2] + p[3]) / 4
            f.append(quad if nrm.dot(centre - mid_p) >= 0 else quad[::-1])
    return mesh_obj(name, v, f, mid)


# Pantheon: Kuppelinnenraum (Radius 21,65 m, Oculus Ø 9,1 m) und Blick von innen
x, y = local("ROM_02")
zP = fz(x, y, 55.3, 55.3) + 0.3
dome_inside("Pantheon_Kuppel_Innen_RW", x, y, zP + 21.65, 21.65, 4.55, "MAT_PLASTER_ROMAN")

# Kolosseum: Arena-Sand (innere Ellipse 87 × 55 m)
x, y = local("ROM_01")
disc("Kolosseum_Arena_RW", x, y, fz(x, y, 87, 55) + 0.2, 43.5, 27.5, "MAT_TRAVERTINE_ROMAN")

# Basilica Ulpia: Säulenreihen im Innenraum (2 Reihen, Abstand 12 m, Höhe 17 m)
x, y = local("ROM_04")
bx, by, bz = x, y + 92, fz(x, y + 92, 117, 55)
for k in range(9):
    for side in (-1, 1):
        cyl(f"Basilica_Saeule_{side:+d}_{k}_RW", bx - 48 + k * 12, by + side * 14, bz + 0.3, 0.8, 17.0, "MAT_MARBLE_WHITE_CARRARA", n=8)

# Trajansthermen: Säulenraster der Innenhalle (30 m, Höhe 10 m, RW)
x, y = local("ROM_08")
tz = fz(x, y, 330, 340)
for ix in range(-4, 5):
    for iy in range(-5, 6):
        cyl(f"Trajansthermen_Saeule_{ix:+d}_{iy:+d}_RW", x + ix * 30.0, y + iy * 30.0, tz + 0.3, 1.2, 10.0, "MAT_MARBLE_WHITE_CARRARA", n=8)

# Dächer: Satteldach als Prisma, First in x-Richtung (Neigung und Höhe Annahme, RW)
def gable(name, cx, cy, z, lx, ly, rise, mid):
    hx, hy = lx / 2, ly / 2
    v = [(cx - hx, cy - hy, z), (cx + hx, cy - hy, z), (cx + hx, cy + hy, z), (cx - hx, cy + hy, z),
         (cx - hx, cy, z + rise), (cx + hx, cy, z + rise)]
    f = [(0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
    return mesh_obj(name, v, f, mid)


x, y = local("ROM_04")
gable("Basilica_Dach_RW", x, y + 92, fz(x, y + 92, 117, 55) + 20.0, 119.0, 57.0, 9.0, "MAT_BRICK_OPUS_LATERICIUM")
x, y = local("ROM_06")
gable("AulaRegia_Dach_RW", x, y, fz(x, y, 210, 160) + 20.0, 42.0, 34.0, 6.0, "MAT_BRICK_OPUS_LATERICIUM")

# Normalen einheitlich nach außen (Innenflächen ausgenommen, ihre Richtung ist gesetzt)
import bmesh
for ob in bpy.data.objects:
    if ob.type == "MESH" and "_Innen" not in ob.name and not ob.name.startswith(("Baum", "Gelaende", "ROAD_", "Tiber")):
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data); bm.free()

# ----------------------------------------------------------- Export
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "rom_stufe_d.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "rom_stufe_d.glb"), export_format="GLB")
print("Stufe D fertig:", len(bpy.data.objects), "Objekte")
