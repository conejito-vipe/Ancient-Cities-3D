"""Athen, Stufe B: Stufe A plus Texturen (CC0, ambientCG), Details und Vegetation.

Aufruf aus dem Repo-Wurzelordner:
    python3 europa/athen/skripte/build_stufe_b.py build     # erzeugt .blend und .glb
    python3 europa/athen/skripte/build_stufe_b.py render    # erzeugt Vorschaubilder

Daten:      europa/athen/daten/athen_alles_komplett_v5.json (Datensatz v5, keine Befunde)
Texturen:   europa/athen/daten/texturen (ambientCG, CC0, 512 px; Quellen in daten/README.md)
Pigmente:   Hex-Werte aus dem Datensatz (Abschnitt frescoes_and_wall_paintings)
Eigene Annahmen (nicht im Datensatz): Farben für Vegetation und Holz, Platzierung der Details.
Geländeform: Näherung aus Höhenpunkten (kein DEM), wie Stufe A.
"""
import bpy
import bmesh
import json
import math
import os
import random
import sys

import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.normpath(os.path.join(HERE, ".."))
DATA = os.path.join(CITY, "daten", "athen_alles_komplett_v5.json")
TEX_DIR = os.path.join(CITY, "daten", "texturen")
MODEL_DIR = os.path.join(CITY, "modell")
RENDER_DIR = os.path.join(CITY, "renderings", "stufe_b")
BLEND = os.path.join(MODEL_DIR, "athen_stufe_b.blend")
GLB = os.path.join(MODEL_DIR, "athen_stufe_b.glb")
MODE = sys.argv[1] if len(sys.argv) > 1 else "build"

J = json.load(open(DATA, encoding="utf-8"))["ephesus_3d_master"]
S = {s["id"]: s for s in J["structures"]}
# Unterstadt: Basishöhe aus dem Copernicus-DEM statt der synthetischen Datensatz-Höhe
# (20-%-Quantil auf Grundfläche + 30 m Rand; DSM misst stehende Bauten und Bäume mit).
# Datensatz: ATH_04 78, ATH_05 115, ATH_06 82, ATH_07 88, ATH_08 82 m. Akropolis bleibt beim Datensatz.
# Theater: Grundhöhe (Orchestra) aus dem DEM, der Zuschauerraum lehnt am Akropolis-Südhang.
ELEV_DEM = {"ATH_04": 59.1, "ATH_05": 90.8, "ATH_06": 77.8, "ATH_07": 62.5, "ATH_08": 65.8}
for _k, _z in ELEV_DEM.items():
    S[_k]["elevation_m"] = _z
# Lage nach ToposText (WGS84, umgerechnet wie der Datensatz; Hephaisteion dort 9 m neben dem Datensatz)
STOA_XY, STOA_Z = (-219.4, 390.0), 63.2       # Stoa des Attalos, 37.975003 N, 23.724200 E
THOLOS_XY = (-418.2, 375.6)                   # Tholos, 37.974874 N, 23.721934 E
BOULEUTERION_XY = (-430.0, 410.0)             # Bouleuterion, 37.975183 N, 23.721800 E
# Rechteckige Bauplätze: (x, y, halbe Breite x, halbe Länge y, Höhe); 6 m Rand, 25 m Übergang
EXTRA_PADS = [(STOA_XY[0], STOA_XY[1], 19.4 / 2, 116.5 / 2, STOA_Z)]
PBR = {m["id"]: m for m in J["pbr_materials"]}
BASE_Z = 78.0
PIGMENTS = J["frescoes_and_wall_paintings"]["styles_and_techniques"][0]["pigments"]

