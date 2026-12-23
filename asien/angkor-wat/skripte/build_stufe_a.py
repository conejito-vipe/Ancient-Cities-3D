"""Angkor Wat, Stufe A (Übersicht): Gelände, Wassergraben, Umfassung, Hauptbauten als Volumen.

Aufruf (Repo-Wurzel oder beliebig):
    blender -b --factory-startup --python asien/angkor-wat/skripte/build_stufe_a.py
oder ohne Blender-Binary (bpy als Modul):
    python3 asien/angkor-wat/skripte/build_stufe_a.py

Quelle: daten/angkor_wat_daten_v5.json. Alle Annahmen, die nicht aus der Datei stammen,
sind mit ANNAHME markiert und in daten/QUELLEN_UND_ANNAHMEN.md aufgelistet.
"""
import bpy, bmesh, math, json, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
DATA = os.path.join(ROOT, "daten", "angkor_wat_daten_v5.json")
OUT = os.path.join(ROOT, "modell")
REND = os.path.join(ROOT, "renderings")
BLEND = os.path.join(OUT, "angkor_wat_stufe_a.blend")
GLB = os.path.join(OUT, "angkor_wat_stufe_a.glb")

J = json.load(open(DATA))["ephesus_3d_master"]   # Schlüssel der Quelldatei
S = {s["id"]: s for s in J["structures"]}
MAT = {m["id"]: m for m in J["pbr_materials"]}
GROUND = 65.0                                    # Geländehöhe; ANNAHME: flach (siehe Quellen-Notiz zum DEM)
WATER = 62.0                                     # water_level_reference_m aus Datei

# ------------------------------------------------------------------ Szene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
COL = {}
for n in ("Gelaende", "Wasser", "Strassen", "Bauwerke", "Vegetation", "Kameras_Licht"):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); COL[n] = c

_mats = {}
def material(key, rgb, rough=0.75, **kw):
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb[:3], 1.0)
    b.inputs["Roughness"].default_value = rough
    for k, v in kw.items(): b.inputs[k].default_value = v
    _mats[key] = m; return m

def mat_of(mid, rough=0.7):
    return material(mid, MAT[mid]["base_color_rgb"], rough)

def make_obj(name, verts, faces, mat, coll):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.update()
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.data.materials.append(mat); return o

def box(name, x0, x1, y0, y1, z0, z1, mat, coll=None):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return make_obj(name, v, f, mat, coll or COL["Bauwerke"])

def bounds(cx, cy, L, W, az):
    """Achsenparallele Grenzen. L liegt auf der Achse az, W quer dazu."""
    if round(az) % 180 == 0: hx, hy = W / 2, L / 2
    else: hx, hy = L / 2, W / 2
    return cx - hx, cx + hx, cy - hy, cy + hy

def ring(name, b, t, z0, z1, mat, coll=None):
    """Rechteckiger Ring (Wandung) mit Dicke t innerhalb der Grenzen b."""
    x0, x1, y0, y1 = b
    box(name + "_N", x0, x1, y1 - t, y1, z0, z1, mat, coll)
    box(name + "_S", x0, x1, y0, y0 + t, z0, z1, mat, coll)
    box(name + "_W", x0, x0 + t, y0 + t, y1 - t, z0, z1, mat, coll)
    box(name + "_E", x1 - t, x1, y0 + t, y1 - t, z0, z1, mat, coll)

def sweep(name, path, profile, mat, coll):
    """Profil (Seitenversatz, Höhenversatz) entlang eines Pfades extrudieren."""
    path = np.array(path); n = len(path); m = len(profile); v = []
    for k in range(n):
        t = path[min(k + 1, n - 1), :2] - path[max(k - 1, 0), :2]
        t = t / (np.hypot(*t) + 1e-9); nl = np.array([-t[1], t[0]])
        for off, dz in profile: v.append((path[k, 0] + nl[0] * off, path[k, 1] + nl[1] * off, path[k, 2] + dz))
    f = []
    for k in range(n - 1):
        for q in range(m):
            a = k * m + q; b = k * m + (q + 1) % m; f.append((a, b, b + m, a + m))
    f.append(tuple(range(m - 1, -1, -1))); f.append(tuple(range((n - 1) * m, n * m)))
    return make_obj(name, v, f, mat, coll)

