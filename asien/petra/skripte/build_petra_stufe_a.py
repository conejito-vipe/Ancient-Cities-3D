"""Petra, Stufe A: Gelände (Copernicus DEM), Bauten als Massen mit Details, Kolonnadenstraße, Texturen (prozedural).

Quelle Maße: daten/gebaeude/PET_0*.md und daten/widersprueche.md (Entscheidungen dort dokumentiert).
Koordinaten: lokal, Meter. +X Ost, +Y Nord, Z Höhe. Ursprung 30.3285 N, 35.4444 E.
Höhen: Gebäude stehen auf dem Copernicus-DEM am Bauplatz (v5-Höhen sind verworfen, siehe widersprueche.md, Nr. 1).

Run (Blender-Python, bpy):
    python3 -I build_petra_stufe_a.py -- build <ausgabeordner>
    python3 -I build_petra_stufe_a.py -- render <ausgabeordner>
Out: modell/petra_stufe_a.blend, modell/petra_stufe_a.glb, renderings/*.png
"""
import bpy, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
DATA = os.path.join(ROOT, "daten")
TEX = os.path.join(ROOT, "viewer", "tex")
MOD = os.path.join(ROOT, "modell")
REN = os.path.join(ROOT, "renderings")
MODE = sys.argv[-2]
OUT = sys.argv[-1]

# ------------------------------------------------------------ Gelände
ASC = os.path.join(DATA, "petra_dem_cop30_10m.asc")
with open(ASC) as f:
    hdr = [f.readline() for _ in range(6)]
DEM = np.loadtxt(ASC, skiprows=6)
EXT = 1400.0
STEP = 10.0


def ground(x, y):
    """Bilineare Geländehöhe an lokalem Punkt (x, y)."""
    c = (x + EXT) / STEP
    r = (EXT - y) / STEP
    c = min(max(c, 0), DEM.shape[1] - 1.001)
    r = min(max(r, 0), DEM.shape[0] - 1.001)
    c0, r0 = int(c), int(r)
    fc, fr = c - c0, r - r0
    return float(DEM[r0, c0] * (1 - fr) * (1 - fc) + DEM[r0, c0 + 1] * (1 - fr) * fc
                 + DEM[r0 + 1, c0] * fr * (1 - fc) + DEM[r0 + 1, c0 + 1] * fr * fc)


# ------------------------------------------------------------ Hilfen: Geometrie in Welt-Koordinaten
def rot(u, v, az):
    """Dreht lokale (u, v) um den Azimut az (Grad, von Nord im Uhrzeigersinn)."""
    t = -math.radians(az)
    return (u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t))


class Mesh:
    def __init__(self):
        self.v, self.f = [], []

    def _add(self, verts, faces):
        o = len(self.v)
        self.v.extend(verts)
        self.f.extend([tuple(i + o for i in fc) for fc in faces])

    def box(self, x, y, z0, sx, sy, sz, az=0.0):
        hx, hy = sx / 2, sy / 2
        loc = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
        verts = []
        for z in (z0, z0 + sz):
            for u, v in loc:
                a, b = rot(u, v, az)
                verts.append((x + a, y + b, z))
        faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        self._add(verts, faces)

    def cyl(self, x, y, z0, r, h, n=14, cone=False):
        verts = []
        for z in (z0, z0 + h):
            for i in range(n):
                a = 2 * math.pi * i / n
                verts.append((x + r * math.cos(a) * (0 if (cone and z > z0) else 1),
                              y + r * math.sin(a) * (0 if (cone and z > z0) else 1), z))
        faces = [tuple(range(i, i + 1)) for i in []]
        faces = []
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, j, n + j, n + i))
        if cone:
            apex = len(verts)
            verts.append((x, y, z0 + h))
            for i in range(n):
                j = (i + 1) % n
                faces.append((n + i, n + j, apex))
            faces.append(tuple(range(n)))  # Boden
        else:
            faces.append(tuple(range(n)))
            faces.append(tuple(range(2 * n - 1, n - 1, -1)))
        self._add(verts, faces)

    def sector(self, cx, cy, r1, r2, z0, z1, a0, a1, az=0.0, n=20):
        """Ringsegment (Sitzreihe): Winkel in Grad, lokal um (cx, cy)."""
        verts = []
        for z in (z0, z1):
            for r in (r1, r2):
                for k in range(n + 1):
                    a = math.radians(a0 + (a1 - a0) * k / n)
                    u, v = r * math.cos(a), r * math.sin(a)
                    p, q = rot(u, v, az)
                    verts.append((cx + p, cy + q, z))
        m = n + 1
        faces = []
        # Indizes: z-Ebene 0 (r1, r2), z-Ebene 1 (r1, r2)
        def idx(zi, ri, k):
            return zi * 2 * m + ri * m + k
        for k in range(n):
            faces.append((idx(1, 0, k), idx(1, 0, k + 1), idx(1, 1, k + 1), idx(1, 1, k)))  # Oberseite
            faces.append((idx(0, 0, k), idx(0, 1, k), idx(0, 1, k + 1), idx(0, 0, k + 1)))  # Unterseite
            faces.append((idx(0, 1, k), idx(1, 1, k), idx(1, 1, k + 1), idx(0, 1, k + 1)))  # außen
            faces.append((idx(0, 0, k), idx(0, 0, k + 1), idx(1, 0, k + 1), idx(1, 0, k)))  # innen
        self._add(verts, faces)

    def polyline_strip(self, pts, width, z_fn):
        verts, faces = [], []
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            if i == 0:
                dx, dy = pts[1][0] - x, pts[1][1] - y
            elif i == n - 1:
                dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
            else:
                dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            l = math.hypot(dx, dy) or 1
            nx, ny = -dy / l * width / 2, dx / l * width / 2
            z = z_fn(x, y) + 0.15
            verts.append((x + nx, y + ny, z))
            verts.append((x - nx, y - ny, z))
        for i in range(n - 1):
            a, b = 2 * i, 2 * i + 1
            faces.append((a, a + 2, b + 2, b))
        self._add(verts, faces)

    def terrain(self):
        xs = np.arange(-EXT, EXT + STEP / 2, STEP)
        ys = np.arange(EXT, -EXT - STEP / 2, -STEP)
        zones = flatten_zones()
        verts = []
        for r, y in enumerate(ys):
            for c, x in enumerate(xs):
                z = float(DEM[r, c])
                for (cx, cy, az, u0, u1, v0, v1, mode, h) in zones:
                    t = math.radians(az)                     # Welt -> lokal (Umkehrung von rot)
                    dx, dy = x - cx, y - cy
                    u = dx * math.cos(t) - dy * math.sin(t)
                    v = dx * math.sin(t) + dy * math.cos(t)
                    if u0 <= u <= u1 and v0 <= v <= v1:
                        z = min(z, h) if mode == "min" else h
                verts.append((float(x), float(y), z))
        nx = len(xs)
        faces = []
        for r in range(len(ys) - 1):
            for c in range(nx - 1):
                a = r * nx + c
                faces.append((a, a + 1, a + nx + 1, a + nx))
        self._add(verts, faces)

    def build(self, name, mat, fix_normals=True):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.update()
        if fix_normals:
            recalc_normals(me)
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        auto_uv(me, 0.25)
        ob.data.materials.append(MATS[mat])
        return ob


