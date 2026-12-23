"""Babylon, Stufe C: Stufe B plus Tierreliefs an der Prozessionsstraße.

Neu gegenüber Stufe B:
- Prozessionsmauern (glasiert, 9 m hoch, Annahme) beidseits der Straße vom Ischtar-Tor bis vor die Esagila
- Reliefplatten mit vereinfachten Silhouetten: Löwe, Stier, Mušḫuššu (wechselnd), 1,2–2,2 m hoch
  (Höhe laut Datensatz). Silhouetten sind schematisch, keine Nachbildung eines Originals.

Stufe B (unverändert übernommen):
- Stufe-A-Grundgerüst, Gelände und Wasser
- Ischtar-Tor mit Bogendurchgang und Rosettenfries; Pigmentband; Rampe; Zinnen; Palmen und Pappeln

Stufe A (Grundlage):
- Zinnen auf Stadtmauer, Südburg und Esagila (Sammelmesh je Gruppe)
- Glasurfries am Ischtar-Tor (Rosetten in Gold auf Blau, zwei Bänder je Turm)
- Pigmentband (rotocker) oben auf der Esagila-Mauer
- Rampe an der Südseite des Etemenanki
- Dattelpalmen und Pappeln (Platzhalter, prozedural) an Euphrat und Südburg
- Materialnamen für die Viewer-Textur-Zuordnung (LEHM, GLASUR, PAVING, PIGMENT)

Aufruf (bpy-Python, Blender 5.x Modul):
    python3 asien/babylon/skripte/build_stufe_c.py build asien/babylon/modell
    python3 asien/babylon/skripte/build_stufe_c.py render asien/babylon/renderings/stufe_c

Quelle der Maße: asien/babylon/daten/babylon_alles_komplett_v5.json.
Die Glasurreliefs sind Rosetten- und Bandmuster, keine Tierdarstellungen (Stufe C).
"""
import bpy, bmesh, math, json, sys, os, random
import numpy as np
from mathutils import Vector, Matrix

MODE = sys.argv[-2]
OUT = os.path.abspath(sys.argv[-1])
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "daten")
MODELL = os.path.join(HERE, "..", "modell")
BLEND = os.path.join(MODELL, "babylon_stufe_c.blend")
GLB = os.path.join(MODELL, "babylon_stufe_c.glb")

J = json.load(open(os.path.join(DATA, "babylon_alles_komplett_v5.json"), encoding="utf-8"))["ephesus_3d_master"]
S = {s["id"]: s for s in J["structures"]}
MAT_SRC = {m["id"]: m for m in J["pbr_materials"]}

from lage import STEP, X0, Y1, NX, NY, WALL_NS, WALL_EW, CITY_WALL_CENTER   # Raster und Mauer, siehe lage.py
DEM = np.loadtxt(os.path.join(DATA, "babylon_10m_dem.asc"), skiprows=6)
WATER_Z = 22.0
# Stadtmauer: Nordseite durch das Ischtar-Tor (y = 615; Koldewey Kap. VI: Tor war mit der inneren Stadtmauer verbunden).
# Nord-Süd-Länge 1600 m nach Koldewey Kap. XXV (Ostmauer 1,5–1,7 km), Ost-West 1400 m aus dem Datensatz (ANNAHME).
# Ischtar-Tor: Datensatz (-347,24 / 699,3) liegt im Umriss der Südburg. Verschoben vor die Südburg
# an die Straßenachse (Prozessionsstraße), Südkante der Südburg bei y = 637 m.
GATE_XY = (-310.0, 615.0)
from lage import RIVER_X, BRIDGE_X, SUEDBURG_XY   # Lagekorrekturen, siehe lage.py


def hz(x, y):
    fj = min(max((x - X0) / STEP, 0.0), NX - 1.001)
    fi = min(max((Y1 - y) / STEP, 0.0), NY - 1.001)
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
MATS["PIGMENT_ROT"] = pbr("PIGMENT_ROT", (0.56, 0.24, 0.16), 0.7)
MATS["RELIEF_GOLD"] = pbr("RELIEF_GOLD", (0.82, 0.62, 0.22), 0.35)
MATS["BAUM_BLATT"] = pbr("BAUM_BLATT", (0.23, 0.38, 0.14), 0.8)
MATS["BAUM_STAMM"] = pbr("BAUM_STAMM", (0.42, 0.33, 0.22), 0.9)
MATS["RELIEF_LOEWE"] = pbr("RELIEF_LOEWE", (0.80, 0.56, 0.20), 0.35)
MATS["PFLASTER_BREKZIE"] = pbr("PFLASTER_BREKZIE", (0.55, 0.24, 0.20), 0.55)   # rote Brekzie, weiß geädert (Koldewey Kap. V)


# ------------------------------------------------------------------ Geometrie-Helfer
def mesh_obj(name, bm, mat):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


FOTO_DIR = os.path.join(HERE, "..", "daten", "relieffotos")
# Blickrichtung des Tieres im Foto: True = nach rechts
FOTO_RECHTS = {"loewe": True, "stier": True, "muschhusch": False}
_FOTO_MATS = {}


