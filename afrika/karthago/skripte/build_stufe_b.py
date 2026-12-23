"""Karthago, Stufe B (Detail): Stufe A plus PBR-Texturen (UV per Box-Projektion), Details aus den
Strukturtypen der Quelldatei (Säulen, Kolonnade, Cothon-Ring, Schiffshäuser, Cavea, Stelen, Hofhäuser,
Stadtmauertürme, Mosaikplatte) und Bäume.
Aufruf (Blender 5.x / bpy):
    python3 -I skripte/build_stufe_b.py build modell
    python3 -I skripte/build_stufe_b.py render renderings/stufe_b
Positionen der Details sind Annahmen, wo die Quelldatei keine Lage nennt; siehe README."""
import bpy, bmesh, json, math, os, random, sys
from mathutils import Matrix, Vector

MODE, OUT = sys.argv[-2], sys.argv[-1]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
TEX = os.path.join(ROOT, "tex")
J = json.load(open(os.path.join(ROOT, "daten", "karthago_alles_komplett_v5.json")))["ephesus_3d_master"]
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karthago_boden as BD
DEM = np.loadtxt(os.path.join(ROOT, "daten", "dem_copernicus_glo30_16m.asc"), skiprows=6)
N, STEP, X0, Y1 = DEM.shape[0], 16.0, -1600.0, 1600.0
MATS = {m["id"]: m for m in J["pbr_materials"]}
S = {s["id"]: s for s in J["structures"]}
# Belegte Mindestmaße der Thermen (siehe karthago_lib.py)
S["CAR_03"]["length_m"] = 200.0
S["CAR_03"]["height_m"] = 29.0
# Lagen nach Pleiades (CC BY 3.0: Theater 158203459, Kriegshafen 836358555) und Wikipedia (Thermen), lokal umgerechnet.
# Quelle und Rechnung: daten/recherche/quellen_ergaenzung_2026-12-17.md
_ORIG = {k: (v["local_x_m"], v["local_y_m"]) for k, v in S.items()}
for _k, (_x, _y) in {"CAR_02": (133.9, -823.7), "CAR_03": (1051.4, 135.0), "CAR_04": (554.2, 525.1)}.items():
    S[_k]["local_x_m"], S[_k]["local_y_m"] = _x, _y
for _c in J["camera_presets"]:                                       # Kameras folgen den verschobenen Bauten
    _k = {"CAM_CAR_02_THERMAE_AND_COAST": "CAR_03", "CAM_CAR_01_BYRSA_TO_HARBORS": "CAR_02"}.get(_c["id"])
    if _k:
        _dx, _dy = S[_k]["local_x_m"] - _ORIG[_k][0], S[_k]["local_y_m"] - _ORIG[_k][1]
        if _k == "CAR_03":
            _c["location_local"] = [_c["location_local"][0] + _dx, _c["location_local"][1] + _dy, _c["location_local"][2]]
        _c["target_local"] = [_c["target_local"][0] + _dx, _c["target_local"][1] + _dy, _c["target_local"][2]]
# Cothon (Kriegshafen): Becken ins Gelände schneiden. Quellen: daten/recherche/quellen_ergaenzung_2026-12-17.md
# Radius 160 m aus der Fläche von etwa 8 ha (Beulé, nach Fantar 1993); Tiefe etwa 3,5 m (Goiran et al. 2025).
# Inselradius 70 m: Annahme (kein Maß gefunden).
R_COTHON, R_INSEL, Z_BECKEN = 160.0, 70.0, -3.7
_hx, _hy = S["CAR_02"]["local_x_m"], S["CAR_02"]["local_y_m"]
_d = np.hypot((X0 + STEP * np.arange(N))[None, :] - _hx, (Y1 - STEP * np.arange(N))[:, None] - _hy)
DEM[(_d < R_COTHON) & (_d > R_INSEL)] = Z_BECKEN
rnd = random.Random(11)

# Textur-Sets (siehe make_textures.py) und Kachelgröße in m
TEXSETS = {"MAT_SANDSTONE_CARTHAGE": ("sandstone", 6.0), "MAT_MARBLE_CARTHAGE": ("marble", 4.0),
           "MAT_GRANITE_CARTHAGE": ("granite", 4.0), "MAT_LIMESTONE_PAVING_CARTHAGE": ("paving", 3.0),
           "MAT_PLASTER_LIME_CARTHAGE": ("plaster", 4.0), "TERRAIN": ("terrain", 40.0), "MOSAIC": ("mosaic", 2.0), "RELIEF": ("relief", 2.0), "STELE": ("stele", 1.0), "QUAY": ("quay", 4.6), "STELE_TANIT": ("stele_tanit", 1.0), "STELE_GRANATAPFEL": ("stele_granatapfel", 1.0)}


