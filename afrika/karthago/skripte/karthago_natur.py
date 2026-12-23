"""Gelände, Horizont, Pflanzen und Menschen für Karthago (Detail-Standard tools/DETAIL_STANDARD.md).

Kein eigener Effekt beim Import. Alle Pflanzen, Grasbüschel und Figuren teilen je Art ein Mesh, damit der Browser sie als
Instanzen zeichnet (Handy-tauglich). Annahmen: Arten (Ölbaum, Dattelpalme, Zypresse, Strauch, Gras), Verteilung,
Horizont (Boukornine und Cap Bon im Südosten, Hügel im Westen, schematisch), Figuren.
"""
import math, os, random

import numpy as np


def _mat(name, rgb, rough=0.8):
    import bpy
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m


def _mesh(name, parts):
    """parts: Liste (bmesh-Funktion, Materialindex); erzeugt ein Mesh mit mehreren Materialien."""
    import bpy, bmesh
    bm = bmesh.new()
    for build, mi in parts:
        before = set(bm.faces)
        build(bm)
        for fc in bm.faces:
            if fc not in before:
                fc.material_index = mi
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _tube(bm, p, q, r0, r1, n=6):
    import bmesh
    from mathutils import Vector, Matrix
    p, q = Vector(p), Vector(q); d = q - p
    rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r0, radius2=r1, depth=d.length,
                          matrix=Matrix.Translation((p + q) / 2) @ rot)


def _blob(bm, c, s, sub=1):
    import bmesh
    from mathutils import Matrix
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*s, 1)))


def _frond(bm, base, ang, length, droop, width=0.35):
    """Palmwedel als beidseitiges, gebogenes Band (5 Abschnitte)."""
    pts = []
    for k in range(6):
        t = k / 5
        r = length * t; z = 0.35 * length * t - droop * t * t
        pts.append((base[0] + r * math.cos(ang), base[1] + r * math.sin(ang), base[2] + z))
    nx, ny = -math.sin(ang) * width, math.cos(ang) * width
    for side in (0, 1):                                                 # Vorder- und Rückseite mit eigenen Punkten
        vs = []
        for k, (x, y, z) in enumerate(pts):
            w = math.sin(math.pi * min(1, (k + 0.5) / 5))
            vs.append(bm.verts.new((x + nx * w, y + ny * w, z))); vs.append(bm.verts.new((x - nx * w, y - ny * w, z - 0.05)))
        for k in range(5):
            q = (vs[2 * k], vs[2 * k + 1], vs[2 * k + 3], vs[2 * k + 2])
            bm.faces.new(q if side == 0 else q[::-1])