def recalc_normals(me):
    """Flächennormalen nach außen ausrichten (die Box-Hilfen erzeugen teils innen liegende Normalen)."""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()


def auto_uv(me, scale):
    """Box-Projektion je Fläche: UV aus der Achse mit dem größten Normalenanteil."""
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 2:
                uv = (co.x, co.y)
            elif ax == 0:
                uv = (co.y, co.z)
            else:
                uv = (co.x, co.z)
            uvl.data[li].uv = (uv[0] * scale, uv[1] * scale)


# ------------------------------------------------------------ Materialien
MATS = {}


def make_mat(name, tex):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    base = nt.nodes.new("ShaderNodeTexImage")
    base.image = bpy.data.images.load(os.path.join(TEX, f"petra_{tex}.jpg"))
    nt.links.new(base.outputs["Color"], bsdf.inputs["Base Color"])
    nrm_img = nt.nodes.new("ShaderNodeTexImage")
    nrm_img.image = bpy.data.images.load(os.path.join(TEX, f"petra_{tex}_n.jpg"))
    nrm_img.image.colorspace_settings.name = "Non-Color"
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 0.6
    nt.links.new(nrm_img.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    rough_img = nt.nodes.new("ShaderNodeTexImage")
    rough_img.image = bpy.data.images.load(os.path.join(TEX, f"petra_{tex}_r.jpg"))
    rough_img.image.colorspace_settings.name = "Non-Color"
    nt.links.new(rough_img.outputs["Color"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = 0.0
    return m


def setup_materials():
    for key, tex in [("sandstein", "sandstein"), ("band", "sandstein_band"), ("pflaster", "pflaster"),
                     ("putz", "putz"), ("gelaende", "gelaende")]:
        MATS[key] = make_mat(f"PET_{key}", tex)


# ------------------------------------------------------------ Stufe B: Details
DARK = None


def dark_mat():
    global DARK
    if DARK is None:
        DARK = bpy.data.materials.new("PET_Innen")
        DARK.use_nodes = True
        bsdf = DARK.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (0.05, 0.035, 0.03, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.95
    return DARK


def add_details():
    """Stufe B. Innenräume sind Platzhalter (keine belegten Maße), Reliefs sind Gliederungen, keine Bildhauerei."""
    # Eingangsnischen (dunkel) an Khazneh, Ad-Deir, Qasr al-Bint, Königsgräber
    dk = Mesh()
    for nm, off in [("palast", 0.0), ("urne", -60.0), ("korinth", 40.0), ("seide", 80.0)]:
        pp, qq = rot(off, -6.1, 270)
        bb = ground(393.95 + pp, 111.0 + qq)
        dk.box(393.95 + pp, 111.0 + qq, bb, 4.0, 0.3, 6.0, 270)    # Grabeingang (Platzhalter)
    dk.build("PET_Eingaenge", "putz").data.materials[0] = dark_mat()

    # Theater: drei Auftrittsöffnungen an der Bühnenrückwand (Lonely Planet), Säulen davor
    x, y, az = 365.12, -410.7, 330
    b = ground(x, y)
    th = Mesh()
    for k, off in enumerate([-7.0, 0.0, 7.0]):
        pp, qq = rot(off, 8.9, az)
        th.box(x + pp, y + qq, b + 1.2, 2.2, 0.4, 3.4, az)           # Öffnung
    for k in range(4):
        pp, qq = rot(-9.5 + k * 6.3, 7.8, az)
        th.cyl(x + pp, y + qq, b + 1.2, 0.35, 10.5, n=10)            # Bühnensäulen (Platzhalter)
    th.build("PET_Theater_Buehne", "putz")

    build_gate()

    # Säulenkapitelle der Kolonnadenstraße (verknüpfte Kopien)
    cap = Mesh(); cap.box(0, 0, 0, 1.4, 1.4, 0.7, 0)
    cm = bpy.data.meshes.new("KapitellMesh"); cm.from_pydata(cap.v, [], cap.f); cm.update()
    auto_uv(cm, 0.25); cm.materials.append(MATS["putz"])
    for ob in list(bpy.data.objects):
        if ob.name.startswith("Saeule_"):
            o = bpy.data.objects.new("K_" + ob.name, cm)
            o.location = (ob.location.x, ob.location.y, ob.location.z + 8.0)
            bpy.context.collection.objects.link(o)

    # Vegetation: Wacholder und Feigen in Felsspalten, sparsam an Steilhängen (Quelle: Petra National Trust)
    rng = np.random.default_rng(3)
    vg = Mesh(); vg.cyl(0, 0, 0, 1.3, 2.2, n=8, cone=True)          # Platzhalter-Busch
    vm = bpy.data.meshes.new("BuschMesh"); vm.from_pydata(vg.v, [], vg.f); vm.update()
    auto_uv(vm, 0.25); vm.materials.append(MATS["gelaende"])
    count = 0
    while count < 160:
        x, y = rng.uniform(-900, 900), rng.uniform(-900, 900)
        gx = ground(x + 5, y) - ground(x - 5, y)
        gy = ground(x, y + 5) - ground(x, y - 5)
        slope = math.hypot(gx, gy) / 10.0
        if slope < 0.35:
            continue
        o = bpy.data.objects.new(f"Busch_{count}", vm)
        o.location = (x, y, ground(x, y) - 0.2)
        o.scale = (1.0 + rng.random(), 1.0 + rng.random(), 0.8 + rng.random() * 0.6)
        bpy.context.collection.objects.link(o)
        count += 1

def cliff_block(name, x0, x1, y0, y1, H, seed, mat="sandstein"):
    """Felsmasse als Höhenfeld über dem DEM. H in m über Gelände, Ränder fallen auf Gelände ab."""
    rng = np.random.default_rng(seed)
    nx, ny = 24, 8
    xs = np.linspace(x0, x1, nx); ys = np.linspace(y0, y1, ny)
    noise = rng.random((ny, nx))
    top = np.zeros((ny, nx)); base = np.zeros((ny, nx))
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            edge = min(x - x0, x1 - x, y - y0, y1 - y) / 25.0
            t = min(1.0, max(0.0, edge))
            g = ground(x, y)
            top[j, i] = g + H * t * (0.7 + 0.3 * noise[j, i])
            base[j, i] = g - 3.0
    m = Mesh()
    idx_t = np.arange(nx * ny).reshape(ny, nx)
    verts = [(float(xs[i]), float(ys[j]), float(top[j, i])) for j in range(ny) for i in range(nx)]
    verts += [(float(xs[i]), float(ys[j]), float(base[j, i])) for j in range(ny) for i in range(nx)]
    faces = []
    off = nx * ny
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = idx_t[j, i]; b = idx_t[j, i + 1]; c = idx_t[j + 1, i + 1]; d = idx_t[j + 1, i]
            faces.append((a, b, c, d))
            faces.append((a + off, d + off, c + off, b + off))
    for i in range(nx - 1):
        for j in (0, ny - 1):
            a = idx_t[j, i]; b = idx_t[j, i + 1]
            faces.append((a, a + off, b + off, b))
    for j in range(ny - 1):
        for i in (0, nx - 1):
            a = idx_t[j, i]; b = idx_t[j + 1, i]
            faces.append((a, b, b + off, a + off))
    m._add(verts, faces)
    m.build(name, mat)


def add_cliffs():
    """Felsumgebung nach Referenzfotos (Wikimedia Commons, CC BY-SA 3.0):
    - Qasr al-Bint 03 (Blick von Süden): Fels jenseits des Wadi nördlich des Tempels, etwa 2 bis 3 mal Tempelhöhe (Tempel 23 m, Fels 40 m).
    - Amphitheatre Petra 1: Theater ist in einen steilen Felshang gehauen, der Fels überragt die Sitzreihen deutlich (Theater 25 m, Fels 55 m).
    Höhen und Formen sind geschätzt, nicht vermessen (Konfidenz C).
    """
    cliff_block("PET_Felsrahmen_Nord", -340.0, -150.0, 175.0, 225.0, 40.0, 5)   # jenseits von Altar und Wadi (widersprueche Nr. 37)
    cliff_block("PET_Felsrahmen_Theater", 300.0, 430.0, -520.0, -452.0, 55.0, 7)


def add_reliefs():
    """Stufe B, Reliefs und Gliederung. Belegt sind: Nischen und Fassadengliederung an Petra-Felsfassaden (Fotos),
    korinthische Ordnung (Khazneh, Qasr al-Bint), Fresken-Nischen an der Bühnenrückwand (Lonely Planet),
    Pilaster und Giebel an den Königsgräbern (Madain). Die Anordnung im Einzelnen ist Schätzung (Konfidenz C).
    """
    rl = Mesh()
    # Königsgräber: Pilaster-Fries und Giebel (je Fassade eine Giebel-Platte)
    x0, y0, az = 393.95, 111.0, 270
    for off, w, h in [(0.0, 49.0, 46.0), (-60.0, 26.0, 16.5), (40.0, 27.55, 28.0), (80.0, 25.0, 25.0)]:
        p, q = rot(off, -6.3, az)
        bb = ground(x0 + p, y0 + q)
        rl.box(x0 + p, y0 + q, bb + h, w * 0.7, 1.0, 1.4, az)        # Giebel-Platte
    # Theater: drei Fresken-Nischen an der Bühnenrückwand (Lonely Planet: frescoed niches)
    x, y, az = 365.12, -410.7, 330
    b = ground(x, y)
    for off in (-7.0, 0.0, 7.0):
        pp, qq = rot(off, 9.2, az)
        rl.box(x + pp, y + qq, b + 6.0, 2.6, 0.5, 3.0, az)          # Nische
    rl.build("PET_Reliefs_Gliederung", "putz")


# ------------------------------------------------------------ Bauten mit Innenräumen (Belege: daten/belege_details.md)
KHAZ = (682.21, -699.3, 243.0)     # Fassade blickt nach ca. 63 Grad (zum Siq-Ende, [B7]); az = Blickrichtung - 180
DEIR = (-1143.41, 888.0, 62.5)     # Fassade blickt nach 242,5 Grad (Wintersonnenwende-Abendsonne, [B13])
QASR = (-249.82, 77.7, 180.0)      # Nordfassade ([B8])
GATE_XY = (-150.0, 46.6)           # westliches Straßenende vor dem Bezirk; Abstand zum Tempel nicht belegt (C)
GATE_AZ = 287.0                    # Tor blickt nach ca. 107 Grad, zur Straße hin


def flatten_zones():
    """Gelände unter Felsmassen absenken und Vorplätze einebnen, damit das 30-m-DEM nicht durch Innenräume
    und Plätze läuft. Plätze sind real eben (Fotos), Größen sind Schätzung (C)."""
    z = []
    for (x, y, az), w, d in ((KHAZ, 70.0, 40.0), (DEIR, 75.0, 40.0)):
        b = ground(x, y)
        z.append((x, y, az, -w / 2 - 6, w / 2 + 6, -2.0, d - 2.0, "min", b - 1.0))   # unter der Felsmasse
        z.append((x, y, az, -w / 2, w / 2, -45.0, -2.0, "set", b))                    # Vorplatz
    x, y, az = QASR
    b = ground(x, y)
    z.append((x, y, az, -20.0, 20.0, -20.0, 20.0, "min", b - 0.3))                   # unter Plattform
    z.append((x, y, az, -30.0, 30.0, -85.0, -17.0, "set", b))                        # Platz mit Altar
    x, y = GATE_XY
    z.append((x, y, GATE_AZ, -20.0, 20.0, -25.0, 25.0, "set", ground(x, y)))         # Torbereich
    x, y, az = 365.12, -410.7, 330
    z.append((x, y, az, -50.0, 50.0, -50.0, 20.0, "min", ground(x, y)))              # Theater: Cavea und Bühne frei
    return z


def place_box(m, x, y, b, u, v, z0, su, sv, sz, az):
    """Box in lokalen Fassadenkoordinaten (u quer, v in den Fels, z über Boden b)."""
    p, q = rot(u, v, az)
    m.box(x + p, y + q, b + z0, su, sv, sz, az)


def carve(target, cutter_mesh):
    """Boolesche Differenz (exakt), Box für Box (robuster als ein Schnitt mit überlappenden Körpern).
    Danach UV neu und ein Material. cutter_mesh besteht nur aus Boxen (je 8 Punkte, 6 Flächen)."""
    nbox = len(cutter_mesh.v) // 8
    for k in range(nbox):
        verts = cutter_mesh.v[k * 8:(k + 1) * 8]
        faces = [tuple(i - k * 8 for i in fc) for fc in cutter_mesh.f[k * 6:(k + 1) * 6]]
        me = bpy.data.meshes.new("cutter"); me.from_pydata(verts, [], faces); me.update()
        recalc_normals(me)
        cut_ob = bpy.data.objects.new("cutter", me); bpy.context.collection.objects.link(cut_ob)
        mod = target.modifiers.new("cut", "BOOLEAN")
        mod.operation = "DIFFERENCE"; mod.solver = "EXACT"; mod.object = cut_ob
        bpy.context.view_layer.objects.active = target
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut_ob); bpy.data.meshes.remove(me)
    tm = target.data
    while tm.uv_layers:
        tm.uv_layers.remove(tm.uv_layers[0])
    auto_uv(tm, 0.25)
    for poly in tm.polygons:
        poly.material_index = 0


def figure(m, x, y, b, u, v, z0, az, h=3.0, r=0.45):
    """Platzhalter-Figur: Körper (Zylinder) und Kopf (Kegelstumpf). Lage belegt, Form nicht (C)."""
    p, q = rot(u, v, az)
    m.cyl(x + p, y + q, b + z0, r, h * 0.82, n=10)
    m.cyl(x + p, y + q, b + z0 + h * 0.82, r * 0.55, h * 0.18, n=8)


def build_khazneh():
    """Al-Khazneh. Fassade 24,9 x 38,8 m (Q2/Q3; ermakvagus 25,3 x 39,1), Fels darum ca. 40 m ([B6]).
    Unten 6 Säulen, die mittleren zwei freistehend, Ø 1,45 m ([B5]); Vorhalle 14 x 6 m, 4 Stufen, 7 Stufen zum Portal;
    Hauptkammer 12 x 12,5 m, 12,9 m hoch; Rückkammer 3,4 x 3,3 m (3 Stufen); Seitenkammern 7 x 8,6 m, 6,5 m hoch ([B5]).
    Wandstärken, Portalmaße, Säulenhöhe und Höhe der Vorhalle sind nicht belegt (C).
    """
    x, y, az = KHAZ
    b = ground(x, y)
    rock = Mesh()
    place_box(rock, x, y, b, 0, 17.0, -3.0, 70.0, 40.0, 53.0, az)     # Felsmasse, Front bei v = -3
    rock_ob = rock.build("PET_01_Khazneh_Fels", "sandstein")
    c = Mesh()
    place_box(c, x, y, b, 0, -0.5, 1.0, 14.0, 7.0, 18.5, az)         # Vorhalle 14 x 6 m (Front v -3 bis +3, Schnitt 1 m vor die Front)
    place_box(c, x, y, b, 0, 4.0, 2.75, 3.6, 2.4, 8.0, az)           # Portal (Maß C), Schwelle nach 7 Stufen
    place_box(c, x, y, b, 0, 11.25, 2.75, 12.0, 12.5, 12.9, az)      # Hauptkammer 12 x 12,5 x 12,9 m
    place_box(c, x, y, b, 0, 18.85, 3.25, 3.4, 3.3, 3.2, az)         # Rückkammer 3,4 x 3,3 m, 3 Stufen höher
    for u in (-7.0, 7.0):
        sgn = 1 if u > 0 else -1
        place_box(c, x, y, b, u + sgn * 1.25, 1.5, 1.0, 2.6, 2.4, 5.0, az)   # hohe Durchgänge zu den Seitenkammern
        place_box(c, x, y, b, u + sgn * 5.0, 1.5, 1.0, 7.0, 8.6, 6.5, az)    # Seitenkammer 7 x 8,6 x 6,5 m
    place_box(c, x, y, b, 0, 0.5, 22.0, 10.0, 9.0, 16.5, az)          # Nische des Obergeschosses um die Tholos (C)
    carve(rock_ob, c)

    k = Mesh()
    for i in range(4):                                                # 4 Stufen zur Vorhalle (zusammen 1 m)
        place_box(k, x, y, b, 0, -3.0 - 0.4 * (4 - i), 0.0, 18.0, 0.4, 0.25 * (i + 1), az)
    for i in range(7):                                                # 7 Stufen zum Portal (je 0,25 m, zusammen 1,75 m)
        place_box(k, x, y, b, 0, 0.9 + 0.3 * i + 0.15, 1.0, 5.0, 0.3, 0.25 * (i + 1), az)
    place_box(k, x, y, b, 0, 3.0, 1.0, 3.6, 2.2, 1.75, az)            # Schwelle im Portal bis Kammerboden
    for u, v, rr in [(-2.2, -3.0, 0.725), (2.2, -3.0, 0.725),          # freistehend, Ø 1,45 m
                     (-6.5, -2.6, 0.725), (6.5, -2.6, 0.725),          # mit schmalem Steg zur Wand
                     (-10.8, -2.4, 0.725), (10.8, -2.4, 0.725)]:       # Dreiviertelsäulen
        p, q = rot(u, v, az)
        k.cyl(x + p, y + q, b + 1.0, rr, 15.5, n=16)
        place_box(k, x, y, b, u, v, 16.5, 1.9, 1.9, 1.2, az)          # Kapitell (korinthisch vereinfacht)
    place_box(k, x, y, b, 0, -3.2, 17.7, 25.3, 1.4, 2.6, az)          # Gebälk mit Fries
    for u in (-6.0, 6.0):                                             # gebrochener Giebel unten (vereinfacht)
        place_box(k, x, y, b, u, -3.2, 20.3, 8.0, 1.2, 1.4, az)
    for u in (-9.2, 9.2):                                             # Halbpavillons oben mit Säulen
        for du in (-2.4, 2.4):
            p, q = rot(u + du, -2.6, az)
            k.cyl(x + p, y + q, b + 22.0, 0.55, 9.5, n=12)
        place_box(k, x, y, b, u, -2.8, 31.5, 6.0, 1.4, 1.2, az)       # Gebälk Halbpavillon
        place_box(k, x, y, b, u, -2.8, 32.7, 6.0, 1.0, 2.2, az)       # Halbgiebel
        place_box(k, x, y, b, u * 1.08, -2.8, 34.9, 1.0, 1.0, 1.6, az)  # Obelisken-Basis über dem gebrochenen Giebel
    p, q = rot(0, -0.6, az)                                           # Tholos in der Nische
    for i in range(8):
        a = 2 * math.pi * i / 8
        k.cyl(x + p + 3.6 * math.cos(a), y + q + 3.6 * math.sin(a), b + 22.0, 0.45, 9.5, n=10)
    k.cyl(x + p, y + q, b + 22.0, 3.0, 9.5, n=20)                     # Tholos-Kern (Cella)
    k.cyl(x + p, y + q, b + 31.5, 4.2, 1.2, n=20)                     # Gebälk
    k.cyl(x + p, y + q, b + 32.7, 4.2, 3.0, n=20, cone=True)          # Kegeldach
    k.cyl(x + p, y + q, b + 35.5, 0.9, 2.4, n=14)                     # Urne (Maß C)
    k.build("PET_01_Khazneh", "sandstein")

    fg = Mesh()
    for u in (-8.65, 8.65):                                           # Dioskuren: Mann und Pferd zwischen äußeren Säulen ([B5])
        figure(fg, x, y, b, u - 0.9, -3.2, 1.0, az, h=4.2, r=0.45)
        place_box(fg, x, y, b, u + 0.6, -3.25, 2.4, 2.6, 0.5, 1.4, az)   # Pferdekörper (Relief)
        place_box(fg, x, y, b, u + 1.7, -3.25, 3.6, 0.6, 0.5, 1.2, az)   # Pferdehals/-kopf
    figure(fg, x, y, b, 0.0, -4.0, 23.5, az, h=3.2, r=0.5)            # Isis-Tyche vor der Tholos ([B1], Smarthistory)
    for u in (-6.6, 6.6, -11.8, 11.8):                                # Amazonen und Victorien beidseits der Tholos
        figure(fg, x, y, b, u, -3.4, 23.0, az, h=3.0, r=0.42)
    for u in (-9.2, 9.2):                                             # Adler/Greifen auf den Halbgiebeln ([B6], C)
        place_box(fg, x, y, b, u, -3.4, 33.3, 1.4, 0.6, 1.0, az)
    fg.build("PET_01_Figuren", "putz")


def build_addeir():
    """Ad-Deir. Fassade 47 x 47 m (Behörde Breite, Wikipedia Höhe), Tür 4 x 8 m, Kammer 11,5 x 11 x 10 m,
    erhöhte Plattform/Nische an der Rückwand, Urne 2-3 m ([B2], C). Ausrichtung nach Sonnenwende ([B13], C).
    """
    x, y, az = DEIR
    b = ground(x, y)
    rock = Mesh()
    place_box(rock, x, y, b, 0, 17.0, -3.0, 75.0, 40.0, 60.0, az)
    rock_ob = rock.build("PET_03_AdDeir_Fels", "sandstein")
    c = Mesh()
    place_box(c, x, y, b, 0, -1.5, 1.2, 4.0, 5.4, 8.0, az)           # Tür 4 x 8 m, Schwelle 1,2 m (C)
    place_box(c, x, y, b, 0, 6.7, 1.2, 11.5, 11.0, 10.0, az)         # Kammer 11,5 x 11 x 10 m
    place_box(c, x, y, b, 0, -0.5, 28.0, 14.0, 7.0, 19.0, az)        # Nische des Obergeschosses um die Tholos (C)
    carve(rock_ob, c)
    d = Mesh()
    place_box(d, x, y, b, 0, 11.2, 1.2, 6.0, 2.0, 1.0, az)           # erhöhte Plattform an der Rückwand ([B2])
    place_box(d, x, y, b, 0, -4.2, 0.0, 14.0, 2.4, 1.2, az)          # Stufen vor der Tür (C)
    for u in (-21.0, -12.0, 12.0, 21.0):                              # Halbsäulen unten (Kapitelle vereinfacht, [B2])
        p, q = rot(u, -2.8, az)
        d.cyl(x + p, y + q, b + 1.2, 1.0, 21.0, n=14)
        place_box(d, x, y, b, u, -2.8, 22.2, 2.4, 2.4, 1.2, az)
    place_box(d, x, y, b, 0, -3.3, 23.4, 47.0, 1.4, 3.0, az)          # Fries und Gesims ([B2])
    for u in (-10.0, 10.0):                                           # gebrochener Giebel (vereinfacht)
        place_box(d, x, y, b, u, -3.3, 26.4, 12.0, 1.2, 1.6, az)
    for u in (-19.0, 19.0):                                           # Obergeschoss, Seitenteile mit Halbsäulen
        for du in (-3.5, 3.5):
            p, q = rot(u + du, -2.8, az)
            d.cyl(x + p, y + q, b + 28.0, 0.9, 15.0, n=12)
        place_box(d, x, y, b, u, -3.0, 43.0, 11.0, 1.4, 2.0, az)
    p, q = rot(0, -0.5, az)                                           # Tholos in der Nische
    for i in range(10):
        a = 2 * math.pi * i / 10
        d.cyl(x + p + 6.0 * math.cos(a), y + q + 6.0 * math.sin(a), b + 28.0, 0.7, 15.0, n=10)
    d.cyl(x + p, y + q, b + 28.0, 5.0, 15.0, n=22)
    d.cyl(x + p, y + q, b + 43.0, 6.8, 1.6, n=22)
    d.cyl(x + p, y + q, b + 44.6, 6.8, 2.4, n=22, cone=True)          # Kegeldach (bis ca. 47 m)
    d.cyl(x + p, y + q, b + 46.4, 1.0, 3.0, n=14)                     # Urne 3 m ([B2], C)
    d.build("PET_03_AdDeir", "sandstein")


def build_qasr():
    """Qasr al-Bint. Nordfassade ([B8]). Bau 32 x 32 m auf 3 m hoher Plattform, 23 m hoch ([B9]; Tashman 2023 S. 158).
    Vorhalle fast 29 m breit, ca. 9 m tief, 18 m hoch; 4 Säulen Ø 2 m, 15 m hoch ([B9]); Joche 5,72 / 8 / 5,72 m (Tashman).
    Treppe 19 + 8 Stufen ([B9]); flache Nischen in den Seitenwänden ca. 10 m über Boden ([B9]).
    Hinten drei Räume, Mitte mit Altarplattform ([B8]); Raummaße nicht belegt (C).
    Altar 13,5 x 12 x 3 m in der Tempelachse, Treppe von Süden ([B10]); Abstand nicht belegt (C).
    """
    x, y, az = QASR
    b = ground(x, y)
    base = Mesh()
    place_box(base, x, y, b, 0, 0, 0.0, 34.0, 34.0, 3.0, az)          # Plattform 3 m (Grundfläche C)
    place_box(base, x, y, b, 0, 0, 3.0, 32.0, 32.0, 20.0, az)         # Bau 32 x 32 m, gesamt 23 m
    base_ob = base.build("PET_04_QasrAlBint", "pflaster")
    c = Mesh()
    place_box(c, x, y, b, 0, -12.5, 3.0, 29.0, 11.0, 18.0, az)       # Vorhalle 29 x 9 x 18 m (Front v = -16, Schnitt 2 m davor)
    place_box(c, x, y, b, 0, -5.0, 3.0, 6.0, 4.2, 10.0, az)          # Tür zur Cella (C)
    place_box(c, x, y, b, 0, 3.4, 3.0, 26.0, 13.0, 17.0, az)         # Cella (Maß C)
    for u in (-9.0, 0.0, 9.0):                                        # drei Räume hinten (Maß C)
        place_box(c, x, y, b, u, 12.4, 3.0 + (1.4 if u == 0 else 0.0), 8.0, 5.0, 12.0, az)
    for u in (-14.5, 14.5):
        place_box(c, x, y, b, u, -11.5, 13.0, 0.6, 3.0, 4.0, az)       # Nischen ca. 10 m über Boden ([B9])
    carve(base_ob, c)
    q_ = Mesh()
    for u in (-9.72, -4.0, 4.0, 9.72):                                # 4 Säulen Ø 2 m, 15 m ([B9], Tashman)
        p, q = rot(u, -15.0, az)
        q_.cyl(x + p, y + q, b + 3.0, 1.0, 15.0, n=16)
        place_box(q_, x, y, b, u, -15.0, 17.2, 2.6, 2.6, 0.8, az)      # Kapitell
    place_box(q_, x, y, b, 0, -15.0, 18.0, 29.0, 2.0, 3.0, az)         # Gebälk
    place_box(q_, x, y, b, 0, 0.0, 22.6, 32.4, 32.4, 0.6, az)          # Gesims / Stuckband
    place_box(q_, x, y, b, 0, 12.4, 3.0, 6.0, 3.0, 1.4, az)            # Altarplattform im mittleren Raum
    steps = 27
    for i in range(steps):                                            # 19 + 8 Stufen ([B9]); Absatz nach 19
        v = -17.0 - 0.35 * i - (2.0 if i >= 8 else 0.0)
        place_box(q_, x, y, b, 0, v, 0.0, 24.0, 0.35, 3.0 * (steps - i) / steps, az)
    place_box(q_, x, y, b, 0, -19.8 - 0.35 * 8, 0.0, 24.0, 2.0, 3.0 * 19 / steps, az)   # Absatz
    q_.build("PET_04_Qasr_Saeulen_Treppe", "putz")
    al = Mesh()                                                       # Altar 13,5 x 12 x 3 m, 30 m vor der Treppe (Abstand C)
    av = -16.0 - 11.5 - 30.0 - 6.0
    place_box(al, x, y, b, 0, av, 0.0, 13.5, 12.0, 3.0, az)
    for i in range(8):                                                # Treppe von Süden (vom Tempel her)
        place_box(al, x, y, b, 0, av + 6.0 + 0.4 * i + 0.2, 0.0, 6.0, 0.4, 3.0 * (8 - i) / 8, az)
    al.build("PET_04_Altar", "pflaster")


def carve_solid(target, verts, faces):
    """Boolesche Differenz mit einem beliebigen geschlossenen Körper."""
    me = bpy.data.meshes.new("cutter"); me.from_pydata(verts, [], faces); me.update(); recalc_normals(me)
    cut_ob = bpy.data.objects.new("cutter", me); bpy.context.collection.objects.link(cut_ob)
    mod = target.modifiers.new("cut", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.solver = "EXACT"; mod.object = cut_ob
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cut_ob); bpy.data.meshes.remove(me)


def arch_solid(x, y, b, u0, z0, r, depth, az, n=16):
    """Halbkreis-Bogen (Achse quer zur Wand) als geschlossener Körper: Mitte u0, Kämpferhöhe z0, Radius r."""
    verts = []
    for v in (-depth / 2, depth / 2):
        for k in range(n + 1):
            a = math.pi * k / n
            uu, zz = u0 + r * math.cos(a), z0 + r * math.sin(a)
            p, q = rot(uu, v, az)
            verts.append((x + p, y + q, b + zz))
    m = n + 1
    faces = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))]
    for k in range(n):
        faces.append((k, k + 1, m + k + 1, m + k))
    faces.append((n, 0, m, m + n))                                    # Unterseite (Kämpferlinie)
    return verts, faces