def hz(x, y):
    fj = min(max((x - X0) / STEP, 0), N - 1.001); fi = min(max((Y1 - y) / STEP, 0), N - 1.001)
    i, j = int(fi), int(fj); a, b = fi - i, fj - j
    return float(DEM[i, j] * (1 - a) * (1 - b) + DEM[i + 1, j] * a * (1 - b) + DEM[i, j + 1] * (1 - a) * b + DEM[i + 1, j + 1] * a * b)


# ------------------------------------------------------------------ Szene
bpy.ops.wm.read_factory_settings(use_empty=True)
C_K = bpy.data.collections.new("Karthago_StufeB"); bpy.context.scene.collection.children.link(C_K)
_img = {}


def image(path, noncolor=False):
    if path not in _img:
        im = bpy.data.images.load(path, check_existing=True)
        if noncolor: im.colorspace_settings.name = "Non-Color"
        _img[path] = im
    return _img[path]


def mat(mid):
    """PBR-Material aus der Quelldatei; mit Textur, wenn ein Set existiert."""
    if mid in bpy.data.materials: return bpy.data.materials[mid]
    m = MATS.get(mid)
    md = bpy.data.materials.new(mid); md.use_nodes = True
    nt = md.node_tree; bsdf = nt.nodes["Principled BSDF"]
    if m:
        bsdf.inputs["Base Color"].default_value = (*m["base_color_rgb"], 1.0)
        bsdf.inputs["Roughness"].default_value = m["roughness"]
        if "ior" in m:
            try: bsdf.inputs["IOR"].default_value = m["ior"]
            except Exception: pass
    key = TEXSETS.get(mid) or TEXSETS.get("TERRAIN" if mid == "MAT_TERRAIN" else "")
    if key:
        name, tile = key
        c = nt.nodes.new("ShaderNodeTexImage"); c.image = image(os.path.join(TEX, f"{name}_color.jpg"))
        nt.links.new(c.outputs["Color"], bsdf.inputs["Base Color"])
        r = nt.nodes.new("ShaderNodeTexImage"); r.image = image(os.path.join(TEX, f"{name}_rough.jpg"), True)
        nt.links.new(r.outputs["Color"], bsdf.inputs["Roughness"])
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = image(os.path.join(TEX, f"{name}_normal.png"), True)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
        md["tile"] = 1.0 / tile
    return md


def project_uv(me, scale):
    """Box-Projektion: jede Fläche nach ihrer dominanten Normalenachse (Objekte liegen in Weltkoordinaten)."""
    bm = bmesh.new(); bm.from_mesh(me)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        ax = max(range(3), key=lambda k: abs(f.normal[k]))
        for l in f.loops:
            v = l.vert.co
            u, w = (v.x, v.y) if ax == 2 else ((v.y, v.z) if ax == 0 else (v.x, v.z))
            l[uv].uv = (u * scale, w * scale)
    bm.to_mesh(me); bm.free()


def add(name, me, material):
    if "tile" in material: project_uv(me, material["tile"])
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me); C_K.objects.link(ob); return ob


