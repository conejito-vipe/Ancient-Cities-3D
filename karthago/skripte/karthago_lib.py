"""Gemeinsame Hilfsfunktionen für die Karthago-Bauskripte (Blender 5.x, bpy).
Koordinaten: lokal in m, X = Ost, Y = Nord, Z = hoch. Wird von build_stufe_c.py importiert."""
import bmesh, json, math, os
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
TEX = os.path.join(ROOT, "tex")
J = json.load(open(os.path.join(ROOT, "daten", "karthago_alles_komplett_v5.json")))["ephesus_3d_master"]
DEM = np.loadtxt(os.path.join(ROOT, "daten", "dem_copernicus_glo30_16m.asc"), skiprows=6)
N, STEP, X0, Y1 = DEM.shape[0], 16.0, -1600.0, 1600.0
MATS = {m["id"]: m for m in J["pbr_materials"]}
S = {s["id"]: s for s in J["structures"]}
# Belegte Mindestmaße (Recherche-ZIP 02_bauten/bauten_masse.csv, CAR_03, Konfidenz C, Wikipedia "Baths of Antoninus"):
# Hauptblock > 200 m x > 100 m, Gewölbe > 29 m. Ersetzt die Werte 180 x 120 x 26 aus der Ausgangsdatei.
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

# Textur-Sets (siehe make_textures.py) und Kachelgröße in m
TEXSETS = {"MAT_SANDSTONE_CARTHAGE": ("sandstone", 6.0), "MAT_MARBLE_CARTHAGE": ("marble", 4.0),
           "MAT_GRANITE_CARTHAGE": ("granite", 4.0), "MAT_LIMESTONE_PAVING_CARTHAGE": ("paving", 3.0),
           "MAT_PLASTER_LIME_CARTHAGE": ("plaster", 4.0), "MAT_TERRAIN": ("terrain", 40.0),
           "MOSAIC": ("mosaic", 2.0), "FRESCO": ("fresco", 3.0), "RELIEF": ("relief", 2.0), "STELE": ("stele", 1.0), "QUAY": ("quay", 4.6), "STELE_TANIT": ("stele_tanit", 1.0), "STELE_GRANATAPFEL": ("stele_granatapfel", 1.0)}

C_K = None
_img = {}


def init(collection_name):
    """Leere Szene, eine Sammlung für alle Objekte."""
    global C_K
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    C_K = bpy.data.collections.new(collection_name); bpy.context.scene.collection.children.link(C_K)


def hz(x, y):
    fj = min(max((x - X0) / STEP, 0), N - 1.001); fi = min(max((Y1 - y) / STEP, 0), N - 1.001)
    i, j = int(fi), int(fj); a, b = fi - i, fj - j
    return float(DEM[i, j] * (1 - a) * (1 - b) + DEM[i + 1, j] * a * (1 - b) + DEM[i, j + 1] * (1 - a) * b + DEM[i + 1, j + 1] * a * b)


def image(path, noncolor=False):
    import bpy
    if path not in _img:
        im = bpy.data.images.load(path, check_existing=True)
        if noncolor: im.colorspace_settings.name = "Non-Color"
        _img[path] = im
    return _img[path]


def mat(mid):
    """PBR-Material aus der Quelldatei; mit Textur, wenn ein Set existiert. Tile (1/m) als Eigenschaft."""
    import bpy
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
    if mid in TEXSETS:
        name, tile = TEXSETS[mid]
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
    """Box-Projektion nach dominanter Normalenachse (Objekte liegen in Weltkoordinaten)."""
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
    import bpy
    if "tile" in material: project_uv(me, material["tile"])
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me); C_K.objects.link(ob); return ob