def build_gate():
    """Temenos-Tor am westlichen Ende der Kolonnadenstraße ([B12], WHE). 17 m breit ([B12]), 17 m hoch (WHE),
    drei Bogendurchgänge, der mittlere höher, vier Pfeiler auf profilierten Sockeln, Seitentürme, Holztüren.
    Ostfassade mit vier vorspringenden Säulen und Fries ([B4]); je sieben Reliefs an den inneren Pilastern des
    Mitteldurchgangs, nur Ostseite ([B12]).
    Proportionen nach Foto (universes.art, Westseite): Pfeiler ca. 2,1 m breit und bis zum Kämpfer ca. 11 m hoch
    (Personen als Maßstab), Mitteldurchgang ca. 3,6 m, Seitendurchgänge ca. 2,5 m (Konfidenz C).
    Turmmaße, Wandtiefe und Kämpferhöhe der Seitendurchgänge nicht belegt (C).
    """
    x, y = GATE_XY
    az = GATE_AZ
    b = ground(x, y)
    D = 4.0                                                           # Wandtiefe (C)
    wall = Mesh()
    place_box(wall, x, y, b, 0, 0, 0.0, 17.0, D, 17.0, az)
    wall_ob = wall.build("PET_Temenos_Tor", "pflaster")
    c = Mesh()
    place_box(c, x, y, b, 0, 0, -0.5, 3.6, D + 2, 11.5, az)          # Mitteldurchgang bis Kämpfer 11 m
    for u in (-5.15, 5.15):
        place_box(c, x, y, b, u, 0, -0.5, 2.5, D + 2, 7.5, az)        # Seitendurchgänge bis Kämpfer 7 m
    carve(wall_ob, c)
    v_, f_ = arch_solid(x, y, b, 0.0, 11.0, 1.8, D + 2, az)
    carve_solid(wall_ob, v_, f_)
    for u in (-5.15, 5.15):
        v_, f_ = arch_solid(x, y, b, u, 7.0, 1.25, D + 2, az)
        carve_solid(wall_ob, v_, f_)
    tm = wall_ob.data
    while tm.uv_layers:
        tm.uv_layers.remove(tm.uv_layers[0])
    auto_uv(tm, 0.25)

    g = Mesh()
    for u in (-7.45, -2.85, 2.85, 7.45):                              # profilierte Sockel
        place_box(g, x, y, b, u, 0, 0.0, 2.5, D + 0.6, 1.0, az)
    for u in (-10.0, 10.0):                                           # Seitentürme (WHE), Höhe/Breite C
        place_box(g, x, y, b, u, 0, 0.0, 3.0, D + 1.0, 13.0, az)
    for u in (-7.45, -2.85, 2.85, 7.45):                              # vier vorspringende Säulen an der Ostseite ([B4])
        p, q = rot(u, -D / 2 - 0.5, az)
        g.cyl(x + p, y + q, b + 1.0, 0.5, 10.0, n=12)
        place_box(g, x, y, b, u, -D / 2 - 0.5, 11.0, 1.4, 1.4, 0.7, az)   # verziertes Kapitell (vereinfacht)
    place_box(g, x, y, b, 0, -D / 2 - 0.4, 12.9, 17.0, 0.8, 1.0, az)  # Fries Ostseite ([B4])
    g.build("PET_Temenos_Tor_Saeulen", "pflaster")
    rf = Mesh()                                                       # 7 Reliefs je Seite am Mitteldurchgang, Ostseite
    for u in (-1.75, 1.75):
        for k in range(7):
            place_box(rf, x, y, b, u, -D / 2 + 0.6, 1.4 + k * 1.3, 0.2, 1.0, 1.0, az)
    rf.build("PET_Temenos_Tor_Reliefs", "putz")
    pv = Mesh()                                                       # Pflaster des Bezirks: Tor -> Platz vor dem Tempel (C)
    pv.polyline_strip([GATE_XY, (-200.0, 80.0), (-249.82, 120.0)], 20.0, ground)
    pv.build("PET_Temenos_Pflaster", "pflaster")