def photo_mat(motiv):
    """Material mit Relieffoto (Wikimedia Commons, Lizenz siehe daten/relieffotos/LIZENZ.md)."""
    if motiv not in _FOTO_MATS:
        m = bpy.data.materials.new(f"RELIEFFOTO_{motiv.upper()}")
        m.use_nodes = True
        nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
        bsdf.inputs["Roughness"].default_value = 0.35
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(os.path.abspath(os.path.join(FOTO_DIR, f"relief_{motiv}.jpg")))
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        _FOTO_MATS[motiv] = m
    return _FOTO_MATS[motiv]


def photo_panel(bm, centre, z0, w, h, normal, walk, motiv, lift=0.03):
    """Fototafel vor einer Wand. normal zeigt zum Betrachter, walk = Laufrichtung des Tieres (2D)."""
    n = np.array(normal, float); n /= np.linalg.norm(n)
    right = np.array([-n[1], n[0]])            # rechts aus Sicht des Betrachters
    mirror = (float(np.dot(walk, right)) > 0) != FOTO_RECHTS[motiv]
    c = np.array(centre, float) + n * lift
    a, b = c - right * w / 2, c + right * w / 2
    vs = [bm.verts.new((a[0], a[1], z0)), bm.verts.new((b[0], b[1], z0)),
          bm.verts.new((b[0], b[1], z0 + h)), bm.verts.new((a[0], a[1], z0 + h))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.verify()
    us = (1, 0, 0, 1) if mirror else (0, 1, 1, 0)
    for loop, uu, vv in zip(f.loops, us, (0, 0, 1, 1)):
        loop[uv].uv = (uu, vv)


def photo_obj(name, bm, motiv):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(photo_mat(motiv))
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def vorlagen(bm, cx, cy, L, W, az, step, bw, depth, H, sink=0.5, gap=None, depth2=None):
    """Wandvorlagen oder Türme an der Außenseite eines Mauerrechtecks (Außenfläche bei ±W/2 bzw. ±L/2).
    step = Abstand, bw = Breite entlang der Mauer, depth = Vorsprung, H = Höhe. gap=(x, y, r): dort keine."""
    u = axis(az); v = np.array([-u[1], u[0]]); c = np.array([cx, cy], float)
    def frei(p):
        return gap is None or float(np.linalg.norm(p - np.array(gap[:2]))) > gap[2]
    k = 0
    for side in (-1, 1):
        for laenge, quer, a, b in ((L, W, u, v), (W, L, v, u)):
            s_ = -laenge / 2 + step / 2
            while s_ < laenge / 2:
                d = depth if (depth2 is None or k % 2 == 0) else depth2   # depth2: abwechselnd kleinere Türme
                k += 1
                p = c + s_ * a + side * (quer / 2 + d / 2) * b
                if frei(p):
                    pts = rect_pts(p[0], p[1], bw, d, az) if a is u else rect_pts(p[0], p[1], d, bw, az)
                    add_prism(bm, pts, hz(p[0], p[1]) - sink, H)
                s_ += step


def rect_pts(cx, cy, L, W, az):
    u = axis(az)
    v = np.array([-u[1], u[0]])
    c = np.array([cx, cy], float)
    return [c + sx * L / 2 * u + sy * W / 2 * v for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def add_prism(bm, pts, z0, H):
    bot = [bm.verts.new((p[0], p[1], z0)) for p in pts]
    top = [bm.verts.new((p[0], p[1], z0 + H)) for p in pts]
    bm.faces.new(bot[::-1])
    bm.faces.new(top)
    for k in range(4):
        a, b = k, (k + 1) % 4
        bm.faces.new((bot[a], bot[b], top[b], top[a]))


def prism(name, pts, z0, H, mat):
    bm = bmesh.new()
    add_prism(bm, pts, z0, H)
    return mesh_obj(name, bm, mat)


def box(name, cx, cy, z0, L, W, H, az, mat):
    return prism(name, rect_pts(cx, cy, L, W, az), z0, H, mat)


def ring(name, cx, cy, L, W, t, H, az, mat, seg=40.0, sink=0.5, zinnen=False, gap=None):
    """Hohler Rechteckring. Lange Seiten entlang L, Stücke höchstens seg lang, je auf dem Gelände.
    zinnen=True setzt auf jedes Stück Zinnen (ein Sammelmesh pro Ring)."""
    u = axis(az)
    v = np.array([-u[1], u[0]])
    c = np.array([cx, cy], float)
    merl = bmesh.new() if zinnen else None
    out = []

    def piece(pname, p, Lp, Wp, along_u):
        # Lp entlang u, Wp entlang v; Zinnen sitzen auf der Länge des Stücks
        z = hz(p[0], p[1]) - sink
        out.append(box(pname, p[0], p[1], z, Lp, Wp, H, az, mat))
        if zinnen:
            length = Lp if along_u else Wp
            dirv = u if along_u else v
            am = az if along_u else az + 90
            n = max(1, int(length // 5)); st = length / n
            for k in range(n):
                s = -length / 2 + st * (k + 0.5)
                mp = p + s * dirv
                add_prism(merl, rect_pts(mp[0], mp[1], 2.0, t * 0.8, am), z + H, 1.6)

    n = max(1, math.ceil(L / seg)); part = L / n
    # gap=(x, y, halb): Wandstücke entlang der langen Seiten, die die Toröffnung schneiden, entfallen
    gs = None if gap is None else float((np.array(gap[:2], float) - c) @ u)
    gv = None if gap is None else float((np.array(gap[:2], float) - c) @ v)
    for side in (-1, 1):
        for k in range(n):
            s = -L / 2 + part * (k + 0.5)
            a0, a1 = s - part / 2, s + part / 2
            spans = [(a0, a1)]
            # Torseite: Stück an der Toröffnung abschneiden, damit die Mauer direkt an die Tortürme anschließt
            if gs is not None and abs(gv - side * W / 2) < 40.0 and a1 > gs - gap[2] and a0 < gs + gap[2]:
                spans = [(a0, min(a1, gs - gap[2])), (max(a0, gs + gap[2]), a1)]
            for j, (b0, b1) in enumerate(spans):
                if b1 - b0 < 0.5:
                    continue
                p = c + (b0 + b1) / 2 * u + side * (W / 2 - t / 2) * v
                piece(f"{name}_lang{side}_{k}_{j}", p, b1 - b0, t, True)
    n = max(1, math.ceil((W - 2 * t) / seg)); part = (W - 2 * t) / n
    for side in (-1, 1):
        for k in range(n):
            s = -(W - 2 * t) / 2 + part * (k + 0.5)
            p = c + side * (L / 2 - t / 2) * u + s * v
            piece(f"{name}_quer{side}_{k}", p, t, part, False)
    if zinnen:
        mesh_obj(f"{name}_Zinnen", merl, mat)
    return out


def add_profile_prism(bm, profile, x0, x1):
    """Geschlossenes Profil (Liste von (y, z)) in Ebene, entlang x von x0 bis x1 extrudiert."""
    a = [bm.verts.new((x0, y, z)) for y, z in profile]
    b = [bm.verts.new((x1, y, z)) for y, z in profile]
    n = len(profile)
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((a[k], a[j], b[j], b[k]))


def rot_to(normal):
    n = list(normal) + [0.0] * (3 - len(normal))
    return Vector((0, 0, 1)).rotation_difference(Vector(n)).to_matrix().to_4x4()


# ------------------------------------------------------------------ Gelände und Wasser
def build_terrain():
    bm = bmesh.new()
    for i in range(NY):
        for j in range(NX):
            bm.verts.new((X0 + STEP * j, Y1 - STEP * i, float(DEM[i, j])))
    bm.verts.ensure_lookup_table()
    for i in range(NY - 1):
        for j in range(NX - 1):
            a = bm.verts[i * NX + j]; b = bm.verts[i * NX + j + 1]
            c = bm.verts[(i + 1) * NX + j + 1]; d = bm.verts[(i + 1) * NX + j]
            bm.faces.new((a, b, c, d))
    mesh_obj("Gelaende", bm, MATS["BODEN"])


def build_water():
    box("Euphrat_Wasser", RIVER_X, Y1 - STEP * (NY - 1) / 2, WATER_Z - 0.05, STEP * (NY - 1), 156.0, 0.1, 0,   # L entlang Nord-Süd (Fehler bis 17.12.2026: Ost-West)
        MATS["MAT_EUPHRATES_WATER"])


# ------------------------------------------------------------------ Bauwerke
def build_structures():
    # BAB_01 Etemenanki: 7 Stufen, Glasur-Band je Stufe, Rampe an der Südseite
    e = S["BAB_01"]; cx, cy = e["local_x_m"], e["local_y_m"]; z0 = hz(cx, cy)
    # Maße nach Pedersén (2024), aus der Turmbau-Stele maßstäblich abgeleitet (Basis 91,5 m wie Wetzel 1938 / Schmid 1995):
    # Terrassenbreiten 91,5 / 80,5 / 71,0 / 61,5 / 51,2 / 40,3 m; Höhen 27,1–29,3 (Mittel 28,2) / 9,5 / 8,8 / 8,8 / 8,8 / 8,1 m;
    # Hochtempel 28,5 m breit, 20,4 m hoch. Pedersén nennt die Werte Projektionen, keine Baumaße.
    breiten = [91.5, 80.5, 71.0, 61.5, 51.2, 40.3]
    hoehen = [28.2, 9.5, 8.8, 8.8, 8.8, 8.1]
    zb = z0
    for i, (sz, hh) in enumerate(zip(breiten, hoehen)):
        box(f"BAB_01_stufe{i}", cx, cy, zb, sz, sz, hh - 1.0, 0, MATS[e["material_primary"]])
        box(f"BAB_01_glasur{i}", cx, cy, zb + hh - 1.0, sz + 0.1, sz + 0.1, 1.0, 0, MATS[e["material_accent"]])
        zb += hh
    tempel_b, tempel_h = 28.5, 20.4
    box("BAB_01_hochtempel", cx, cy, zb, tempel_b, tempel_b, tempel_h - 1.0, 0, MATS[e["material_accent"]])
    box("BAB_01_hochtempel_dach", cx, cy, zb + tempel_h - 1.0, tempel_b + 1.0, tempel_b + 1.0, 1.0, 0, MATS["RELIEF_GOLD"])
    bm = bmesh.new()
    s0 = breiten[0] / 2
    # Haupttreppe an der Südseite bis zur ersten Terrasse; Länge 58 m ist ANNAHME (Neigung wie zuvor, keine Quelle)
    ramp_profile = [(cy - s0 - 58.0, z0), (cy - s0, z0 + hoehen[0] - 1.0), (cy - s0, z0), ]
    add_profile_prism(bm, ramp_profile, cx - 6.0, cx + 6.0)
    mesh_obj("BAB_01_rampe", bm, MATS[e["material_primary"]])

    # BAB_02 Esagila: Ummauerung (Putz), Pigmentband oben, Zinnen, Cella
    e = S["BAB_02"]; cx, cy = e["local_x_m"], e["local_y_m"]
    ring("BAB_02_mauer", cx, cy, e["length_m"], e["width_m"], 6.0, e["height_m"], e["azimuth_deg"], MATS[e["material_accent"]], seg=1e9, zinnen=True)
    ring("BAB_02_pigmentband", cx, cy, e["length_m"] + 0.4, e["width_m"] + 0.4, 6.4, 0.5, e["azimuth_deg"], MATS["PIGMENT_ROT"], seg=1e9, sink=-(e["height_m"] - 0.5))
    box("BAB_02_cella", cx, cy, hz(cx, cy) - 0.5, 40.0, 24.0, e["height_m"], e["azimuth_deg"], MATS[e["material_primary"]])
    bm = bmesh.new()   # Vorlagen alle 6 m (Nischengliederung, ANNAHME), unter dem Pigmentband
    vorlagen(bm, cx, cy, e["length_m"], e["width_m"], e["azimuth_deg"], 6.0, 2.0, 0.8, e["height_m"] - 1.0)
    mesh_obj("BAB_02_vorlagen", bm, MATS[e["material_accent"]])

    # BAB_03 Ischtar-Tor: glasierte Türme mit Rosettenfries, Mittelteil
    g = S["BAB_03"]; cx, cy = GATE_XY
    az = g["azimuth_deg"] + 90   # Spannweite (45 m) quer zur Straße, Durchgang in Straßenrichtung (Datensatz: Azimut 350)
    L, W, H = g["length_m"], g["width_m"], g["height_m"]
    u = axis(az); v = np.array([-u[1], u[0]]); tw = 10.0
    rosette = bmesh.new(); gold = bmesh.new()

    def frieze(p, z_base, normal, half, along, span):
        """Rosettenreihe auf einer Fläche: Fläche liegt bei p + normal*half, Reihe läuft über span entlang 'along'."""
        n = max(1, int(span // 2.6))
        for band in (0.35, 0.70):
            z = z_base + H * band
            for k in range(n):
                t = -span / 2 + 1.3 + 2.6 * k
                q = p + t * along + normal * (half + 0.05)
                pos = Matrix.Translation((q[0], q[1], z)) @ rot_to(normal)
                bmesh.ops.create_cone(rosette, cap_ends=True, segments=10, radius1=0.85, radius2=0.85, depth=0.25, matrix=pos)
                q2 = p + t * along + normal * (half + 0.12)
                bmesh.ops.create_cone(gold, cap_ends=True, segments=8, radius1=0.35, radius2=0.35, depth=0.3,
                                      matrix=Matrix.Translation((q2[0], q2[1], z)) @ rot_to(normal))

    for side in (-1, 1):
        p = np.array([cx, cy]) + side * (L / 2 - tw / 2) * u
        z_base = hz(p[0], p[1]) - 0.5
        box(f"BAB_03_turm{side}", p[0], p[1], z_base, tw, W, H, az, MATS[g["material_primary"]])
        # Rosettenfries: Stirnflächen (±v, Breite tw) und die Außenseite des Turms (side*u, Breite W)
        frieze(p, z_base, v, W / 2, u, tw)
        frieze(p, z_base, -v, W / 2, u, tw)
        frieze(p, z_base, side * u, tw / 2, v, W)
    stier_bm = bmesh.new(); drache_bm = bmesh.new()
    for side in (-1, 1):
        p = np.array([cx, cy]) + side * (L / 2 - tw / 2) * u
        z_base = hz(p[0], p[1]) - 0.5
        walk = -side * u                       # Tiere laufen zum Durchgang (Annahme)
        for nv in (v, -v):
            for t in (-2.4, 2.4):
                c = p + t * u + nv * (W / 2)
                photo_panel(stier_bm, c, z_base + 3.0, 3.6, 2.6, nv, walk, "stier")
                photo_panel(drache_bm, c, z_base + H * 0.525 - 1.35, 3.6, 2.7, nv, walk, "muschhusch")
    photo_obj("BAB_03_relief_stier", stier_bm, "stier")
    photo_obj("BAB_03_relief_muschhusch", drache_bm, "muschhusch")
    mesh_obj("BAB_03_rosetten", rosette, MATS[g["material_accent"]])
    mesh_obj("BAB_03_rosetten_gold", gold, MATS["RELIEF_GOLD"])
    # Mittelteil mit Durchgang: zwei Pfeiler, Bogen (Profil in u-z, über die Tiefe W extrudiert)
    gz = hz(cx, cy) - 0.5
    opening = 10.0            # lichte Weite des Durchgangs (entlang u)
    pier = (L - 2 * tw - opening) / 2
    for side in (-1, 1):
        pp = np.array([cx, cy]) + side * (opening / 2 + pier / 2) * u
        box(f"BAB_03_pfeiler{side}", pp[0], pp[1], gz, pier, W * 0.9, 16.0, az, MATS[g["material_accent"]])
    arch_bm = bmesh.new()
    arch = [(-5.0, 10.0), (-3.54, 13.54), (0.0, 15.0), (3.54, 13.54), (5.0, 10.0), (5.0, 16.0), (-5.0, 16.0)]
    frame_pts = []
    for a, z in arch:
        frame_pts.append((a, z))
    b0, b1 = -W * 0.45, W * 0.45
    cc = np.array([cx, cy], float)
    v0 = [arch_bm.verts.new(tuple(cc + a * u + b0 * v) + (z + gz,)) for a, z in frame_pts]
    v1 = [arch_bm.verts.new(tuple(cc + a * u + b1 * v) + (z + gz,)) for a, z in frame_pts]
    n_ = len(frame_pts)
    arch_bm.faces.new(v0[::-1])
    arch_bm.faces.new(v1)
    for k in range(n_):
        j = (k + 1) % n_
        arch_bm.faces.new((v0[k], v0[j], v1[j], v1[k]))
    mesh_obj("BAB_03_bogen", arch_bm, MATS[g["material_accent"]])

    # BAB_04 Südburg: Ringmauer mit Zinnen, Thronsaal-Block
    p = S["BAB_04"]; cx, cy = SUEDBURG_XY   # Lage verschoben, siehe lage.py
    ring("BAB_04_mauer", cx, cy, p["length_m"], p["width_m"], 10.0, p["height_m"], p["azimuth_deg"], MATS[p["material_primary"]], seg=20.0, zinnen=True)
    box("BAB_04_thronsaal", cx, cy, hz(cx, cy) - 0.5, 60.0, 30.0, 16.0, p["azimuth_deg"], MATS[p["material_primary"]])
    bm = bmesh.new()   # Vorlagen alle 8 m (Nischengliederung, ANNAHME)
    vorlagen(bm, cx, cy, p["length_m"], p["width_m"], p["azimuth_deg"], 8.0, 3.0, 1.2, p["height_m"] - 1.0)
    mesh_obj("BAB_04_vorlagen", bm, MATS[p["material_primary"]])
    # zwei Innenmauern teilen die Anlage in Höfe (Abstand zum Thronsaal eingehalten)
    for dx in (-45.0, 45.0):
        box(f"BAB_04_innenmauer{dx:+.0f}", cx + dx, cy, hz(cx + dx, cy) - 0.5, 230.0, 5.0, 12.0, 0, MATS[p["material_primary"]])

    # BAB_05 Stadtbefestigung (Lage ANNAHME): innere Hauptmauer und äußere Vormauer, beide mit Zinnen
    w = S["BAB_05"]; cx, cy = CITY_WALL_CENTER
    # Maße nach Koldewey, The Excavations at Babylon (1914), Kap. XXV: Doppelmauer, Zwischenraum 7,2 m;
    # Hauptmauer 6,5 m dick, Türme 9,5 m breit alle 18,1 m, abwechselnd 11,4 m und 8,06 m tief;
    # zweite Mauer 3,72 m dick, Türme 5,1 m breit alle 20,5 m, 5,8 m tief. Türme springen nach außen vor (ANNAHME).
    L1, W1 = WALL_EW, WALL_NS   # Pedersén 2021, siehe lage.py
    off2 = 2 * (7.2 + 3.72)
    g = (GATE_XY[0], GATE_XY[1], 22.0); gt = (GATE_XY[0], GATE_XY[1], 30.0)
    ring("Stadtmauer_innen", cx, cy, L1, W1, 6.5, w["height_m"], 90, MATS[w["material_primary"]], seg=40.0, zinnen=True, gap=g)
    ring("Stadtmauer_aussen", cx, cy, L1 + off2, W1 + off2, 3.72, 10.0, 90, MATS[w["material_accent"]], seg=40.0, zinnen=True, gap=g)
    bm = bmesh.new()
    vorlagen(bm, cx, cy, L1, W1, 90, 18.1, 9.5, 11.4 - 6.5, w["height_m"] + 4.0, gap=gt, depth2=8.06 - 6.5)
    mesh_obj("Stadtmauer_tuerme", bm, MATS[w["material_primary"]])
    bm = bmesh.new()
    vorlagen(bm, cx, cy, L1 + off2, W1 + off2, 90, 20.5, 5.1, 5.8 - 3.72, 13.0, gap=gt)
    mesh_obj("Stadtmauer_tuerme_aussen", bm, MATS[w["material_accent"]])

    # BAB_06 Euphrat-Brücke: Widerlager und Mittelpfeiler, Fahrbahn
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
    for r in J["road_axes"]:
        pts = [(w["x"], w["y"], w["z"]) for w in r["waypoints_local"]]
        road(r["id"], pts, r["width_m"], MATS[r["material"]])


# ------------------------------------------------------------------ Bäume (prozedural, Platzhalter)
def blob(bm, x, y, z, r, rnd):
    res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0,
                                     matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((r, r, r * 0.8, 1)))
    c = Vector((x, y, z))
    for vv in res["verts"]:
        vv.co = c + (vv.co - c) * (1.0 + rnd.uniform(-0.2, 0.2))


def make_palm(x, y, rnd):
    z0 = hz(x, y)
    h = rnd.uniform(8.0, 12.0)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=0.38, radius2=0.22, depth=h,
                          matrix=Matrix.Translation((x, y, z0 + h / 2)))
    crown = z0 + h
    for k in range(9):
        ang = k * (2 * math.pi / 9) + rnd.uniform(-0.2, 0.2)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        tilt = math.radians(rnd.uniform(35, 55))
        dirv = Vector((d.x * math.cos(tilt), d.y * math.cos(tilt), -math.sin(tilt)))
        L = rnd.uniform(4.5, 6.0)
        mid = Vector((x, y, crown)) + dirv * L / 2
        mat = rot_to(dirv.normalized())
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.45, radius2=0.05, depth=L,
                              matrix=Matrix.Translation(mid) @ mat)
    return mesh_obj(f"Baum_Palme_{int(x)}_{int(y)}", bm, MATS["BAUM_BLATT"])


def make_poplar(x, y, rnd):
    z0 = hz(x, y)
    h = rnd.uniform(5.0, 7.0)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.25, radius2=0.12, depth=h,
                          matrix=Matrix.Translation((x, y, z0 + h / 2)))
    blob(bm, x, y, z0 + h + 2.0, rnd.uniform(2.2, 2.8), rnd)
    return mesh_obj(f"Baum_Pappel_{int(x)}_{int(y)}", bm, MATS["BAUM_BLATT"])


def baum_frei(x, y):
    """Kein Baum in der Südburg, auf der Prozessionsstraße oder in der Stadtmauer."""
    sx, sy = SUEDBURG_XY
    if abs(x - sx) < 95 + 8 and abs(y - sy) < 140 + 8:
        return False
    for (x0, y0), (x1, y1) in list(zip(LOEWEN_PTS[:-1], LOEWEN_PTS[1:])) + [(PROC_START, PROC_MID[0]), (PROC_MID[0], PROC_END)]:
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - x0 - t * dx, y - y0 - t * dy) < WALL_OFFSET + 6:
            return False
    cx, cy = CITY_WALL_CENTER
    for half in (WALL_NS / 2, WALL_NS / 2 + 10.92):
        if abs(abs(y - cy) - half) < 12 or abs(abs(x - cx) - (WALL_EW / 2 + (half - WALL_NS / 2))) < 12:
            return False
    return True


def build_trees():
    rnd = random.Random(7)
    # Dattelpalmen am Euphrat-Ufer (beidseits des Flussbetts)
    placed = 0
    while placed < 40:
        x = RIVER_X + rnd.choice((-1, 1)) * rnd.uniform(90, 170)
        y = rnd.uniform(-900, 900)
        if hz(x, y) < WATER_Z + 2.0 or not baum_frei(x, y):
            continue
        make_palm(x, y, rnd); placed += 1
    # Palmen im Umkreis der Südburg (ANNAHME, Lage siehe lage.py)
    placed = 0
    while placed < 10:
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(130, 210)
        x, y = SUEDBURG_XY[0] + r * math.cos(a), SUEDBURG_XY[1] + r * math.sin(a) * 1.3
        if hz(x, y) < WATER_Z + 2.0 or not baum_frei(x, y):
            continue
        make_palm(x, y, rnd); placed += 1
    # Pappeln/Weiden entlang des Flussufers
    for _ in range(25):
        x = RIVER_X + rnd.choice((-1, 1)) * rnd.uniform(70, 110)
        y = rnd.uniform(-900, 900)
        if hz(x, y) < WATER_Z + 1.0 or not baum_frei(x, y):
            continue
        make_poplar(x, y, rnd)


# ------------------------------------------------------------------ Prozessionsmauern und Tierreliefs
# Silhouetten in der Ebene (a entlang der Blickrichtung, z Höhe), Maße in m, Figur ca. 1,6 m hoch.
# Schematische Umrisse, keine Nachbildung eines Originals.
FIG = {
    "Loewe": [(0.0, 0.9), (-0.2, 1.2), (-0.05, 1.2), (0.1, 0.95), (0.6, 1.05), (1.2, 1.1), (1.45, 1.15), (1.6, 1.45),
              (1.7, 1.6), (1.95, 1.5), (2.15, 1.35), (2.2, 1.25), (2.0, 1.15), (1.85, 1.0), (1.8, 0.6), (1.85, 0.0),
              (1.6, 0.0), (1.6, 0.55), (1.45, 0.7), (1.0, 0.7), (0.9, 0.0), (0.7, 0.0), (0.7, 0.6), (0.5, 0.65),
              (0.2, 0.6), (0.0, 0.4), (-0.1, 0.0), (-0.3, 0.0)],
    "Stier": [(0.0, 1.0), (0.3, 1.1), (0.9, 1.15), (1.2, 1.45), (1.4, 1.3), (1.7, 1.0), (1.9, 1.05), (2.05, 1.35),
              (2.0, 1.0), (2.1, 0.7), (2.0, 0.6), (1.8, 0.65), (1.7, 0.0), (1.5, 0.0), (1.5, 0.6), (1.1, 0.6),
              (1.0, 0.0), (0.8, 0.0), (0.8, 0.6), (0.4, 0.6), (0.3, 0.0), (0.1, 0.0), (0.1, 0.6), (0.0, 0.7)],
    "Muschhusch": [(0.0, 1.2), (0.3, 1.3), (0.9, 1.25), (1.3, 1.2), (1.6, 1.5), (1.8, 1.9), (2.0, 2.0), (2.3, 1.8),
                   (2.45, 1.6), (2.4, 1.45), (2.2, 1.5), (2.0, 1.3), (1.9, 1.0), (1.8, 0.4), (1.9, 0.0), (1.6, 0.0),
                   (1.5, 0.5), (1.1, 0.9), (0.9, 0.2), (0.6, 0.0), (0.4, 0.0), (0.5, 0.9), (0.3, 1.0), (0.0, 1.0)],
}
FIG_ORDER = ["Loewe", "Stier", "Muschhusch"]
FIG_HEIGHT = 1.6          # Höhe laut Datensatz 1,2–2,2 m; Mitte des Bereichs
# Löwenstraße nach Koldewey (1914), Kap. V: nördlich des Ischtar-Tors, zwei Friese von je 180 m,
# Mauern 7 m dick, Löwen je ca. 2 m lang. Achse = Datensatz-Straße ROAD_PROCESSIONAL_WAY_BAB (18 m breit).
LOEWEN_PTS = [(-317.9, 632.0), (-347.24, 699.3), (-362.9, 804.7)]   # ab Torfront nach Norden, 180 m
WALL_OFFSET = 9.0 + 3.5   # Mauermitte: halbe Straßenbreite (18 m) + halbe Mauerdicke
WALL_H = 9.0              # ANNAHME (keine Höhe bei Koldewey)
WALL_T = 7.0              # Koldewey Kap. V
FIG_STEP = 3.0            # 180 m / 60 Löwen je Seite
BREKZIE_B = 2.0           # Breite der Brekzie-Randstreifen (ANNAHME; Plattengröße 0,66 m nach Koldewey)
PROC_START = (-298.0, 587.0)   # 30 m südlich des Ischtar-Tors, Richtung Esagila
PROC_END = (-19.6, 34.8)       # 40 m vor dem Esagila-Mittelpunkt
PROC_MID = [(-187.7, 333.0)]


def add_fig(bm, poly, origin, along, nrm, z0, scale, depth):
    """Silhouette in der Ebene (along, z) an origin, um depth nach nrm extrudiert."""
    xs = [p[0] for p in poly]
    cx = (max(xs) + min(xs)) / 2
    base = origin - np.array([0, 0, 0])
    a_vec = np.array([along[0], along[1]])
    n_vec = np.array([nrm[0], nrm[1]])
    front, back = [], []
    for a, zz in poly:
        p2 = base[:2] + (a - cx) * scale * a_vec
        z = z0 + zz * scale
        front.append(bm.verts.new((p2[0], p2[1], z)))
        q2 = p2 + depth * n_vec
        back.append(bm.verts.new((q2[0], q2[1], z)))
    n = len(poly)
    bm.faces.new(front[::-1])
    bm.faces.new(back)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((front[k], front[j], back[j], back[k]))


def build_processional_reliefs():
    """Löwenstraße nördlich des Ischtar-Tors (Koldewey 1914, Kap. V): glasierte Mauern mit Löwenfries auf der
    Innenseite, Pflaster aus Kalksteinplatten (Mitte) und roter Brekzie (Ränder)."""
    pts = LOEWEN_PTS
    walls = bmesh.new(); loewen = bmesh.new(); brekzie = bmesh.new(); kalk = bmesh.new()
    for k in range(len(pts) - 1):
        p = np.array(pts[k], float); q = np.array(pts[k + 1], float)
        d = q - p; L = float(np.linalg.norm(d)); dn = d / L
        nrm = np.array([-dn[1], dn[0]])
        az = math.degrees(math.atan2(dn[0], dn[1]))
        for side in (-1, 1):
            off = side * WALL_OFFSET * nrm
            mid = (p + q) / 2 + off
            add_prism(walls, rect_pts(mid[0], mid[1], L + WALL_T, WALL_T, az), hz(mid[0], mid[1]) - 0.5, WALL_H)
            # Pflaster in 5-m-Stücken, jeweils auf Geländehöhe (Datensatz-Straße liegt teils unter dem Gelände)
            n_st = max(1, math.ceil(L / 5.0)); st = L / n_st
            for j in range(n_st):
                c0 = p + dn * (st * (j + 0.5))
                if side == -1:   # Kalksteinplatten in der Mitte
                    add_prism(kalk, rect_pts(c0[0], c0[1], st + 0.3, 18.0 - 2 * BREKZIE_B, az), hz(c0[0], c0[1]) + 0.1, 0.4)
                ms = c0 + side * (9.0 - BREKZIE_B / 2) * nrm   # Brekzie-Randstreifen
                add_prism(brekzie, rect_pts(ms[0], ms[1], st + 0.3, BREKZIE_B, az), hz(ms[0], ms[1]) + 0.1, 0.4)
            inner = -side * nrm
            s_pos = FIG_STEP / 2
            while s_pos < L:
                c = p + dn * s_pos + off
                zb = hz(c[0], c[1]) - 0.5
                face = c + inner * (WALL_T / 2)
                photo_panel(loewen, face, zb + 1.6, FIG_STEP - 0.1, 2.0, inner, -dn, "loewe")   # Löwen laufen zum Tor (ANNAHME)
                s_pos += FIG_STEP
    mesh_obj("Prozessionsmauer", walls, MATS["MAT_GLAZED_BRICK_BABYLON"])
    mesh_obj("Prozessionspflaster_Brekzie", brekzie, MATS["PFLASTER_BREKZIE"])
    mesh_obj("Prozessionspflaster_Kalkstein", kalk, MATS["MAT_LIMESTONE_PAVING_BABYLON"])
    photo_obj("Prozessionsreliefs_Loewen", loewen, "loewe")


# ------------------------------------------------------------------ Licht und Kameras
def make_world():
    w = bpy.data.worlds.new("Welt")
    w.use_nodes = True
    bpy.context.scene.world = w
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.6, 0.7, 0.85, 1.0)
    bg.inputs[1].default_value = 0.35


