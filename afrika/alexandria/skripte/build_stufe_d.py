"""Alexandria – Stufe D: Stufe C plus Caesareum mit Obelisken, Timonium, Gymnasion und Paneion (nach Strabon 17.1.9–10).

Änderungen gegenüber Stufe B:
- Gelände aus daten/alexandria_10m_dem.asc (Copernicus DEM GLO-30, geglättet)
- Stadtmauer mit Schmalseiten-Schluss und zwei Toren nach daten/alexandria_stadtmauer_trace.json
- Pharos: Mittelgeschoss 16,4 m Breite, Kopf 8,7 m Durchmesser (Balawi, zit. in Wikipedia 'Lighthouse of Alexandria')
- Serapeion: Obelisken entfernt (nicht belegt); Gelände auf der Plattform wie Projektdaten
- Heptastadion: Oberkante nach dem Gelände

Vorher (Stufe B):

Neu gegenüber Stufe A:
- Theater Kom el-Dikka mit gestuften Sitzreihen und Bühnenwand (weiter spätantik, gekennzeichnet)
- Pharos mit Balkonringen und Kappe
- Kanobos-Straße: Säulenbasen, Kapitelle, Architrav, Laternen, Statuen auf Sockeln
- Serapeion: Treppe, Peristyl, Architrav
- Königsviertel: Säulenreihen um die Hallen
- Heptastadion: Laternen entlang des Damms
- Kulisse: Wohnhäuser (schematisch, Platzhalter) und Dächer, Palmen an der Küste und in Gärten
Materialnamen tragen die Art (stone, marble, granite, paving, plaster, brick, tile), damit der Viewer
die Texturen aus viewer/tex/ zuordnet.

Aufruf (aus dem Ordner alexandria/):
    python3 skripte/build_stufe_b.py build modell
    python3 skripte/build_stufe_b.py render modell     (Vorschauen nach renderings/stufe_b/)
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
BLEND = os.path.join(OUT, "alexandria_stufe_d.blend")
GLB = os.path.join(OUT, "alexandria_stufe_d.glb")
RENDER_DIR = os.path.join(HERE, "..", "renderings", "stufe_d")
WALLS = json.load(open(os.path.join(DATA, "alexandria_stadtmauer_trace.json"), encoding="utf-8"))


# ------------------------------------------------------------------ Daten
J = json.load(open(os.path.join(DATA, "alexandria_alles_komplett_v5.json"), encoding="utf-8"))["ephesus_3d_master"]
S = {s["id"]: s for s in J["structures"]}
# Heptastadion-Breite: Wikipedia nennt 200 m (ohne Quelle), Datei 180 m. Auf 200 m gesetzt; siehe daten/quellen.md
S["ALX_02"]["width_m"] = 200.0
MAT_RGB = {m["id"]: m["base_color_rgb"] for m in J["pbr_materials"]}
LIGHTS = {l["id"]: l for l in J["lighting_presets"]}
CAMS = {c["id"]: c for c in J["camera_presets"]}
CAUSEWAY = [(-1923.42, -11.1), (-2351.91, 599.4), (-2875.62, 1265.4)]
# Heptastadion: Länge 1300 m (Goiran et al. 2009); Polylinie am Südende (Festland) gekürzt
_L = [math.hypot(CAUSEWAY[i + 1][0] - CAUSEWAY[i][0], CAUSEWAY[i + 1][1] - CAUSEWAY[i][1]) for i in range(2)]
_cut = sum(_L) - 1300.0
_t = _cut / _L[0]
CAUSEWAY[0] = (CAUSEWAY[0][0] + (CAUSEWAY[1][0] - CAUSEWAY[0][0]) * _t, CAUSEWAY[0][1] + (CAUSEWAY[1][1] - CAUSEWAY[0][1]) * _t)

DEM_PATH = os.path.join(DATA, "alexandria_10m_dem.asc")
DEC = int(os.environ.get("DEC", 2))
dem = np.flipud(np.loadtxt(DEM_PATH, skiprows=6))[::DEC, ::DEC]
NY, NX = dem.shape
X0, Y0, STEP = -3500.0, -3000.0, 10.0 * DEC
GX, GY = np.meshgrid(X0 + STEP * np.arange(NX), Y0 + STEP * np.arange(NY))


def hz(x, y):
    fj = min(max((x - X0) / STEP, 0), NX - 1.001)
    fi = min(max((y - Y0) / STEP, 0), NY - 1.001)
    j, i = int(fj), int(fi)
    tj, ti = fj - j, fi - i
    return float(dem[i, j] * (1 - tj) * (1 - ti) + dem[i, j + 1] * tj * (1 - ti)
                 + dem[i + 1, j] * (1 - tj) * ti + dem[i + 1, j + 1] * tj * ti)


def axis(az):
    r = math.radians(az)
    return np.array([math.sin(r), math.cos(r)])


def local(cx, cy, a, b, az):
    u = axis(az)
    v = np.array([-u[1], u[0]])
    p = np.array([cx, cy]) + a * u + b * v
    return float(p[0]), float(p[1])


def seg_dist(px, py, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((px - a[0]) * vx + (py - a[1]) * vy) / (vx * vx + vy * vy), 0, 1)
    return math.hypot(px - (a[0] + t * vx), py - (a[1] + t * vy))


def in_rect(x, y, cx, cy, L, W, az, margin=0.0):
    u = axis(az)
    v = np.array([-u[1], u[0]])
    d = np.array([x - cx, y - cy])
    return abs(d @ u) <= L / 2 + margin and abs(d @ v) <= W / 2 + margin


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
C_M = collection("Mobiliar")
C_H = collection("Kulisse_Haeuser")
C_P = collection("Kulisse_Baeume")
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


def prism_verts(poly, z0, z1):
    n = len(poly)
    v = [(p[0], p[1], z0) for p in poly] + [(p[0], p[1], z1) for p in poly]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    f += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    return v, f


def prism(name, poly, z0, z1, mat, coll=None):
    v, f = prism_verts(poly, z0, z1)
    return make_obj(name, v, f, mat, coll or C_B)


def rect_poly(cx, cy, L, W, az):
    u = axis(az)
    v = np.array([-u[1], u[0]])
    c = np.array([cx, cy])
    return [tuple(c + sx * L / 2 * u + sy * W / 2 * v) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def rect_prism(name, cx, cy, L, W, az, z0, z1, mat, coll=None):
    return prism(name, rect_poly(cx, cy, L, W, az), z0, z1, mat, coll)


def circle(cx, cy, r, n=16):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def sector(name, cx, cy, r0, r1, phi0, phi1, z0, z1, mat, n=40):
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


def proto(name, poly, z0, z1, mat):
    """Gemeinsames Mesh für viele Kopien (Säulen, Laternen, Häuser)."""
    tmp = prism("tmp_" + name, poly, z0, z1, mat, C_K)
    me = tmp.data
    bpy.data.objects.remove(tmp, do_unlink=True)
    return me


def inst(name, mesh, coll, x, y, z, rot=0.0, scale=(1, 1, 1)):
    o = bpy.data.objects.new(name, mesh)
    o.location = (x, y, z)
    o.rotation_euler[2] = math.radians(rot)
    o.scale = scale
    coll.objects.link(o)
    return o


def set_sun(sun, elevation, azimuth, color, energy):
    el, az = math.radians(elevation), math.radians(azimuth)
    d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sun.data.color = color
    sun.data.energy = energy


def kelvin_rgb(k):
    return {4000: (1.0, 0.80, 0.60), 4500: (1.0, 0.86, 0.70), 5500: (1.0, 0.95, 0.88)}.get(k, (1.0, 0.95, 0.88))


# ------------------------------------------------------------------ Materialien (Namen = Viewer-Art)
M_TERRAIN = material("Gelaende_Mat", (0.6, 0.57, 0.48), 0.92)
M_WATER = material("Wasser_Mittelmeer", MAT_RGB["MAT_MEDITERRANEAN_SEA_WATER"], 0.12)
M_STONE = material("stone_alexandria_kalkstein", MAT_RGB["MAT_LIMESTONE_ALEXANDRIA"], 0.72)
M_MARBLE = material("marble_alexandria_marmor", MAT_RGB["MAT_MARBLE_ALEXANDRIA"], 0.36)
M_GRANITE = material("granite_aswan", MAT_RGB["MAT_GRANITE_ASWAN_ALEXANDRIA"], 0.42)
M_PAVING = material("paving_kanobos_pflaster", MAT_RGB["MAT_LIMESTONE_PAVING_ALEXANDRIA"], 0.64)
M_PLASTER = material("plaster_innen_putz", MAT_RGB["MAT_PLASTER_STUCCO_ALEXANDRIA"], 0.6)
M_BRICK = material("brick_lehm_haus", (0.66, 0.50, 0.36), 0.85)
M_BRICK2 = material("plaster_haus_putz", (0.90, 0.86, 0.78), 0.62)
M_TILE = material("tile_dach_ziegel", (0.62, 0.32, 0.20), 0.70)
M_BRONZE = material("Bronze_Lampe", (0.55, 0.42, 0.22), 0.35)
M_PALM = material("palm_krone", (0.22, 0.34, 0.14), 0.7)
M_TRUNK = material("palm_stamm", (0.45, 0.36, 0.26), 0.85)

# ------------------------------------------------------------------ Gelände
dem_v = np.stack([GX.ravel(), GY.ravel(), dem.ravel()], axis=1)
idx = np.arange(NY * NX).reshape(NY, NX)
quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], axis=-1).reshape(-1, 4)
terrain = make_obj("Gelaende", dem_v, quads.tolist(), M_TERRAIN, C_T, recalc=False)

sand = np.array([0.66, 0.60, 0.46])
lime = np.array([0.40, 0.36, 0.27])
green = np.array([0.22, 0.28, 0.12])
rock = np.array([0.50, 0.47, 0.42])
slope = np.hypot(*np.gradient(dem, STEP))
wet = np.clip((1.5 - dem) / 1.0, 0, 1)[..., None]
veg = np.clip((dem - 3.0) / 10.0, 0, 1)[..., None]
steep = np.clip((slope - 0.25) / 0.45, 0, 1)[..., None]
base = lime * (1 - veg) + green * veg * 0.8
base = base * (1 - wet) + sand * wet
col = base * (1 - steep) + rock * steep
colors = np.concatenate([col, np.ones(col.shape[:2] + (1,))], axis=-1).reshape(-1, 4)
ca = terrain.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
ca.data.foreach_set("color", colors.reshape(-1))
nt = M_TERRAIN.node_tree
attr = nt.nodes.new("ShaderNodeAttribute")
attr.attribute_name = "Col"
nt.links.new(attr.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])

x_min, x_max = X0, X0 + STEP * (NX - 1)
y_min, y_max = Y0, Y0 + STEP * (NY - 1)
make_obj("Wasser", [(x_min, y_min, 0.5), (x_max, y_min, 0.5), (x_max, y_max, 0.5), (x_min, y_max, 0.5)],
         [(0, 1, 2, 3)], M_WATER, C_W, recalc=False)

# ------------------------------------------------------------------ Pharos
p = S["ALX_01"]
px, py, pg = p["local_x_m"], p["local_y_m"], p["elevation_m"]
rect_prism("ALX_01_Pharos_Sockel", px, py, 30, 30, 0, pg, pg + 35, M_STONE)
prism("ALX_01_Pharos_Mitte", circle(px, py, 16.4 / 2 / math.cos(math.pi / 8), 8), pg + 35, pg + 80, M_STONE)   # Flachseite 16,4 m
prism("ALX_01_Pharos_Oben", circle(px, py, 8.7 / 2, 16), pg + 80, pg + 110, M_STONE)   # Durchmesser 8,7 m
prism("ALX_01_Pharos_Laterne", circle(px, py, 3.0, 12), pg + 110, pg + 116, M_GRANITE)
for n, zb in enumerate((pg + 35, pg + 60, pg + 80), start=1):      # Balkonringe
    prism(f"ALX_01_Pharos_Ring_{n}", circle(px, py, 16.4 / 2 / math.cos(math.pi / 8) + 1.2, 8), zb, zb + 1.2, M_MARBLE)
prism("ALX_01_Pharos_Kappe", circle(px, py, 6.0, 12), pg + 116, pg + 118, M_GRANITE)
prism("ALX_01_Pharos_Spitze", circle(px, py, 1.2, 8), pg + 118, pg + 124, M_BRONZE)

# ------------------------------------------------------------------ Heptastadion
lamp_m = proto("lampe_m", circle(0, 0, 0.15, 6), 0.0, 7.0, M_BRONZE)
lamp_top = proto("lampe_top", rect_poly(0, 0, 0.6, 0.6, 0), 0.0, 0.6, M_BRONZE)
for i, (a, b) in enumerate([(CAUSEWAY[0], CAUSEWAY[1]), (CAUSEWAY[1], CAUSEWAY[2])]):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    az = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360
    rect_prism(f"ALX_02_Heptastadion_{i + 1}", mx, my, L, S["ALX_02"]["width_m"], az, -2.0,
               hz(mx, my) + 0.5, M_STONE)
    # Laternen an beiden Kanten, alle 80 m
    for k in range(int(L // 80)):
        for side in (-1, 1):
            t = (k + 0.5) * 80 / L
            cx = a[0] + (b[0] - a[0]) * t
            cy = a[1] + (b[1] - a[1]) * t
            x, y = local(cx, cy, 0, side * (S["ALX_02"]["width_m"] / 2 - 10), az)
            z = hz(x, y)
            inst(f"Laterne_Damm_{i}_{k}_{side}", lamp_m, C_M, x, y, z)
            inst(f"Laterne_Damm_top_{i}_{k}_{side}", lamp_top, C_M, x, y, z + 6.8)

# ------------------------------------------------------------------ Königsviertel
k6 = S["ALX_03"]
kx, ky = k6["local_x_m"], k6["local_y_m"]
rect_prism("ALX_03_Koenigsviertel_Terrasse", kx, ky, k6["length_m"], k6["width_m"], k6["azimuth_deg"], 7.0, 9.0, M_MARBLE)
col_h5 = proto("saeule_k", circle(0, 0, 0.5, 8), 0.0, 7.0, M_MARBLE)
for n, (a, b) in enumerate([(-70, -40), (70, -40), (-70, 40), (70, 40)], start=1):
    cx_, cy_ = local(kx, ky, a, b, k6["azimuth_deg"])
    rect_prism(f"ALX_03_Halle_{n}", cx_, cy_, 80, 50, k6["azimuth_deg"], 9.0, 16.0, M_MARBLE)
    for side in (-1, 1):                                      # Säulen an den Langseiten, 8 m Abstand
        for s_pos in np.arange(-36, 37, 8):
            x, y = local(cx_, cy_, s_pos, side * 28.5, k6["azimuth_deg"])
            inst(f"Saeule_Halle_{n}", col_h5, C_V, x, y, 9.0)
for side in (-1, 1):                                          # Säulenreihe außen an der Terrasse
    for s_pos in np.arange(-125, 126, 10):
        x, y = local(kx, ky, s_pos, side * 90, k6["azimuth_deg"])
        inst(f"Saeule_Terrasse_{side}_{s_pos:.0f}", col_h5, C_V, x, y, 9.0)

# ------------------------------------------------------------------ Serapeion
sp = S["ALX_04"]
sx, sy, sg = sp["local_x_m"], sp["local_y_m"], sp["elevation_m"]
rect_prism("ALX_04_Serapeion_Podest", sx, sy, sp["length_m"], sp["width_m"], 0, sg, sg + 4, M_STONE)
for k in range(4):                                             # Treppe nach Süden, 4 Stufen (Tiefe längs y, Breite längs x)
    yk = sy - 60 - 1.2 * (4 - k) - 0.6
    rect_prism(f"ALX_04_Treppe_{k + 1}", sx, yk, 1.2, 40, 0, sg, sg + k + 1, M_STONE)
rect_prism("ALX_04_Serapeion_Tempel", sx, sy + 10, 60, 40, 0, sg + 4, sg + sp["height_m"], M_MARBLE)
cx_t, cy_t = sx, sy + 10
col_tem = proto("saeule_tem", circle(0, 0, 0.9, 8), 0.0, 12.5, M_MARBLE)   # Höhe 12,5 m bis zum Architrav
peri = [(xo, yo) for xo in (-24, 24) for yo in (-34, -17, 0, 17, 34)] + [(xo, yo) for xo in (-24, 0, 24) for yo in (-34, 34)]
for n, (xo, yo) in enumerate(sorted(set(peri))):
    inst(f"Saeule_Peristyl_{n:02d}", col_tem, C_V, cx_t + xo, cy_t + yo, sg + 4)
rect_prism("ALX_04_Architrav_Nord", cx_t, cy_t + 36, 52, 2.0, 90, sg + 16.5, sg + 18.0, M_MARBLE)
rect_prism("ALX_04_Architrav_Sued", cx_t, cy_t - 36, 52, 2.0, 90, sg + 16.5, sg + 18.0, M_MARBLE)
rect_prism("ALX_04_Architrav_West", cx_t - 26, cy_t, 74, 2.0, 0, sg + 16.5, sg + 18.0, M_MARBLE)
rect_prism("ALX_04_Architrav_Ost", cx_t + 26, cy_t, 74, 2.0, 0, sg + 16.5, sg + 18.0, M_MARBLE)
# Obelisken entfernt: in der Quelle nicht belegt (Stufe B hatte Platzhalter)

# ------------------------------------------------------------------ Theater Kom el-Dikka (spätantik, gekennzeichnet)
th = S["ALX_05"]
tx, ty, tg = th["local_x_m"], th["local_y_m"], th["elevation_m"]
# Maße nach Ancient Theatre Archive (Cavea ca. 33 m Durchmesser, Orchestra 6 m, 13 Reihen) und
# Wikipedia "Kom El Deka" (Bau 4. Jh., Umbau um 500). Stufenhöhe 0,4 m und Bühnenwand sind Annahmen.
TIERS = 13
R_ORCH, R_OUT = 3.0, 16.5
radii = [R_ORCH + (R_OUT - R_ORCH) * k / TIERS for k in range(TIERS + 1)]   # Ring k zwischen radii[k] und radii[k+1]
for k in range(TIERS):
    r_in, r_out = radii[k], radii[k + 1]
    sector(f"ALX_05_Theater_Sitzreihe_{k + 1:02d}_SPAETANTIK", tx, ty, r_in, r_out, math.pi, 2 * math.pi,
           tg, tg + 0.4 * (k + 1), M_MARBLE)
rect_prism("ALX_05_Theater_Buehnenwand_SPAETANTIK", tx, ty + 4, 33, 1.5, 0, tg, tg + 6.0, M_MARBLE)

# ------------------------------------------------------------------ Kanobos-Straße
ks = S["ALX_06"]
ks["azimuth_deg"] = WALLS["street_azimuth_deg"]      # 65°15' nach Ferro & Magli 2012 (Datei: 285°)
ks["length_m"] = WALLS["street_length_m"]             # 30 Stadien nach Strabon (Datei: 1200 m)
ks["local_x_m"], ks["local_y_m"] = WALLS["street_center_xy"]
kx6, ky6 = ks["local_x_m"], ks["local_y_m"]
ROAD_W = 24.0
COL_OFF = ROAD_W / 2 + 1.5
G = 6.0                                                        # Straßenhöhe
SEG = 20.0                                                     # Straße in Abschnitten, folgt dem Gelände
for k, s_pos in enumerate(np.arange(-ks["length_m"] / 2 + SEG / 2, ks["length_m"] / 2, SEG)):
    x, y = local(kx6, ky6, s_pos, 0, ks["azimuth_deg"])
    g = max(hz(*local(x, y, a_, b_, ks["azimuth_deg"])) for a_ in (-SEG / 2, 0, SEG / 2) for b_ in (-ROAD_W / 2, 0, ROAD_W / 2))
    rect_prism(f"ALX_06_Kanobos_Strasse_{k:03d}", x, y, SEG + 0.5, ROAD_W, ks["azimuth_deg"], g - 2.0, g + 0.3, M_PAVING, C_R)

col_c = proto("saeule_k6", circle(0, 0, 0.6, 8), 0.6, 8.0, M_MARBLE)        # Protos relativ zum Boden
base_c = proto("basis_k6", rect_poly(0, 0, 1.4, 1.4, 0), 0.0, 0.6, M_MARBLE)
cap_c = proto("kapitell_k6", rect_poly(0, 0, 1.3, 1.3, 0), 8.0, 8.6, M_MARBLE)
lamp_k = proto("laterne_k6", circle(0, 0, 0.12, 6), 0.0, 6.0, M_BRONZE)
lamp_kt = proto("laterne_k6_kopf", rect_poly(0, 0, 0.5, 0.5, 0), 6.0, 6.6, M_BRONZE)
statue_p = proto("statue_sockel", rect_poly(0, 0, 1.2, 1.2, 0), 0.0, 1.2, M_MARBLE)
statue_f = proto("statue_figur", circle(0, 0, 0.4, 8), 1.2, 3.4, M_MARBLE)

half = ks["length_m"] / 2
n_col = n_lamp = n_stat = 0
for s_pos in np.arange(-half + 3.0, half, 6.0):
    for side in (-1, 1):
        x, y = local(kx6, ky6, s_pos, side * COL_OFF, ks["azimuth_deg"])
        g = hz(x, y)
        inst(f"Saeule_K_{n_col:03d}", col_c, C_V, x, y, g)
        inst(f"Basis_K_{n_col:03d}", base_c, C_V, x, y, g)
        inst(f"Kapitell_K_{n_col:03d}", cap_c, C_V, x, y, g)
        n_col += 1
for side in (-1, 1):                                           # Architrav beidseits, in Abschnitten
    for k, s_pos in enumerate(np.arange(-half + 3.0, half - 6.0, 6.0)):
        x, y = local(kx6, ky6, s_pos + 3.0, side * COL_OFF, ks["azimuth_deg"])
        g = min(hz(*local(kx6, ky6, s_pos, side * COL_OFF, ks["azimuth_deg"])),
                hz(*local(kx6, ky6, s_pos + 6.0, side * COL_OFF, ks["azimuth_deg"])))
        rect_prism(f"Architrav_K_{side}_{k:04d}", x, y, 6.2, 1.0, ks["azimuth_deg"], g + 8.6, g + 9.6, M_MARBLE)
for s_pos in np.arange(-half + 30, half, 60.0):                # Laternen in der Straßenmitte-Seite
    for side in (-1, 1):
        x, y = local(kx6, ky6, s_pos, side * 9.0, ks["azimuth_deg"])
        g = hz(x, y)
        inst(f"Laterne_K_{n_lamp:03d}", lamp_k, C_M, x, y, g)
        inst(f"Laterne_K_kopf_{n_lamp:03d}", lamp_kt, C_M, x, y, g)
        n_lamp += 1
for s_pos in np.arange(-half + 60, half, 120.0):               # Statuen auf Sockeln
    for side in (-1, 1):
        x, y = local(kx6, ky6, s_pos, side * (COL_OFF + 1.4), ks["azimuth_deg"])
        g = hz(x, y)
        inst(f"Statuensockel_{n_stat:02d}", statue_p, C_M, x, y, g)
        inst(f"Statue_{n_stat:02d}", statue_f, C_M, x, y, g + 0.0)
        n_stat += 1
print("Kanobos: Säulen", n_col, "Laternen", n_lamp, "Statuen", n_stat)

# ------------------------------------------------------------------ Stadtmauer (angenommen) und Tore
W_H, W_T = 7.0, 2.5
for wi, w in enumerate(WALLS["walls"]):
    x1, y1, x2, y2 = w["x1"], w["y1"], w["x2"], w["y2"]
    L = math.hypot(x2 - x1, y2 - y1)
    az_w = math.degrees(math.atan2(x2 - x1, y2 - y1)) % 360
    n = max(1, int(L // 20))
    gate = WALLS["gates"][wi]
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        xm, ym = x1 + (x2 - x1) * (t0 + t1) / 2, y1 + (y2 - y1) * (t0 + t1) / 2
        if math.hypot(xm - gate["x"], ym - gate["y"]) < 14.0 + L / n / 2:   # Durchgang für Straße
            continue
        g = hz(xm, ym)
        rect_prism(f"Stadtmauer_{wi}_{k:03d}", xm, ym, L / n + 0.5, W_T, az_w, g - 1.0, g + W_H, M_STONE)
    for e, (xx, yy) in enumerate(((x1, y1), (x2, y2))):        # Ecktürme an beiden Enden
        g = hz(xx, yy)
        rect_prism(f"Stadtmauer_Eckturm_{wi}_{e}", xx, yy, 8, 8, az_w, g - 1.0, g + W_H + 3, M_STONE)
                                                                # Tor an der Straße, Türme beidseits
    gx, gy = gate["x"], gate["y"]
    g = hz(gx, gy)
    for side in (-1, 1):
        tx_, ty_ = local(gx, gy, side * 17.0, 0, az_w)
        rect_prism(f"Stadtmauer_Tor_{wi}_{side}", tx_, ty_, 6, 6, az_w, g - 1.0, g + W_H + 4, M_STONE)
    rect_prism(f"Stadtmauer_Tor_Sturz_{wi}", gx, gy, 34.0, 3.0, az_w, g + W_H + 1.5, g + W_H + 3.0, M_STONE)
print("Stadtmauer:", len(WALLS["walls"]), "Abschnitte,", len(WALLS["gates"]), "Tore")

# ------------------------------------------------------------------ Stufe D: weitere Bauten nach Strabon 17.1.9–10
# Lage nach Strabons Reihenfolge am Hafen bzw. an der Kanobos-Straße geschätzt (Annahme); Maße siehe daten/quellen.md
EXTRA_EXCL = []

# Caesareum (Kleopatra VII begonnen, Augustus vollendet) mit zwei Obelisken („Kleopatras Nadeln“, 13/12 v. Chr. aufgestellt)
CX, CY = -1300.0, 560.0
g = hz(CX, CY)
rect_prism("ALX_07_Caesareum_Temenos", CX, CY, 120, 80, 0, g - 2.0, g + 1.0, M_PAVING, C_B)
rect_prism("ALX_07_Caesareum_Tempel", CX, CY - 10, 22, 40, 0, g + 1.0, g + 15.0, M_MARBLE, C_B)
rect_prism("ALX_07_Caesareum_Giebel", CX, CY - 10, 23, 41, 0, g + 15.0, g + 16.2, M_MARBLE, C_B)
for k in range(6):                                              # Säulenfront zum Hafen (Norden)
    rect_prism(f"ALX_07_Caesareum_Saeule_{k}", CX - 9 + k * 3.6, CY + 12, 1.2, 1.2, 0, g + 1.0, g + 13.5, M_MARBLE, C_V)
for side in (-1, 1):                                            # Obelisken: 21 m (New York, Wikipedia), Granit
    ox, oy = CX + side * 15.0, CY + 34.0
    rect_prism(f"ALX_07_Obelisk_Sockel_{side}", ox, oy, 3.6, 3.6, 0, g + 1.0, g + 3.0, M_GRANITE, C_B)
    sec = [(2.4, 0.0, 4.0), (2.25, 4.0, 8.0), (2.1, 8.0, 12.0), (1.95, 12.0, 16.0), (1.8, 16.0, 19.6)]
    for j, (w, z0, z1) in enumerate(sec):
        rect_prism(f"ALX_07_Obelisk_{side}_{j}", ox, oy, w, w, 0, g + 3.0 + z0, g + 3.0 + z1, M_GRANITE, C_B)
    prism(f"ALX_07_Obelisk_Pyramidion_{side}", rect_poly(ox, oy, 1.0, 1.0, 0), g + 22.6, g + 24.0, M_BRONZE, C_B)
EXTRA_EXCL.append((CX, CY, 140, 110, 0))

# Timonium: Mole vom Poseidion in den Hafen, Esplanade 50 × 22 m (Goddio, nach Bengtsson)
TX, TY0 = -850.0, 1120.0
rect_prism("ALX_08_Timonium_Mole", TX, TY0 + 140, 18, 280, 0, -2.0, 1.6, M_STONE, C_B)
rect_prism("ALX_08_Timonium_Esplanade", TX, TY0 + 291, 50, 22, 90, -2.0, 1.8, M_STONE, C_B)
rect_prism("ALX_08_Timonium_Bau", TX, TY0 + 291, 20, 12, 90, 1.8, 8.5, M_PLASTER, C_B)
rect_prism("ALX_08_Timonium_Dach", TX, TY0 + 291, 21, 13, 90, 8.5, 9.1, M_TILE, C_B)
for k in range(8):                                              # rote Granitsäulen (Ø 0,9 m)
    prism(f"ALX_08_Timonium_Saeule_{k}", circle(TX - 21 + k * 6.0, TY0 + 300.5, 0.45, 8), 1.8, 7.8, M_GRANITE, C_V)

# Gymnasion: Portiken „länger als ein Stadion“ (Strabon 17.1.10) → 200 m, an der Kanobos-Straße in der Stadtmitte
GX_, GY_ = local(kx6, ky6, 150.0, -95.0, ks["azimuth_deg"])
GAZ = ks["azimuth_deg"]
g = hz(GX_, GY_)
rect_prism("ALX_09_Gymnasion_Hof", GX_, GY_, 200, 110, GAZ, g - 2.0, g + 0.6, M_PAVING, C_B)
for side in (-1, 1):                                            # Portikusdächer an den Langseiten
    x, y = local(GX_, GY_, 0, side * 51.0, GAZ)
    rect_prism(f"ALX_09_Gymnasion_Portikus_Dach_{side}", x, y, 200, 8, GAZ, g + 7.0, g + 7.6, M_TILE, C_B)
    rect_prism(f"ALX_09_Gymnasion_Rueckwand_{side}", *local(GX_, GY_, 0, side * 55.0, GAZ), 200, 1.2, GAZ, g + 0.6, g + 7.0, M_PLASTER, C_B)
for side in (-1, 1):
    x, y = local(GX_, GY_, side * 96.0, 0, GAZ)
    rect_prism(f"ALX_09_Gymnasion_Stirn_{side}", x, y, 8, 110, GAZ, g + 0.6, g + 7.6, M_PLASTER, C_B)
n_gc = 0
for s_pos in np.arange(-96.0, 96.1, 4.0):
    for side in (-1, 1):
        x, y = local(GX_, GY_, s_pos, side * 47.0, GAZ)
        inst(f"ALX_09_Gymnasion_Saeule_{n_gc:03d}", col_c, C_V, x, y, g + 0.6 - 0.6, 0.0, (1, 1, 7.0 / 8.6))
        n_gc += 1
EXTRA_EXCL.append((GX_, GY_, 220, 130, GAZ))

# Paneion: künstlicher Hügel in Kegelform mit Spiralweg und Pan-Heiligtum (Strabon 17.1.10); Höhe nicht überliefert
PX_, PY_ = local(kx6, ky6, 150.0, -360.0, ks["azimuth_deg"])
g = hz(PX_, PY_)
PR, PH, NL = 70.0, 25.0, 12
for j in range(NL):
    r = PR * (1 - j / NL)
    prism(f"ALX_10_Paneion_Huegel_{j:02d}", circle(PX_, PY_, r, 32), g - 2.0 + PH * j / NL, g + PH * (j + 1) / NL, M_STONE, C_B)
n_sp = 0
for t in np.arange(0.0, 1.0, 0.012):                           # Spiralweg: 3 Umläufe
    ang = t * 3 * 2 * math.pi
    r = PR * (1 - t) + 2.0
    x, y = PX_ + r * math.cos(ang), PY_ + r * math.sin(ang)
    prism(f"ALX_10_Paneion_Weg_{n_sp:03d}", rect_poly(x, y, 6.0, 3.0, (90 - math.degrees(ang)) % 360),
          g + PH * t - 1.0, g + PH * t + 0.35, M_PAVING, C_R)
    n_sp += 1
rect_prism("ALX_10_Paneion_Heiligtum", PX_, PY_, 8, 6, 0, g + PH, g + PH + 5.0, M_MARBLE, C_B)
EXTRA_EXCL.append((PX_, PY_, 160, 160, 0))
print("Stufe D: Caesareum, Timonium, Gymnasion (Säulen", n_gc, "), Paneion (Wegstücke", n_sp, ")")

# ------------------------------------------------------------------ Kulisse: Häuser und Palmen
EXCL_STREET = (ks["length_m"] / 2 + 40, ROAD_W / 2 + 60)
ex_objs = [
    (k6["local_x_m"], k6["local_y_m"], k6["length_m"] / 2 + 40, k6["width_m"] / 2 + 40, k6["azimuth_deg"]),
    (sp["local_x_m"], sp["local_y_m"], sp["length_m"] / 2 + 40, sp["width_m"] / 2 + 40, 0),
    (th["local_x_m"], th["local_y_m"], 75, 75, 0),
    (px, py, 110, 110, 0),
]


def excluded(x, y):
    if in_rect(x, y, kx6, ky6, ks["length_m"] + 80, ROAD_W + 90, ks["azimuth_deg"]):
        return True
    for cx, cy, L, W, az in ex_objs[:3]:
        if in_rect(x, y, cx, cy, 2 * L, 2 * W, az):
            return True
    if math.hypot(x - px, y - py) < 110:
        return True
    for cx, cy, L, W, az in EXTRA_EXCL:
        if in_rect(x, y, cx, cy, L, W, az):
            return True
    if min(seg_dist(x, y, CAUSEWAY[i], CAUSEWAY[i + 1]) for i in range(2)) < 120:
        return True
    return False


rng = np.random.default_rng(12)
house_mesh_b = proto("haus_brick", rect_poly(0, 0, 1, 1, 0), 0.0, 1.0, M_BRICK)
house_mesh_p = proto("haus_putz", rect_poly(0, 0, 1, 1, 0), 0.0, 1.0, M_BRICK2)
roof_mesh = proto("dach_ziegel", rect_poly(0, 0, 1, 1, 0), 0.0, 1.0, M_TILE)
n_house = 0
CELL = 34.0
HALF_S = ks["length_m"] / 2 - 30
for s0 in np.arange(-HALF_S, HALF_S, CELL):
    for n0 in np.arange(-1000, 900, CELL):
        if rng.random() < 0.5:
            continue
        x, y = local(kx6, ky6, s0 + rng.uniform(0, CELL), n0 + rng.uniform(0, CELL), ks["azimuth_deg"])
        if hz(x, y) < 2.0 or excluded(x, y):
            continue
        w, d = rng.uniform(8, 12), rng.uniform(8, 11)
        h = rng.choice([4.0, 6.5, 9.0], p=[0.35, 0.45, 0.2])
        az = float(rng.choice([ks["azimuth_deg"], ks["azimuth_deg"] + 90.0]))
        g = hz(x, y)
        mesh = house_mesh_b if rng.random() < 0.7 else house_mesh_p
        inst(f"Haus_brick_{n_house:04d}" if mesh is house_mesh_b else f"Haus_plaster_{n_house:04d}",
             mesh, C_H, x, y, g, az, (w, d, h))
        inst(f"Dach_tile_{n_house:04d}", roof_mesh, C_H, x, y, g + h, az, (w + 0.6, d + 0.6, 0.5))
        n_house += 1
print("Häuser:", n_house)

palm_trunk = proto("palme_stamm", circle(0, 0, 0.3, 8), 0.0, 9.0, M_TRUNK)
palm_crown = proto("palme_krone", circle(0, 0, 3.2, 10), 0.0, 0.4, M_PALM)
palm_crown2 = proto("palme_krone2", circle(0, 0, 1.6, 8), 0.4, 1.0, M_PALM)
n_palm = 0
for x0 in np.arange(-3000, 2300, 60):
    for y0 in np.arange(-2000, 1700, 60):
        x = x0 + rng.uniform(-20, 20)
        y = y0 + rng.uniform(-20, 20)
        g = hz(x, y)
        near_sea = g < 4.5 and g > 1.0 and y > 300
        garden = (g > 2.0) and (rng.random() < 0.08) and not excluded(x, y)
        if not ((near_sea and rng.random() < 0.25) or garden):
            continue
        if excluded(x, y) and not near_sea:
            continue
        inst(f"Baum_Palme_{n_palm:03d}", palm_trunk, C_P, x, y, g)
        inst(f"Baum_Palme_krone_{n_palm:03d}", palm_crown, C_P, x, y, g + 9.0)
        inst(f"Baum_Palme_krone2_{n_palm:03d}", palm_crown2, C_P, x, y, g + 9.0)
        n_palm += 1
print("Palmen:", n_palm)

# ------------------------------------------------------------------ Kameras & Licht
CAMERA_RENDERS = []
cam_map = [("Pharos", "CAM_ALX_01_PHAROS_AND_HARBOR", "LIGHT_ALX_MORNING_HARBOR"),
           ("Koenigsviertel", "CAM_ALX_02_ROYAL_QUARTER_COAST", "LIGHT_ALX_MEDITERRANEAN_NOON"),
           ("Theater", "CAM_ALX_03_THEATER_KOM_EL_DIKKA", "LIGHT_ALX_GOLDEN_WEST_SEA")]
for tag, cid, light_id in cam_map:
    c = CAMS[cid]
    cam_data = bpy.data.cameras.new(cid)
    cam_data.lens = c["lens_mm"]
    cam = bpy.data.objects.new(cid, cam_data)
    loc = Vector(c["location_local"])
    tgt = Vector(c["target_local"])
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    C_K.objects.link(cam)
    lp = LIGHTS[light_id]
    CAMERA_RENDERS.append((tag, cid, lp["sun_elevation_deg"], lp["sun_azimuth_deg"],
                           kelvin_rgb(lp["color_temp_kelvin"]), lp["sun_intensity_blender"]))

sun = bpy.data.objects.new("Sonne", bpy.data.lights.new("Sonne", "SUN"))
C_K.objects.link(sun)
set_sun(sun, 61.0, 180.0, (1.0, 0.95, 0.88), 5.5)
world = bpy.data.worlds.new("Himmel")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.55, 0.7, 0.85, 1.0)
bg.inputs[1].default_value = 0.35
sc.world = world


# ------------------------------------------------------------------ Render / Speichern
def render():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc2 = bpy.context.scene
    sc2.render.engine = "CYCLES"
    sc2.cycles.device = "CPU"
    sc2.cycles.samples = int(os.environ.get("SAMPLES", 24))
    sc2.render.resolution_x = 1600
    sc2.render.resolution_y = 900
    os.makedirs(RENDER_DIR, exist_ok=True)
    only = os.environ.get("ONLY")
    sun_o = bpy.data.objects["Sonne"]
    for tag, cam_name, el, az, col_, energy in CAMERA_RENDERS:
        if only and tag != only:
            continue
        sc2.camera = bpy.data.objects[cam_name]
        set_sun(sun_o, el, az, col_, energy)
        sc2.render.filepath = os.path.join(RENDER_DIR, f"render_{tag}.png")
        bpy.ops.render.render(write_still=True)
        print("gerendert:", sc2.render.filepath)


if MODE == "build":
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB")
    print("gespeichert:", BLEND, GLB)
elif MODE == "render":
    render()
else:
    raise SystemExit(f"Unbekannter Modus: {MODE}")