# ------------------------------------------------------------ Szene
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build_scene():
    setup_materials()
    # Gelände
    m = Mesh(); m.terrain(); ter = m.build("Gelaende", "gelaende", fix_normals=False)
    # Steilhänge als Fels: Flächen steiler als 18 Grad (30-m-DEM glättet Felswände) bekommen das Sandstein-Material (Fotos: Felswände um den Talkessel)
    ter.data.materials.append(MATS["sandstein"])
    # Neigung über Nachbarflächen glätten (2 Durchläufe), damit die Grenze Sand/Fels keine Treppenmuster zeigt; weiche Schattierung
    polys = ter.data.polygons
    vpoly = {}
    for poly in polys:
        for v in poly.vertices:
            vpoly.setdefault(v, []).append(poly.index)
    nz = [abs(poly.normal.z) for poly in polys]
    for _ in range(2):
        nz = [sum(nz[j] for v in poly.vertices for j in vpoly[v]) / sum(len(vpoly[v]) for v in poly.vertices) for poly in polys]
    for poly, z in zip(polys, nz):
        poly.material_index = 1 if z < 0.951 else 0
        poly.use_smooth = True

    build_khazneh()
    build_addeir()
    build_qasr()

    # PET_02 Theater: 45 Reihen, Stufe 0,55 m, Radius 12 bis 43,5 m (v5 85 x 65 m, Maße unbelegt)
    x, y, az = 365.12, -410.7, 330
    b = ground(x, y)
    t = Mesh()
    for i in range(45):
        r1 = 12.0 + 0.7 * i
        r2 = r1 + 0.7
        z1 = b + 0.55 * (i + 1)
        t.sector(x, y, r1, r2, b, z1, 180, 360, az, n=24)
    st = Mesh()
    st.box(x, y + 2.0, b, 20.0, 6.0, 1.2, az)                       # Bühnenpodest
    for lvl in range(3):                                            # dreistöckige Bühnenrückwand (Lonely Planet)
        st.box(x, y + 9.0, b + 1.2 + lvl * 4.0, 20.0, 1.2, 4.0, az)
    t.v.extend(st.v); t.f.extend([tuple(i + len(t.v) - len(st.v) for i in fc) for fc in st.f])
    t.build("PET_02_Theater", "sandstein")

    # PET_05 Kolonnadenstraße: Polyline Theater -> Zentrum -> Qasr; 120 Säulen (60 je Seite), Fahrbahn 6 m + Gehwege
    pts = [(365.12, -410.7), (0.0, 0.0), GATE_XY]   # Straße endet am Temenos-Tor (westliches Straßenende, [B12])
    dense = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        for s in np.linspace(0, 1, max(2, int(L / 4))):
            dense.append((x0 + (x1 - x0) * s, y0 + (y1 - y0) * s))
    st2 = Mesh()
    st2.polyline_strip(dense, 16.0, ground)
    st2.build("PET_05_Strasse", "pflaster")
    # Säulen als verknüpfte Kopien
    cols_mesh = Mesh(); cols_mesh.cyl(0, 0, 0, 0.45, 8.0, n=10)
    me = bpy.data.meshes.new("SaeuleMesh"); me.from_pydata(cols_mesh.v, [], cols_mesh.f); me.update()
    auto_uv(me, 0.25); me.materials.append(MATS["putz"])
    seg = [math.hypot(dense[i + 1][0] - dense[i][0], dense[i + 1][1] - dense[i][1]) for i in range(len(dense) - 1)]
    cum = np.concatenate([[0], np.cumsum(seg)])
    total = cum[-1]
    spacing = total / 60.0
    for side in (-1, 1):
        for k in range(60):
            s = (k + 0.5) * spacing
            i = min(np.searchsorted(cum, s) - 1, len(seg) - 1)
            i = max(i, 0)
            t_ = (s - cum[i]) / seg[i] if seg[i] else 0
            x = dense[i][0] + (dense[i + 1][0] - dense[i][0]) * t_
            y = dense[i][1] + (dense[i + 1][1] - dense[i][1]) * t_
            dx, dy = dense[i + 1][0] - dense[i][0], dense[i + 1][1] - dense[i][1]
            l = math.hypot(dx, dy) or 1
            ox, oy = -dy / l * 7.0 * side, dx / l * 7.0 * side
            ob = bpy.data.objects.new(f"Saeule_{side}_{k}", me)
            ob.location = (x + ox, y + oy, ground(x + ox, y + oy))
            bpy.context.collection.objects.link(ob)

    # PET_06 Königsgräber: Fassaden (Palast 49 x 46, Urnen 26 x 16,5, Korinth 27,55 x 28, Seiden 25 x 25 Platzhalter)
    x0, y0, az = 393.95, 111.0, 270
    kg = Mesh()
    tombs = [("palast", 0.0, 49.0, 46.0), ("urne", -60.0, 26.0, 16.5),
             ("korinth", 40.0, 27.55, 28.0), ("seide", 80.0, 25.0, 25.0)]
    for nm, off, w, h in tombs:
        p, q = rot(off, 0, az)
        bb = ground(x0 + p, y0 + q)
        kg.box(x0 + p, y0 + q, bb, w, 12.0, h, az)
        for j in range(5):                                        # Pilaster
            pp = -w / 2 + 4 + j * (w - 8) / 4
            a, c = rot(pp, -6.2, az)
            kg.box(x0 + p + a, y0 + q + c, bb, 1.2, 0.8, h * 0.95, az)
    kg.build("PET_06_Koenigsgraeber", "band")

    # Umgebung: Terrain-Gelände bleibt, Pflanzen werden in Stufe B ergänzt.
    return