CAM_OVERRIDE = {"CAM_BAB_02_ISHTAR_GATE_PROCESSION": ((-300.0, 500.0, 38.0), (-310.0, 615.0, 38.0)),
                "CAM_BAB_03_EUPHRATES_PALACE_OVERVIEW": ((-900.0, 300.0, 110.0), (-420.0, 450.0, 30.0))}


EXTRA_CAMS = [
    {"id": "CAM_PROZESSION", "location_local": [-360.0, 792.0, hz(-360.0, 792.0) + 2.5], "target_local": [-318.0, 630.0, hz(-318.0, 630.0) + 6.0], "lens_mm": 28.0},
    {"id": "CAM_GESAMT", "location_local": [900.0, -2600.0, 1500.0], "target_local": [-473.0, -235.0, 0.0], "lens_mm": 35.0},
    {"id": "CAM_STADTMAUER", "location_local": [-170.0, 700.0, 45.0], "target_local": [-300.0, 615.0, 30.0], "lens_mm": 30.0},
    {"id": "CAM_PROZESS_OBEN", "location_local": [-330.0, 700.0, 300.0], "target_local": [-336.0, 712.0, 0.0], "lens_mm": 35.0},
]


def build_cameras_and_sun():
    for c in J["camera_presets"] + EXTRA_CAMS:
        loc, tgt = (Vector(x) for x in CAM_OVERRIDE.get(c["id"], (c["location_local"], c["target_local"])))
        cd = bpy.data.cameras.new(c["id"]); cd.lens = c["lens_mm"]; cd.clip_end = 10000.0   # ganze Stadt sichtbar
        ob = bpy.data.objects.new(c["id"], cd)
        bpy.context.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sd = bpy.data.lights.new("Sonne", "SUN")
    bpy.context.collection.objects.link(bpy.data.objects.new("Sonne", sd))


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
    sun.data.color = (1.0, 0.85 + 0.0001 * (k - 4000), 0.7 + 0.00006 * (k - 3000))
    sun.data.energy = p["sun_intensity_blender"]


