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
           "MOSAIC": ("mosaic", 2.0), "FRESCO": ("fresco", 3.0), "RELIEF": ("relief", 2.0), "STELE": ("stele", 1.0), "QUAY": ("quay", 4.6), "STELE_TANIT": ("stele_tanit", 1.0), "STELE_GRANATAPFEL": ("stele_granatapfel", 1.0),
           "ROOF": ("dachziegel", 3.0), "STREET": ("pflaster", 4.0), "PLAS_OCKER": ("putz_ocker", 3.0), "PLAS_ROT": ("putz_rot", 3.0)}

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
        if ob.type != "MESH" or not ob.data.materials or ob.data.users > 1:   # Instanzen (geteilte Meshes) bleiben einzeln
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


def holz():
    import bpy
    if "Holz_Tuer" in bpy.data.materials: return bpy.data.materials["Holz_Tuer"]
    m = bpy.data.materials.new("Holz_Tuer"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.34, 0.22, 0.13, 1); b.inputs["Roughness"].default_value = 0.7
    return m


_COLMESH = {}


def column(name, x, y, z0, r, h, material, seg=None):
    """Säule mit Plinthe, Wulst, Schaft mit Verjüngung, Halsring, Kapitell (Kelch) und Abakus; gleiche Säulen teilen ein
    Mesh (im Viewer als Instanzen). Proportionen nach der korinthischen Ordnung vereinfacht (Annahme)."""
    import bpy
    key = (round(r, 3), round(h, 3), material.name)
    if key not in _COLMESH:
        bm = bmesh.new()
        def ring(z0_, z1_, r0, r1, n=20):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r0, radius2=r1, depth=z1_ - z0_,
                                  matrix=Matrix.Translation((0, 0, (z0_ + z1_) / 2)))
        def sq(z0_, z1_, s):
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, (z0_ + z1_) / 2)) @ Matrix.Diagonal((s, s, z1_ - z0_, 1)))
        hb, hc = 0.06 * h, 0.11 * h                                    # Basis- und Kapitellhöhe
        sq(0, hb * 0.35, 2.6 * r)                                       # Plinthe
        ring(hb * 0.35, hb * 0.7, 1.25 * r, 1.25 * r)                   # Wulst (Torus vereinfacht)
        ring(hb * 0.7, hb, 1.1 * r, 1.0 * r)
        for k in range(4):                                              # Schaft in 4 Trommeln, Verjüngung auf 0,85 r
            z0_, z1_ = hb + (h - hb - hc) * k / 4, hb + (h - hb - hc) * (k + 1) / 4
            ring(z0_, z1_, r * (1 - 0.15 * k / 4), r * (1 - 0.15 * (k + 1) / 4))
        ring(h - hc, h - hc + 0.08 * hc, 0.95 * r, 0.95 * r)            # Halsring
        ring(h - hc + 0.08 * hc, h - 0.18 * hc, 0.85 * r, 1.25 * r, 16) # Kelch (Akanthus vereinfacht)
        sq(h - 0.18 * hc, h, 2.8 * r)                                   # Abakus
        me = bpy.data.meshes.new(f"Saeule_{key[0]}_{key[1]}_{material.name}"); bm.to_mesh(me); bm.free()
        if "tile" in material: project_uv(me, material["tile"])
        me.materials.append(material)
        _COLMESH[key] = me
    ob = bpy.data.objects.new(name, _COLMESH[key]); ob.location = (x, y, z0); C_K.objects.link(ob)
    return ob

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

    def wall_open(self, name, p, q, t, H, z0, material, n, ww, wh, sills):
        """Wand mit n Fensteröffnungen (Breite ww, Höhe wh) je Reihe; sills = Brüstungshöhen über z0 (eine je Geschoss)."""
        (px, py), (qx, qy) = p, q
        Lw = math.hypot(qx - px, qy - py)
        if n <= 0 or Lw < n * (ww + 0.8):
            return self.wall(name, p, q, t, H, z0, material)
        pt = lambda s: (px + (qx - px) * s / Lw, py + (qy - py) * s / Lw)
        cs = [Lw * (k + 0.5) / n for k in range(n)]
        edges = [0.0] + [e for c in cs for e in (c - ww / 2, c + ww / 2)] + [Lw]
        for k in range(0, len(edges), 2):                              # volle Pfeiler zwischen den Fenstern
            if edges[k + 1] - edges[k] > 0.05:
                self.wall(f"{name}_Pfeiler_{k // 2}", pt(edges[k]), pt(edges[k + 1]), t, H, z0, material)
        for k, c in enumerate(cs):                                     # Brüstungen und Stürze über der Öffnung
            a0, a1 = pt(c - ww / 2), pt(c + ww / 2)
            lo = 0.0
            for r, s in enumerate(sills):
                if s - lo > 0.05:
                    self.wall(f"{name}_F{k}_{r}_unten", a0, a1, t, s - lo, z0 + lo, material)
                lo = s + wh
            if H - lo > 0.05:
                self.wall(f"{name}_F{k}_oben", a0, a1, t, H - lo, z0 + lo, material)

    def shell(self, name, W, L, H, t, mat_w, door_w=5.0, door_h=3.2, roof=True, mat_roof=None, windows=None, pitch=22.0, doors=True):
        """Geschlossenes Rechteck (W lokal X, L lokal Y), Tür in der Südwand, Sockel und Gesims.
        windows = (Fenster je Wand, Breite, Höhe, [Brüstungshöhen]) für Nord-, West- und Ostwand.
        roof: Satteldach mit Ziegeln (Objekt "..._Dach", im Viewer abschaltbar), Giebel in Wandmaterial."""
        z = self.z0
        hw, hl = W / 2, L / 2
        self.wall(f"{name}_Wand_S_links", (-hw, -hl), (-door_w / 2, -hl), t, H, z, mat_w)
        self.wall(f"{name}_Wand_S_rechts", (door_w / 2, -hl), (hw, -hl), t, H, z, mat_w)
        self.wall(f"{name}_Sturz", (-door_w / 2, -hl), (door_w / 2, -hl), t, H - door_h, z + door_h, mat_w)
        if doors:                                                       # zwei Holzflügel, 70° nach innen geöffnet
            lw = door_w / 2
            for sg in (-1, 1):
                hx, hy = sg * door_w / 2, -hl + t / 2
                dx, dy = -sg * math.cos(math.radians(70)), math.sin(math.radians(70))
                cx_, cy_ = self.w(hx + dx * lw / 2, hy + dy * lw / 2)
                box(f"{name}_Tuer_{'l' if sg < 0 else 'r'}", cx_, cy_, z + 0.02, lw, 0.08, door_h - 0.05,
                    self.az + math.degrees(math.atan2(dy, dx)), holz())
        sides = [("N", (-hw, hl), (hw, hl), W), ("W", (-hw, -hl), (-hw, hl), L), ("O", (hw, -hl), (hw, hl), L)]
        for nm, p, q, ln in sides:
            if windows:
                n, ww, wh, sills = windows
                self.wall_open(f"{name}_Wand_{nm}", p, q, t, H, z, mat_w, max(1, round(n * ln / max(W, L))), ww, wh, sills)
            else:
                self.wall(f"{name}_Wand_{nm}", p, q, t, H, z, mat_w)
        # Sockel (0,5 m, 0,1 m vorstehend) und Gesims (0,35 m, 0,25 m vorstehend), Profil vereinfacht
        for nm, p, q in [("N", (-hw, hl), (hw, hl)), ("W", (-hw, -hl), (-hw, hl)), ("O", (hw, -hl), (hw, hl)),
                         ("S1", (-hw, -hl), (-door_w / 2, -hl)), ("S2", (door_w / 2, -hl), (hw, -hl))]:
            self.wall(f"{name}_Sockel_{nm}", p, q, t + 0.2, 0.5, z, mat_w)
        for nm, p, q in [("N", (-hw, hl), (hw, hl)), ("S", (-hw, -hl), (hw, -hl)), ("W", (-hw, -hl), (-hw, hl)), ("O", (hw, -hl), (hw, hl))]:
            self.wall(f"{name}_Gesims_{nm}", p, q, t + 0.5, 0.35, z + H - 0.35, mat_w)
        if roof:
            self.gable(f"{name}_Dach", W, L, z + H, mat("ROOF"), mat_w, pitch)

    def gable(self, name, W, L, zb, mat_roof, mat_gable, pitch=22.0, over=0.5):
        """Satteldach als geschlossenes Prisma (Unterseite = Decke), First über der längeren Seite; Giebeldreiecke extra."""
        import bpy
        along_y = L >= W
        a = (W if along_y else L) / 2 + over                            # halbe Spannweite quer zum First
        b = (L if along_y else W) / 2 + over                            # halbe Länge entlang des Firsts
        r = a * math.tan(math.radians(pitch))
        loc = (lambda u, v: (u, v)) if along_y else (lambda u, v: (v, u))   # u quer, v entlang
        def P(u, v, zz):
            x, y = loc(u, v); wx, wy = self.w(x, y); return (wx, wy, zz)
        v = [P(-a, -b, zb), P(a, -b, zb), P(0, -b, zb + r), P(-a, b, zb), P(a, b, zb), P(0, b, zb + r)]
        f = [(0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)]
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        add(name, me, mat_roof)
        for k, s in enumerate((-1, 1)):                                 # Giebelfelder in Wandmaterial, 2 cm vor dem Dach
            bb = (b - over + 0.02) * s
            gv = [P(-a + over, bb, zb), P(a - over, bb, zb), P(0, bb, zb + r * (a - over) / a)]
            gm = bpy.data.meshes.new(f"{name}_Giebel_{k}"); gm.from_pydata(gv, [], [(0, 1, 2) if s < 0 else (0, 2, 1)]); gm.update()
            add(f"{name.replace('_Dach', '')}_Giebel_{k}", gm, mat_gable)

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