def box(name, cx, cy, z0, dx, dy, dz, az_deg, material):
    bm = bmesh.new()
    M = Matrix.Translation((cx, cy, z0 + dz / 2)) @ Matrix.Rotation(math.radians(az_deg), 4, "Z") @ Matrix.Diagonal((dx, dy, dz, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return add(name, me, material)


def cyl(name, cx, cy, z0, r, h, material, seg=32):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h,
                          matrix=Matrix.Translation((cx, cy, z0 + h / 2)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return add(name, me, material)



def ring(name, cx, cy, r_in, r_out, z0, h, material, seg=128):
    """Kreisring (z. B. Ringkai) von r_in bis r_out, Unterkante z0, Höhe h."""
    import bpy
    v, f = [], []
    for k in range(seg):
        a = 2 * math.pi * k / seg; c, s = math.cos(a), math.sin(a)
        for r in (r_in, r_out):
            for z in (z0, z0 + h):
                v.append((cx + r * c, cy + r * s, z))
    for k in range(seg):
        i, j = 4 * k, 4 * ((k + 1) % seg)                              # 0 innen unten, 1 innen oben, 2 außen unten, 3 außen oben
        f += [(i + 1, j + 1, j + 3, i + 3), (i, i + 2, j + 2, j), (i, j, j + 1, i + 1), (i + 2, i + 3, j + 3, j + 2)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return add(name, me, material)


def decal(name, cx, cy, z0, w, d, h, material):
    """Platte ohne Drehung (Breite w in X, Dicke d in Y); Bild auf Vorder- und Rückseite, UV 0..1 über Breite und Höhe."""
    ob = box(name, cx, cy, z0, w, d, h, 0, material)
    me = ob.data; uv = me.uv_layers.active or me.uv_layers.new()
    for lp in me.loops:
        v = me.vertices[lp.vertex_index].co
        uv.data[lp.index].uv = ((v.x - (cx - w / 2)) / w, (v.z - z0) / h)
    return ob


def ering(name, cx, cy, a_in, b_in, a_out, b_out, z0, h, material, az_deg=0.0, seg=96):
    """Elliptischer Ring (Halbachsen innen a_in/b_in, außen a_out/b_out), Unterkante z0, Höhe h, gedreht um az_deg."""
    import bpy
    ca, sa = math.cos(math.radians(az_deg)), math.sin(math.radians(az_deg))
    v, f = [], []
    for k in range(seg):
        t = 2 * math.pi * k / seg
        for a, b in ((a_in, b_in), (a_out, b_out)):
            px, py = a * math.cos(t), b * math.sin(t)
            for z in (z0, z0 + h):
                v.append((cx + px * ca - py * sa, cy + px * sa + py * ca, z))
    for k in range(seg):
        i, j = 4 * k, 4 * ((k + 1) % seg)
        f += [(i + 1, j + 1, j + 3, i + 3), (i, i + 2, j + 2, j), (i, j, j + 1, i + 1), (i + 2, i + 3, j + 3, j + 2)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return add(name, me, material)

def segment(name, p, q, width, thick, material):
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    return box(name, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 - thick / 2, width, L, thick, ang - 90, material)


SAND, MARB, GRAN, PAVE, PLAS = (mat(k) for k in ["MAT_SANDSTONE_CARTHAGE", "MAT_MARBLE_CARTHAGE", "MAT_GRANITE_CARTHAGE",
                                                  "MAT_LIMESTONE_PAVING_CARTHAGE", "MAT_PLASTER_LIME_CARTHAGE"])

# ------------------------------------------------------------------ CAR_01 Byrsa-Zitadelle
s = S["CAR_01"]; cx, cy = s["local_x_m"], s["local_y_m"]; z0 = hz(cx, cy); top = z0 + s["height_m"]
box("CAR_01_Block", cx, cy, z0, s["width_m"], s["length_m"], s["height_m"], s["azimuth_deg"], SAND)
for k, (ox, oy) in enumerate([(-1, 0), (1, 0)]):                    # Stützmauern/Terrassen an den Schmalseiten
    box(f"CAR_01_Terrasse{k}", cx + ox * (s["width_m"] / 2 + 6), cy, z0 - 4, 12, s["length_m"] * 0.8, s["height_m"] * 0.6, 0, SAND)
for ix in range(-9, 10):                                              # Forum-Kolonnade, zwei Reihen
    for side in (-1, 1):
        cyl(f"CAR_01_Saeule_{ix}_{side}", cx + ix * 10, cy + side * 60, top, 0.45, 8.5, MARB, 12)
for side in (-1, 1):
    box(f"CAR_01_Gebalk_{side}", cx, cy + side * 60, top + 8.5, 200, 1.8, 1.2, 0, MARB)
box("CAR_01_Eshmun_Tempel", cx - 40, cy, top, 36, 50, 12, 0, MARB)    # Tempelkörper auf dem Plateau
for k in range(-2, 3):
    cyl(f"CAR_01_Tempelsaeule_{k}", cx - 40 + 21, cy + k * 10, top, 0.5, 10, MARB, 12)
for i in range(5):                                                    # Flachreliefplatten an der Nordwand des Tempels
    box(f"CAR_01_Eshmun_Relief_{i}", cx - 40 + (i - 2) * 6.5, cy + 25 + 0.15, top + 4.0, 5.0, 0.3, 3.0, 0, mat("RELIEF"))
for k, ox in enumerate((-6.0, 6.0)):                                   # Stele AO 23538 (CC0) als Reliefplatte neben der Tempeltür
    decal(f"CAR_01_Eshmun_Stele_AO23538_{k}", cx - 40 + ox, cy - 25 - 0.06, top + 0.5, 1.4, 0.1, 1.4 / 0.519, mat("STELE_TANIT"))
print("CAR_01: Kolonnade, Gebälk, Tempelkörper, 5 Reliefplatten, 2 Stelenplatten AO 23538 (Position angenommen)")

# ------------------------------------------------------------------ CAR_02 Cothon
s = S["CAR_02"]; cx, cy = s["local_x_m"], s["local_y_m"]
cyl("CAR_02_Insel", cx, cy, Z_BECKEN, R_INSEL, 4.0 - Z_BECKEN, PAVE, 48)
cyl("CAR_02_Kiosk_Sockel", cx, cy, 4.0, 12.0, 1.0, SAND, 24)
box("CAR_02_Kiosk", cx, cy, 5.0, 16, 16, 9, 0, SAND)
ring("CAR_02_Ringkai", cx, cy, R_COTHON, R_COTHON + 12, Z_BECKEN, 3.0 - Z_BECKEN, mat("QUAY"))  # Quader 2,30 x 0,75 m in der Textur
# Schiffshäuser: 30 auf der Insel (Ennabli 1992, gemessen), 140 am Beckenrand (Beschaouch 1993, Lancel 2000, rekonstruiert).
# Breite 6 m und Länge 20 m sind Annahmen.
for n, r, turn in ((30, R_INSEL + 10, 90), (140, R_COTHON - 10, -90)):
    for k in range(n):
        a = 2 * math.pi * k / n
        box(f"CAR_02_Schiffshaus_{n}_{k}", cx + r * math.cos(a), cy + r * math.sin(a), 0.0, 6, 20, 6, math.degrees(a) + turn, SAND)
print("CAR_02: Becken r = 160 m, Ringkai, 30 + 140 Schiffshäuser, Insel mit Kiosk")

# ------------------------------------------------------------------ CAR_03 Antoninus-Pius-Thermen
s = S["CAR_03"]; cx, cy = s["local_x_m"], s["local_y_m"]; z0 = hz(cx, cy)
box("CAR_03_Thermen", cx, cy, z0, s["width_m"], s["length_m"], s["height_m"], s["azimuth_deg"], MARB)
box("CAR_03_Dach_Stufe1", cx, cy, z0 + s["height_m"], s["width_m"] * 0.75, s["length_m"] * 0.85, 4.0, s["azimuth_deg"], MARB)
box("CAR_03_Dach_Stufe2", cx, cy, z0 + s["height_m"] + 4.0, s["width_m"] * 0.5, s["length_m"] * 0.6, 3.0, s["azimuth_deg"], MARB)
for k in range(18):                                                   # Säulenreihen an beiden Langseiten
    for side in (-1, 1):
        cyl(f"CAR_03_Saeule_{k}_{side}", cx + side * (s["width_m"] / 2 + 3), cy - s["length_m"] / 2 + 5 + k * 10,
            z0, 0.6, 12, MARB, 12)
for k in range(4):                                                    # Granit-Monolithe, 15 m wie die stehende Säule (Raddato/WHE, Konfidenz C)
    cyl(f"CAR_03_Granit_{k}", cx + 75 + 4 * k, cy - 92, z0, 0.7, 15.0, GRAN, 16)
box("CAR_03_Vorplatz_Mosaik", cx, cy - 135, z0 + 0.05, 40, 30, 0.2, 0, mat("MOSAIC"))
print("CAR_03: Säulenreihen, Granitmonolithe, Mosaikplatte (Position angenommen)")

# ------------------------------------------------------------------ CAR_04 Theater (Cavea in Stufen)
s = S["CAR_04"]; cx, cy = s["local_x_m"], s["local_y_m"]; z0 = hz(cx, cy)
steps = 5; r_out = min(s["width_m"], s["length_m"]) / 2; h_step = s["height_m"] / steps
for k in range(steps):
    r = r_out - k * (r_out - 16) / steps
    cyl(f"CAR_04_Cavea_{k}", cx, cy, z0 + k * h_step, r, h_step, SAND, 48)
box("CAR_04_Scaenae", cx, cy + r_out + 2, z0, 40, 10, 14, s["azimuth_deg"], SAND)
for k in range(8):
    cyl(f"CAR_04_Saeule_{k}", cx - 18 + k * 5.2, cy + r_out + 9, z0, 0.6, 12, MARB, 12)
print("CAR_04: Cavea in 5 Stufen (Zylinder, vereinfacht), Bühnenwand mit Säulen")
# ------------------------------------------------------------------ Amphitheater (eigener Bau, nicht im Datensatz)
# Lage 36.856336 N, 10.314921 E und Außenachsen 156 x 128 m (Wikipedia "List of Roman amphitheatres"; Außenmaße auch AMVPPC);
# Arena 64,66 x 36,70 m, Podium 2,5 m, 54 Joche (Wikipedia "Carthage amphitheatre"); drei Arkadengeschosse (AMVPPC).
# Annahmen: Höhe 30 m (3 x 10 m), Hauptachse Ost-West, Cavea in 8 Ringen.
AX, AY = -746.4, 357.8; az0 = hz(AX, AY)
A_OUT, B_OUT, A_AR, B_AR, H_AM = 78.0, 64.0, 32.33, 18.35, 30.0
box("CAR_04_Amphi_Arena", AX, AY, az0 - 0.3, 2 * A_AR, 2 * B_AR, 0.3, 0, mat("TERRAIN"))   # Arenaboden (rechteckig unter der Ellipse)
ering("CAR_04_Amphi_Podium", AX, AY, A_AR, B_AR, A_AR + 1.0, B_AR + 1.0, az0, 2.5, SAND)
for k in range(8):                                                   # Cavea: 8 Ringe, nach außen ansteigend
    f0, f1 = k / 8, (k + 1) / 8
    ai, bi = A_AR + 1 + (A_OUT - 4 - A_AR - 1) * f0, B_AR + 1 + (B_OUT - 4 - B_AR - 1) * f0
    ao, bo = A_AR + 1 + (A_OUT - 4 - A_AR - 1) * f1, B_AR + 1 + (B_OUT - 4 - B_AR - 1) * f1
    ering(f"CAR_04_Amphi_Cavea_{k}", AX, AY, ai, bi, ao, bo, az0, 2.5 + (H_AM - 4.5) * f1, SAND)
ering("CAR_04_Amphi_Fassade", AX, AY, A_OUT - 4, B_OUT - 4, A_OUT, B_OUT, az0, H_AM, SAND)
for k in range(54):                                                  # 54 Joche: Pfeilervorlagen an der Fassade
    t = 2 * math.pi * k / 54
    box(f"CAR_04_Amphi_Pfeiler_{k}", AX + (A_OUT + 0.4) * math.cos(t), AY + (B_OUT + 0.4) * math.sin(t), az0, 1.6, 0.8, H_AM,
        math.degrees(math.atan2(A_OUT * math.sin(t), B_OUT * math.cos(t))) + 90, MARB)
print("Amphitheater: 156 x 128 m, Arena 64,7 x 36,7 m, 54 Joche (Höhe 30 m angenommen)")


# ------------------------------------------------------------------ CAR_05 Tophet und Wohnviertel
s = S["CAR_05"]; cx, cy = s["local_x_m"], s["local_y_m"]; z0 = hz(cx, cy)
W, L = s["width_m"], s["length_m"]
for ix in range(4):                                                   # Hofhäuser im Raster
    for iy in range(4):
        hx = cx - W / 2 + 8 + 20 + ix * 38; hy = cy - L / 2 + 8 + 20 + iy * 56
        box(f"CAR_05_Haus_{ix}_{iy}", hx, hy, z0, 30, 44, s["height_m"] * rnd.uniform(0.7, 1.0), 0, PLAS)
for k in range(30):                                                   # Votivstelen im Tophet
    x = cx + rnd.uniform(-W / 2, W / 2) * 0.9; y = cy + rnd.uniform(-L / 2, L / 2) * 0.9
    box(f"CAR_05_Stele_{k}", x, y, hz(x, y), 0.5, 0.3, rnd.uniform(0.8, 3.5), 0, mat("STELE"))
rt = random.Random(23)                                                # 10 Stelen mit dem Bild von AO 23538 (Foto Shonagon, CC0)
for k in range(10):
    x = cx + rt.uniform(-W / 2, W / 2) * 0.8; y = cy + rt.uniform(-L / 2, L / 2) * 0.8; z = hz(x, y)
    box(f"CAR_05_Stele_Tanit_{k}", x, y, z, 0.5, 0.3, 0.5 / 0.519, 0, mat("STELE"))
    decal(f"CAR_05_Stele_Tanit_{k}_Relief", x, y - 0.16, z, 0.5, 0.02, 0.5 / 0.519, mat("STELE_TANIT"))
for k in range(6):                                                    # 6 Stelen mit dem Bild von AO 23981 (Granatapfelbaum, Foto Shonagon, CC0)
    x = cx + rt.uniform(-W / 2, W / 2) * 0.8; y = cy + rt.uniform(-L / 2, L / 2) * 0.8; z = hz(x, y)
    box(f"CAR_05_Stele_Granatapfel_{k}", x, y, z, 0.6, 0.3, 0.6 / 0.899, 0, mat("STELE"))
    decal(f"CAR_05_Stele_Granatapfel_{k}_Relief", x, y - 0.16, z, 0.6, 0.02, 0.6 / 0.899, mat("STELE_GRANATAPFEL"))
print("CAR_05: 4x4 Hofhäuser, 30 Votivstelen (Anordnung zufällig, Position angenommen)")

# ------------------------------------------------------------------ CAR_06 Stadtmauer, Straßen, Türme
s = S["CAR_06"]; W, L, T, HW = s["width_m"], s["length_m"], 4.0, s["height_m"]
for tx, ty in [(-W / 2, -L / 2), (W / 2, -L / 2), (-W / 2, L / 2), (W / 2, L / 2), (0, L / 2), (0, -L / 2), (-W / 2, 0), (W / 2, 0)]:
    box(f"CAR_06_Turm_{tx}_{ty}", tx, ty, hz(tx, ty) - 1.0, 9, 9, HW + 4, 0, SAND)
# Gelände unter Gebäuden auf deren Unterkante einebnen (Terrassen), danach folgen Mauer und Straßen dem Gelände
print("Bodenanpassung:", BD.ground_pads(list(C_K.objects), DEM, X0, Y1, STEP, hz, skip=("CAR_02", "Dach", "Baum", "Meer", "Gelaende")))
for (px, py), (qx, qy), nm in [((-W / 2, L / 2), (W / 2, L / 2), "N"), ((-W / 2, -L / 2), (W / 2, -L / 2), "S"),
                                ((W / 2, -L / 2), (W / 2, L / 2), "O"), ((-W / 2, -L / 2), (-W / 2, L / 2), "W")]:
    BD.strip(f"CAR_06_Mauer_{nm}", (px, py), (qx, qy), T, HW, 1.5, SAND, hz, add)
for x in range(-300, 301, 200):                                       # Cardo (angenommen, Abstand 200 m)
    BD.strip(f"Cardo_{x}", (x, -L / 2), (x, L / 2), 8, 0.25, 0.6, PAVE, hz, add)
for y in range(-300, 301, 200):                                       # Decumanus (angenommen, Abstand 200 m)
    BD.strip(f"Decumanus_{y}", (-W / 2, y), (W / 2, y), 8, 0.25, 0.6, PAVE, hz, add)
for rid in J["road_axes"]:
    pts = [(w["x"], w["y"]) for w in rid["waypoints_local"]]
    for k in range(len(pts) - 1):
        BD.strip(f"{rid['id']}_{k}", pts[k], pts[k + 1], rid["width_m"], 0.3, 0.6, PAVE, hz, add)
print("CAR_06: Mauer mit 8 Türmen, Cardo/Decumanus im 200-m-Raster (angenommen), Achsen aus der Quelle")

# ------------------------------------------------------------------ Bäume (Oliven, Zypressen)
def tree(name, kind, x, y, z, leaf):
    bm = bmesh.new()
    if kind == "Olive":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.32, radius2=0.18, depth=2.6,
                              matrix=Matrix.Translation((0, 0, 1.3)))
        for dx, dy, dz, r in [(0, 0, 3.4, 2.1), (-1.2, 0.5, 2.8, 1.5), (1.0, -0.6, 3.0, 1.6)]:
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation((dx, dy, dz)))
    else:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.22, radius2=0.14, depth=1.5,
                              matrix=Matrix.Translation((0, 0, 0.75)))
        for z_, r in [(2.6, 1.2), (4.6, 1.05), (6.5, 0.85), (8.2, 0.6)]:
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Diagonal((0.75, 0.75, 1.7, 1)) @ Matrix.Translation((0, 0, z_ / 1.7)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = add(name, me, leaf if kind != "trunk" else SAND)
    ob.location = (x, y, z)
    return ob


LEAF = bpy.data.materials.new("Laub"); LEAF.use_nodes = True
LEAF.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.38, 0.22, 1)
LEAF.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
placed, tries = 0, 0
while placed < 80 and tries < 5000:
    tries += 1
    x, y = rnd.uniform(-1450, 1450), rnd.uniform(-1450, 1450)
    if hz(x, y) < 2.0: continue                                       # nicht im Meer
    if any(math.hypot(x - S[k]["local_x_m"], y - S[k]["local_y_m"]) < 140 for k in S): continue
    tree(f"Baum_{placed}", "Olive" if placed % 3 else "Zypresse", x, y, hz(x, y), LEAF)
    placed += 1
print("Bäume:", placed, "(Standorte zufällig, Art Annahme)")

# ------------------------------------------------------------------ Gelände & Meer
verts, faces = [], []
for i in range(N):
    for j in range(N):
        verts.append((X0 + STEP * j, Y1 - STEP * i, float(DEM[i, j])))
for i in range(N - 1):
    for j in range(N - 1):
        k = i * N + j; faces.append((k, k + 1, k + N + 1, k + N))
me = bpy.data.meshes.new("Gelaende"); me.from_pydata(verts, [], faces); me.update()
for p in me.polygons: p.use_smooth = True
terrain_mat = mat("MAT_TERRAIN"); terrain_mat["tile"] = 1.0 / 40.0
add("Gelaende", me, terrain_mat)

bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=N * STEP / 2)
me = bpy.data.meshes.new("Meer"); bm.to_mesh(me); bm.free()
for v in me.vertices: v.co.z = -0.2
add("Meer", me, mat("MAT_MEDITERRANEAN_SEA_CARTHAGE"))


# ------------------------------------------------------------------ Licht, Himmel, Kameras
L_NOON = next(l for l in J["lighting_presets"] if l["id"] == "LIGHT_CAR_MEDITERRANEAN_NOON")
sun_d = bpy.data.lights.new("Sonne", "SUN"); sun_d.energy = L_NOON["sun_intensity_blender"]; sun_d.color = (1.0, 0.95, 0.9)
sun = bpy.data.objects.new("Sonne", sun_d); C_K.objects.link(sun)
el, az = math.radians(L_NOON["sun_elevation_deg"]), math.radians(L_NOON["sun_azimuth_deg"])
d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()

wd = bpy.data.worlds.new("Himmel"); wd.use_nodes = True
bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.72, 0.85, 1.0); bg.inputs[1].default_value = 1.0
bpy.context.scene.world = wd