# ------------------------------------------------------------------ Gelände und Wasser
# Gelände flach auf GROUND. Der Wassergraben ist ein Ausschnitt: Außenkante = AW_04,
# Innenkante = Außenkante minus Grabenbreite (ANNAHME 195 m, Datei: ca. 190–200 m).
MOAT_W = 195.0
aw04 = S["AW_04"]
mx0, mx1, my0, my1 = bounds(aw04["local_x_m"], aw04["local_y_m"], aw04["length_m"], aw04["width_m"], aw04["azimuth_deg"])
ix0, ix1, iy0, iy1 = mx0 + MOAT_W, mx1 - MOAT_W, my0 + MOAT_W, my1 - MOAT_W
B = 3000.0
flora = mat_of("MAT_TROPICAL_JUNGLE_FLORA", 0.9)
court = mat_of("MAT_SANDSTONE_ANGKOR_GREY", 0.85)
# Umland: vier Bänder außerhalb des Grabens
box("Umland_N", -B, B, my1, B, 60, GROUND, flora, COL["Gelaende"])
box("Umland_S", -B, B, -B, my0, 60, GROUND, flora, COL["Gelaende"])
box("Umland_W", -B, mx0, my0, my1, 60, GROUND, flora, COL["Gelaende"])
box("Umland_E", mx1, B, my0, my1, 60, GROUND, flora, COL["Gelaende"])
# Innenfläche: Tempelhof innerhalb der Grabeninnenkante
box("Tempelhof", ix0, ix1, iy0, iy1, 60, GROUND, court, COL["Gelaende"])
# Grabensohle und Wasserspiegel (Wasser liegt über der Sohle, Wände entstehen aus den Bändern)
box("Grabensohle", mx0, mx1, my0, my1, 60, 61.5, flora, COL["Gelaende"])
box("Wasser_Graben", mx0, mx1, my0, my1, 61.5, WATER, material("Wasser", MAT["MAT_ANGKOR_MOAT_WATER"]["base_color_rgb"], 0.14, IOR=1.333), COL["Wasser"])

# ------------------------------------------------------------------ Umfassungsmauer (AW_06)
s = S["AW_06"]
# ANNAHME: Ausrichtung az 90, damit die Länge 1.025 m auf der Ost-West-Achse liegt (Datei: az 0).
b6 = bounds(s["local_x_m"], s["local_y_m"], s["length_m"], s["width_m"], 90)
ring("Umfassung", b6, 6.0, GROUND, GROUND + s["height_m"], mat_of("MAT_LATERITE_KHMER", 0.85), COL["Bauwerke"])

# ------------------------------------------------------------------ Äußere Galerie (AW_02) mit Ecktürmen
s = S["AW_02"]
b2 = bounds(s["local_x_m"], s["local_y_m"], s["length_m"], s["width_m"], s["azimuth_deg"])
# Plan EFEO 1929 (gemessen): Galerie 19 m nach Osten gegenueber der Datei (wie Stufe D).
SANCT_X = S["AW_01"]["local_x_m"]
GAL_DX = (SANCT_X + 94.0) - b2[1]
# Plan EFEO 1969 (Nafilyan; Abb. 29 bei Svamivastu & Maleesee 2025): Tempelachse 96,0 m von der Nordkante,
# 91,0 m von der Suedkante der Galerie, also 2,5 m suedlich der Galeriemitte.
SANCT_Y = S["AW_01"]["local_y_m"]
GAL_DY = (SANCT_Y + 96.0) - b2[3]
b2 = (b2[0] + GAL_DX, b2[1] + GAL_DX, b2[2] + GAL_DY, b2[3] + GAL_DY)
gm = mat_of("MAT_SANDSTONE_ANGKOR_GREY")
ring("Galerie", b2, 18.0, GROUND, GROUND + s["height_m"], gm)
# ANNAHME: vier Ecktürme, 14 m breit, 6 m über Galeriehöhe
for i, (px, py) in enumerate([(b2[0], b2[2]), (b2[1], b2[2]), (b2[0], b2[3]), (b2[1], b2[3])]):
    box(f"Galerie_Eckturm{i}", px - 7, px + 7, py - 7, py + 7, GROUND, GROUND + s["height_m"] + 6, gm)