def add_lights():
    bpy.ops.object.light_add(type="SUN")
    sun = bpy.context.object
    sun.name = "Sonne"
    sun.data.energy = 4.0
    sun.data.color = (1.0, 0.92, 0.82)
    bpy.context.scene.world = bpy.data.worlds.new("Welt")
    bpy.context.scene.world.use_nodes = True
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.55, 0.7, 0.9, 1.0)
    bg.inputs[1].default_value = 1.0


def point_sun(az, el):
    d = (math.sin(math.radians(az)) * math.cos(math.radians(el)),
         math.cos(math.radians(az)) * math.cos(math.radians(el)),
         math.sin(math.radians(el)))
    sun = bpy.data.objects["Sonne"]
    sun.rotation_euler = (-(d[0]), -(d[1]), -(d[2]))
    from mathutils import Vector
    sun.rotation_euler = Vector((-d[0], -d[1], -d[2])).to_track_quat("-Z", "Y").to_euler()


CAMS = {
    # name: (Kamera-Position, Ziel), lokal. Blickrichtungen aus daten/belege_details.md
    "CAM_01_KHAZNEH": ((682.21 + 52 * math.sin(math.radians(63)), -699.3 + 52 * math.cos(math.radians(63)), ground(682, -699) + 3),
                       (682.21, -699.3, ground(682, -699) + 18)),
    "CAM_02_THEATER_KOLONNADE": ((365 - 40, -410 + 120, ground(365, -410) + 22), (0, 0, ground(0, 0) + 8)),
    "CAM_03_ADDEIR": ((-1143.41 + 44 * math.sin(math.radians(242.5)), 888 + 44 * math.cos(math.radians(242.5)), ground(-1143, 888) + 12),
                      (-1143.41, 888.0, ground(-1143, 888) + 22)),
    "CAM_08_TOR_WEST": ((-150 + 30 * math.sin(math.radians(287)), 46.6 + 30 * math.cos(math.radians(287)), ground(-150, 46.6) + 1.7),
                        (-150 + 60 * math.sin(math.radians(107)), 46.6 + 60 * math.cos(math.radians(107)), ground(-150, 46.6) + 12)),
    "CAM_04_TOR": ((-150 + 40 * math.sin(math.radians(107)), 46.6 + 40 * math.cos(math.radians(107)), ground(-150, 46.6) + 6),
                   (-150.0, 46.6, ground(-150, 46.6) + 8)),
    "CAM_05_QASR_VON_NORD": ((-249.82, 165.0, ground(-249.82, 165.0) + 6), (-249.82, 77.7, ground(-249.82, 77.7) + 12)),
    "CAM_06_THEATER": ((365, -360, ground(365, -360) + 6), (365, -440, ground(365, -440) + 12)),
    "CAM_07_KHAZNEH_INNEN": ((682.21 + 4.5 * math.sin(math.radians(243)), -699.3 + 4.5 * math.cos(math.radians(243)), ground(682, -699) + 4.5),
                             (682.21 + 18 * math.sin(math.radians(243)), -699.3 + 18 * math.cos(math.radians(243)), ground(682, -699) + 6)),
}