# Materialdefinitionen. "tex": CC0-Set aus daten/texturen, sonst "color" (Hex).
MAT_SPECS = {
    "marmor": {"tex": "marble", "scale": 2.0, "rough": 0.35},
    "kalk": {"tex": "rock_light", "scale": 3.0, "rough": 0.82},
    "fels": {"tex": "rock_light", "scale": 8.0, "rough": 0.82},
    "boden": {"tex": "ground", "scale": 14.0, "rough": 0.80, "tint": "#D8C49A"},
    "ziegel": {"color": PBR["MAT_TERRACOTTA_ROOF"]["base_color_hex"], "rough": 0.68},  # Terrakotta laut Datensatz
    "kies": {"tex": "gravel", "scale": 2.5, "rough": 0.78},
    "dunkel": {"tex": "rock_dark", "scale": 3.0, "rough": 0.52},
    "putz": {"tex": "plaster", "scale": 2.0, "rough": 0.72},
    # Polychromie: Pigmente aus dem Datensatz
    "blau": {"color": PIGMENTS[0]["hex"], "rough": 0.55},     # Ägyptisch Blau
    "rot": {"color": PIGMENTS[1]["hex"], "rough": 0.70},      # Zinnober / Roter Ocker
    # Vegetation und Holz: eigene Annahmen
    "olive": {"color": "#5E6B34", "rough": 0.85},
    "zypresse": {"color": "#2E4A2C", "rough": 0.85},
    "macchia": {"color": "#6B6B44", "rough": 0.90},
    "holz": {"color": "#4A3524", "rough": 0.80},
}
MATS = {}
_IMG = {}
# Materialnamen im glTF. Der Viewer leitet die Textur-Art aus dem Namen ab
# (Marble, Stone, Plaster, Strasse, Boden, Gelaende, Baum, Dach).
MAT_NAME = {
    "marmor": "Marble_Marmor", "kalk": "Stone_Kalk", "fels": "Fels_stone", "boden": "Boden",
    "ziegel": "Dach_Ziegel", "kies": "Strasse_Kies", "dunkel": "Stone_Dunkel", "putz": "Plaster_Putz",
    "blau": "Blau_Triglyphe", "rot": "Rot_Metope", "olive": "Olive_Laub", "zypresse": "Zypresse_Laub",
    "macchia": "Macchia_Strauch", "holz": "Holz_Stamm",
}

LIGHT_RGB = {
    "LIGHT_ATH_MORNING": (1.0, 0.95, 0.88),
    "LIGHT_ATH_GOLDEN": (1.0, 0.72, 0.45),
    "LIGHT_ATH_MIDDAY": (1.0, 0.97, 0.93),
}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def load_img(path, colorspace):
    if path not in _IMG:
        img = bpy.data.images.load(path, check_existing=True)
        img.colorspace_settings.name = colorspace
        _IMG[path] = img
    return _IMG[path]