# ------------------------------------------------------------------ Zentralheiligtum (AW_01)
s = S["AW_01"]; cx, cy, e = s["local_x_m"], s["local_y_m"], s["elevation_m"]
tm = mat_of("MAT_SANDSTONE_ANGKOR_GREY")
terr = s["upper_terrace_m"] if "upper_terrace_m" in s else [60, 60]
# Oberterrasse: Datei nennt 60 x 60 m, Höhe der Terrasse über Gelände ANNAHME 13 m
box("Oberterrasse", cx - terr[0] / 2, cx + terr[0] / 2, cy - terr[1] / 2, cy + terr[1] / 2, GROUND, e, tm)
# Zentralturm als drei gestufte Geschosse. Gesamthöhe laut Datei: height_m 65 über e.
# Warnung: e + height_m = 143 m, der Datei-Gipfel liegt bei 130 m (siehe Quellen-Notiz).
H = s["height_m"]
box("Prasat_Mitte_1", cx - 12, cx + 12, cy - 12, cy + 12, e, e + 0.45 * H, tm)
box("Prasat_Mitte_2", cx - 8, cx + 8, cy - 8, cy + 8, e + 0.45 * H, e + 0.75 * H, tm)
box("Prasat_Mitte_3", cx - 5, cx + 5, cy - 5, cy + 5, e + 0.75 * H, e + H, tm)
# Vier Ecktürme. ANNAHME: je 10 m breit, 40 m hoch über Oberterrasse, auf ±24 m versetzt.
for i, (dx, dy) in enumerate([(-24, -24), (24, -24), (-24, 24), (24, 24)]):
    box(f"Prasat_Ecke{i}", cx + dx - 5, cx + dx + 5, cy + dy - 5, cy + dy + 5, e, e + 40, tm)

# ------------------------------------------------------------------ Westlicher Gopura (AW_03)
s = S["AW_03"]
# Datei: azimuth 270 (Front nach Westen). Lange Seite (230 m) liegt quer zur Achse, also N-S (az 0).
b3 = bounds(s["local_x_m"], s["local_y_m"], s["length_m"], s["width_m"], 0)
gate = 6.0   # Durchgang: 12 m Mittelöffnung (ANNAHME) zur Achse
gpm = mat_of("MAT_LATERITE_KHMER", 0.85)
gx0, gx1, gy0, gy1 = b3
box("Gopura_W_Nord", gx0, gx1, gate, gy1, GROUND, GROUND + s["height_m"], gpm)
box("Gopura_W_Sued", gx0, gx1, gy0, -gate, GROUND, GROUND + s["height_m"], gpm)
box("Gopura_W_Sturz", gx0, gx1, -gate, gate, GROUND + s["height_m"] - 4, GROUND + s["height_m"], gpm)  # ANNAHME Sturz
for i, yy in enumerate([gy0 + 15, 0.0, gy1 - 15]):
    # ANNAHME: drei Türme (Datei) über dem Gopura, je 8 m, 8 m hoch
    box(f"Gopura_W_Turm{i}", -11, 11, yy - 4, yy + 4, GROUND + s["height_m"], GROUND + s["height_m"] + 8, gpm)

# ------------------------------------------------------------------ Östlicher Gopura (AW_07)
s = S["AW_07"]
# ANNAHME: vereinfacht als Volumen mit Ausrichtung N-S (lange Seite 90 m).
b7 = bounds(s["local_x_m"], s["local_y_m"], s["length_m"], s["width_m"], 0)
box("Gopura_O", *b7, GROUND, GROUND + s["height_m"], gpm)