# ------------------------------------------------------------------ Lauf
def build():
    make_world()
    build_terrain()
    build_water()
    build_structures()
    build_roads()
    build_trees()
    build_processional_reliefs()
    build_cameras_and_sun()
    apply_light("LIGHT_BAB_HIGH_SUN")
    os.makedirs(MODELL, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", export_cameras=False, export_lights=False)
    print("Stufe C gebaut:", len(bpy.data.objects), "Objekte")


def ziegelverband():
    """Prozeduraler Ziegelverband (Läuferverband) für alle *BRICK*-Materialien, nur im Rendering.
    Ziegel 0,33 m lang, Lage 0,11 m (ANNAHME nach Standardformat), Fuge 1,5 cm."""
    for m in bpy.data.materials:
        pflaster = "PAVING" in m.name or "BREKZIE" in m.name
        if ("BRICK" not in m.name and not pflaster) or not m.use_nodes:
            continue
        nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
        if b is None or b.inputs["Base Color"].is_linked:
            continue
        base = tuple(b.inputs["Base Color"].default_value)
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
        comb = nt.nodes.new("ShaderNodeCombineXYZ"); br = nt.nodes.new("ShaderNodeTexBrick")
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        nt.links.new(sep.outputs["X"], add.inputs[0]); nt.links.new(sep.outputs["Y"], add.inputs[1])
        if pflaster:   # Aufsicht: Platten in x-y (Koldewey Kap. V: Kalkstein 1,05 m, Brekzie 0,66 m)
            nt.links.new(sep.outputs["X"], comb.inputs["X"]); nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
        else:
            nt.links.new(add.outputs[0], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
        nt.links.new(comb.outputs[0], br.inputs["Vector"])
        br.inputs["Scale"].default_value = 1.0
        plat = 0.66 if "BREKZIE" in m.name else 1.05
        br.inputs["Brick Width"].default_value = plat if pflaster else 0.33
        br.inputs["Row Height"].default_value = plat if pflaster else 0.11
        if pflaster:
            br.offset = 0.0
        br.inputs["Mortar Size"].default_value = 0.015
        br.inputs["Color1"].default_value = base
        br.inputs["Color2"].default_value = tuple(x * 0.85 for x in base[:3]) + (1.0,)
        br.inputs["Mortar"].default_value = tuple(x * 0.6 for x in base[:3]) + (1.0,)
        nt.links.new(br.outputs["Color"], b.inputs["Base Color"])


def render():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    ziegelverband()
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
        ("CAM_PROZESSION", "LIGHT_BAB_GOLDEN_WEST", "04_Prozessionsstrasse"),
        ("CAM_PROZESS_OBEN", "LIGHT_BAB_HIGH_SUN", "05_Prozessionsstrasse_Oben"),
        ("CAM_STADTMAUER", "LIGHT_BAB_HIGH_SUN", "06_Stadtmauer_Tor"),
        ("CAM_GESAMT", "LIGHT_BAB_HIGH_SUN", "07_Gesamtstadt"),
    ]
    only = os.environ.get("ONLY")
    for cam, light, tag in jobs:
        if only and only not in tag:
            continue
        sc.camera = bpy.data.objects[cam]
        apply_light(light)
        sc.render.filepath = os.path.join(OUT, f"stufe_c_{tag}.png")
        bpy.ops.render.render(write_still=True)
        print("gerendert:", sc.render.filepath)


if MODE == "render":
    render()
else:
    build()