def get_mat(key):
    if key in MATS:
        return MATS[key]
    spec = MAT_SPECS[key]
    mat = bpy.data.materials.new(MAT_NAME[key])
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = spec["rough"]
    if "tex" in spec:
        t = spec["tex"]
        c = nodes.new("ShaderNodeTexImage")
        c.image = load_img(os.path.join(TEX_DIR, f"{t}_color.jpg"), "sRGB")
        if "tint" in spec:                                   # Farbton über Multiplikation
            mx = nodes.new("ShaderNodeMixRGB")
            mx.blend_type = "MULTIPLY"
            mx.inputs[0].default_value = 1.0
            mx.inputs[2].default_value = (*hex_rgb(spec["tint"]), 1.0)
            links.new(c.outputs["Color"], mx.inputs[1])
            links.new(mx.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            links.new(c.outputs["Color"], bsdf.inputs["Base Color"])
        n = nodes.new("ShaderNodeTexImage")
        n.image = load_img(os.path.join(TEX_DIR, f"{t}_normal.jpg"), "Non-Color")
        nm = nodes.new("ShaderNodeNormalMap")
        links.new(n.outputs["Color"], nm.inputs["Color"])
        links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
        r = nodes.new("ShaderNodeTexImage")
        r.image = load_img(os.path.join(TEX_DIR, f"{t}_rough.jpg"), "Non-Color")
        links.new(r.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Base Color"].default_value = (*hex_rgb(spec["color"]), 1.0)
    MATS[key] = mat
    return mat


def theta_for(az_deg):
    """Drehwinkel, sodass die lokale X-Achse (Längsachse) in Richtung des Azimuts zeigt."""
    return math.radians(90.0 - az_deg)


def perimeter(L, W, m, n_long, n_short):
    pts = []
    xs = [-L / 2 + m + i * (L - 2 * m) / (n_long - 1) for i in range(n_long)]
    ys = [-W / 2 + m + j * (W - 2 * m) / (n_short - 1) for j in range(n_short)]
    for x in xs:
        pts += [(x, -W / 2 + m), (x, W / 2 - m)]
    for y in ys[1:-1]:
        pts += [(-L / 2 + m, y), (L / 2 - m, y)]
    return pts


def uv_box(me, scale, planar=False):
    """UV-Projektion in Weltmaßen: Würfelprojektion je Fläche, bei planar=True von oben.
    Entfernt zusätzlich lose Eckpunkte."""
    bm = bmesh.new()
    bm.from_mesh(me)
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for loop in f.loops:
            p = loop.vert.co
            if planar or ax == 2:
                u, v = p.x, p.y
            elif ax == 0:
                u, v = p.y, p.z
            else:
                u, v = p.x, p.z
            loop[uvl].uv = (u / scale, v / scale)
    bm.to_mesh(me)
    bm.free()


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

    def cone(self, x, y, r, z0, z1, n=7):
        ring = [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z0)
                for k in range(n)]
        b = self._add(ring + [(x, y, z1)])
        for k in range(n):
            self._face([b + k, b + (k + 1) % n, b + n])
        self._face([b + k for k in range(n)])

    def sphere(self, x, y, z, r, nu=8, nv=5):
        pts = []
        for iv in range(nv + 1):
            phi = math.pi * iv / nv
            for iu in range(nu):
                th = 2 * math.pi * iu / nu
                pts.append((x + r * math.sin(phi) * math.cos(th),
                            y + r * math.sin(phi) * math.sin(th),
                            z + r * math.cos(phi)))
        b = self._add(pts)
        for iv in range(nv):
            for iu in range(nu):
                a = b + iv * nu + iu
                c = b + iv * nu + (iu + 1) % nu
                self._face([a, c, c + nu, a + nu])

    def gable(self, x0, x1, hw, z_eave, z_ridge, over=0.6):
        h = hw + over
        b = self._add([(x0, -h, z_eave), (x0, h, z_eave), (x0, 0, z_ridge),
                       (x1, -h, z_eave), (x1, h, z_eave), (x1, 0, z_ridge)])
        self._face([b + 0, b + 1, b + 2])
        self._face([b + 3, b + 5, b + 4])
        self._face([b + 0, b + 2, b + 5, b + 3])
        self._face([b + 1, b + 4, b + 5, b + 2])

    def arc(self, r0, r1, z0, z1, a0, a1, seg=24):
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
            self._face([i + 2, i + 3, j + 3, j + 2])
            self._face([i + 1, j + 1, j + 3, i + 3])
            self._face([i + 0, i + 2, j + 2, j + 0])
        last = b + 4 * seg
        self._face([b + 0, b + 1, b + 3, b + 2])
        self._face([last + 0, last + 2, last + 3, last + 1])

    def finish(self, name, coll):
        out = []
        for key, (verts, faces) in self.groups.items():
            if not verts:
                continue
            me = bpy.data.meshes.new(f"{name}_{MAT_NAME[key]}")
            me.from_pydata(verts, [], faces)
            me.update()
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bm.to_mesh(me)
            bm.free()
            me.materials.append(get_mat(key))
            if "tex" in MAT_SPECS[key]:
                uv_box(me, MAT_SPECS[key]["scale"])
            ob = bpy.data.objects.new(me.name, me)
            coll.objects.link(ob)
            out.append(ob)
        return out


# ------------------------------------------------------------------ Gelände
DEM_FILE = os.path.join(CITY, "daten", "athen_dem_10m.asc")
_DEM = None


def load_dem():
    """Copernicus-DEM (GLO-30), umgerechnet auf das 10-m-Raster des Datensatzes.
    Erzeugt von skripte/make_dem_athen.py. Zeilen im Dateikopf: Nord zuerst, hier Süd zuerst."""
    global _DEM
    if _DEM is None:
        with open(DEM_FILE, encoding="ascii") as f:
            hdr = {}
            for _ in range(6):
                k, v = f.readline().split()
                hdr[k.lower()] = float(v)
            rows = [[float(v) for v in ln.split()] for ln in f if ln.strip()]
        _DEM = np.array(rows, dtype=float)[::-1]
        assert _DEM.shape == (int(hdr["nrows"]), int(hdr["ncols"]))
    return _DEM


def height(X, Y):
    """Geländehöhe in m ü. NN: DEM, bilinear abgetastet, danach Bauplätze auf Basishöhe."""
    Z = load_dem()
    ny, nx = Z.shape
    fx = np.clip((np.asarray(X, dtype=float) + 1000.0) / 10.0, 0, nx - 1.000001)
    fy = np.clip((np.asarray(Y, dtype=float) + 900.0) / 10.0, 0, ny - 1.000001)
    i, j = np.floor(fx).astype(int), np.floor(fy).astype(int)
    tx, ty = fx - i, fy - j
    z = (Z[j, i] * (1 - tx) * (1 - ty) + Z[j, i + 1] * tx * (1 - ty)
         + Z[j + 1, i] * (1 - tx) * ty + Z[j + 1, i + 1] * tx * ty)
    return apply_pads(X, Y, z)


def apply_pads(X, Y, Z):
    for s in S.values():
        R = 0.5 * math.hypot(s["length_m"], s["width_m"]) + 6.0
        d = np.sqrt((X - s["local_x_m"]) ** 2 + (Y - s["local_y_m"]) ** 2)
        w = np.clip((R + 25.0 - d) / 25.0, 0.0, 1.0)
        Z = Z * (1.0 - w) + s["elevation_m"] * w
    for px, py, hx, hy, pz in EXTRA_PADS:
        d = np.hypot(np.maximum(np.abs(X - px) - hx, 0.0), np.maximum(np.abs(Y - py) - hy, 0.0))
        w = np.clip((6.0 + 25.0 - d) / 25.0, 0.0, 1.0)
        Z = Z * (1.0 - w) + pz * w
    return Z


def terrain(coll):
    """Gelände in zwei Teilen: Fels (über 118 m) und Boden, getrennt nach Flächenmittel."""
    xs = np.arange(-1000, 1200 + 0.5, 10.0)   # 221 Spalten, wie Datensatz
    ys = np.arange(-900, 1000 + 0.5, 10.0)    # 191 Zeilen, wie Datensatz
    X, Y = np.meshgrid(xs, ys)
    Z = height(X, Y)
    nx, ny = len(xs), len(ys)
    verts = [(float(X[j, i]), float(Y[j, i]), float(Z[j, i])) for j in range(ny) for i in range(nx)]
    fels, boden = [], []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            zavg = (Z[j, i] + Z[j, i + 1] + Z[j + 1, i + 1] + Z[j + 1, i]) / 4.0
            (fels if zavg > 118.0 else boden).append((a, a + 1, a + nx + 1, a + nx))
    out = []
    for key, faces in (("boden", boden), ("fels", fels)):
        if not faces:
            continue
        me = bpy.data.meshes.new("Gelaende_Boden" if key == "boden" else "Akropolis_Fels")
        me.from_pydata(verts, [], faces)
        me.update()
        me.materials.append(get_mat(key))
        uv_box(me, MAT_SPECS[key]["scale"], planar=True)
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(me.name, me)
        coll.objects.link(ob)
        out.append(ob)
    return out


def road(name, wps, width, coll):
    # Polylinie alle 8 m abtasten, Höhe aus dem Gelände (nach Bauplätzen)
    src = [(w["x"], w["y"]) for w in wps]
    pts = []
    for (x0, y0), (x1, y1) in zip(src[:-1], src[1:]):
        k = max(1, int(math.hypot(x1 - x0, y1 - y0) // 8.0))
        for i in range(k):
            t = i / k
            pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    pts.append(src[-1])
    zz = height(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]))
    pts = [(x, y, float(z)) for (x, y), z in zip(pts, zz)]
    n = len(pts)
    left, right = [], []
    for i, (x, y, z) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        hw = width / 2
        left.append((x + nx * hw, y + ny * hw))
        right.append((x - nx * hw, y - ny * hw))
    zl = height(np.array([p[0] for p in left]), np.array([p[1] for p in left]))
    zr = height(np.array([p[0] for p in right]), np.array([p[1] for p in right]))
    left = [(x, y, float(z) + 0.35) for (x, y), z in zip(left, zl)]
    right = [(x, y, float(z) + 0.35) for (x, y), z in zip(right, zr)]
    verts = left + right
    faces = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(get_mat("kies"))
    uv_box(me, MAT_SPECS["kies"]["scale"], planar=True)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


# ------------------------------------------------------------------ Bauten
def temple(key, name, coll, n_long, n_short, m, r, col_h, cella_inset, inner=None, polychrom=False, roof="ziegel"):
    """Peripteraler Tempel: dreistufiger Stylobat, Säulenumlauf, Gebälk, massive Cella, Satteldach.
    polychrom=True: Triglyphen (blau) und Metopen (rot) auf den Längsseiten des Gebälks.
    roof: Material des Daches. "marmor" für Marmorziegel (Parthenon, Belege siehe Doku)."""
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
    P.box(-ext_x, ext_x, -ext_y, ext_y, zc1, H)
    P.box(-(L / 2 - cella_inset), L / 2 - cella_inset,
          -(W / 2 - cella_inset), W / 2 - cella_inset, col_z, zc1)
    if polychrom:
        n = int(2 * ext_x / 1.9)
        for x in np.linspace(-ext_x + 1.0, ext_x - 1.0, n):
            x = float(x)
            for sy in (1, -1):
                y0, y1 = (ext_y, ext_y + 0.06) if sy > 0 else (-ext_y - 0.06, -ext_y)
                P.sel("blau").box(x - 0.3, x + 0.3, y0, y1, zc1 + 0.4, H - 0.4)     # Triglyphen
                P.sel("rot").box(x + 0.35, x + 1.55, y0, y1, zc1 + 0.5, H - 0.5)    # Metopen
    P.sel(roof)
    hw = W / 2 - 0.5
    P.gable(-ext_x, ext_x, hw, H, H + hw * 0.30)
    return P.finish(name, coll)


def propylaeen(coll):
    s = S["ATH_02"]
    L, W, H = s["length_m"], s["width_m"], s["height_m"]
    P = Part(s["local_x_m"], s["local_y_m"], s["elevation_m"], theta_for(s["azimuth_deg"]))
    P.sel("dunkel").box(-L / 2, L / 2, -W / 2, W / 2, 0, 1.0)
    P.sel("marmor").box(-L / 2, L / 2, -W / 2, W / 2, 1.0, H - 2.5)
    for sx in (-1, 1):
        for y in np.linspace(-W / 2 + 1.5, W / 2 - 1.5, 6):
            P.cyl(sx * (L / 2 + 0.3), float(y), 0.7, 1.0, H - 2.5)
    P.box(-L / 2 - 0.5, L / 2 + 0.5, -W / 2 - 0.5, W / 2 + 0.5, H - 2.5, H)
    return P.finish("ATH_02_Propylaeen", coll)


def erechtheion(coll):
    s = S["ATH_03"]
    L, W, H = s["length_m"], s["width_m"], s["height_m"]
    P = Part(s["local_x_m"], s["local_y_m"], s["elevation_m"], theta_for(s["azimuth_deg"]))
    P.sel("marmor").box(-L / 2, L / 2, -W / 2, W / 2, 0, H - 2.5)
    for x in np.linspace(-L / 2 + 3.0, L / 2 - 3.0, 6):
        P.cyl(float(x), -W / 2 - 0.8, 0.35, 0.0, 7.0)
    P.box(-L / 2, L / 2, -W / 2 - 1.6, -W / 2, 7.0, 7.6)
    P.sel("ziegel").gable(-L / 2, L / 2, W / 2, H - 2.5, H)
    return P.finish("ATH_03_Erechtheion", coll)


def stoa_attalos(coll):
    """Stoa des Attalos an der Lage nach ToposText, Längsachse Nord-Süd, Säulenfront nach Westen zur Agora."""
    L, W, H = 116.5, 19.4, 11.0
    P = Part(STOA_XY[0], STOA_XY[1], STOA_Z, theta_for(0.0))
    P.sel("putz").box(-L / 2, L / 2, -W / 2, -W / 2 + 1.2, 0, H)            # Rückwand (Putz)
    P.sel("marmor").box(-L / 2, L / 2, W / 2 - 1.7, W / 2 - 0.7, 5.2, 6.0)
    for x in np.linspace(-L / 2 + 1.0, L / 2 - 1.0, 39):
        P.cyl(float(x), W / 2 - 1.2, 0.45, 0.0, 5.2)
        P.cyl(float(x), W / 2 - 1.2, 0.40, 6.0, 10.0)
    P.sel("ziegel").box(-L / 2, L / 2, -W / 2, W / 2, 10.0, 10.6)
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
    P.box(-L / 2, L / 2, -W / 2, -W / 2 + t, 0, Hw)
    P.box(-L / 2, L / 2, W / 2 - t, W / 2, 0, Hw)
    P.box(-L / 2, -L / 2 + t, -W / 2, W / 2, 0, Hw)
    P.box(L / 2 - t, L / 2, -W / 2, W / 2, 0, Hw)
    P.box(-20, 20, -10, 10, 0, 0.5)
    for y in np.linspace(-W / 2 + 6, W / 2 - 6, 14):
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
        P.arc(r0, r0 + STEP_R, 0.0, STEP_H * (i + 1), 0.0, math.pi)
    P.sel("kalk").cyl(0, 0, R_ORCH, -0.05, 0.05, n=24)
    P.box(-17, 17, -R_ORCH - 7, -R_ORCH - 1.0, 0, 11.0)
    return P.finish("ATH_05_Dionysostheater", coll)


# ------------------------------------------------------------------ Details
def polyline_sides(wps, spacing_frac=(0.25, 0.75), offset=6.0):
    """Punkte beidseits einer Straßenachse, je Segment bei den Bruchteilen."""
    pts = [(w["x"], w["y"], w["z"]) for w in wps]
    out = []
    for (ax, ay, az), (bx, by, bz) in zip(pts[:-1], pts[1:]):
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        for f in spacing_frac:
            px, py, pz = ax + dx * f, ay + dy * f, az + (bz - az) * f
            out.append((px + nx * offset, py + ny * offset, pz))
            out.append((px - nx * offset, py - ny * offset, pz))
    return out


def agora_rundbauten(coll):
    """Tholos und Bouleuterion (Richtwerte). Maße und Lage belegt (Lage: ToposText), Höhen sind Annahmen.
    Tholos: Durchmesser > 18 m, c. 470 v. Chr., sechs Innensäulen (von Hadrian entfernt, 117-138 n. Chr.), Ziegeldach.
    Bouleuterion (spätes 5. Jh. v. Chr.): 17,5 x 22,5 m. Quellen: siehe daten/README.md."""
    # Tholos (Lage nach ToposText; Radius 9 m)
    tx, ty = THOLOS_XY
    T = Part(tx, ty, float(height(np.array(tx), np.array(ty))), 0.0)
    T.sel("marmor").cyl(0, 0, 9.0, -1.5, 4.0, n=24)
    T.sel("ziegel").cone(0, 0, 9.6, 4.0, 7.5, n=24)
    ob = T.finish("ATH_RW_Tholos", coll)
    # Bouleuterion (Lage nach ToposText; 22,5 m x 17,5 m, Traufhöhe 7 m, Firsthöhe 9,5 m)
    bx, by = BOULEUTERION_XY
    B = Part(bx, by, float(height(np.array(bx), np.array(by))), 0.0)
    B.sel("marmor").box(-11.25, 11.25, -8.75, 8.75, -1.5, 7.0)
    B.sel("ziegel").gable(-11.25, 11.25, 8.75, 7.0, 9.5)
    ob += B.finish("ATH_RW_Bouleuterion", coll)
    return ob


def details(coll):
    """Hermen an der Panathenäischen Straße, Statuenbasen, Krene (Brunnenhaus) an der Agora."""
    P = Part()
    road_ = next(r for r in J["road_axes"] if r["id"] == "ROAD_PANATHENAIC_WAY_ATH")
    for x, y, z in polyline_sides(road_["waypoints_local"]):
        P.sel("marmor").cyl(x, y, 0.22, z, z + 1.3, n=8)                      # Schaft
        P.sel("marmor").box(x - 0.21, x + 0.21, y - 0.21, y + 0.21, z + 1.3, z + 1.65)  # Kopf (vereinfacht)
    agora = S["ATH_04"]
    ax, ay = agora["local_x_m"], agora["local_y_m"]
    bases = [(ax - 40, ay + 30), (ax + 10, ay - 40), (ax - 95, ay + 10), (ax + 40, ay + 55),
             (-30, 40), (35, -30), (-60, -60), (60, 40)]
    for bx, by in bases:
        bz = float(height(np.array(bx, dtype=float), np.array(by, dtype=float)))
        P.sel("marmor").box(bx - 0.6, bx + 0.6, by - 0.6, by + 0.6, bz, bz + 0.9)  # Statuenbasis
    kz = float(height(np.array(ax - 20.0), np.array(ay - 80.0)))
    k = Part(ax - 20.0, ay - 80.0, kz, 0.0)
    k.sel("kalk").box(-4, 4, -2.5, 2.5, 0, 3.0)                                  # Krene
    k.sel("ziegel").gable(-4, 4, 2.5, 3.0, 3.0 + 2.5 * 0.5)
    ob = P.finish("Details_Hermen_Basen", coll)
    ob += k.finish("ATH_04_Krene", coll)
    return ob


def vegetation(coll, seed=42):
    """Olivenbäume, Zypressen und Macchia auf dem Boden (nicht auf Fels, nicht auf Bauten und Straßen)."""
    rnd = random.Random(seed)
    N = 8000
    xs = np.array([rnd.uniform(-980, 1180) for _ in range(N)])
    ys = np.array([rnd.uniform(-880, 980) for _ in range(N)])
    zs = height(xs, ys)
    bw = [(s["local_x_m"], s["local_y_m"], 0.5 * math.hypot(s["length_m"], s["width_m"]) + 10.0)
          for s in S.values()]
    bw += [(px, py, math.hypot(hx, hy) + 10.0) for px, py, hx, hy, _ in EXTRA_PADS]
    bw += [(THOLOS_XY[0], THOLOS_XY[1], 15.0), (BOULEUTERION_XY[0], BOULEUTERION_XY[1], 20.0)]
    rp = np.array([(w["x"], w["y"]) for ra in J["road_axes"] for w in ra["waypoints_local"]])
    ok = []
    for x, y, z in zip(xs, ys, zs):
        if z > 118.0:
            continue
        if any((x - bx) ** 2 + (y - by) ** 2 < R * R for bx, by, R in bw):
            continue
        if np.min((rp[:, 0] - x) ** 2 + (rp[:, 1] - y) ** 2) < 144.0:
            continue
        ok.append((float(x), float(y), float(z)))
    rnd.shuffle(ok)
    P = Part()
    take = iter(ok)
    for _ in range(110):                                                     # Oliven
        x, y, z = next(take)
        P.sel("holz").cyl(x, y, 0.25, z, z + 2.2, n=6)
        P.sel("olive").sphere(x, y, z + 3.2, rnd.uniform(1.8, 2.6), nu=8, nv=5)
    for _ in range(45):                                                      # Zypressen
        x, y, z = next(take)
        P.sel("zypresse").cone(x, y, rnd.uniform(1.0, 1.4), z, z + rnd.uniform(8.0, 11.0), n=7)
    for _ in range(300):                                                     # Macchia
        x, y, z = next(take)
        P.sel("macchia").sphere(x, y, z + 0.5, rnd.uniform(0.7, 1.1), nu=6, nv=4)
    return P.finish("Baum_Vegetation", coll)


# ------------------------------------------------------------------ Kameras, Licht, Welt
def sun_direction(el, az):
    el, az = math.radians(el), math.radians(az)
    return Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))


