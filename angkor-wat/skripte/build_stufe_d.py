"""Angkor Wat, Stufe D (Innenräume, mit Details und Materialien aus Stufe C): wie Stufe A, dazu Säulen, Dachring, Treppen 70°, Gesimse, Lotusknospen, Dvarapalas, Naga-Balustraden.

Aufruf (Repo-Wurzel oder beliebig):
    blender -b --factory-startup --python angkor-wat/skripte/build_stufe_d.py
oder ohne Blender-Binary (bpy als Modul):
    python3 angkor-wat/skripte/build_stufe_d.py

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
gm = mat_of("MAT_SANDSTONE_ANGKOR_GREY")
# Galerie: hohl, siehe Innenräume (Stufe D)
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

# Galerie: Säulen-Arkade außen (1,5 m vor der Wand), alle 4,5 m. ANNAHME: Säulenmaß 0,9 m, Höhe 11 m.
col_m = linked_mesh("Galerie_Saeule", "cube", gm)
gb = b2
for x in np.arange(gb[0] + 4, gb[1] - 3, 4.5):
    inst("Gal_S_N", col_m, (x, gb[3] + 1.5, GROUND + 5.5), (0.9, 0.9, 11))
    inst("Gal_S_S", col_m, (x, gb[2] - 1.5, GROUND + 5.5), (0.9, 0.9, 11))
for y in np.arange(gb[2] + 4, gb[3] - 3, 4.5):
    inst("Gal_S_W", col_m, (gb[0] - 1.5, y, GROUND + 5.5), (0.9, 0.9, 11))
    inst("Gal_S_E", col_m, (gb[1] + 1.5, y, GROUND + 5.5), (0.9, 0.9, 11))
# Dachring der Galerie mit Überstand 2 m
ring("Dach_Galerie", (gb[0] - 2, gb[1] + 2, gb[2] - 2, gb[3] + 2), 2.5, GROUND + S["AW_02"]["height_m"], GROUND + S["AW_02"]["height_m"] + 0.8, gm)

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
# Reliefs: Platten an der Außengalerie mit einem Foto eines Reliefs (Stufe D). Das Foto ist eine Textur auf
# Platten, keine Nachbildung der Abfolge der Friese; die Platten sind Annahmen. Platten 0,4 m vor der Wand, 8 m hoch, Lücken bei den Säulen.
relief_m = pbr("RELIEF_FOTO", "relieffoto", 2.5, normal_strength=1.0)   # Foto-Relief, CC BY 2.0 (siehe daten/relief_foto/)
rp = S["AW_02"]["height_m"]
# Motive je Galeriewand-Hälfte nach Roveda 1999, Abschnitt 4.2 (Quelle, siehe daten/QUELLEN_UND_ANNAHMEN.md).
# Die Quelle nennt Himmelsrichtungen; das Modell hat dieselben Richtungen (N = +y, W = -x, Front nach Westen).
# Das Foto wird auf alle Platten gelegt; der Name zeigt, welches Motiv nach der Quelle dorthin gehört.
MOTIV = {
    ("W", "S"): "Kurukshetra", ("W", "N"): "Lanka",
    ("S", "W"): "Prozession", ("S", "E"): "Himmel_Hoelle",
    ("E", "S"): "Milchozean", ("E", "N"): "Vishnu_Asura",
    ("N", "E"): "Bana", ("N", "W"): "Deva_Asura",
}
cx_g = (b2[0] + b2[1]) / 2
cy_g = (b2[2] + b2[3]) / 2
for side, (ax, ay, horiz) in {"N": (0, 1, True), "S": (0, -1, True), "E": (1, 0, False), "W": (-1, 0, False)}.items():
    lo, hi = (b2[0] + 6, b2[1] - 6) if horiz else (b2[2] + 6, b2[3] - 6)
    wall = (b2[3] if side == "N" else b2[2] if side == "S" else b2[1] if side == "E" else b2[0])
    t = 0.0
    for a in np.arange(lo, hi, 4.5):
        seg = (a, min(a + 3.5, hi))
        # Flügel: Hälfte der Wand, die zur Quelle gehört (Mitte = Achse der Galerie)
        half = ("E" if a >= cx_g else "W") if side in ("N", "S") else ("N" if a >= cy_g else "S")
        motiv = MOTIV[(side, half)]
        if horiz:
            y0, y1 = (wall, wall + 0.4) if side == "N" else (wall - 0.4, wall)
            box(f"Relief_{side}_{half}_{motiv}_{t:.0f}", seg[0], seg[1], y0, y1, GROUND + 3, GROUND + 11, relief_m)
        else:
            x0, x1 = (wall, wall + 0.4) if side == "E" else (wall - 0.4, wall)
            box(f"Relief_{side}_{half}_{motiv}_{t:.0f}", x0, x1, seg[0], seg[1], GROUND + 3, GROUND + 11, relief_m)
        t += 1

# ------------------------------------------------------------------ Eckpavillons West (Roveda 1999, Nummern S.01–S.12 und N.01–N.12)
# ANNAHME: 20 x 20 m Grundfläche, Höhe wie Galerie + 6 m, je an die westliche Ecke der Galerie gesetzt.
# Roveda nennt die Platten mit Nummer, nicht die Wand. ANNAHME: je 6 Platten auf der Westseite und 6 auf der Außenseite.
PAV_PANELS = {
    "SW": [("S01", "Milchozean"), ("S02", "Krishna_Govardhana"), ("S03", "Rama_Marica"), ("S04", "Shiva_Pinienwald"),
           ("S05", "Ravana_Kailasa"), ("S06", "Krishna_Knabe_Moerser"), ("S07", "Shiva_Kama"), ("S08", "Tod_Valin"),
           ("S09", "Pralamba_Feuer"), ("S10", "Dvaravati_Wasserfest"), ("S11", "Shiva_Parvati"), ("S12", "Krishna_Opfer_Indra")],
    "NW": [("N01", "Vishnu_Abstieg"), ("N02", "Krishna_Manipavarata"), ("N03", "Rama_Sugriva"), ("N04", "Akrura_Vision"),
           ("N05", "Sita_Feuerprobe"), ("N06", "Viradha"), ("N07", "Rama_Pushpaka"), ("N08", "Sita_Hanuman"),
           ("N09", "Rama_Vibhishana"), ("N10", "Sita_Svayamvara"), ("N11", "Krishna_Gopis"), ("N12", "Rama_Kabandha")],
}
for pk, (px, py, dy) in {"SW": (b2[0], b2[2], 1), "NW": (b2[0], b2[3], -1)}.items():
    x0, x1 = px - 20, px
    ya, yb = sorted((py, py + dy * 20))
    box(f"Eckpavillon_{pk}", x0, x1, ya, yb, GROUND, GROUND + S["AW_02"]["height_m"] + 6, gm)
    panels = PAV_PANELS[pk]
    # Westseite: Platten S.01–S.06 bzw. N.01–N.06 entlang der Länge
    for k, (nr, motiv) in enumerate(panels[:6]):
        a = ya + 1.0 + k * 3.2
        box(f"Relief_P{pk}_P_{motiv}_{nr}", x0 - 0.4, x0, a, a + 2.8, GROUND + 3, GROUND + 11, relief_m)
    # Außenseite (Stirnseite am Galerie-Ende): Platten S.07–S.12 bzw. N.07–N.12
    yf0, yf1 = (py - 0.4, py) if dy > 0 else (py, py + 0.4)
    for k, (nr, motiv) in enumerate(panels[6:]):
        a = x0 + 1.0 + k * 3.2
        box(f"Relief_P{pk}_P_{motiv}_{nr}", a, a + 2.8, yf0, yf1, GROUND + 3, GROUND + 11, relief_m)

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
# Äußere Galerie als begehbarer Gang: Außenwand 1,5 m, Gang 13 m, Innenwand 1,5 m, Durchgänge 4 m in der Mitte.
# Säulen im Gang alle 4,5 m. ANNAHME: alle Maße frei gewählt (keine Quelle).
gal_out = b2
gal_in = (b2[0] + 16.5, b2[1] - 16.5, b2[2] + 16.5, b2[3] - 16.5)
wall_gap("Galerie_Aussen", gal_out, 1.5, GROUND, GROUND + S["AW_02"]["height_m"], gm)
wall_gap("Galerie_Innen", gal_in, 1.5, GROUND, GROUND + S["AW_02"]["height_m"], gm)
gcx = (gal_out[0] + gal_out[1]) / 2; gcy = (gal_out[2] + gal_out[3]) / 2
gcol = linked_mesh("Gang_Saeule", "cube", gm)
for x in np.arange(gal_out[0] + 12, gal_out[1] - 8, 4.5):
    if abs(x - gcx) > 3:
        inst("Gang_S_N", gcol, (x, gal_out[2] + 9, GROUND + 6.5), (0.8, 0.8, S["AW_02"]["height_m"] - 1))
        inst("Gang_S_S", gcol, (x, gal_out[3] - 9, GROUND + 6.5), (0.8, 0.8, S["AW_02"]["height_m"] - 1))
for y in np.arange(gal_out[2] + 12, gal_out[3] - 8, 4.5):
    if abs(y - gcy) > 3:
        inst("Gang_S_W", gcol, (gal_out[0] + 9, y, GROUND + 6.5), (0.8, 0.8, S["AW_02"]["height_m"] - 1))
        inst("Gang_S_E", gcol, (gal_out[1] - 9, y, GROUND + 6.5), (0.8, 0.8, S["AW_02"]["height_m"] - 1))

# Zentralheiligtum: Zelle im Hauptgeschoss (Innenraum 20 x 20 m, Außenmaß 24 m), Tür nach Westen.
# ANNAHME: Zellengröße und Türhöhe frei gewählt. Die Decke ist Teil der Dach_-Gruppe (ausblendbar).
cella("Zelle", cx, cy, 12, e, e + 0.45 * H, 2.0, 3.5, tm)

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