for c in J["camera_presets"]:
    cd = bpy.data.cameras.new(c["id"]); cd.lens = c["lens_mm"]; cd.clip_end = 8000
    loc = list(c["location_local"])
    if c["id"] == "CAM_CAR_01_BYRSA_TO_HARBORS":                      # Quellposition liegt im Block: auf Dach + 15 m
        loc[2] = max(loc[2], hz(loc[0], loc[1]) + S["CAR_01"]["height_m"] + 15.0)
    co = bpy.data.objects.new(c["id"], cd); co.location = loc; C_K.objects.link(co)
    co.rotation_euler = (Vector(c["target_local"]) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

scn = bpy.context.scene
scn.camera = bpy.data.objects["CAM_CAR_03_OVERVIEW_CITY_SEA"]
scn.view_settings.view_transform = "AgX"
scn.render.engine = "CYCLES"; scn.cycles.device = "CPU"

# ------------------------------------------------------------------ Ausgabe
if MODE == "build":
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "karthago_stufe_b.blend"))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "karthago_stufe_b.glb"), export_format="GLB",
                              export_apply=False, export_yup=True, export_image_format="AUTO")
    print("fertig:", OUT, "Objekte:", len(bpy.data.objects))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True)
    scn.cycles.samples = 24; scn.render.resolution_x = 1600; scn.render.resolution_y = 900
    for c in J["camera_presets"]:
        scn.camera = bpy.data.objects[c["id"]]
        scn.render.filepath = os.path.join(OUT, f"{c['id']}.png")
        bpy.ops.render.render(write_still=True)
        print("render:", c["id"])