def species_meshes():
    """Ein Mesh je Art: Ölbaum, Dattelpalme, Zypresse, Strauch, Gras (grün), Gras (trocken), Figuren (3 Farben)."""
    import bpy
    bark = _mat("Natur_Rinde", (0.30, 0.24, 0.18)); palmtrunk = _mat("Natur_Palmstamm", (0.42, 0.34, 0.24))
    olive = _mat("Natur_Oelbaum_Laub", (0.33, 0.39, 0.25)); palm = _mat("Natur_Palme_Laub", (0.25, 0.36, 0.14))
    cyp = _mat("Natur_Zypresse_Laub", (0.13, 0.22, 0.10)); shrub = _mat("Natur_Strauch", (0.30, 0.34, 0.18))
    grass = _mat("Natur_Gras", (0.38, 0.45, 0.20)); dry = _mat("Natur_Gras_trocken", (0.66, 0.58, 0.36))
    skin = _mat("Natur_Haut", (0.55, 0.38, 0.27)); hair = _mat("Natur_Haar", (0.10, 0.08, 0.06))
    m = {}

    def olive_parts(bm):
        _tube(bm, (0, 0, 0), (0.2, 0.1, 1.8), 0.32, 0.22, 7)
        for ang, h in ((0.3, 3.4), (2.4, 3.1), (4.3, 3.3)):
            _tube(bm, (0.2, 0.1, 1.7), (1.4 * math.cos(ang), 1.4 * math.sin(ang), h), 0.16, 0.08, 6)
    def olive_leaves(bm):
        for c, s in (((0, 0, 3.9), (2.0, 2.0, 1.2)), ((1.4, 0.4, 3.4), (1.3, 1.2, 0.9)), ((-1.1, 1.0, 3.3), (1.2, 1.3, 0.9)),
                     ((-0.5, -1.3, 3.5), (1.3, 1.1, 0.9)), ((0.6, -0.4, 4.6), (1.1, 1.1, 0.7))):
            _blob(bm, c, s)
    m["Oelbaum"] = _mesh("Natur_Oelbaum", [(olive_parts, 0), (olive_leaves, 1)]); m["Oelbaum"].materials.append(bark); m["Oelbaum"].materials.append(olive)

    def palm_trunk(bm):
        for k in range(6):                                              # leicht gebogener, geringelter Stamm, 9 m
            z0, z1 = 1.5 * k, 1.5 * (k + 1)
            _tube(bm, (0.04 * z0 * z0 / 9, 0, z0), (0.04 * z1 * z1 / 9, 0, z1), 0.28 - 0.01 * k, 0.27 - 0.01 * k, 8)
    def palm_fronds(bm):
        top = (0.04 * 81 / 9, 0, 9.0)
        for k in range(14):
            _frond(bm, top, 2 * math.pi * k / 14 + 0.2 * (k % 2), 3.6 + 0.5 * (k % 3), 1.6 + 0.4 * (k % 2))
    m["Palme"] = _mesh("Natur_Dattelpalme", [(palm_trunk, 0), (palm_fronds, 1)]); m["Palme"].materials.append(palmtrunk); m["Palme"].materials.append(palm)

    def cyp_trunk(bm):
        _tube(bm, (0, 0, 0), (0, 0, 1.4), 0.2, 0.15, 6)
    def cyp_leaves(bm):
        for z, r, s in ((2.6, 1.1, 1.6), (4.6, 1.0, 1.7), (6.6, 0.8, 1.7), (8.4, 0.55, 1.4), (9.6, 0.3, 0.8)):
            _blob(bm, (0, 0, z), (r, r, s))
    m["Zypresse"] = _mesh("Natur_Zypresse", [(cyp_trunk, 0), (cyp_leaves, 1)]); m["Zypresse"].materials.append(bark); m["Zypresse"].materials.append(cyp)

    def shrub_parts(bm):
        for c, s in (((0, 0, 0.45), (0.8, 0.7, 0.5)), ((0.5, 0.3, 0.35), (0.5, 0.5, 0.4)), ((-0.4, 0.2, 0.3), (0.5, 0.45, 0.35))):
            _blob(bm, c, s)
    m["Strauch"] = _mesh("Natur_Strauch", [(shrub_parts, 0)]); m["Strauch"].materials.append(shrub)

    def tuft(bm):
        for k in range(7):                                              # 7 beidseitige Halme, 0,3-0,5 m
            a = 2 * math.pi * k / 7; l = 0.3 + 0.03 * k
            for side in (0, 1):
                p0 = bm.verts.new((0.05 * math.cos(a + 1.6), 0.05 * math.sin(a + 1.6), 0))
                p1 = bm.verts.new((-0.05 * math.cos(a + 1.6), -0.05 * math.sin(a + 1.6), 0))
                p2 = bm.verts.new((0.18 * math.cos(a), 0.18 * math.sin(a), l))
                bm.faces.new((p0, p1, p2) if side == 0 else (p2, p1, p0))
    for key, mt in (("Gras", grass), ("Gras_trocken", dry)):
        m[key] = _mesh(f"Natur_{key}", [(tuft, 0)]); m[key].materials.append(mt)

    for k, rgb in enumerate(((0.85, 0.82, 0.74), (0.55, 0.22, 0.18), (0.30, 0.36, 0.52))):
        cloth = _mat(f"Natur_Tunika_{k}", rgb)
        def body(bm):
            _tube(bm, (0, 0, 0), (0, 0, 1.38), 0.26, 0.17, 8)              # Tunika bis zur Schulter
            _tube(bm, (0.2, 0, 1.3), (0.24, 0, 0.8), 0.06, 0.05, 5); _tube(bm, (-0.2, 0, 1.3), (-0.24, 0, 0.8), 0.06, 0.05, 5)
        def head(bm):
            _tube(bm, (0, 0, 1.38), (0, 0, 1.5), 0.06, 0.06, 6); _blob(bm, (0, 0, 1.6), (0.11, 0.12, 0.13))
        def hairp(bm):
            _blob(bm, (0, -0.02, 1.66), (0.115, 0.115, 0.08))
        mm = _mesh(f"Natur_Figur_{k}", [(body, 0), (head, 1), (hairp, 2)])
        for x in (cloth, skin, hair):
            mm.materials.append(x)
        m[f"Figur_{k}"] = mm
    return m


def instance(C_K, me, name, x, y, z, rot=0.0, s=1.0):
    import bpy
    ob = bpy.data.objects.new(name, me); ob.location = (x, y, z); ob.rotation_euler = (0, 0, rot); ob.scale = (s, s, s)
    C_K.objects.link(ob); return ob


