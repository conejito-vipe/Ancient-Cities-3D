"""Angkor Wat, Stufe D (Innenräume, mit Details und Materialien aus Stufe C): wie Stufe A, dazu Säulen, Dachring, Treppen 70°, Gesimse, Lotusknospen, Dvarapalas, Naga-Balustraden.

Aufruf (Repo-Wurzel oder beliebig):
    blender -b --factory-startup --python asien/angkor-wat/skripte/build_stufe_d.py
oder ohne Blender-Binary (bpy als Modul):
    python3 asien/angkor-wat/skripte/build_stufe_d.py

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
BLEND = os.path.join(OUT, "angkor_wat_stufe_d.blend")
GLB = os.path.join(OUT, "angkor_wat_stufe_d.glb")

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

TEXSET = {  # Material-ID -> (Textur-Set aus modell/tex, Kachel in m)
    "MAT_SANDSTONE_ANGKOR_GREY": ("sandstein", 2.0),
    "MAT_LATERITE_KHMER": ("laterit", 3.0),
    "MAT_PLASTER_STUCCO_KHMER": ("stuck", 2.0),
    "MAT_TROPICAL_JUNGLE_FLORA": ("flora", 6.0),
}
TEX = os.path.join(ROOT, "modell", "tex")

def pbr(key, set_name, tile, normal_strength=1.0):
    """Principled-Material mit Farb-, Rauheits- und Normal-Textur (ambientCG, CC0; Farbe auf Datei-Wert getönt)."""
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nodes = nt.nodes; links = nt.links
    bsdf = nodes["Principled BSDF"]
    def img(suffix, colorspace):
        im = bpy.data.images.load(os.path.join(TEX, f"{set_name}_{suffix}.jpg"), check_existing=True)
        im.colorspace_settings.name = colorspace; return im
    tc = nodes.new("ShaderNodeTexImage"); tc.image = img("color", "sRGB")
    tr = nodes.new("ShaderNodeTexImage"); tr.image = img("rough", "Non-Color")
    tn = nodes.new("ShaderNodeTexImage"); tn.image = img("normal", "Non-Color")
    nm = nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_strength
    uv = nodes.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"
    links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(tn.outputs["Color"], nm.inputs["Color"]); links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    m["tile"] = float(tile)
    _mats[key] = m; return m

def mat_of(mid, rough=None):
    if mid in TEXSET:
        s_, tile = TEXSET[mid]; return pbr(mid, s_, tile)
    return material(mid, MAT[mid]["base_color_rgb"], MAT[mid]["roughness"])

def box_uv(me, mat):
    """Box-Projektion je Fläche: Koordinaten in Metern, geteilt durch die Kachelgröße des Materials."""
    tile = float(mat.get("tile", 4.0)) if mat else 4.0
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        keep = [i for i in range(3) if i != ax]
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (co[keep[0]] / tile, co[keep[1]] / tile)

def make_obj(name, verts, faces, mat, coll):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.update()
    box_uv(me, mat)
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

# ------------------------------------------------------------------ Innenräume (Stufe D)
# ANNAHME: Die Datei enthält keine Innenmaße. Grundrisse, Wandstärken und Öffnungen sind frei gewählt
# und in daten/QUELLEN_UND_ANNAHMEN.md dokumentiert.

def wall_gap(name, b, t, z0, z1, mat, gap=4.0):
    """Rechteckiger Wandring mit Durchgang (gap) in der Mitte jeder Seite."""
    x0, x1, y0, y1 = b; h = gap / 2; cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    for tag, (ya, yb) in (("N", (y1 - t, y1)), ("S", (y0, y0 + t))):
        box(f"{name}_{tag}a", x0, cx - h, ya, yb, z0, z1, mat)
        box(f"{name}_{tag}b", cx + h, x1, ya, yb, z0, z1, mat)
    for tag, (xa, xb) in (("W", (x0, x0 + t)), ("E", (x1 - t, x1))):
        box(f"{name}_{tag}a", xa, xb, y0 + t, cy - h, z0, z1, mat)
        box(f"{name}_{tag}b", xa, xb, cy + h, y1 - t, z0, z1, mat)

def cella(name, cx, cy, half, z0, z1, t, door_h, mat):
    """Hohler Kammerkörper mit Tür an der Westseite (2,5 m breit) und Decke (Dach_-Gruppe)."""
    x0, x1, y0, y1 = cx - half, cx + half, cy - half, cy + half
    box(f"{name}_O", x0, x1, y1 - t, y1, z0, z1, mat)            # Nordwand
    box(f"{name}_S", x0, x1, y0, y0 + t, z0, z1, mat)            # Südwand
    box(f"{name}_E", x1 - t, x1, y0 + t, y1 - t, z0, z1, mat)    # Ostwand
    box(f"{name}_Wn", x0, x0 + t, y0 + t, cy - 1.25, z0, z1, mat)  # Westwand Nord
    box(f"{name}_Ws", x0, x0 + t, cy + 1.25, y1 - t, z0, z1, mat)  # Westwand Süd
    box(f"{name}_Sturz", x0, x0 + t, cy - 1.25, cy + 1.25, z0 + door_h, z1, mat)  # Türsturz
    box(f"Decke_{name}", x0, x1, y0, y1, z1 - 1.5, z1 + 0.01, mat)

# ------------------------------------------------------------------ Gelände und Wasser
# Gelände flach auf GROUND. Der Wassergraben ist ein Ausschnitt: Außenkante = AW_04,
# Innenkante = Außenkante minus Grabenbreite (ANNAHME 195 m, Datei: ca. 190–200 m).
MOAT_W = 195.0
aw04 = S["AW_04"]
mx0, mx1, my0, my1 = bounds(aw04["local_x_m"], aw04["local_y_m"], aw04["length_m"], aw04["width_m"], aw04["azimuth_deg"])
ix0, ix1, iy0, iy1 = mx0 + MOAT_W, mx1 - MOAT_W, my0 + MOAT_W, my1 - MOAT_W
B = 3000.0
flora = mat_of("MAT_TROPICAL_JUNGLE_FLORA")
court = pbr("HOF_BODEN", "boden", 8.0)
# Umland: vier Bänder außerhalb des Grabens
box("Umland_N", -B, B, my1, B, 60, GROUND, flora, COL["Gelaende"])
box("Umland_S", -B, B, -B, my0, 60, GROUND, flora, COL["Gelaende"])
box("Umland_W", -B, mx0, my0, my1, 60, GROUND, flora, COL["Gelaende"])
box("Umland_E", mx1, B, my0, my1, 60, GROUND, flora, COL["Gelaende"])
# Innenfläche: Tempelhof innerhalb der Grabeninnenkante
box("Tempelhof", ix0, ix1, iy0, iy1, 60, GROUND, court, COL["Gelaende"])
# Grabensohle und Wasserspiegel (Wasser liegt über der Sohle, Wände entstehen aus den Bändern)
box("Grabensohle", mx0, mx1, my0, my1, 60, 61.5, court, COL["Gelaende"])
box("Wasser_Graben", mx0, mx1, my0, my1, 61.5, WATER, material("Wasser", MAT["MAT_ANGKOR_MOAT_WATER"]["base_color_rgb"], 0.14, IOR=1.333), COL["Wasser"])

# ------------------------------------------------------------------ Umfassungsmauer (AW_06)
s = S["AW_06"]
# ANNAHME: Ausrichtung az 90, damit die Länge 1.025 m auf der Ost-West-Achse liegt (Datei: az 0).
b6 = bounds(s["local_x_m"], s["local_y_m"], s["length_m"], s["width_m"], 90)
ring("Umfassung", b6, 6.0, GROUND, GROUND + s["height_m"], mat_of("MAT_LATERITE_KHMER"), COL["Bauwerke"])

# ------------------------------------------------------------------ Äußere Galerie (AW_02) mit Ecktürmen
s = S["AW_02"]
b2 = bounds(s["local_x_m"], s["local_y_m"], s["length_m"], s["width_m"], s["azimuth_deg"])
# Plan EFEO 1929 (gemessen): Mitte des Heiligtums 94 m von der Galerie-Ostkante, 121 m von der Westkante.
# Die Datei setzt die Galerie so, dass es 75 m sind. Stufe D verschiebt die Galerie deshalb nach Osten.
SANCT_X = S["AW_01"]["local_x_m"]
GAL_DX = (SANCT_X + 94.0) - b2[1]
# Plan EFEO 1969 (Nafilyan; Abb. 29 bei Svamivastu & Maleesee 2025): Tempelachse 96,0 m von der Nordkante,
# 91,0 m von der Suedkante der Galerie, also 2,5 m suedlich der Galeriemitte.
SANCT_Y = S["AW_01"]["local_y_m"]
GAL_DY = (SANCT_Y + 96.0) - b2[3]
b2 = (b2[0] + GAL_DX, b2[1] + GAL_DX, b2[2] + GAL_DY, b2[3] + GAL_DY)
gm = mat_of("MAT_SANDSTONE_ANGKOR_GREY")
# Galerie: hohl, siehe Innenräume (Stufe D)
# ANNAHME: vier Ecktürme, 14 m breit, 6 m über Galeriehöhe
# Ecken: kreuzförmige Eckpavillons an allen vier Ecken (Plan EFEO 1929, siehe unten); keine Ecktürme mehr.

# ------------------------------------------------------------------ Zentralheiligtum (AW_01)
s = S["AW_01"]; cx, cy, e = s["local_x_m"], s["local_y_m"], s["elevation_m"]
tm = mat_of("MAT_SANDSTONE_ANGKOR_GREY")
terr = s["upper_terrace_m"] if "upper_terrace_m" in s else [60, 60]
# Oberterrasse: Datei nennt 60 x 60 m, Höhe der Terrasse über Gelände ANNAHME 13 m
box("Oberterrasse", cx - terr[0] / 2, cx + terr[0] / 2, cy - terr[1] / 2, cy + terr[1] / 2, GROUND, e, tm)
# Zentralturm als drei gestufte Geschosse. Gesamthöhe laut Datei: height_m 65 über e.
# Warnung: e + height_m = 143 m, der Datei-Gipfel liegt bei 130 m (siehe Quellen-Notiz).
H = s["height_m"]
# Hauptgeschoss: hohle Zelle, siehe Innenräume (Stufe D)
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
    gtx = (b3[0] + b3[1]) / 2   # Mitte des Westgopura (Fehler früherer Stufen: absolute Koordinaten)
    box(f"Gopura_W_Turm{i}", gtx - 11, gtx + 11, yy - 4, yy + 4, GROUND + s["height_m"], GROUND + s["height_m"] + 8, gpm)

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

# ------------------------------------------------------------------ Details Stufe D (Innenräume, mit Details und Materialien aus Stufe C)
# Roughness und Farben kommen aus den PBR-Daten der Datei (mat_of nutzt sie).
# Wiederholte Teile (Säulen, Balustraden, Figuren) sind verlinkte Objekte, je ein Mesh.

def linked_mesh(name, kind, mat, size=(1, 1, 1)):
    bm = bmesh.new()
    if kind == "cube": bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    elif kind == "sphere": bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.5)
    elif kind == "cone": bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.5, radius2=0.0, depth=1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    if kind != "cube": box_uv(me, mat)
    return me

def inst(name, me, loc, scale, coll=None, rot=0.0):
    o = bpy.data.objects.new(name, me); o.location = loc; o.scale = scale; o.rotation_euler[2] = rot
    (coll or COL["Bauwerke"]).objects.link(o); return o

# Galerie nach Glaize 1944: glatte Innenwand mit Reliefs, Gang 2,45 m, außen eine Säulenreihe,
# davor ein Seitenschiff mit Halbgewölbe auf Säulen. Abstände d von der Außenkante b2 nach innen:
# Seitenschiff-Säulen d=0,6; Hauptsäulen d=3,1; Gang d=3,55..6,0 (2,45 m); Reliefwand d=6,0..9,0.
# Tiefe nach Plan EFEO 1969 (Abb. 29 bei Svamivastu & Maleesee 2025, Maßstab aus 187 x 215 m = 0,1014 m/px):
# äußere Säulenreihe 2,0 m, Hauptsäulen 3,2 m, Reliefwand 6,6–7,1 m, Wandrückseite 7,1–8,7 m (Mittel 7,9 m).
# Der Plan EFEO 1929 ergab 8,4–9,7 m. Gang 2,45 m nach Glaize (Plan: rund 2,8 m, im Rahmen der Unschärfe).
# ANNAHME: Wandrückseite 8,0 m, Säulen 0,9 m und alle 3 m,
# Höhen (Seitenschiff 4 m, Gang 9 m). Die Datei nennt 14 m Galeriehöhe; das Modell bleibt darunter (siehe Quellen-Notiz).
GAL = dict(aisle=2.0, pillar=3.1, nave0=3.55, nave1=6.0, wall1=8.0, h_aisle=4.0, h_nave=9.0)
def gal_range(side):
    """Längsbereich je Seite: an allen Ecken 18,5 m frei (Eckpavillons)."""
    if side in ("N", "S"): return b2[0] + 18.5, b2[1] - 18.5
    return b2[2] + 18.5, b2[3] - 18.5
def gal_axis(side):
    """Achse der Galerie-Gopuras: alle auf den Achsen des Heiligtums (Pläne EFEO 1929 und 1969)."""
    return SANCT_X if side in ("N", "S") else SANCT_Y
GOP = 6.0   # halbe Breite der Gopura-Vorsprünge (Plan EFEO 1929: rund 12 m); hier enden die Reliefs
def gal_box(name, side, a0, a1, d0, d1, z0, z1, mat):
    """Box entlang einer Galerieseite: a längs, d von der Außenkante nach innen."""
    if side == "N": box(name, a0, a1, b2[3] - d1, b2[3] - d0, z0, z1, mat)
    elif side == "S": box(name, a0, a1, b2[2] + d0, b2[2] + d1, z0, z1, mat)
    elif side == "E": box(name, b2[1] - d1, b2[1] - d0, a0, a1, z0, z1, mat)
    else: box(name, b2[0] + d0, b2[0] + d1, a0, a1, z0, z1, mat)
col_m = linked_mesh("Galerie_Saeule", "cube", gm)
def gal_pt(side, a, d):
    return {"N": (a, b2[3] - d), "S": (a, b2[2] + d), "E": (b2[1] - d, a), "W": (b2[0] + d, a)}[side]
for side in ("N", "S", "E", "W"):
    lo, hi = gal_range(side); ax = gal_axis(side)
    for a in np.arange(lo + 1.5, hi - 0.5, 3.0):
        x, y = gal_pt(side, a, GAL["pillar"]); inst(f"Gal_S_{side}", col_m, (x, y, GROUND + GAL["h_nave"] / 2 - 1.5), (0.9, 0.9, GAL["h_nave"] - 3))
        x, y = gal_pt(side, a, GAL["aisle"]); inst(f"Gal_SS_{side}", col_m, (x, y, GROUND + GAL["h_aisle"] / 2), (0.7, 0.7, GAL["h_aisle"]))
    # Reliefwand mit Durchgang 4 m an der Achse (Gopura)
    gal_box(f"Galerie_Wand_{side}a", side, lo, ax - 2, GAL["nave1"], GAL["wall1"], GROUND, GROUND + GAL["h_nave"], gm)
    gal_box(f"Galerie_Wand_{side}b", side, ax + 2, hi, GAL["nave1"], GAL["wall1"], GROUND, GROUND + GAL["h_nave"], gm)
    # Architrav über den Hauptsäulen, Gangdach, Seitenschiffdach (Dach_ = ausblendbar)
    gal_box(f"Galerie_Architrav_{side}", side, lo, hi, GAL["pillar"] - 0.45, GAL["nave0"], GROUND + GAL["h_nave"] - 3, GROUND + GAL["h_nave"], gm)
    gal_box(f"Dach_Galerie_{side}", side, lo, hi, GAL["pillar"] - 0.45, GAL["wall1"], GROUND + GAL["h_nave"], GROUND + GAL["h_nave"] + 0.8, gm)
    gal_box(f"Dach_Seitenschiff_{side}", side, lo, hi, 0.15, GAL["pillar"] - 0.45, GROUND + GAL["h_aisle"], GROUND + GAL["h_aisle"] + 0.6, gm)

# Zentralheiligtum: Treppen 70° an allen vier Seiten, Gesimse, Lotusknospen
RISE = 0.45                                   # ANNAHME: Stufenhöhe
RUN = RISE / math.tan(math.radians(70.0))     # Datei: stair_steepness_deg 70
SW = 6.0                                      # ANNAHME: Treppenbreite
n_steps = int(round((e - GROUND) / RISE))
half_terr = terr[0] / 2
for k in range(n_steps):
    d_in = half_terr + RUN * (n_steps - 1 - k)
    d_out = half_terr + RUN * (n_steps - k)
    zt = GROUND + (k + 1) * RISE
    box(f"Treppe_N_{k}", cx - SW / 2, cx + SW / 2, cy + d_in, cy + d_out, GROUND, zt, tm)
    box(f"Treppe_S_{k}", cx - SW / 2, cx + SW / 2, cy - d_out, cy - d_in, GROUND, zt, tm)
    box(f"Treppe_E_{k}", cx + d_in, cx + d_out, cy - SW / 2, cy + SW / 2, GROUND, zt, tm)
    box(f"Treppe_W_{k}", cx - d_out, cx - d_in, cy - SW / 2, cy + SW / 2, GROUND, zt, tm)
# Gesimse an den Geschossoberkanten des Hauptturms
for hh, half in ((0.45 * H, 12), (0.75 * H, 8)):
    box(f"Gesims_{hh:.0f}", cx - half - 1.2, cx + half + 1.2, cy - half - 1.2, cy + half + 1.2, e + hh - 0.6, e + hh + 0.4, tm)
lotus_m = linked_mesh("Lotusknospe", "cone", tm)
inst("Lotus_Mitte", lotus_m, (cx, cy, e + H + 2.5), (3.6, 3.6, 5.0))
for i, (dx, dy) in enumerate([(-24, -24), (24, -24), (-24, 24), (24, 24)]):
    inst(f"Lotus_Ecke{i}", lotus_m, (cx + dx, cy + dy, e + 40 + 2.0), (2.6, 2.6, 4.0))

# Dvarapalas (Wächterfiguren) an den Enden der Westpassage. ANNAHME: Maße aus der Datei (1,2 bis 2,5 m).
fig_body = linked_mesh("Dvarapala_Koerper", "cube", mat_of("MAT_SANDSTONE_ANGKOR_GREY"))
fig_head = linked_mesh("Dvarapala_Kopf", "sphere", mat_of("MAT_SANDSTONE_ANGKOR_GREY"))
for i, (fx, fy) in enumerate([(b3[1] + 3, gate + 2), (b3[1] + 3, -gate - 2), (b3[0] - 3, gate + 2), (b3[0] - 3, -gate - 2)]):
    inst(f"Dvarapala_{i}", fig_body, (fx, fy, GROUND + 1.0), (0.7, 0.7, 2.0))
    inst(f"Dvarapala_Kopf_{i}", fig_head, (fx, fy, GROUND + 2.35), (0.7, 0.7, 0.7))

# Naga-Balustraden entlang des Westdamms (2,5 m Länge, 1,1 m Höhe, alle 3 m). ANNAHME: Lage ±6,2 m zur Achse.
nag_m = linked_mesh("Naga_Balustrade", "cube", mat_of("MAT_SANDSTONE_ANGKOR_GREY"))
for x in np.arange(mx0 + 8, b3[0] - 6, 3.0):
    inst("Naga_N", nag_m, (x, 6.2, GROUND + 0.3 + 0.55), (2.5, 0.4, 1.1))
    inst("Naga_S", nag_m, (x, -6.2, GROUND + 0.3 + 0.55), (2.5, 0.4, 1.1))

# ------------------------------------------------------------------ Details Stufe C (Reliefs, Nischen, Abdeckungen)
# Reliefs nach Glaize 1944: 2 m hoch auf der Rückwand der Galerie (Gangseite der Reliefwand).
# ANNAHME: Unterkante 1,0 m über dem Boden, Platten 0,15 m stark, je 4,5 m lang (fortlaufend).
# Foto-Textur (CC BY 2.0, siehe daten/relief_foto/); Motive je Wandhälfte nach Roveda 1999, Abschnitt 4.2.
relief_m = pbr("RELIEF_FOTO", "relieffoto", 2.0, normal_strength=1.0)
MOTIV = {
    ("W", "S"): "Kurukshetra", ("W", "N"): "Lanka",
    ("S", "W"): "Prozession", ("S", "E"): "Himmel_Hoelle",
    ("E", "S"): "Milchozean", ("E", "N"): "Vishnu_Asura",
    ("N", "E"): "Bana", ("N", "W"): "Deva_Asura",
}
# Szenenfotos je Motiv (daten/relief_foto/LIZENZEN.md); ohne eigenes Foto: allgemeines Relieffoto.
MOTIV_TEX = {"Kurukshetra": "kurukshetra", "Lanka": "lanka", "Prozession": "prozession", "Himmel_Hoelle": "himmel_hoelle",
             "Milchozean": "milchozean", "Vishnu_Asura": "vishnu_asura", "Deva_Asura": "deva_asura", "Bana": "bana"}
def relief_mat(motiv):
    k = MOTIV_TEX.get(motiv)
    return pbr(f"RELIEF_{k.upper()}", f"relief_{k}", 2.0, normal_strength=1.0) if k else relief_m
RZ0, RZ1 = GROUND + 1.0, GROUND + 3.0
for side in ("N", "S", "E", "W"):
    lo, hi = gal_range(side); ax = gal_axis(side); t = 0
    for seg0, seg1 in ((lo, ax - GOP), (ax + GOP, hi)):
        for a in np.arange(seg0, seg1 - 0.01, 4.5):
            a1 = min(a + 4.5, seg1)
            half = ("E" if a >= ax else "W") if side in ("N", "S") else ("N" if a >= ax else "S")
            motiv = MOTIV[(side, half)]
            gal_box(f"Relief_{side}_{half}_{motiv}_{t}", side, a, a1, GAL["nave1"] - 0.15, GAL["nave1"], RZ0, RZ1, relief_mat(motiv))
            t += 1

# ------------------------------------------------------------------ Eckpavillons West (Glaize 1944)
# Glaize: kreuzförmiger Grundriss mit vier Armen, sich kreuzenden Schiffen, Türen an den Armenden; Reliefs über
# den vier Türen und an den Wänden der Arme. Lage der 12 Platten je Pavillon nach Glaize (Nummern G01–G12).
# Plan EFEO 1929 (gemessen, ±0,7 m): Arme rund 10 m breit, ragen rund 8,4 m über die Galerie-Außenkante hinaus;
# Pavillons an allen vier Ecken (Reliefs nur an den beiden westlichen, Glaize).
# ANNAHME: Mitte auf der Gangachse (d = 4,78 m), Arme 13,2 m ab Mitte, Wände 1 m, Türen 2,5 x 3,5 m,
# Wandhöhe 8 m, Turm 6 x 6 m bis 16 m. Platten an Seitenwänden 4 m lang, über Türen 5 m.
# Zwei NW-Platten sind im Text doppelt belegt (G09 und G12); ihre Lage ist hier angenommen (siehe Quellen-Notiz).
PAV = {
    "SW": [("G01", "Rama_Marica", "N", None), ("G02", "Krishna_Govardhana", "N", "E"), ("G03", "Milchozean", "N", "W"),
           ("G04", "Ravana_Chamaeleon", "W", "N"), ("G05", "Krishna_Knabe_Moerser", "W", None), ("G06", "Ravana_Kailasa", "W", "S"),
           ("G07", "Shiva_Kama", "S", "W"), ("G08", "Pralamba_Feuer", "S", None), ("G09", "Tod_Valin", "S", "E"),
           ("G10", "Unbestimmt", "E", "S"), ("G11", "Krishna_Opfer_Indra", "E", None), ("G12", "Dvaravati_Wasserfest", "E", "N")],
    "NW": [("G01", "Rama_Sugriva", "E", None), ("G02", "Vishnu_Ananta", "E", "N"), ("G03", "Krishna_Manipavarata", "E", "S"),
           ("G04", "Palastgespraech", "N", "E"), ("G05", "Viradha", "N", None), ("G06", "Sita_Feuerprobe", "N", "W"),
           ("G07", "Rama_Pushpaka", "W", "N"), ("G08", "Rama_Vibhishana", "W", None), ("G09", "Sita_Hanuman", "W", "S"),
           ("G10", "Unbestimmt", "S", "E"), ("G11", "Rama_Kabandha", "S", None), ("G12", "Sita_Svayamvara", "S", "W")],
}
DIRV = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}
PW, PL, PT, PH = 5.0, 13.2, 1.0, 8.0          # halbe Armbreite, Armlänge ab Mitte, Wanddicke, Wandhöhe
DOOR = 1.25
def rbox(name, c, u0, u1, v0, v1, z0, z1, mat, arm):
    """Box in Arm-Koordinaten: u entlang des Arms (ab Mitte), v quer (positiv = links der Armrichtung)."""
    dx, dy = DIRV[arm]; lx, ly = -dy, dx
    xs = [c[0] + dx * u + lx * v for u in (u0, u1) for v in (v0, v1)]
    ys = [c[1] + dy * u + ly * v for u in (u0, u1) for v in (v0, v1)]
    box(name, min(xs), max(xs), min(ys), max(ys), z0, z1, mat)
def side_v(arm, wall):
    """Querlage v der Innenfläche einer Seitenwand (wall = Himmelsrichtung der Wand)."""
    dx, dy = DIRV[arm]; lx, ly = -dy, dx; wx, wy = DIRV[wall]
    return (PW - PT) if (lx * wx + ly * wy) > 0 else -(PW - PT)
PD = (GAL["nave0"] + GAL["nave1"]) / 2
for pk, (px, py) in {"SW": (b2[0] + PD, b2[2] + PD), "NW": (b2[0] + PD, b2[3] - PD),
                     "SE": (b2[1] - PD, b2[2] + PD), "NE": (b2[1] - PD, b2[3] - PD)}.items():
    c = (px, py)
    for arm in ("N", "S", "E", "W"):
        rbox(f"Eckpavillon_{pk}_{arm}_L", c, PW - PT, PL, PW - PT, PW, GROUND, GROUND + PH, gm, arm)
        rbox(f"Eckpavillon_{pk}_{arm}_R", c, PW - PT, PL, -PW, -(PW - PT), GROUND, GROUND + PH, gm, arm)
        rbox(f"Eckpavillon_{pk}_{arm}_Ea", c, PL - PT, PL, DOOR, PW - PT, GROUND, GROUND + PH, gm, arm)
        rbox(f"Eckpavillon_{pk}_{arm}_Eb", c, PL - PT, PL, -(PW - PT), -DOOR, GROUND, GROUND + PH, gm, arm)
        rbox(f"Eckpavillon_{pk}_{arm}_Sturz", c, PL - PT, PL, -DOOR, DOOR, GROUND + 3.5, GROUND + PH, gm, arm)
        rbox(f"Dach_Eckpavillon_{pk}_{arm}", c, PW - PT, PL, -PW, PW, GROUND + PH, GROUND + PH + 0.8, gm, arm)
    box(f"Dach_Eckpavillon_{pk}_Mitte", px - PW, px + PW, py - PW, py + PW, GROUND + PH, GROUND + PH + 0.8, gm)
    box(f"Eckpavillon_{pk}_Turm", px - 3, px + 3, py - 3, py + 3, GROUND + PH + 0.8, GROUND + 16, gm)
    for nr, motiv, arm, wall in PAV.get(pk, []):
        name = f"Relief_P{pk}_P_{motiv}_{nr}"
        if wall is None:      # über der Tür, Innenseite der Stirnwand
            rbox(name, c, PL - PT - 0.15, PL - PT, -2.5, 2.5, GROUND + 4.0, GROUND + 6.0, relief_m, arm)
        else:                 # Innenseite der Seitenwand, über der Öffnung (ANNAHME: Höhe 4–6 m)
            v = side_v(arm, wall); v0, v1 = (v - 0.15, v) if v > 0 else (v, v + 0.15)
            rbox(name, c, PW + 0.5, PW + 4.5, v0, v1, GROUND + 4.0, GROUND + 6.0, relief_m, arm)

# Nischen mit Devatas an den Geschossen des Hauptturms (Frame 1,6 m breit, Figur 0,6 x 0,6 x 2,0 m).
# ANNAHME: je Geschoss eine Nische pro Seite, Maße aus der Datei (Devata 1,2 bis 2,5 m).
niche_m = pbr("NISCHE_STUCK", "stuck", 2.0)
devata_body = linked_mesh("Devata_Koerper", "cube", niche_m)
devata_head = linked_mesh("Devata_Kopf", "sphere", niche_m)
for tier, (half, z0) in enumerate([(12, e), (8, e + 0.45 * H)]):
    zc = z0 + 4.0
    for side, (dx, dy) in {"N": (0, half + 0.3), "S": (0, -half - 0.3), "E": (half + 0.3, 0), "W": (-half - 0.3, 0)}.items():
        sizes = (1.6, 0.6, 3.0) if dx == 0 else (0.6, 1.6, 3.0)
        box(f"Nische_{tier}_{side}", cx + dx - sizes[0] / 2, cx + dx + sizes[0] / 2,
            cy + dy - sizes[1] / 2, cy + dy + sizes[1] / 2, zc - 1.5, zc + 1.5, niche_m)
        inst(f"Devata_{tier}_{side}", devata_body, (cx + dx * 1.0 + (0.45 if dx else 0), cy + dy * 1.0 + (0.45 if dy else 0), zc - 0.5), (0.6, 0.6, 2.0))
        inst(f"Devata_Kopf_{tier}_{side}", devata_head, (cx + dx * 1.0 + (0.45 if dx else 0), cy + dy * 1.0 + (0.45 if dy else 0), zc + 1.0), (0.4, 0.4, 0.4))

# Sandsteinabdeckung auf der Laterit-Umfassung (0,6 m)
ring("Umfassung_Abdeckung", b6, 6.0, GROUND + S["AW_06"]["height_m"], GROUND + S["AW_06"]["height_m"] + 0.6, mat_of("MAT_SANDSTONE_ANGKOR_GREY"), COL["Bauwerke"])

# ------------------------------------------------------------------ Details Stufe D (Innenräume)
# Galeriegang: siehe Galerie-Querschnitt oben (Glaize 1944, Gang 2,45 m).
# Zentralheiligtum: Glaize nennt für die Kammer der Gottheit höchstens 5 m Breite. Außenmaß bleibt 24 m,
# daher Wände 9,5 m stark (ANNAHME). Tür nach Westen 2,5 x 3,5 m (ANNAHME).
cella("Zelle", cx, cy, 12, e, e + 0.45 * H, 9.5, 3.5, tm)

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
