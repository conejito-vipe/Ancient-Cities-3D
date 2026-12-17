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
        verts = [(float(x), float(y), float(DEM[r, c])) for r, y in enumerate(ys) for c, x in enumerate(xs)]
        nx = len(xs)
        faces = []
        for r in range(len(ys) - 1):
            for c in range(nx - 1):
                a = r * nx + c
                faces.append((a, a + 1, a + nx + 1, a + nx))
        self._add(verts, faces)

    def build(self, name, mat):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        auto_uv(me, 0.25)
        ob.data.materials.append(MATS[mat])
        return ob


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
    x, y, az = 682.21, -699.3, 315
    b = ground(x, y); p, q = rot(0, -3.1, az)
    dk.box(x + p, y + q, b, 6.0, 0.4, 9.0, az)                    # Khazneh-Portal (Platzhalter)
    x, y, az = -1143.41, 888.0, 135
    b = ground(x, y); p, q = rot(0, -3.1, az)
    dk.box(x + p, y + q, b, 4.0, 0.4, 8.0, az)                    # Ad-Deir-Tür 4 x 8 m (ermakvagus, Wikipedia 8 m)
    x, y, az = -249.82, 77.7, 0
    b = ground(x, y)
    dk.box(x, y - 8.0, b + 3.0, 7.0, 0.4, 9.0, az)                # Qasr-Cella-Eingang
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

    # Qasr al-Bint: Kapitelle und Stuckband
    x, y, az = -249.82, 77.7, 0
    b = ground(x, y)
    qc = Mesh()
    for pp in (-9.72, -4.0, 4.0, 9.72):
        qc.box(x + pp, y - 14.8, b + 16.7, 2.0, 2.0, 0.6, 0)         # Kapitell (korinthisch vereinfacht)
    qc.box(x, y, b + 22.3, 28.5, 28.2, 0.5, 0)                       # Stuckband
    qc.build("PET_Qasr_Detail", "putz")

    # Temenos-Tor (Hadrianstor), dreibogig. Lage laut Petra-Behörde: vor dem westlichen Eingang des Tempels (Qasr al-Bint).
    # Höhe 17 m laut World History Encyclopedia. Breite 14 m ist Platzhalter (keine Quelle).
    x, y = -283.0, 78.0
    b = ground(x, y)
    g = Mesh()
    for yy in (-7.0, 7.0):
        g.box(x, y + yy, b, 3.0, 3.0, 14.0, 0)                       # Seitenpfeiler
    g.box(x, y, b, 3.0, 3.0, 14.0, 0)                                # Mittelpfeiler (Mitteldurchgang)
    g.box(x, y, b + 14.0, 3.0, 14.0, 3.0, 0)                         # Gebälk und Attika bis 17 m
    for yy in (-3.5, 3.5):
        g.box(x, y + yy, b, 2.4, 3.0, 9.0, 0)                        # Seitendurchgänge (vereinfacht)
    g.build("PET_Temenos_Tor", "pflaster")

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
    - Qasr al-Bint 03: Fels steht direkt hinter dem Tempel, etwa 2 bis 3 mal Tempelhöhe (Tempel 23 m, Fels 40 m).
    - Amphitheatre Petra 1: Theater ist in einen steilen Felshang gehauen, der Fels überragt die Sitzreihen deutlich (Theater 25 m, Fels 55 m).
    Höhen und Formen sind geschätzt, nicht vermessen (Konfidenz C).
    """
    cliff_block("PET_Felsrahmen_Nord", -340.0, -150.0, 112.0, 150.0, 40.0, 5)
    cliff_block("PET_Felsrahmen_Theater", 300.0, 430.0, -520.0, -452.0, 55.0, 7)


def add_reliefs():
    """Stufe B, Reliefs und Gliederung. Belegt sind: Nischen und Fassadengliederung an Petra-Felsfassaden (Fotos),
    korinthische Ordnung (Khazneh, Qasr al-Bint), Fresken-Nischen an der Bühnenrückwand (Lonely Planet),
    Pilaster und Giebel an den Königsgräbern (Madain). Die Anordnung im Einzelnen ist Schätzung (Konfidenz C).
    """
    rl = Mesh()
    # Khazneh: Gesims und Nischen rechts/links der Tholos
    x, y, az = 682.21, -699.3, 315
    b = ground(x, y)
    for u in (-9.0, 9.0):
        p, q = rot(u, -3.2, az)
        rl.box(x + p, y + q, b + 26.0, 2.0, 0.8, 4.0, az)           # Nische (vertieft dargestellt)
    p, q = rot(0, -3.4, az)
    rl.box(x + p, y + q, b + 20.8, 24.9, 0.6, 0.6, az)               # Fries-Gesims
    # Ad-Deir: Gesimse und Nischen seitlich des Portals
    x, y, az = -1143.41, 888.0, 135
    b = ground(x, y)
    for u in (-16.0, 16.0):
        p, q = rot(u, -3.2, az)
        rl.box(x + p, y + q, b + 20.0, 3.0, 0.8, 5.0, az)           # Nische
    p, q = rot(0, -3.4, az)
    rl.box(x + p, y + q, b + 38.0, 47.0, 0.6, 0.8, az)               # Gesims unter Tholos
    # Qasr al-Bint: Gebälkfries und Eckpilaster
    x, y, az = -249.82, 77.7, 0
    b = ground(x, y)
    rl.box(x, y - 14.1, b + 19.3, 27.9, 0.6, 0.8, 0)                 # Fries
    for cx in (-13.95, 13.95):
        for cy in (-13.81, 13.81):
            rl.box(x + cx, y + cy, b + 3.0, 1.0, 1.0, 19.0, 0)     # Eckpilaster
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

    # Khazneh-Figuren (Madain Project): Dioskuren beidseits des Eingangs, Isis-Tyche an der Tholos,
    # Amazonen und Victorien beidseits der Tholos. Form und Größe sind Platzhalter (Konfidenz C).
    fg = Mesh()
    x, y, az = 682.21, -699.3, 315
    b = ground(x, y)
    for u in (-4.5, 4.5):                                            # Dioskuren
        p, q = rot(u, -3.6, az)
        fg.box(x + p, y + q, b, 1.6, 1.2, 1.0, az)                   # Sockel
        fg.cyl(x + p, y + q, b + 1.0, 0.5, 3.2, n=10)                 # Figur
    p, q = rot(0, -7.4, az)
    fg.cyl(x + p, y + q, b + 29.5, 0.5, 3.0, n=10)                    # Isis-Tyche vor der Tholos
    for u in (-6.5, -11.0, 6.5, 11.0):                               # Amazonen und Victorien
        p, q = rot(u, -3.6, az)
        fg.cyl(x + p, y + q, b + 29.5, 0.45, 2.8, n=10)
    fg.build("PET_01_Figuren", "sandstein")


# ------------------------------------------------------------ Szene
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build_scene():
    setup_materials()
    # Gelände
    m = Mesh(); m.terrain(); m.build("Gelaende", "gelaende")

    # PET_01 Al-Khazneh: Fassade 24,9 x 38,8 m (Mittel Q2/Q3), Azimut 315 (v5, unbelegt)
    x, y, az = 682.21, -699.3, 315
    b = ground(x, y)
    k = Mesh()
    k.box(x, y, b, 24.9, 6.0, 38.8, az)                              # Felsfassade
    for i in range(6):                                              # 6 korinthische Säulen (Platzhalter)
        u = -10.5 + i * 4.2
        p, q = rot(u, -3.2, az)
        k.cyl(x + p, y + q, b + 4.0, 0.7, 16.0, n=12)
    p, q = rot(0, -3.0, az)
    k.box(x + p, y + q, b + 20.0, 24.0, 1.2, 1.0, az)                # Gebälk
    p, q = rot(0, -3.0, az)                                          # Tholos vor die Fassade
    k.cyl(x + p, y + q, b + 29.0, 4.2, 6.0, n=18)                    # Tholos (vereinfacht)
    k.cyl(x + p, y + q, b + 35.0, 4.8, 0.8, n=18)
    k.cyl(x + p, y + q, b + 36.0, 2.0, 2.4, n=14, cone=True)          # Urne (Platzhalter)
    k.build("PET_01_Khazneh", "sandstein")

    # PET_03 Ad-Deir: Fassade 47 x 47 m (Wikipedia-Höhe, Behörde-Breite), Azimut 135 (v5)
    x, y, az = -1143.41, 888.0, 135
    b = ground(x, y)
    d = Mesh()
    d.box(x, y, b, 47.0, 6.0, 47.0, az)
    p, q = rot(0, -3.0, az)
    d.box(x + p, y + q, b + 0.0, 8.0, 0.8, 8.0, az)                  # Portal (Hinweis: Vorplatz)
    p, q = rot(0, -3.0, az)                                          # Tholos vor die Fassade
    d.cyl(x + p, y + q, b + 47.0, 7.0, 7.0, n=18)                    # Tholos
    d.cyl(x + p, y + q, b + 54.0, 8.0, 0.8, n=18)
    d.cyl(x + p, y + q, b + 55.0, 1.5, 3.0, n=16, cone=True)          # Urne 2-3 m (ermakvagus, Konfidenz C; v5 9 m unbelegt)
    d.build("PET_03_AdDeir", "sandstein")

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

    # PET_04 Qasr al-Bint: Podium 3 m, Wände 23 m gesamt (v5 / Madain), 32 x 32 m, Azimut 0
    x, y, az = -249.82, 77.7, 0
    b = ground(x, y)
    q_ = Mesh()
    q_.box(x, y, b, 32.0, 32.0, 3.0, az)                             # Podium
    q_.box(x, y, b + 3.0, 27.90, 27.62, 20.0, az)                    # Bau 27,90 x 27,62 m, 23 m hoch (Tashman 2023, S. 160)
    COLS_Q = (-9.72, -4.0, 4.0, 9.72)                               # Joche 5,72 / 8 / 5,72 m (Tashman 2023, S. 160)
    for p in COLS_Q:
        q_.cyl(x + p, y - 14.8, b + 3.0, 0.9, 14.0, n=12)
    q_.box(x, y - 14.8, b + 17.0, 22.0, 1.4, 1.2, az)                 # Gebälk Vorhalle
    q_.build("PET_04_QasrAlBint", "pflaster")

    # PET_05 Kolonnadenstraße: Polyline Theater -> Zentrum -> Qasr; 120 Säulen (60 je Seite), Fahrbahn 6 m + Gehwege
    pts = [(365.12, -410.7), (0.0, 0.0), (-249.82, 77.7)]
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
    # name: (Kamera-Position, Ziel), lokal
    "CAM_01_KHAZNEH": ((682 + 30, -699 - 90, ground(682, -699) + 6), (682.21, -699.3, ground(682, -699) + 20)),
    "CAM_02_THEATER_KOLONNADE": ((365 - 40, -410 + 120, ground(365, -410) + 22), (0, 0, ground(0, 0) + 8)),
    "CAM_05_QASR_VON_SUED": ((-330, -60, ground(-330, -60) + 4), (-250, 110, ground(-250, 110) + 30)),
    "CAM_06_THEATER": ((365, -360, ground(365, -360) + 6), (365, -440, ground(365, -440) + 12)),
    "CAM_04_TOR": ((-240, 40, ground(-240, 40) + 2), (-283, 78, ground(-283, 78) + 8)),
    "CAM_03_ADDEIR": ((-1143 + 30, 888 - 140, ground(-1143, 888) + 4), (-1143, 888, ground(-1143, 888) + 22)),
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
               ("CAM_04_TOR", (58.7, 165.1), "tor"),
               ("CAM_05_QASR_VON_SUED", (58.7, 165.1), "qasr_sued"),
               ("CAM_06_THEATER", (58.7, 165.1), "theater")]
    only = os.environ.get("ONLY")
    for cam, (el, az), tag in presets:
        if only and tag != only:
            continue
        sc.camera = bpy.data.objects[cam]
        point_sun(az, el)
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