def ground_classes(DEM, STEP, built):
    """Bodenart je Rasterpunkt: 0 Sand (Küste), 1 Fels (steil), 2 Erde (bebaut, Wege), 3 trockenes Gras, 4 Gras."""
    gy, gx = np.gradient(DEM, STEP)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    from PIL import Image
    rng = np.random.default_rng(7)
    small = Image.fromarray((rng.random((DEM.shape[0] // 8, DEM.shape[1] // 8)) * 255).astype(np.uint8))
    noise = np.asarray(small.resize((DEM.shape[1], DEM.shape[0]), Image.BICUBIC)).astype(float) / 255
    cls = np.where(noise > 0.5, 3, 4)
    cls = np.where(built, 2, cls)
    cls = np.where(slope > 16, 1, cls)
    cls = np.where(DEM < 2.5, 0, cls)
    return cls, slope


def bake_ground(DEM, STEP, built, path, size=1024):
    """Farbtextur des Geländes (eine Kachel über das ganze Raster, 1024 px = rund 3 m je Pixel) nach Bodenart."""
    from PIL import Image, ImageFilter
    cls, slope = ground_classes(DEM, STEP, built)
    cols = np.array([[0.80, 0.72, 0.56], [0.55, 0.50, 0.44], [0.62, 0.52, 0.40], [0.62, 0.58, 0.40], [0.42, 0.48, 0.26]]) * 255
    img = cols[cls]
    big = np.asarray(Image.fromarray(img.astype(np.uint8)).resize((size, size), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))).astype(float)
    rng = np.random.default_rng(11)
    n = np.asarray(Image.fromarray((rng.random((size // 4, size // 4)) * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC)).astype(float) / 255
    n2 = rng.random((size, size))
    big = big * (0.88 + 0.16 * n[..., None]) * (0.95 + 0.07 * n2[..., None])
    Image.fromarray(np.clip(big, 0, 255).astype(np.uint8)).save(path, quality=88)
    return cls


def ground_material(path):
    import bpy
    m = bpy.data.materials.new("Boden_Bodenarten"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); t.extension = "EXTEND"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95
    return m


def terrain_uv(me, X0, Y1, STEP, N):
    uv = me.uv_layers.new(name="UVMap")
    ext = STEP * (N - 1)
    for lp in me.loops:
        v = me.vertices[lp.vertex_index].co
        uv.data[lp.index].uv = ((v.x - X0) / ext, (v.y - (Y1 - ext)) / ext)


def horizon(C_K, add_fn, center_z=0.0, R=10000.0):
    """Horizont: Höhenzug als Band in 10 km Abstand. Höhen winkeltreu von der echten Entfernung auf 10 km umgerechnet
    (Annahme, schematisch): Boukornine (576 m, rund 18 km SSE) und Cap-Bon-Höhen (bis 637 m, 40-60 km ESE), Hügel um Tunis
    im Südwesten und Westen (100-300 m, 10-15 km), offenes Meer von Nordwest über Nord bis Ost."""
    import bpy
    prof = [(0, 0), (60, 0), (85, 40), (100, 90), (120, 130), (140, 200), (155, 320), (165, 260), (180, 170), (200, 140),
            (220, 120), (245, 160), (270, 150), (295, 190), (310, 120), (325, 30), (340, 0), (360, 0)]
    def H(az):
        for (a0, h0), (a1, h1) in zip(prof, prof[1:]):
            if a0 <= az <= a1:
                t = (az - a0) / (a1 - a0); return h0 + (h1 - h0) * t
        return 0.0
    rng = random.Random(3)
    v, f = [], []
    n = 360
    for k in range(n):
        az = 360.0 * k / n
        h = H(az) * (0.8 + 0.4 * rng.random()) if H(az) > 0 else 0
        a = math.radians(az)                                            # Azimut von Nord im Uhrzeigersinn
        x, y = R * math.sin(a), R * math.cos(a)
        x2, y2 = (R + 1500) * math.sin(a), (R + 1500) * math.cos(a)
        v += [(x, y, center_z - 5), (x2, y2, center_z + h)]
    for k in range(n):
        i, j = 2 * k, 2 * ((k + 1) % n)
        f.append((i, j, j + 1, i + 1))
    me = bpy.data.meshes.new("Horizont"); me.from_pydata(v, [], f); me.update()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    for fc in bm.faces:                                                 # nach innen (zur Stadt) zeigen
        c = fc.calc_center_median()
        if fc.normal.dot(-c) < 0:
            fc.normal_flip()
    bm.to_mesh(me); bm.free()
    return add_fn("Horizont", me, _mat("Horizont_Berge", (0.47, 0.52, 0.55), 1.0))


def street(strip_fn, name, p, q, width, road_mat, kerb_mat, hz, add_fn):
    """Straße mit Pflaster und Bordsteinen (0,5 m breit, 0,2 m über der Fahrbahn), folgt dem Gelände."""
    strip_fn(name, p, q, width, 0.25, 0.6, road_mat, hz, add_fn, step=6.0)
    L = math.hypot(q[0] - p[0], q[1] - p[1]); nx, ny = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
    for s, tag in ((1, "L"), (-1, "R")):
        o = s * (width / 2 - 0.25)
        strip_fn(f"{name}_Bord{tag}", (p[0] + nx * o, p[1] + ny * o), (q[0] + nx * o, q[1] + ny * o), 0.5, 0.45, 0.6, kerb_mat, hz, add_fn, step=8.0)