# ------------------------------------------------------------------ Bibliotheken und Hofterrassen (AW_05)
s = S["AW_05"]
b5 = bounds(s["local_x_m"], s["local_y_m"], s["length_m"], s["width_m"], s["azimuth_deg"])
box("Hofterrasse", b5[0], b5[1], b5[2], b5[3], GROUND, GROUND + 1.0, gm)
# ANNAHME: zwei symmetrische Pavillons zu beiden Seiten der Achse, je 20 x 14 m, Höhe laut Datei.
for i, yy in enumerate([b5[2] + 14, b5[3] - 14]):
    box(f"Bibliothek{i}", s["local_x_m"] - 10, s["local_x_m"] + 10, yy - 7, yy + 7,
        GROUND + 1.0, GROUND + 1.0 + s["height_m"], gm)

# ------------------------------------------------------------------ Dammwege (Straßenachsen)
rm = mat_of("MAT_SANDSTONE_ANGKOR_GREY", 0.8)
for r in J["road_axes"]:
    pts = [(p["x"], p["y"], p["z"]) for p in r["waypoints_local"]]
    if r["id"] == "ROAD_WEST_CAUSEWAY_AW":
        # ANNAHME: Damm reicht bis zur äußeren Grabenkante (Datei startet innerhalb des Grabens).
        pts = [(mx0, 0.0, GROUND)] + pts
    hw = r["width_m"] / 2
    # Damm: Profil bis in die Grabensohle, damit er über dem Wasser sitzt.
    sweep(r["id"], pts, [(-hw, -5.0), (hw, -5.0), (hw, 0.3), (-hw, 0.3)], rm, COL["Strassen"])

# ------------------------------------------------------------------ Vegetation (Kulisse außerhalb des Grabens)
rng = np.random.default_rng(7)
tree_m = bpy.data.meshes.new("Baum_Kugel")
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=4.0)
bm.to_mesh(tree_m); bm.free()
tree_m.materials.append(material("Baum", (0.16, 0.30, 0.10), 0.9))
placed = 0
for _ in range(4000):
    if placed >= 320: break
    x = rng.uniform(-B * 0.6, B * 0.6); y = rng.uniform(-B * 0.6, B * 0.6)
    if mx0 - 40 < x < mx1 + 40 and my0 - 40 < y < my1 + 40: continue   # nicht auf dem Graben
    o = bpy.data.objects.new(f"Baum_{placed}", tree_m)
    o.location = (x, y, GROUND + 2.5); sc_ = rng.uniform(0.8, 1.6); o.scale = (sc_, sc_, sc_ * 1.4)
    COL["Vegetation"].objects.link(o); placed += 1

# ------------------------------------------------------------------ Licht, Welt, Kameras
sun = bpy.data.lights.new("Sonne", "SUN"); sun.energy = 4.0; sun.angle = math.radians(0.8)
sun.color = (1.0, 0.93, 0.85)   # ANNAHME: ca. 5300 K, vorgegeben als Vormittagslicht
so = bpy.data.objects.new("Sonne", sun); COL["Kameras_Licht"].objects.link(so)
el, az = math.radians(48.0), math.radians(115.0)     # LIGHT_AW_MORNING_LIGHT aus Datei
d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
so.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()

w = bpy.data.worlds.new("Welt"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.52, 0.68, 0.92, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.8

cams = [(c["id"], c["location_local"], c["target_local"], c["lens_mm"]) for c in J["camera_presets"]]
for cid, loc, tgt, lens in cams:
    cd = bpy.data.cameras.new(cid); cd.lens = lens; cd.clip_end = 8000
    co = bpy.data.objects.new(cid, cd); co.location = loc; COL["Kameras_Licht"].objects.link(co)
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.camera = bpy.data.objects[cams[2][0]]
sc.view_settings.view_transform = "AgX"

# ------------------------------------------------------------------ Speichern und Export
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
try:
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", export_apply=False, export_yup=True)
except Exception as ex:
    print("GLTF-Fehler:", ex)
print("OK: Objekte", len(bpy.data.objects), "Bäume", placed)