# Sonnenstand 37.97 N, 23.73 E zur Äquinoktium (delta = 0) statt der Voreinstellungen im Datensatz.
# Quelle: Recherche 2026-12-05, Q005 (astronomische Berechnung, Bezugszeit wie dort angegeben).
# Die Voreinstellungen im Datensatz (z. B. 40/120, 62/180, 15/255) bleiben in der JSON unverändert.
EQUINOX_SUN = {
    "LIGHT_ATH_MORNING": (34.70, 122.71),   # 09:30
    "LIGHT_ATH_MIDDAY": (51.96, 175.91),    # 12:15
    "LIGHT_ATH_GOLDEN": (7.88, 263.80),     # 17:45
}


def set_sun(ob, preset):
    el, az = EQUINOX_SUN.get(preset["id"], (preset["sun_elevation_deg"], preset["sun_azimuth_deg"]))
    d = sun_direction(el, az)
    ob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    ob.data.color = LIGHT_RGB[preset["id"]]
    ob.data.energy = preset["sun_intensity_blender"] * 0.5


def add_cameras(coll):
    cams = list(J["camera_presets"])
    cams.append({"id": "CAM_B_NAHANSICHT_PARTHENON", "lens_mm": 35.0,
                 "location_local": [-95.0, -80.0, 172.0], "target_local": [0.0, 0.0, 162.0]})
    cams.append({"id": "CAM_B_AGORA_PLATZ", "lens_mm": 28.0,
                 "location_local": [-320.0, 180.0, 130.0], "target_local": [-330.0, 400.0, 62.0]})
    for c in cams:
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