def box(name, cx, cy, z0, dx, dy, dz, az_deg, material):
    import bpy
    bm = bmesh.new()
    M = Matrix.Translation((cx, cy, z0 + dz / 2)) @ Matrix.Rotation(math.radians(az_deg), 4, "Z") @ Matrix.Diagonal((dx, dy, dz, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return add(name, me, material)


def cyl(name, cx, cy, z0, r, h, material, seg=32):
    import bpy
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


def merge_objects():
    """Für den Browser: Meshes je Bauwerk (CAR_xx bzw. erstes Namensglied), Material und Dach/kein Dach zusammenfassen.
    Dach-Objekte behalten "Dach" im Namen (Dächer-Schalter im Viewer, Innenkameras)."""
    import bpy
    groups = {}
    for ob in list(C_K.objects):
        if ob.type != "MESH" or not ob.data.materials:
            continue
        pre = "_".join(ob.name.split("_")[:2]) if ob.name.startswith("CAR_") else ob.name.split("_")[0]
        key = (pre, ob.data.materials[0].name, "Dach" in ob.name)
        groups.setdefault(key, []).append(ob)
    n0 = len(C_K.objects)
    for (pre, mn, dach), obs in groups.items():
        if len(obs) < 2:
            continue
        with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
            bpy.ops.object.join()
        obs[0].name = ("Stadtmauer_" if pre == "CAR_06" else "") + f"{pre}_{mn}" + ("_Dach" if dach else "")   # Mauer-Schalter im Viewer
    print("zusammengefasst:", n0, "->", len(C_K.objects))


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


# ------------------------------------------------------------------ Lokales Rahmensystem (Gebäude)
class Frame:
    """Gebäudelokale Koordinaten: Ursprung (cx, cy), Drehung az (Grad), Basis z0."""
    def __init__(self, cx, cy, az, z0):
        self.cx, self.cy, self.az, self.z0 = cx, cy, az, z0
        a = math.radians(az); self.c, self.s = math.cos(a), math.sin(a)

    def w(self, px, py):
        return (self.cx + px * self.c - py * self.s, self.cy + px * self.s + py * self.c)

    def wall(self, name, p, q, t, h, z0, material):
        """Wand von lokal p nach q, Dicke t, Höhe h, Fuß bei z0 (absolut)."""
        a, b = self.w(*p), self.w(*q)
        L = math.hypot(b[0] - a[0], b[1] - a[1]) + t
        phi = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        return box(name, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0, t, L, h, phi - 90, material)

    def shell(self, name, W, L, H, t, mat_w, door_w=5.0, door_h=3.2, roof=True, mat_roof=None):
        """Geschlossenes Rechteck (W lokal X, L lokal Y), Tür in der Südwand; Dach als eigenes Objekt."""
        z = self.z0
        hw, hl = W / 2, L / 2
        self.wall(f"{name}_Wand_S_links", (-hw, -hl), (-door_w / 2, -hl), t, H, z, mat_w)
        self.wall(f"{name}_Wand_S_rechts", (door_w / 2, -hl), (hw, -hl), t, H, z, mat_w)
        self.wall(f"{name}_Sturz", (-door_w / 2, -hl), (door_w / 2, -hl), t, H - door_h, z + door_h, mat_w)
        self.wall(f"{name}_Wand_N", (-hw, hl), (hw, hl), t, H, z, mat_w)
        self.wall(f"{name}_Wand_W", (-hw, -hl), (-hw, hl), t, H, z, mat_w)
        self.wall(f"{name}_Wand_O", (hw, -hl), (hw, hl), t, H, z, mat_w)
        if roof:
            cx, cy = self.w(0, 0)
            box(f"{name}_Dach", cx, cy, z + H, W + 0.6, L + 0.6, 0.8, self.az, mat_roof or mat_w)

    def partition(self, name, p, q, t, h, z0, mat_w, gap_w=4.0):
        """Innenwand mit Durchgang in der Mitte."""
        (px, py), (qx, qy) = p, q
        mx, my = (px + qx) / 2, (py + qy) / 2
        if abs(qx - px) > abs(qy - py):          # horizontal
            self.wall(f"{name}_a", (px, py), (mx - gap_w / 2, py), t, h, z0, mat_w)
            self.wall(f"{name}_b", (mx + gap_w / 2, py), (qx, qy), t, h, z0, mat_w)
        else:                                    # vertikal
            self.wall(f"{name}_a", (px, py), (px, my - gap_w / 2), t, h, z0, mat_w)
            self.wall(f"{name}_b", (px, my + gap_w / 2), (qx, qy), t, h, z0, mat_w)

    def floor(self, name, px, py, W, L, z, material):
        cx, cy = self.w(px, py)
        return box(name, cx, cy, z, W, L, 0.15, self.az, material)

    def local_box(self, name, px, py, W, L, h, z0, material):
        cx, cy = self.w(px, py)
        return box(name, cx, cy, z0, W, L, h, self.az, material)