def add_cams():
    from mathutils import Vector
    for nm, (loc, tgt) in CAMS.items():
        cam = bpy.data.cameras.new(nm)
        cam.lens = 32
        ob = bpy.data.objects.new(nm, cam)
        bpy.context.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def render_all():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = int(os.environ.get("SAMPLES", 32))
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    prefix = os.environ.get("PREFIX", "petra_stufe_b")
    sc.view_settings.exposure = -0.5
    presets = [("CAM_01_KHAZNEH", (22.4, 103.6), "khazneh"),
               ("CAM_02_THEATER_KOLONNADE", (58.7, 165.1), "kolonnade"),
               ("CAM_03_ADDEIR", (22.7, 256.0), "addeir"),
               ("CAM_04_TOR", (22.4, 103.6), "tor"),
               ("CAM_05_QASR_VON_NORD", (58.7, 165.1), "qasr_nord"),
               ("CAM_06_THEATER", (58.7, 165.1), "theater"),
               ("CAM_07_KHAZNEH_INNEN", (22.4, 103.6), "khazneh_innen"),
               ("CAM_08_TOR_WEST", (58.7, 165.1), "tor_west")]
    only = os.environ.get("ONLY")
    for cam, (el, az), tag in presets:
        if only and tag != only:
            continue
        sc.camera = bpy.data.objects[cam]
        point_sun(az, el)
        lamp = bpy.data.objects.get("Innenlicht")
        if tag.endswith("innen"):
            if lamp is None:
                ld = bpy.data.lights.new("Innenlicht", "POINT"); ld.energy = 6000.0; ld.shadow_soft_size = 2.0
                lamp = bpy.data.objects.new("Innenlicht", ld); bpy.context.collection.objects.link(lamp)
            lamp.location = sc.camera.location
            lamp.hide_render = False
        elif lamp is not None:
            lamp.hide_render = True
        sc.render.filepath = os.path.join(REN, f"{prefix}_{tag}.png")
        bpy.ops.render.render(write_still=True)
        print("gerendert", sc.render.filepath)


def export():
    os.makedirs(MOD, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MOD, "petra_stufe_a.blend"))
    bpy.ops.export_scene.gltf(filepath=os.path.join(MOD, "petra_stufe_a.glb"), export_format="GLB",
                              export_apply=True, use_selection=False)
    print("exportiert: modell/petra_stufe_a.glb")


if __name__ == "__main__":
    if MODE == "build":
        clear()
        build_scene()
        add_lights()
        add_cams()
        point_sun(103.6, 22.4)
        export()
    elif MODE == "build_b":
        clear()
        build_scene()
        add_details()
        add_reliefs()
        add_cliffs()
        add_lights()
        add_cams()
        point_sun(103.6, 22.4)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MOD, "petra_stufe_b.blend"))
        bpy.ops.export_scene.gltf(filepath=os.path.join(MOD, "petra_stufe_b.glb"), export_format="GLB",
                                  export_apply=True, use_selection=False)
        print("exportiert: modell/petra_stufe_b.glb")
    elif MODE == "render":
        bpy.ops.wm.open_mainfile(filepath=os.path.join(MOD, os.environ.get("BLEND", "petra_stufe_b.blend")))
        os.makedirs(REN, exist_ok=True)
        render_all()