def coll(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


# ------------------------------------------------------------------ Ablauf
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    c_gel = coll("Gelaende")
    c_akr = coll("Akropolis")
    c_unt = coll("Unterstadt")
    c_str = coll("Strassen")
    c_det = coll("Details")
    c_veg = coll("Vegetation")
    c_cam = coll("Kameras")
    c_lic = coll("Licht")

    terrain(c_gel)
    temple("ATH_01", "ATH_01_Parthenon", c_akr, n_long=17, n_short=8, m=2.1, r=0.95,
           col_h=10.4, cella_inset=6.1, polychrom=True, roof="marmor")
    propylaeen(c_akr)
    erechtheion(c_akr)
    theater(c_akr)
    temple("ATH_06", "ATH_06_Olympieion", c_unt, n_long=20, n_short=8, m=2.0, r=1.1,
           col_h=15.0, cella_inset=11.0, inner=8.0)
    temple("ATH_07", "ATH_07_Hephaisteion", c_unt, n_long=13, n_short=6, m=1.3, r=0.6,
           col_h=6.4, cella_inset=3.8, roof="marmor")  # Marmorziegel, Dinsmoor 1976 S. 223, 242
    agora_platz(c_unt)
    agora_rundbauten(c_unt)
    stoa_attalos(c_unt)
    hadrianbibliothek(c_unt)
    for ra in J["road_axes"]:
        road(f"Strasse_{ra['id']}", ra["waypoints_local"], ra["width_m"], c_str)
    details(c_det)
    vegetation(c_veg)
    add_cameras(c_cam)
    sun = bpy.data.lights.new("Sonne", "SUN")
    sun_ob = bpy.data.objects.new("Sonne", sun)
    c_lic.objects.link(sun_ob)
    set_sun(sun_ob, {p["id"]: p for p in J["lighting_presets"]}["LIGHT_ATH_MORNING"])
    setup_world(sc)

    os.makedirs(MODEL_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB")
    print("Stufe B gebaut:", BLEND, GLB)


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
        ("CAM_B_NAHANSICHT_PARTHENON", "LIGHT_ATH_MORNING", "Parthenon_Nah"),
        ("CAM_B_AGORA_PLATZ", "LIGHT_ATH_MORNING", "Agora_Platz"),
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
