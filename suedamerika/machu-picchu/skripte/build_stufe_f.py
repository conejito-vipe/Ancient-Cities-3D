"""Machu Picchu, stage F: the mapped city in the detail standard (tools/DETAIL_STANDARD.md).

New against stage E: hollow, walkable buildings (bau_f.py), stones as geometry on the sanctuaries, terrain levelled under every building on a 2 m grid,
household goods, maize, people and llamas (tools/figures/inka.py), plausibility check (pruefung_f.py). Layout, monuments and plants come from stage E.

Output: ../modell/machu_picchu_stufe_f.glb, ../viewer/szene.json (people, llamas, paths), ../viewer/tex/boden.png (grass mask)
Run:    python3 build_stufe_f.py      (needs bpy, shapely, scipy, opencv, Pillow); then baue_viewer_f.py and tools/build_site.py
Conventions: metres, +X east, +Y north, Z = elevation - 2020 m; azimuth = compass degrees.
"""
import bpy, bmesh, json, math, os, random
import sys
import numpy as np
from mathutils import Matrix, Vector as Vec
from mathutils.geometry import tessellate_polygon
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bau_f as BF
import pruefung_f as PF
MP = os.path.abspath(os.path.join(HERE, ".."))
DATA = os.path.join(MP, "daten")
TEX = os.path.join(DATA, "texturen")
MODELL = os.path.join(MP, "modell")
RENDER = os.path.join(MP, "renderings")
Z0 = 2020.0
STEP, X0, Y1 = 10.0, -800.0, 900.0
LEAN = 4.0
TERRACE_MAX_SLOPE = 48.0      # degrees; steeper ground stays natural slope
ROOF_PITCH = 52.0             # degrees; Inca thatch was steep, up to 63 (es.wikipedia "Machu Picchu"); value is an assumption
HOUSE_MAX_DROP = 7.5          # metres; no house where the terrain falls more than this across its platform

J = json.load(open(os.path.join(DATA, "machu_picchu_alles_komplett_v5.json")))["ephesus_3d_master"]
DEM = np.loadtxt(os.path.join(DATA, "machu_picchu_dem_cop30_10m.asc"), skiprows=6)
NY, NX = DEM.shape
S = {s["id"]: s for s in J["structures"]}


def ground(x, y):
    """Terrain height at (x, y), interpolated on the same two triangles per cell as the terrain mesh."""
    fx = min(max((x - X0) / STEP, 0.0), NX - 1.001)
    fy = min(max((Y1 - y) / STEP, 0.0), NY - 1.001)
    j, i = int(fx), int(fy)
    a, b = fx - j, fy - i
    z00, z01, z10, z11 = DEM[i, j], DEM[i, j + 1], DEM[i + 1, j], DEM[i + 1, j + 1]
    z = z00 + b * (z10 - z00) + a * (z11 - z10) if b >= a else z00 + a * (z01 - z00) + b * (z11 - z01)
    return float(z) - Z0


def local_to_world(cx, cy, az, u, v):
    """u across (right of azimuth), v along azimuth, relative to (cx, cy)."""
    a = math.radians(az)
    return cx + u * math.cos(a) + v * math.sin(a), cy - u * math.sin(a) + v * math.cos(a)


def footprint(cx, cy, sx, sy, az, grow=0.0):
    hx, hy = sx / 2 + grow, sy / 2 + grow
    return Polygon([local_to_world(cx, cy, az, u, v) for u, v in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))])


def ground_range(cx, cy, sx, sy, az):
    """Lowest and highest terrain under a rotated rectangle (samples at most 1 m apart)."""
    zs = [ground(*local_to_world(cx, cy, az, u, v))
          for u in np.linspace(-sx / 2, sx / 2, max(int(sx) + 1, 2)) for v in np.linspace(-sy / 2, sy / 2, max(int(sy) + 1, 2))]
    return min(zs), max(zs)


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ---------------------------------------------------------------- materials
def image(name, colorspace="sRGB", ext=".jpg"):
    img = bpy.data.images.load(os.path.join(TEX, "Inka", name + ext), check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def photo_material(name, *a, **k):
    """Name only; the textures are applied in the browser (viewer/extra.js)."""
    return procedural_material(name, (.5, .5, .5), .9)


def procedural_material(name, rgb, rough, metallic=0.0):
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    b = mt.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    return mt


def leaf_material(name):
    """Alpha-tested foliage from the plant atlas (glTF alphaMode MASK)."""
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    nt = mt.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = image("Laub_Color", ext=".png")
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = "GREATER_THAN"
    m.inputs[1].default_value = 0.4
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Alpha"], m.inputs[0])
    nt.links.new(m.outputs["Value"], b.inputs["Alpha"])
    return mt


def srgb_hex(h):
    h = h.lstrip("#")
    r, g, bl = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(bl), 1.0)


MAT = {   # tile sizes in metres; roughness from the data file
    "MAT_GRANITE_ASHLAR_INCA": photo_material("MAT_GRANITE_ASHLAR_INCA", "Quader", 4.5, 0.48),
    "MAT_GRANITE_RUBBLE_MORTAR": photo_material("MAT_GRANITE_RUBBLE_MORTAR", "Bruchstein", 3.6, 0.78),
    "MAT_GRANITE_BEDROCK_MP": photo_material("MAT_GRANITE_BEDROCK_MP", "Fels", 8.0, 0.86),
    "MAT_ANDEAN_TERRACE_GRASS": photo_material("MAT_ANDEAN_TERRACE_GRASS", "Gras", 3.0, 0.84),
    "MAT_THATCH_GRASS_ROOF": photo_material("MAT_THATCH_GRASS_ROOF", "Ichu", 2.4, 0.88),
    "MAT_BODEN": photo_material("MAT_BODEN", "Boden", 9.0, 0.9, vertex_tint=True, normal=0.5, normal_tex="Gras"),
    "PUTZ_OCKER": photo_material("PUTZ_OCKER", "Putz_Ocker", 3.0, 0.85, normal_tex="Putz"),
    "PUTZ_ROT": photo_material("PUTZ_ROT", "Putz_Rot", 3.0, 0.85, normal_tex="Putz"),
    "GRANIT_HELL": photo_material("GRANIT_HELL", "Granit", 3.0, 0.42),      # worked surfaces, roughness 0.42 (MP_WALL_02)
    "OEFFNUNG": procedural_material("OEFFNUNG", (0.05, 0.045, 0.04), 0.9),
    "FLUSS": procedural_material("FLUSS", srgb_hex("#5F7468")[:3], 0.45),
    "WASSER": procedural_material("WASSER", (0.22, 0.32, 0.36), 0.05),
    "MAT_PIGMENT_OCHRE": procedural_material("MAT_PIGMENT_OCHRE", srgb_hex("#8B3A2B")[:3], 0.8),
    "LAUB": leaf_material("LAUB"),
    "STAMM": photo_material("STAMM", "Rinde", 1.5, 0.95, normal_tex="Ichu"),
}


# ---------------------------------------------------------------- geometry helpers
def link(obj):
    bpy.context.collection.objects.link(obj)
    return obj


def uv_xy(me):
    """Terrain UVs from x and y (metres), per vertex, so the grid stays indexed and small."""
    return
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x, lp.vert.co.y)
    bm.to_mesh(me)
    bm.free()


def planar_uv(me):
    """Per-face planar UVs in metres: each flat face is projected onto its own plane, so walls keep their proportions."""
    return
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        u = Vec((0, 0, 1)).cross(n)
        if u.length < 1e-6:
            u = Vec((1, 0, 0))
        u.normalize()
        v = n.cross(u)
        for lp in f.loops:
            p = lp.vert.co
            lp[uv].uv = (p.dot(u), p.dot(v))
    bm.to_mesh(me)
    bm.free()


def tapered_block(name, cx, cy, base_z, sx, sy, h, az, mat, lean=LEAN, top_scale=1.0, foot=0.0):
    """Prism with base sx x sy at base_z, walls leaning inwards by `lean` degrees; top_scale narrows the top.
    foot > 0 continues the wall vertically that far below base_z (foundation down into the slope)."""
    hx, hy = sx / 2, sy / 2
    inset = h * math.tan(math.radians(lean))
    tx = max(hx * top_scale - inset, 0.05)
    ty = max(hy - inset, 0.05)
    verts = [(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0),
             (-tx, -ty, h), (tx, -ty, h), (tx, ty, h), (-tx, ty, h)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if foot > 0:
        verts += [(-hx, -hy, -foot), (hx, -hy, -foot), (hx, hy, -foot), (-hx, hy, -foot)]
        faces[0] = (8, 11, 10, 9)
        faces += [(8, 9, 1, 0), (9, 10, 2, 1), (10, 11, 3, 2), (11, 8, 0, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    planar_uv(me)
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.location = (cx, cy, base_z)
    o.rotation_euler = (0.0, 0.0, math.radians(-az))
    return o


def gable_roof(name, cx, cy, top_z, sx, sy, az, mat):
    hx, hy = sx / 2 * 1.08, sy / 2 * 1.05
    rh = sx / 2 * math.tan(math.radians(ROOF_PITCH))
    verts = [(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0), (0, -hy, rh), (0, hy, rh)]
    faces = [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (3, 5, 2)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    planar_uv(me)
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.location = (cx, cy, top_z)
    o.rotation_euler = (0.0, 0.0, math.radians(-az))
    return o


def house_roof(prefix, cx, cy, top_z, span, length, az, stone=True):
    """Stone gable (triangular prism) under two thatch slabs with overhang; the ridge runs across the azimuth."""
    pitch = min(math.tan(math.radians(ROOF_PITCH)), 4.6 / (span / 2))      # ridge at most 4.6 m above the wall (assumption)
    hl, hs, rh = length / 2, span / 2, span / 2 * pitch
    out = []
    for part, mat in (("Giebel", "MAT_GRANITE_RUBBLE_MORTAR"), ("Dach", "MAT_THATCH_GRASS_ROOF")):
        if part == "Giebel" and not stone:
            continue
        if part == "Giebel":
            sec = [[(-hs, 0.0), (hs, 0.0), (0.0, rh)]]
            ext = hl
        else:
            e, th = hs + 0.35, 0.3                 # eaves overhang, thatch thickness
            sec = [[(sg * e, -0.35 * pitch), (0.0, rh), (0.0, rh + th * math.sqrt(1 + pitch * pitch)), (sg * e, -0.35 * pitch + th * math.sqrt(1 + pitch * pitch))] for sg in (-1, 1)]
            ext = hl + 0.35
        verts, faces = [], []
        for pts in sec:
            n, m = len(verts), len(pts)
            verts += [(-ext, v, z) for v, z in pts] + [(ext, v, z) for v, z in pts]
            faces += [tuple(n + i for i in range(m)), tuple(n + m + i for i in reversed(range(m)))]
            faces += [(n + i, n + m + i, n + m + (i + 1) % m, n + (i + 1) % m) for i in range(m)]
        me = bpy.data.meshes.new(f"{prefix}_{part}")
        me.from_pydata(verts, [], faces)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        planar_uv(me)
        me.materials.append(MAT[mat])
        o = link(bpy.data.objects.new(f"{prefix}_{part}", me))
        o.location = (cx, cy, top_z)
        o.rotation_euler = (0.0, 0.0, math.radians(-az))
        out.append(o)
    return out


def box(name, cx, cy, cz, sx, sy, sz, az, mat):
    """Plain box (meters, no scale): sx across, sy along azimuth, sz high; centre at (cx, cy, cz)."""
    return tapered_block(name, cx, cy, cz - sz / 2, sx, sy, sz, az, mat, lean=0.0)


def along(cx, cy, az, t):
    return cx + t * math.sin(math.radians(az)), cy + t * math.cos(math.radians(az))


def pocket(name, cx, cy, az, base_z, u, v, width, height, depth=1.0):
    """Cutter for a trapezoidal opening, centred on the wall face at local (u, v); cuts depth / 2."""
    return tapered_block(name, *local_to_world(cx, cy, az, u, v), base_z, width, depth, height,
                         az, MAT["OEFFNUNG"], lean=2.0, top_scale=0.86)


def boolean_cut(wall, cutter):
    """Subtract the cutter from the wall (Boolean modifier, applied), then delete the cutter."""
    mod = wall.modifiers.new("Oeffnung", "BOOLEAN")
    mod.object = cutter
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    with bpy.context.temp_override(object=wall, active_object=wall, selected_objects=[wall]):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def painted_frame(prefix, cx, cy, az, base_z, u, v, width, height):
    """Red ochre frame (double jamb and lintel) on the wall face around an opening, as in MP_WALL_01."""
    h_fr = height + 0.1
    for side, uu in (("L", u - width / 2 - 0.06), ("R", u + width / 2 + 0.06)):
        x, y = local_to_world(cx, cy, az, uu, v - 0.09)
        box(f"{prefix}_Rahmen{side}", x, y, base_z + h_fr / 2, 0.12, 0.3, h_fr, az, MAT["MAT_PIGMENT_OCHRE"])
    x, y = local_to_world(cx, cy, az, u, v - 0.09)
    box(f"{prefix}_Rahmen_Sturz", x, y, base_z + height + 0.06, width + 0.24, 0.3, 0.12, az, MAT["MAT_PIGMENT_OCHRE"])


def lintel(prefix, cx, cy, az, base_z, u, v, width, height, mat):
    x, y = local_to_world(cx, cy, az, u, v + 0.05)
    box(f"{prefix}_Sturz_Stein", x, y, base_z + height + 0.2, width + 0.5, 0.12, 0.35, az, mat)


def arc_wall(name, cx, cy, base_z, R, thick, h, az, mat, foot, N=32):
    """Half-ring wall (curved tower wall): outer radius R, bulging toward the azimuth, leaning inwards, foundation `foot`."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    lean = math.tan(math.radians(LEAN))

    def quad(pts):          # pts: (radius, angle, z)
        fc = bm.faces.new([bm.verts.new((r * math.cos(t), r * math.sin(t), z)) for r, t, z in pts])
        flat = len({p[2] for p in pts}) == 1
        end = len({p[1] for p in pts}) == 1
        for lp, (r, t, z) in zip(fc.loops, pts):
            lp[uv].uv = (t * R, r) if flat else ((r, z) if end else (t * R, z))

    levels = (-foot, 0.0, h)
    ro = lambda z: R - max(z, 0.0) * lean
    ri = R - thick
    for k in range(N):
        a, b = math.pi * k / N, math.pi * (k + 1) / N
        for z0, z1 in zip(levels, levels[1:]):
            quad([(ro(z0), a, z0), (ro(z0), b, z0), (ro(z1), b, z1), (ro(z1), a, z1)])
            quad([(ri, a, z0), (ri, a, z1), (ri, b, z1), (ri, b, z0)])
        quad([(ro(h), a, h), (ro(h), b, h), (ri, b, h), (ri, a, h)])
        quad([(ro(-foot), a, -foot), (ri, a, -foot), (ri, b, -foot), (ro(-foot), b, -foot)])
    for t in (0.0, math.pi):
        for z0, z1 in zip(levels, levels[1:]):
            quad([(ro(z0), t, z0), (ro(z1), t, z1), (ri, t, z1), (ri, t, z0)])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.location = (cx, cy, base_z)
    o.rotation_euler = (0.0, 0.0, math.radians(-az))
    return o


def prism(name, poly, z0, z1, mat_side, mat_top):
    """Vertical prism over a shapely polygon (holes allowed): side texture runs along the wall, top is mapped in x and y."""
    me = bpy.data.meshes.new(name)
    rings = [list(r.coords)[:-1] for r in [poly.exterior, *poly.interiors]]
    verts, faces, uvs, mats = [], [], [], []
    for ring in rings:
        run = 0.0
        for p, q in zip(ring, ring[1:] + ring[:1]):
            ln = math.dist(p, q)
            n = len(verts)
            verts += [(*p, z0), (*q, z0), (*q, z1), (*p, z1)]
            faces.append((n, n + 1, n + 2, n + 3))
            uvs += [(run, z0), (run + ln, z0), (run + ln, z1), (run, z1)]
            mats.append(0)
            run += ln
    flat = [p for r in rings for p in r]
    n = len(verts)
    verts += [(*p, z1) for p in flat]
    for a, b, c in tessellate_polygon([[Vec((*p, 0.0)) for p in r] for r in rings]):
        (ax, ay), (bx, by), (cx, cy) = flat[a], flat[b], flat[c]
        area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(area) < 1e-9:
            continue
        tri = (a, b, c) if area > 0 else (a, c, b)
        faces.append(tuple(n + t for t in tri))
        uvs += [flat[t] for t in tri]
        mats.append(1)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new(name="UVMap")
    for lp, uv in zip(layer.data, uvs):
        lp.uv = uv
    me.materials.append(mat_side)
    me.materials.append(mat_top)
    for p, m in zip(me.polygons, mats):
        p.material_index = m
    me.update()
    return link(bpy.data.objects.new(name, me))


def stepped_path(name, pts, width, mat, tread=0.5, lift=0.12, skip=None):
    """Steps along a polyline, each tread just above the highest terrain under it and sunk into the slope; one mesh."""
    line = LineString(pts)
    parts, n = [], max(int(line.length / tread), 1)
    for k in range(n):
        p, q = line.interpolate(k * line.length / n), line.interpolate((k + 1) * line.length / n)
        cx, cy = (p.x + q.x) / 2, (p.y + q.y) / 2
        if skip is not None and skip.contains(Point(cx, cy)):
            continue
        az = math.degrees(math.atan2(q.x - p.x, q.y - p.y))
        lo, hi = ground_range(cx, cy, width, tread, az)
        parts.append(tapered_block(name, cx, cy, hi + lift - 0.25, width, line.length / n, 0.25, az, mat,
                                   lean=0.0, foot=hi - lo + 0.5))
    return join(name, parts)


def join(name, parts):
    with bpy.context.temp_override(active_object=parts[0], selected_objects=parts, selected_editable_objects=parts):
        bpy.ops.object.join()
    parts[0].name = parts[0].data.name = name
    return parts[0]


def rock_mound(name, cx, cy, base_z, sx, sy, sh, seed):
    """Natural granite outcrop with irregular surface, used under the sacred sites."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    rnd = random.Random(seed)
    for v in bm.verts:
        v.co *= 1.0 + rnd.uniform(-0.18, 0.18)
        if v.co.z < 0:
            r = math.hypot(v.co.x, v.co.y)          # lower half: straight sides deep into the slope, no overhang
            if r > 0.05:
                v.co.x, v.co.y = v.co.x / r, v.co.y / r
            v.co.z *= 3.0
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    planar_uv(me)
    me.materials.append(MAT["MAT_GRANITE_BEDROCK_MP"])
    o = link(bpy.data.objects.new(name, me))
    o.scale = (sx, sy, sh)
    o.location = (cx, cy, base_z)
    return o


def mesh_object(name, verts, faces, mat, uv=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if uv:
        planar_uv(me)
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def outside_stair(name, cx, cy, start, az, z_top, width, mat, rise=0.2, tread=0.27):
    """Flight that starts at distance `start` from (cx, cy) at height z_top and runs down in direction az to the ground."""
    parts, n = [], 0
    while n < 200:
        x, y = along(cx, cy, az, start + (n + 0.5) * tread)
        z = z_top - (n + 1) * rise
        lo, hi = ground_range(x, y, width, tread, az)
        if z < hi:
            break
        parts.append(tapered_block(name, x, y, z - 0.2, width, tread + 0.02, 0.2, az, mat, lean=0.0, foot=z - lo + 0.3))
        n += 1
    return join(name, parts)


def rock_cone(name, cx, cy, z_top, r_top, r_bottom, mat, seed, N=30, levels=9):
    """Natural rock with a level top at z_top and rough, steep flanks reaching 1.5 m into the ground."""
    rnd = random.Random(seed)
    z_lo = min(ground(cx + r_bottom * math.cos(t), cy + r_bottom * math.sin(t)) for t in np.linspace(0, 6.28, 16)) - 1.5
    verts, faces = [], []
    lobes = [1 + 0.10 * math.sin(3 * t + seed) + 0.06 * math.sin(7 * t) for t in np.linspace(0, 2 * math.pi, N, endpoint=False)]
    for i in range(levels):
        q = i / (levels - 1)
        r = r_bottom + (r_top - r_bottom) * q
        for k in range(N):
            t = 2 * math.pi * k / N
            rr = r * (1 + (lobes[k] - 1) * (1 - q)) * (1 + rnd.uniform(-0.055, 0.055) * (1 if 0 < i < levels - 1 else 0.2))
            verts.append((rr * math.cos(t), rr * math.sin(t), z_lo - z_top + (z_top - z_lo) * q + (rnd.uniform(-0.2, 0.2) if 0 < i < levels - 1 else 0)))
    for i in range(levels - 1):
        for k in range(N):
            a, b = i * N + k, i * N + (k + 1) % N
            faces += [(a, b, b + N), (a, b + N, a + N)]
    faces += [tuple(range((levels - 1) * N, levels * N)), tuple(reversed(range(N)))]
    o = mesh_object(name, verts, faces, mat)
    o.location = (cx, cy, z_top)
    return o


# ---------------------------------------------------------------- terrain
CITY = (-160, 250, -300, 190)      # x0, x1, y0, y1 of the fine grid (2 m)
verts = [(X0 + STEP * j, Y1 - STEP * i, float(DEM[i, j]) - Z0) for i in range(NY) for j in range(NX)]
faces = []
for i in range(NY - 1):
    for j in range(NX - 1):
        a = i * NX + j
        if CITY[0] <= X0 + STEP * j < CITY[1] and CITY[2] < Y1 - STEP * i <= CITY[3]:
            continue
        faces.append((a, a + NX, a + NX + 1))          # two triangles per cell, normals up (rows run north to south);
        faces.append((a, a + NX + 1, a + 1))           # ground() uses the same split
me = bpy.data.meshes.new("Gelaende")
me.from_pydata(verts, [], faces)
me.update()
uv_xy(me)
for p in me.polygons:
    p.use_smooth = True
# ground cover from the slope: grass on gentle ground, cloud forest on the flanks, bare granite on the steepest parts.
# Thresholds are assumptions; colours from the data file (terrace green #4E6B38, bedrock #696A64).
C = lambda h: np.array(srgb_hex(h)[:3])
smooth = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))


def cover(z, step, seed):
    """Linear RGB per grid point and the slope in degrees."""
    gy, gx = np.gradient(z, step)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    r = np.random.default_rng(seed)
    nz, fine = r.standard_normal(z.shape), r.standard_normal(z.shape)
    for _ in range(2):
        nz = (nz + np.roll(nz, 1, 0) + np.roll(nz, -1, 0) + np.roll(nz, 1, 1) + np.roll(nz, -1, 1)) / 5
    nz /= nz.std()
    forest = smooth(slope + 4 * nz, 22, 36)[..., None]
    dry = smooth(nz, 0.4, 2.0)[..., None] * 0.6                       # patches of dry grass
    rock = smooth(slope + 5 * nz, 52, 64)[..., None]
    high = smooth(z, 3700, 4300)[..., None]                          # bare ground above the forest line
    w = np.concatenate([np.clip(dry * 1.2 + high * .5, 0, 1), np.clip(forest * (1 - high), 0, 1), np.clip(rock + high * .45, 0, 1)], -1)
    return np.clip(w + 0.03 * fine[..., None], 0, 1), slope                # weights: dry grass, forest, rock

rgb, slope = cover(DEM, STEP, 3)
att = me.color_attributes.new("Farbe", "FLOAT_COLOR", "POINT")
att.data.foreach_set("color", np.dstack([rgb, np.zeros_like(slope)]).ravel().astype(np.float32))
me.color_attributes.active_color = att
me.materials.append(MAT["MAT_BODEN"])
link(bpy.data.objects.new("Gelaende", me))

# ---------------------------------------------------------------- surroundings: real mountains to +-9 km (Copernicus GLO-30)
def surroundings(name, fn, step, half, hole, seed):
    """Coarser grid around the model with a rectangular hole and a skirt that hides the seam to the finer grid."""
    z = np.loadtxt(os.path.join(DATA, fn), skiprows=6)
    n = z.shape[0]
    rgb, _ = cover(z, step, seed)
    verts = [(-half + step * j, half - step * i, z[i, j] - Z0) for i in range(n) for j in range(n)]
    cols = [tuple(c) + (0.0,) for c in rgb.reshape(-1, 3)]
    faces = []
    for i in range(n - 1):
        for j in range(n - 1):
            x, y = -half + step * (j + 0.5), half - step * (i + 0.5)
            if abs(x) < hole[0] and abs(y) < hole[1]:
                continue
            a = i * n + j
            faces += [(a, a + n, a + n + 1), (a, a + n + 1, a + 1)]
    ring = [i * n + j for i in range(n) for j in range(n)
            if max(abs(verts[i * n + j][0]) / hole[0], abs(verts[i * n + j][1]) / hole[1]) == 1.0]
    ring.sort(key=lambda q: math.atan2(verts[q][1], verts[q][0]))
    base = len(verts)
    verts += [(verts[q][0], verts[q][1], verts[q][2] - 60.0) for q in ring]
    cols += [cols[q] for q in ring]
    for k in range(len(ring)):
        m = (k + 1) % len(ring)
        faces.append((ring[k], ring[m], base + m, base + k))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uv_xy(me)
    for p in me.polygons:
        p.use_smooth = p.vertices[0] < base and max(p.vertices) < base
    att = me.color_attributes.new("Farbe", "FLOAT_COLOR", "POINT")
    att.data.foreach_set("color", np.array(cols, np.float32).ravel())
    me.color_attributes.active_color = att
    me.materials.append(MAT["MAT_BODEN"])
    return link(bpy.data.objects.new(name, me))


surroundings("Umland_nah", "machu_picchu_umland_50m.asc", 50, 3000, (800, 900), 4)
surroundings("Umland_fern", "machu_picchu_umland_200m.asc", 200, 9000, (3000, 3000), 5)

# Urubamba: ribbon along the computed valley line (urubamba_verlauf.py), 35 m wide (assumption)
UMLAND = np.loadtxt(os.path.join(DATA, "machu_picchu_umland_50m.asc"), skiprows=6)


def ground_far(x, y):
    if abs(x) < 799 and abs(y) < 899:
        return ground(x, y)
    fx, fy = min(max((x + 3000) / 50, 0), 119.999), min(max((3000 - y) / 50, 0), 119.999)
    j, i = int(fx), int(fy)
    a, b = fx - j, fy - i
    return float(UMLAND[i, j] * (1 - a) * (1 - b) + UMLAND[i, j + 1] * a * (1 - b) + UMLAND[i + 1, j] * (1 - a) * b + UMLAND[i + 1, j + 1] * a * b) - Z0


rv = json.load(open(os.path.join(DATA, "urubamba_verlauf.json")))
line = LineString([(p[0], p[1]) for p in rv])
n_ = int(line.length / 25)
vs = []
for q in range(n_ + 1):
    p, t0, t1 = line.interpolate(q * 25), line.interpolate(max(q * 25 - 10, 0)), line.interpolate(q * 25 + 10)
    d = Vec((t1.x - t0.x, t1.y - t0.y, 0)).normalized()
    zz = max(ground_far(p.x - d.y * u, p.y + d.x * u) for u in (-14, -7, 0, 7, 14)) + 0.8
    vs += [(p.x - d.y * 17.5, p.y + d.x * 17.5, zz), (p.x + d.y * 17.5, p.y - d.x * 17.5, zz)]
zs = np.minimum.accumulate(np.convolve(np.pad([v[2] for v in vs[::2]], 4, mode="edge"), np.ones(9) / 9, "valid") + 1.0)
vs = [(v[0], v[1], float(zs[q // 2])) for q, v in enumerate(vs)]
river = mesh_object("Umland_Urubamba", vs, [(2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2) for q in range(n_)], MAT["FLUSS"])

# ================================================================ STAGE E: layout from OpenStreetMap
# Positions and footprints: daten/osm/machu_picchu_osm.geojson. The coordinates of the data file are not used for buildings:
# they are up to 135 m off (Sun Temple) against the mapped ruins.
OSM = json.load(open(os.path.join(DATA, "osm", "machu_picchu_osm.geojson")))["features"]
KX, KY, LON0, LAT0 = 111320.0 * math.cos(math.radians(13.1631)), 110574.0, -72.545, -13.1631
to_local = lambda c: ((c[0] - LON0) * KX, (c[1] - LAT0) * KY)
WAYS, NAMED = [], {}
for ft in OSM:
    pr, ge = ft["properties"], ft["geometry"]
    if ge["type"] == "Point":
        NAMED[pr["name"]] = to_local(ge["coordinates"])
    else:
        co = ge["coordinates"][0] if ge["type"] == "Polygon" else ge["coordinates"]
        WAYS.append((pr, [to_local(c) for c in co]))
by_id = {pr["osm"][4:]: pts for pr, pts in WAYS}
CLIP = Polygon([(-150, 175), (120, 175), (150, 95), (245, 100), (245, 0), (130, -20), (190, -165), (180, -225), (60, -290), (-60, -290), (-150, -120)])


def oriented_rect(poly):
    """centre, long side, short side, azimuth of the short axis (0-180)."""
    m = poly.minimum_rotated_rectangle
    c = list(m.exterior.coords)
    a, b = math.dist(c[0], c[1]), math.dist(c[1], c[2])
    p, q = (c[1], c[2]) if a >= b else (c[0], c[1])
    return m.centroid.x, m.centroid.y, max(a, b), min(a, b), math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])) % 180


ID_PRINCIPAL, ID_SACRISTY, ID_SUN, ID_CONDOR = "844865406", "1436032057", "1436032059", "1436032058"
ID_WAYRANA = ("136131090", "136131091")
SPECIAL = {ID_PRINCIPAL, ID_SACRISTY, ID_SUN, ID_CONDOR, *ID_WAYRANA}
ruins = {}
for pr, pts in WAYS:
    wid = pr["osm"][4:]
    if pr.get("building") == "ruins" and wid not in SPECIAL or wid in ("844863623", "844863644", "1591393591"):
        ruins[wid] = Polygon(pts)
ID_THREE = min(ruins, key=lambda q: ruins[q].distance(Point(NAMED["Templo de las Tres Ventanas"])))
three_windows = ruins.pop(ID_THREE)

# ---- positions of the main monuments (size from the data file unless noted)
sx_, sy_ = 26.3, -110.0                    # centre of the curve inside the mapped Sun Temple footprint (8.6 m wide)
S["MP_02"].update(local_x_m=sx_, local_y_m=sy_, length_m=8.8, width_m=6.3)
ix, iy = NAMED["Intihuantana"]
S["MP_01"].update(local_x_m=ix, local_y_m=iy, azimuth_deg=335.0)
USHNU = footprint(ix, iy, 22.0, 28.0, 335.0, 0.5)
sun_area = Point(sx_, sy_).buffer(6.3)
condor_poly = Polygon(by_id[ID_CONDOR])
prin = Polygon(by_id[ID_PRINCIPAL])

# ================================================================ STAGE F: floor levels and fine terrain
BAU = {}                                   # name -> dict(rect, floor)
def anmelden(name, poly, bias=.42):
    cx, cy, L_, B_, a_ = oriented_rect(poly)
    lo, hi = ground_range(cx, cy, L_, B_, a_)
    BAU[name] = dict(c=(cx, cy), L=L_, B=B_, a=a_, z=lo + (hi - lo) * bias, p=footprint(cx, cy, L_, B_, a_))
CLEAR_, dropped = [], []
for wid, g in sorted(ruins.items(), key=lambda kv: -kv[1].area):
    r_ = g.minimum_rotated_rectangle
    if any(r_.intersection(o_).area > .02 * r_.area for o_ in CLEAR_) or r_.intersects(sun_area.buffer(.4)) or condor_poly.buffer(-3).intersects(r_):
        dropped.append(wid)                                       # mapped rectangles that overlap a larger one or a monument
        continue
    CLEAR_.append(r_)
    if any(r_.intersects(o_) for o_ in CLEAR_[:-1]):
        g = r_.buffer(-.18, join_style=2)                         # neighbours that touch: a narrow gap instead of shared walls
        ruins[wid] = CLEAR_[-1] = g
    anmelden("H" + wid, g)
ruins = {w: g for w, g in ruins.items() if w not in dropped}
pp = by_id[ID_PRINCIPAL]
PRIN_AZ = math.degrees(math.atan2(pp[7][0] - pp[0][0], pp[7][1] - pp[0][1])) % 360
c_ = prin.minimum_rotated_rectangle.centroid
BAU["prin"] = dict(c=(c_.x, c_.y), L=10.8, B=9.0, a=PRIN_AZ, z=0, p=footprint(c_.x, c_.y, 10.8, 9.0, PRIN_AZ))
lo, hi = ground_range(c_.x, c_.y, 10.8, 9.0, PRIN_AZ)
BAU["prin"]["z"] = (lo + hi) / 2
anmelden("sakr", Polygon(by_id[ID_SACRISTY]), .5)
anmelden("drei", three_windows, .6)
for q, w in enumerate(ID_WAYRANA):
    anmelden(f"way{q}", Polygon(by_id[w]), .5)
BAU["way0"]["z"] = BAU["way1"]["z"] = (BAU["way0"]["z"] + BAU["way1"]["z"]) / 2
names_ = list(BAU)
# buildings of one group share a level where the slope allows it
for _ in range(12):
    for i, a in enumerate(names_):
        for b in names_[i + 1:]:
            A, B = BAU[a], BAU[b]
            if A["p"].distance(B["p"]) < 2.6 and .02 < abs(A["z"] - B["z"]) < .9:
                A["z"] = B["z"] = (A["z"] + B["z"]) / 2
FX, FY = np.arange(CITY[0], CITY[1] + 1, 2.0), np.arange(CITY[2], CITY[3] + 1, 2.0)
FINE = np.array([[ground(x, y) for x in FX] for y in FY])
RAW = FINE.copy()
level = np.full(FINE.shape, np.inf)
PX, PY = np.meshgrid(FX, FY)
import shapely
PTS = shapely.points(PX, PY)
for d in BAU.values():                     # lowest floor wins where the level areas of two buildings overlap
    m = shapely.intersects(d["p"].buffer(2.6, join_style=2), PTS)
    level[m] = np.minimum(level[m], d["z"] - .06)
FINE = np.where(np.isfinite(level), level, FINE)
border = np.zeros(FINE.shape, bool)
border[[0, -1], :] = border[:, [0, -1]] = True
FINE[border] = RAW[border]
ground_raw = ground
KC = (condor_poly.centroid.x - 1.5, condor_poly.centroid.y + 1.0)
KONDOR_Z = ground_raw(*KC) - .3
m = shapely.intersects(Point(*KC).buffer(6.5), PTS)                # level court around the condor
FINE[m] = KONDOR_Z


def ground(x, y):
    """Fine terrain inside the city rectangle, else the 10 m grid."""
    if not (CITY[0] <= x <= CITY[1] and CITY[2] <= y <= CITY[3]):
        return ground_raw(x, y)
    fx, fy = min((x - CITY[0]) / 2, len(FX) - 1.001), min((y - CITY[2]) / 2, len(FY) - 1.001)
    j, i = int(fx), int(fy)
    a, b = fx - j, fy - i
    z00, z01, z10, z11 = FINE[i, j], FINE[i, j + 1], FINE[i + 1, j], FINE[i + 1, j + 1]
    return float(z00 + a * (z01 - z00) + b * (z11 - z01) if a >= b else z00 + b * (z10 - z00) + a * (z11 - z10))


# door side of every house: valley side first, then the side with free, level ground
allh = {q: g.minimum_rotated_rectangle for q, g in ruins.items()}
ALLB = {**allh, **{k: d["p"] for k, d in BAU.items() if not k.startswith("H")}, "sonne": sun_area.buffer(-.8)}
h_tree, h_keys = STRtree(list(ALLB.values())), list(ALLB)
SIDE, VORPLATZ = {}, []
# steep places where the automatic choice led to a cliff or a long stair: door side set by hand (compass direction the door faces, position along the wall)
TUER_FEST = {"844988194": (127.0, .35), "844863627": (250.0, -2.9)}
EINE_TUER = {"844863612": -2.4}              # the second door of this long house would open above a 4 m drop
for wid in ruins:
    d = BAU["H" + wid]
    (cx, cy), L_, B_, a_, z_ = d["c"], d["L"], d["B"], d["a"], d["z"]

    def note(az_, tief):
        """badness of a door side: building in front, level difference"""
        probe = footprint(*local_to_world(cx, cy, az_, 0, tief / 2 + .85), 1.3, 1.5, az_)
        if any(h_keys[h_] != wid and ALLB[h_keys[h_]].intersects(probe) for h_ in h_tree.query(probe)):
            return 99
        zz = [ground(*local_to_world(cx, cy, az_, u_, tief / 2 + v_)) for u_ in (-.4, .4) for v_ in (.5, 1.3)]
        return max(abs(v_ - z_) for v_ in zz) + (.35 if tief == L_ else 0)

    haz = a_ if ground_raw(*local_to_world(cx, cy, a_, 0, B_ / 2 + 2)) <= ground_raw(*local_to_world(cx, cy, a_ + 180, 0, B_ / 2 + 2)) else a_ + 180
    side = min((note(haz, B_), 0), (note(haz + 180, B_) + .1, 1), (note(haz + 90, L_), 2), (note(haz + 270, L_), 3))[1]
    if side == 1:
        haz += 180
    if wid in TUER_FEST:
        side = min(range(4), key=lambda q: abs((haz + (0, 180, 90, 270)[q] - TUER_FEST[wid][0] + 180) % 360 - 180))
        if side == 1:
            haz += 180
    SIDE[wid] = (haz % 360, side)
    out_ = haz + (0, 0, 90, 270)[side]
    zone = footprint(*local_to_world(cx, cy, out_, 0, (B_ if side < 2 else L_) / 2 + 1.0), (L_ if side < 2 and L_ > 8.6 else 1.6), 1.6, out_).buffer(1.5)
    m = shapely.intersects(zone, PTS) & (FINE > z_ - .06) & ~border
    FINE[m] = z_ - .06                                            # no bank in front of a door
    if wid in TUER_FEST and TUER_FEST[wid][1] is not None:        # level landing, cut and filled
        m = shapely.intersects(footprint(*local_to_world(cx, cy, out_, TUER_FEST[wid][1], (B_ if side < 2 else L_) / 2 + .9), 2.6, 2.6, out_), PTS) & ~border
        FINE[m] = z_ - .06
    VORPLATZ.append(footprint(*local_to_world(cx, cy, out_, 0, (B_ if side < 2 else L_) / 2 + 1.0), (L_ if side < 2 and L_ > 8.6 else 2.0), 2.0, out_))


OBST = [g.minimum_rotated_rectangle.buffer(1.0) for g in ruins.values()] + [prin.minimum_rotated_rectangle.buffer(0.3), Polygon(by_id[ID_SACRISTY]).buffer(0.3),
        three_windows.buffer(0.5), sun_area, *VORPLATZ, USHNU, condor_poly.buffer(-1.5)] + [Polygon(by_id[q]).buffer(0.3) for q in ID_WAYRANA]
OBSTACLES = unary_union(OBST)
OB_CORE = unary_union([g.buffer(.15) for g in ALLB.values()])

# ---------------------------------------------------------------- terraces: a level strip behind every mapped retaining wall
# The fill reaches up the slope to the next wall, building or at most 7 m; the wall is as high as the ground rises over the strip.
RET = [LineString(p) for pr, p in WAYS if pr.get("barrier") == "retaining_wall"]
RET = [l for l in RET if CLIP.contains(l.centroid) and l.length > 3]
lines_ = []
for l in RET:
    g = l.difference(OBSTACLES)
    lines_ += [q for q in (g.geoms if hasattr(g, "geoms") else [g]) if q.length > 3]
tree_ = STRtree(lines_)
STRIP_POLY, STRIP_Z, chunks, n_step = [], [], {}, 0
tritt = tapered_block("Trittstein", 0, 0, 0, 0.45, 0.8, 0.18, 0.0, MAT["MAT_GRANITE_ASHLAR_INCA"], lean=0.0)
tritt_me = tritt.data
bpy.data.objects.remove(tritt)
for li, l in enumerate(lines_):
    n = max(int(l.length / 1.6), 2)
    P = np.array([l.interpolate(q / n, normalized=True).coords[0] for q in range(n + 1)])
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    Nn = np.stack([-T[:, 1], T[:, 0]], 1)
    rise = np.mean([ground(*(p + 3 * m)) - ground(*(p - 3 * m)) for p, m in zip(P, Nn)])
    if rise < 0:
        Nn = -Nn
    D = []
    for p, m in zip(P, Nn):
        ray = LineString([p + 0.35 * m, p + 7.0 * m])
        best = 7.0
        for h_ in tree_.query(ray):
            if h_ != li:
                x_ = ray.intersection(lines_[h_])
                if not x_.is_empty:
                    best = min(best, x_.distance(Point(p)))
        x_ = ray.intersection(OBSTACLES)
        if not x_.is_empty:
            best = min(best, x_.distance(Point(p)))
        D.append(max(best - 0.05, 0.7))
    D = np.array([np.median(D[max(0, q - 2):q + 3]) for q in range(n + 1)])
    D = np.minimum(D, [np.min(D[max(0, q - 1):q + 2]) + 0.8 for q in range(n + 1)])
    B = P + Nn * D[:, None]
    zf = np.array([ground(*p) for p in P])
    zt = np.array([max(ground(*(p + m * d * s_)) for s_ in (0.0, 0.5, 1.0)) for p, m, d in zip(P, Nn, D)]) + 0.06
    zt = np.array([zt[max(0, q - 2):q + 3].max() for q in range(n + 1)])
    zt = np.maximum(np.convolve(np.pad(zt, 1, mode="edge"), [0.25, 0.5, 0.25], "valid"), zf + 0.35)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    vs, fs, uvs, ms = chunks.setdefault(li // 24, ([], [], [], []))

    def quad(a, b, c, d, ua, ub, uc, ud, m):
        k0 = len(vs)
        vs.extend([a, b, c, d])
        e1, e2 = np.subtract(b, a), np.subtract(c, a)
        fs.append((k0, k0 + 1, k0 + 2, k0 + 3))
        uvs.extend([ua, ub, uc, ud])
        ms.append(m)

    out_ = rise >= 0                       # winding so that the wall faces the valley
    for q in range(n):
        a, b, c, d = P[q], P[q + 1], B[q + 1], B[q]
        z0, z1, t0, t1 = zf[q] - 0.7, zf[q + 1] - 0.7, zt[q], zt[q + 1]
        F = [(*a, z0), (*b, z1), (*b, t1), (*a, t0)], [(run[q], z0), (run[q + 1], z1), (run[q + 1], t1), (run[q], t0)]
        G = [(*a, t0), (*b, t1), (*c, t1), (*d, t0)], [tuple(a), tuple(b), tuple(c), tuple(d)]
        H = [(*d, t0), (*c, t1), (*c, t1 - 1.2), (*d, t0 - 1.2)], [(run[q], t0), (run[q + 1], t1), (run[q + 1], t1 - 1.2), (run[q], t0 - 1.2)]
        for (pts_, u_), m_ in ((F, 0), (G, 1), (H, 0)):
            quad(*(pts_ if out_ else pts_[::-1]), *(u_ if out_ else u_[::-1]), m_)
        pg = Polygon([a, b, c, d])
        if pg.intersects(OB_CORE):
            del vs[-12:], uvs[-12:], fs[-3:], ms[-3:]
            continue
        if pg.is_valid and pg.area > 0.1:
            STRIP_POLY.append(pg)
            STRIP_Z.append((t0 + t1) / 2)
    for q, flip in ((0, True), (n, False)):
        a, d = P[q], B[q]
        pts_ = [(*a, zf[q] - 0.7), (*d, zf[q] - 0.7), (*d, zt[q]), (*a, zt[q])]
        u_ = [(0, zf[q] - 0.7), (D[q], zf[q] - 0.7), (D[q], zt[q]), (0, zt[q])]
        f_ = flip == out_
        quad(*(pts_[::-1] if f_ else pts_), *(u_[::-1] if f_ else u_), 0)
    for q in range(6, n - 5, 20):           # climbing stones (0.35-0.50 m, data file), positions are assumptions
        hgt = zt[q] - zf[q]
        if 1.8 < hgt < 4.5:
            for e in range(int((hgt - 0.5) / 0.55)):
                o = link(bpy.data.objects.new(f"MP_04_Trittstein_{n_step:03d}_{e}", tritt_me))
                c = P[q] + T[q] * (e - 1.5) * 0.55 - Nn[q] * 0.05
                o.location = (c[0], c[1], zf[q] + 0.45 + e * 0.55)
                o.rotation_euler = (0.0, 0.0, math.atan2(-Nn[q][1], -Nn[q][0]) - math.pi / 2)
            n_step += 1
for c_, (vs, fs, uvs, ms) in chunks.items():
    me = bpy.data.meshes.new(f"MP_04_Terrassen_{c_:02d}")
    me.from_pydata([tuple(map(float, v)) for v in vs], [], fs)
    layer = me.uv_layers.new(name="UVMap")
    for lp, u_ in zip(layer.data, uvs):
        lp.uv = (float(u_[0]), float(u_[1]))
    me.materials.append(MAT["MAT_GRANITE_RUBBLE_MORTAR"])
    me.materials.append(MAT["MAT_ANDEAN_TERRACE_GRASS"])
    for p, m_ in zip(me.polygons, ms):
        p.material_index = m_
    me.update()
    link(bpy.data.objects.new(me.name, me))
terr_n = len(lines_)
strip_tree = STRtree(STRIP_POLY)
ground_terrain = ground


def ground(x, y):
    """From here on: terrain including the terrace strips."""
    z = ground_terrain(x, y)
    for h_ in strip_tree.query(Point(x, y), predicate="intersects"):
        z = max(z, STRIP_Z[h_])
    return z


def netz_objekt(name, N, instanz=False):
    """one scene object per collection of triangles"""
    vs, fs, ms, o = [], [], [], 0
    mats = []
    for k, (V, T) in N.arrays().items():
        vs.append(V)
        fs.append(T + o)
        ms.append(np.full(len(T), len(mats)))
        mats.append(k)
        o += len(V)
    me = bpy.data.meshes.new(name)
    V, T, M_ = np.concatenate(vs), np.concatenate(fs), np.concatenate(ms)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(T) * 3)
    me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel())
    me.polygons.add(len(T))
    me.polygons.foreach_set("loop_start", np.arange(0, len(T) * 3, 3, dtype=np.int32))
    for k in mats:
        if k not in MAT:
            MAT[k] = procedural_material(k, (.5, .5, .5), .9)
        me.materials.append(MAT[k])
    me.polygons.foreach_set("material_index", M_.astype(np.int32))
    me.update(calc_edges=True)
    me.shade_flat()
    if instanz:
        return me
    o_ = link(bpy.data.objects.new(name, me))
    o_["netz"] = 1
    return o_


INNEN = []                                 # (name, x, y, z, azimuth, footprint polygon) of household goods
BUILT_F, DOORS = [], []                    # Haus objects and doors: (x, y, azimuth out, floor, name, width)
HR = BF.hausrat()
HR_ME = {k: netz_objekt("Innen_" + k, n, True) for k, (n, a, b) in HR.items()}


def tuer_merken(H, name, w, s_, z_, b_):
    x, y, _ = H.abb(w)(s_, z_, 0)
    DOORS.append((x, y, (H.az + (0, 180, 90, 270)[w]) % 360, H.z, name, b_))


def stelle(H, was, u, v, dreh=0.0, z=0.0, pruefen=True):
    """puts a household object into a building if there is room; dreh in degrees clockwise"""
    n, a, b = HR[was]
    x, y, _ = H.welt(u, v, 0)
    az = H.az + dreh
    p = footprint(x, y, 2 * a, 2 * b, az)
    if pruefen:
        free = Polygon([tuple(H.welt(uu, vv, 0)[:2]) for uu, vv in ((-H.L / 2 + H.th + .02, -H.B / 2 + H.th + .02), (H.L / 2 - H.th - .02, -H.B / 2 + H.th + .02), (H.L / 2 - H.th - .02, H.B / 2 - (0 if H.offen else H.th) - .02), (-H.L / 2 + H.th + .02, H.B / 2 - (0 if H.offen else H.th) - .02))])
        if not free.contains(p) or any(p.intersects(q[5]) for q in INNEN if q[6] is H and q[3] < H.z + .3):
            return False
        for dx, dy, da, dz, _, w in DOORS:
            if abs(dz - H.z) < 2 and Point(dx, dy).distance(p) < 4 and footprint(dx, dy, w + .1, 3.4, da).intersects(p):
                return False
    INNEN.append((was, x, y, H.z + .015 + z, az, p, H))
    return True


def in_nische(H, w, s_, z_, was):
    x, y, _ = H.abb(w)(s_, z_, -H.th) + (H.abb(w)(s_, z_, 0) - H.abb(w)(s_, z_, -H.th)) / H.th * .15
    INNEN.append((was, x, y, H.z + z_ + .005, H.az + (180, 0, 270, 90)[w], Point(x, y).buffer(.1), H))


def halle(name, d, open_az, h, th, mat, innen, first=0.0, niches=0, seiten=0, windows=0, pillar=False, muster=None, hoch=.03, lift=0.0):
    """three walls, open towards open_az"""
    (cx, cy), z = d["c"], d["z"] + lift
    lo, _ = ground_range(cx, cy, d["L"] + .4, d["B"] + .4, open_az)
    H = BF.Haus(cx, cy, d["L"], d["B"], open_az, z, h, z - lo + .6, th, first, offen=True, lean=math.tan(math.radians(3.0)))
    wi = d["L"] - 2 * th
    for k in range(niches):
        H.o.append((1, (k - (niches - 1) / 2) * wi / niches, 1.75, .52, .78, "nische"))
    for k in range(seiten):
        v = -d["B"] / 2 + th + (d["B"] - th) * (k + .62) / (seiten + .25)
        H.o += [(2, -v, 1.35, .50, .74, "nische"), (3, v, 1.35, .50, .74, "nische")]
    for k in range(windows):
        H.o.append((1, (k - (windows - 1) / 2) * wi / windows, .85, 1.25, 1.65, "fenster"))
    H.mauern(mat, innen, muster, (lambda w: muster(w + 10)) if muster else None, hoch=hoch, nischen_mat=mat)
    if pillar:
        q = d["B"] / 2 - .38
        BF.quaderstein(H.N, "GRANIT_HELL", -.32, -.3, 0, .32, .3, h - .06, .04)
        k_ = list(H.N.m["GRANIT_HELL"][0])
        n_ = 5
        H.N.m["GRANIT_HELL"][0][-n_:] = [np.array([H.welt(p[0], q + p[1], p[2]) for p in V]) for V in k_[-n_:]]
    if first:
        H.dach(int(cx * 7 + cy))
        BF.rohr(H.D, "HOLZ", [H.welt(u, d["B"] / 2 - .38, h + .05) for u in (-d["L"] / 2 + .1, 0, d["L"] / 2 - .1)], .12, 7)   # timber beam over the open front
    netz_objekt(name, H.N)["az"] = float(open_az)
    if first:
        netz_objekt(name + "_Dach", H.D)["az"] = float(open_az)
    BUILT_F.append((name, H))
    return H


# ---------------------------------------------------------------- Intihuatana hill and Sun Temple
BLOCKS = {}
for sid in ("MP_01", "MP_02"):
    s = S[sid]
    x, y, h, az = s["local_x_m"], s["local_y_m"], s["height_m"], s["azimuth_deg"]
    primary = MAT["MAT_GRANITE_ASHLAR_INCA"]
    if sid == "MP_01":
        BLOCKS[sid] = USHNU
        lo, hi = ground_range(x, y, s["width_m"], s["length_m"], az)
        base = hi - 0.55 * h                # the hill itself forms the core
        s["base"], foot, nm = base, base - lo + 1.0, "MP_01_Intihuatana_Heiliger_Platz"
        # polygonal truncated cone (ushnu) after Lumbreras, p. 216-217; outline and three tiers are assumptions
        shape = [(-0.50, -0.22), (-0.20, -0.50), (0.24, -0.47), (0.50, -0.12), (0.44, 0.30), (0.10, 0.50), (-0.36, 0.42)]
        for k in range(3):
            tw, tl = s["width_m"] - 5.2 * k, s["length_m"] - 5.2 * k
            tier = Polygon([local_to_world(x, y, az, u * tw, v * tl) for u, v in shape])
            prism(f"{nm}_{k+1}", tier, base - foot if k == 0 else base + k * h / 3 - 0.1, base + (k + 1) * h / 3,
                  primary, MAT["MAT_GRANITE_RUBBLE_MORTAR"])
        for nm_, saz, mat_ in (("MP_01_Suedtreppe_Fels", 180.0, "MAT_GRANITE_BEDROCK_MP"), ("MP_01_Nordtreppe", 0.0, "MAT_GRANITE_ASHLAR_INCA")):
            ray = LineString([(x, y), along(x, y, saz, 40.0)]).intersection(tier)
            outside_stair(nm_, x, y, ray.length - 0.6, saz, base + h + 0.2, 1.6, MAT[mat_])
    else:
        BLOCKS[sid] = sun_area
        az = s["azimuth_deg"] = 90.0        # windows NE, E, SE (Lumbreras 2005/2020, p. 202)
        lo, hi = ground_range(x, y, s["length_m"], s["length_m"], az)
        base = s["base"] = hi + 0.4
        foot, front = 1.0, s["length_m"] / 2
        R_, vb, th_ = s["length_m"] / 2, -(s["width_m"] - s["length_m"] / 2), .95
        al, ar = -vb, math.pi * R_                                 # straight vestibule wall, half circle, straight wall
        lean_ = math.tan(math.radians(3.0))

        def turm(q, z, d):
            """q = run along the outer face from the north-west corner; d outwards"""
            r_ = R_ + d - max(z, 0) * lean_ * (1 + min(d, 0) / th_ if d > -th_ else 0)
            if q < al:
                u, v = -r_, vb + q
            elif q > al + ar:
                u, v = r_, -(q - al - ar)
            else:
                t_ = math.pi - (q - al) / R_
                u, v = r_ * math.cos(t_), r_ * math.sin(t_)
            X_ = local_to_world(x, y, az, u, v)
            return np.array([X_[0], X_[1], base + z])

        N_ = BF.Netz()
        ln_ = 2 * al + ar
        op, ni = [], []
        for t_ in (45, 90, 135):                                   # windows NE, E, SE with stone pegs
            op.append(BF.trapez(al + math.radians(t_) * R_, 1.35, .70, 1.05))
        for t_ in (18, 67.5, 112.5, 162):
            ni.append(BF.trapez(al + math.radians(t_) * R_, 1.35, .50, .75))
        ni += [BF.trapez(al * .45, 1.35, .5, .75), BF.trapez(ln_ - al * .45, 1.35, .5, .75)]
        wand_ = BF.sbox(0, -.4, ln_, h).difference(unary_union(op))
        M_ = BF.quader(0, ln_, (-.4, [.44] * 2 + [.40] * 4 + [.36] * 12), .62, 5)
        BF.flaeche(N_, "GRANIT_WEISS", wand_, turm, 0, M_, .03, .02)
        inn_ = lambda a, b, d: turm(a, b, -th_ - d)
        BF.flaeche(N_, "GRANIT_WEISS", wand_.intersection(BF.sbox(0, 0, ln_, h)).difference(unary_union(ni)), lambda a, b, d: turm(a, b, -th_ + (d if d < 0 else -d)), 0, BF.quader(0, ln_, (0, [.42] * 3 + [.38] * 12), .66, 6), .02, .018)
        for t_ in op:
            BF.leibung(N_, "GRANIT_WEISS", t_, turm, 0, -th_)
            cx_, z0_, z1_ = t_.centroid.x, t_.bounds[1], t_.bounds[3]
            for e_ in (-1, 1):
                for zz_ in (z0_ - .12, z1_ + .12):
                    p_ = turm(cx_ + e_ * .46, zz_, 0)
                    BF.rohr(N_, "GRANIT_HELL", [p_, turm(cx_ + e_ * .46, zz_, .20)], .06, 7)
        for t_ in ni:
            BF.leibung(N_, "GRANIT_WEISS", t_, lambda a, b, d: turm(a, b, -th_ + d), 0, .3)
            BF.flaeche(N_, "GRANIT_WEISS", t_, lambda a, b, d: turm(a, b, -th_ + .3 - d), 0)
        for q in np.arange(0, ln_, .5):                             # top
            e_ = min(q + .5, ln_)
            N_.quad("GRANIT_WEISS", turm(q, h, 0), turm(e_, h, 0), turm(e_, h, -th_), turm(q, h, -th_)) if False else N_.quad("GRANIT_WEISS", turm(q, h, -th_), turm(e_, h, -th_), turm(e_, h, 0), turm(q, h, 0))
        # west wall with double-jamb doorway
        west = lambda a, b, d: np.array([*local_to_world(x, y, az, -a, vb - d + max(b, 0) * lean_ * .5), base + b])
        t1, t2 = BF.trapez(0, 0, 1.55, 2.35), BF.trapez(0, 0, 1.10, 2.10)
        wb = Polygon([(-R_, -.4), (R_, -.4), (R_ - h * lean_, h), (-R_ + h * lean_, h)])
        BF.flaeche(N_, "GRANIT_WEISS", wb.difference(t1), west, 0, BF.quader(-R_, R_, (-.4, [.44] * 2 + [.40] * 4 + [.36] * 12), .62, 8), .03, .02)
        BF.leibung(N_, "GRANIT_WEISS", t1, west, 0, -.25)
        BF.flaeche(N_, "GRANIT_WEISS", t1.difference(t2), west, -.25)
        BF.leibung(N_, "GRANIT_WEISS", t2, west, -.25, -.9, boden="STEINPLATTE")
        BF.flaeche(N_, "GRANIT_WEISS", BF.sbox(-R_ + th_, 0, R_ - th_, h).difference(t2), lambda a, b, d: west(a, b, -.9 - d), 0)
        N_.quad("GRANIT_WEISS", west(R_ - .3, h, 0), west(-R_ + .3, h, 0), west(-R_ + .3, h, -.9), west(R_ - .3, h, -.9))
        netz_objekt("MP_02_Sonnentempel", N_)
        DOORS.append((*west(0, 0, 0)[:2], 270.0, base, "Sonnentempel", 1.1))
        # conical thatch roof (Lumbreras, p. 203), carried on over the vestibule as a gable; pitch is an assumption
        re_, rh_ = R_ + 0.35, (R_ + 0.35) * math.tan(math.radians(ROOF_PITCH))
        n_ = 28
        vs = [(re_ * math.cos(math.pi * k / n_), re_ * math.sin(math.pi * k / n_), 0.0) for k in range(n_ + 1)]
        vs += [(0.0, 0.0, rh_), (0.0, vb - 0.4, rh_), (re_, vb - 0.4, 0.0), (-re_, vb - 0.4, 0.0)]
        A_, B_, E_, W_ = n_ + 1, n_ + 2, n_ + 3, n_ + 4
        fs = [(k, k + 1, A_) for k in range(n_)] + [(n_, W_, B_, A_), (0, A_, B_, E_), (E_, B_, W_), tuple(range(n_ + 1)) + (W_, E_)]
        dach = mesh_object(f"{sid}_Dach", vs, fs, MAT["MAT_THATCH_GRASS_ROOF"])
        dach.location = (x, y, base + h - 0.05)
        dach.rotation_euler = (0.0, 0.0, math.radians(-az))

# about 1.80 m high, irregular base, prismatic top (Lumbreras, p. 216-217); about 2 m across, leaning 13 degrees north (es.wikipedia)
m1, m2 = S["MP_01"], S["MP_02"]
b1 = m1["base"]
bx, by, bz = m1["local_x_m"], m1["local_y_m"], b1 + m1["height_m"]
base_ = [(-1.15, -0.75), (-0.35, -1.05), (0.75, -0.9), (1.1, -0.1), (0.8, 0.8), (-0.2, 1.0), (-1.0, 0.55)]
lv = [(0.0, 1.0, 0, 0), (0.42, 0.93, 0, 0)]
vs = [(u * k_ + dx, v * k_ + dy, z) for z, k_, dx, dy in lv for u, v in base_]
nb = len(base_)
fs = [(i, (i + 1) % nb, nb + (i + 1) % nb, nb + i) for i in range(nb)] + [tuple(range(nb, 2 * nb)), tuple(reversed(range(nb)))]
stone = [mesh_object("MP_01_Intihuatana_Stein", vs, fs, MAT["MAT_GRANITE_BEDROCK_MP"])]
stone[0].location = (bx, by, bz)
stone.append(tapered_block("Bank", bx - 0.45, by - 0.35, bz + 0.40, 0.9, 0.55, 0.28, 0.0, MAT["MAT_GRANITE_BEDROCK_MP"], lean=6.0))
t13 = math.tan(math.radians(13.0))
gn = [(-0.30, -0.26), (0.30, -0.24), (0.27, 0.27), (-0.28, 0.25)]
vs = [(u, v, 0.35) for u, v in gn] + [(u * 0.78, v * 0.78 + 1.45 * t13, 1.80) for u, v in gn]
stone.append(mesh_object("Pfeiler", vs, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], MAT["MAT_GRANITE_BEDROCK_MP"]))
stone[-1].location = (bx + 0.2, by + 0.1, bz)
join("MP_01_Intihuatana_Stein", stone)
# Torreon rock with the cave ("Royal Tomb"; Lumbreras, p. 202, 212-213). The cave opens towards the mapped point "Tumba Real" (NE).
x, y, base = m2["local_x_m"], m2["local_y_m"], m2["base"]
fels = rock_cone("MP_02_Felskegel", x, y, base + 0.02, 5.5, 6.6, MAT["MAT_GRANITE_BEDROCK_MP"], 13)
tr = NAMED["Tumba Real"]
caz = math.degrees(math.atan2(tr[0] - x, tr[1] - y)) % 360
gz = min(ground(*along(x, y, caz, 6.0)), ground(*along(x, y, caz, 7.2)))
boolean_cut(fels, pocket("MP_02_Hoehle_Ausschnitt", x, y, caz, gz + 0.05, 0.0, 6.0, 3.0, min(2.6, base - gz - 0.8), depth=8.0))
for q in range(4):
    a_, b_ = local_to_world(x, y, caz, 0.85, 5.9 - 0.42 * q)
    tapered_block(f"MP_02_Hoehle_Felsstufe_{q}", a_, b_, gz - 0.3, 1.1, 0.44, 0.3 + 0.36 * (q + 1), caz, MAT["GRANIT_HELL"], lean=0.0, foot=0.6)
for q, (u, v, a_, b_, c_) in enumerate(((0.2, 0.8, 2.2, 1.7, 0.55), (0.45, 1.1, 1.3, 0.9, 0.95))):
    tapered_block(f"MP_02_Felsaltar_{q}", *local_to_world(x, y, 90.0, u, v), base, a_, b_, c_, 78.0, MAT["GRANIT_HELL"], lean=7.0, foot=0.1)
outside_stair("MP_02_Treppe", *local_to_world(x, y, 90.0, 0.6, 0.0), 4.9, 262.0, base + 0.2, 1.2, MAT["MAT_GRANITE_ASHLAR_INCA"])


# ---------------------------------------------------------------- three-walled halls (wayrana), Principal Temple, Three Windows
# Principal Temple: three walls, open to the Sacred Plaza, 7 + 5 + 5 niches, altar 14 feet long (4.27 m), never roofed, seven courses in the end walls (Bingham 1922, p. 322);
# very large blocks at the bottom; wall height is an assumption
def m_prin(w):
    return BF.quader(-8, 8, (-3.0, [1.5, 1.5, 1.35, .48, .42, .40, .40, .38, .37]), 1.5 if w % 10 < 4 else 1.1, 40 + w)


PR = halle("MP_08_Haupttempel", BAU["prin"], PRIN_AZ, 3.8, 1.1, "GRANIT_WEISS", "GRANIT_WEISS", niches=7, seiten=5, muster=m_prin, hoch=.035)
A_ = BF.Netz()
for u0, u1, v0, v1, h_ in ((-2.135, 2.135, -3.35, -2.15, 1.35), (-2.6, 2.6, -2.15, -1.55, .55)):
    BF.quaderstein(A_, "GRANIT_HELL", u0, v0, 0, u1, v1, h_, .04)
for k, (V, T) in list(A_.arrays().items()):
    A_.m[k] = ([np.array([PR.welt(*p) for p in V])], [T])
netz_objekt("MP_08_Altar", A_)
halle("MP_08_Sakristei", BAU["sakr"], (PRIN_AZ + 180) % 360, 2.6, .8, "GRANIT_WEISS", "GRANIT_WEISS", niches=3, muster=lambda w: BF.quader(-8, 8, (-3, [1, 1, 1, .5, .45, .4, .4, .4, .45]), .9, 70 + w))
# Temple of the Three Windows: windows in the east wall overlooking the citadel, open to the plaza (Bingham 1922, p. 322)
d = BAU["drei"]
px, py = NAMED["Plaza Sagrada"]
a_ = d["a"]
if (px - d["c"][0]) * math.sin(math.radians(a_)) + (py - d["c"][1]) * math.cos(math.radians(a_)) < 0:
    a_ += 180
halle("MP_03_Drei_Fenster", d, a_ % 360, 3.4, 1.0, "GRANIT_WEISS", "GRANIT_WEISS", first=min(d["B"] / 2 * 1.15, 3.6), windows=3, pillar=True, muster=lambda w: BF.polygonal(-9, 9, -4, 5, .95, 90 + w), hoch=.04)

# Sacred Rock: natural slab about 3 m high (Lumbreras, p. 219), 7 m wide (boletomachupicchu.com), on a low pedestal,
# between two gabled wayranas facing a square court (Lumbreras, p. 218-219)
cs = [Polygon(by_id[q]).centroid for q in ID_WAYRANA]
mid = ((cs[0].x + cs[1].x) / 2, (cs[0].y + cs[1].y) / 2)
for q in range(2):
    d = BAU[f"way{q}"]
    a_ = d["a"]
    if (mid[0] - d["c"][0]) * math.sin(math.radians(a_)) + (mid[1] - d["c"][1]) * math.cos(math.radians(a_)) < 0:
        a_ += 180
    W_ = halle(f"MP_09_Wayrana_{q+1}", d, a_ % 360, 2.5, .7, "MAT_GRANITE_RUBBLE_MORTAR", "MAT_GRANITE_RUBBLE_MORTAR", first=d["B"] / 2 * 1.2, niches=5, seiten=1, pillar=True)
    stelle(W_, "teppich", -2.2, -.3)
    stelle(W_, "hocker", 1.6, -.6)
rx, ry = NAMED["Roca Sagrada"][0] + 2.6, NAMED["Roca Sagrada"][1] + 2.9
gz_ = ground(rx, ry)
tapered_block("MP_09_Sockel", rx, ry, gz_ - 0.1, 7.8, 2.6, 0.45, 43.0, MAT["MAT_GRANITE_ASHLAR_INCA"], lean=2.0, foot=1.2)
prof = [(-3.5, 0.0), (-3.4, 1.1), (-2.5, 1.9), (-1.5, 2.3), (-0.5, 3.0), (0.5, 2.6), (1.4, 2.75), (2.5, 1.8), (3.3, 1.2), (3.5, 0.0)]
rnd, vs = random.Random(4), []
for d_, k_ in ((-0.45, 1.0), (0.15, 0.97), (0.65, 0.8)):
    vs += [(u * k_ + rnd.uniform(-0.05, 0.05), d_ + (rnd.uniform(-0.1, 0.1) if d_ > -0.4 else 0), z_ * k_) for u, z_ in prof]
np_ = len(prof)
fs = [tuple(range(np_)), tuple(range(2 * np_, 3 * np_))] + [(r_ * np_ + q, r_ * np_ + (q + 1) % np_, (r_ + 1) * np_ + (q + 1) % np_, (r_ + 1) * np_ + q)
                                                          for r_ in range(2) for q in range(np_)]
o = mesh_object("MP_09_Heiliger_Felsen", vs, fs, MAT["MAT_GRANITE_BEDROCK_MP"])
o.location = (rx, ry, gz_ + 0.33)
o.rotation_euler = (0.0, 0.0, math.radians(-43.0))
BLOCKS["MP_09"] = Point(mid).buffer(11)

# ---------------------------------------------------------------- condor (MP_07) at the mapped place
# condor with spread wings: two rock walls and the head stone lying in front of the cave between them
# (Lumbreras, p. 210 and 218; no dimensions published there, so all sizes are assumptions)
cc = condor_poly.centroid
x, y = cc.x - 1.5, cc.y + 1.0
haz = math.degrees(math.atan2(ground(x - 8, y) - ground(x + 8, y), ground(x, y - 8) - ground(x, y + 8))) % 360
kz = KONDOR_Z + .06
fx, fy = local_to_world(x, y, haz, 0.0, 2.6)
lo, _ = ground_range(fx, fy, 6.5, 5.0, haz)
tapered_block("MP_07_Kondor_Hof", fx, fy, kz - 0.3, 6.5, 5.0, 0.32, haz, MAT["MAT_GRANITE_RUBBLE_MORTAR"], lean=0.0, foot=kz - lo + 0.5)
prof = [(0.0, -4.5), (0.0, 0.9), (0.7, 2.3), (2.2, 3.3), (4.1, 3.9), (5.6, 3.1), (6.3, 1.2), (6.4, -4.5)]
rnd = random.Random(21)
for sg in (-1, 1):
    vs, n_ = [], len(prof)
    for d_ in (0.0, 0.9, 1.9):
        for q, (a_, z_) in enumerate(prof):
            lean_ = 0.16 * max(z_, 0)                                  # the slabs lean towards the hill
            j_ = rnd.uniform(-0.14, 0.14)
            k_ = 0.86 if d_ == 1.9 else 1.0
            vs.append((sg * (0.55 + a_ * k_ * math.cos(0.42)), -d_ - lean_ + a_ * math.sin(0.42) * 0.9 + j_, z_ * (k_ if z_ > 0 else 1) + j_))
    fs = [tuple(range(n_)), tuple(range(2 * n_, 3 * n_))] + [(r_ * n_ + q, r_ * n_ + (q + 1) % n_, (r_ + 1) * n_ + (q + 1) % n_, (r_ + 1) * n_ + q)
                                                            for r_ in range(2) for q in range(n_)]
    fl = mesh_object(f"MP_07_Kondor_Fluegel_{'R' if sg > 0 else 'L'}", vs, fs, MAT["MAT_GRANITE_BEDROCK_MP"])
    fl.location = (x, y, kz)
    fl.rotation_euler = (0.0, 0.0, math.radians(-haz))
P_ = lambda pts: Polygon([local_to_world(x, y, haz, u, v) for u, v in pts])
prism("MP_07_Kondor_Kopf", P_([(-0.55, 1.0), (0.55, 1.0), (0.6, 2.0), (0.34, 2.9), (0.0, 3.75), (-0.34, 2.9), (-0.6, 2.0)]), kz - 0.1, kz + 0.34, MAT["GRANIT_HELL"], MAT["GRANIT_HELL"])
prism("MP_07_Kondor_Schnabel", P_([(-0.2, 3.0), (0.2, 3.0), (0.0, 3.7)]), kz + 0.3, kz + 0.46, MAT["GRANIT_HELL"], MAT["GRANIT_HELL"])
ring_ = [(1.05 * math.cos(a), 1.25 + 0.75 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 14)]
prism("MP_07_Kondor_Kragen", P_(ring_ + [(u * 0.66, 1.25 + (v - 1.25) * 0.62) for u, v in reversed(ring_)]), kz - 0.1, kz + 0.2, MAT["GRANIT_HELL"], MAT["GRANIT_HELL"])
# ---------------------------------------------------------------- houses on the mapped footprints: hollow, with doors, niches, roof timber
# Use, openings, roofs, plaster and contents are assumptions (daten/stufe_f.md); wall thickness 0.72 m, lean 4 degrees.
HOUSES = dict(sorted(ruins.items(), key=lambda kv: -kv[1].area))
house_n = 0
rh_ = random.Random(12)
ROYAL = sorted(HOUSES, key=lambda q: HOUSES[q].distance(Point(NAMED["Residencia Real / Casa del Inca"])))[:3]
USE = {}
stufen_n = 0
STUFEN = []                               # steps in front of doors: x, y, top, tread, house
for wid, g in HOUSES.items():
    d = BAU["H" + wid]
    (cx, cy), L_, B_, a_, z_ = d["c"], d["L"], d["B"], d["a"], d["z"]

    haz, side = SIDE[wid]
    th = .72 if B_ > 4 else .62
    hh = min(2.35 + .010 * g.area, 3.1)
    first = min((B_ / 2) * math.tan(math.radians(ROOF_PITCH)), 4.2)
    lo, _ = ground_range(cx, cy, L_ + .6, B_ + .6, haz)
    H = BF.Haus(cx, cy, L_, B_, haz, z_, hh, max(z_ - lo, 0) + .6, th, first)
    hn = f"Haus_{house_n:03d}"
    royal = wid in ROYAL
    ai, bi = L_ / 2 - th, B_ / 2 - th
    fest = TUER_FEST.get(wid, (0, None))[1] if wid in TUER_FEST else EINE_TUER.get(wid)
    if fest is not None:
        H.o.append((side if side > 1 else 0, fest, 0.0, .95, 1.80, "tuer"))
    elif side < 2:
        doors = 3 if L_ > 11 else (2 if L_ > 8.6 else 1)
        for q in range(doors):
            s_ = (q - (doors - 1) / 2) * L_ / doors
            H.o.append((0, s_, 0.0, .95, 1.80, "tuer"))
        if doors == 1 and L_ > 5.4:
            H.o += [(0, sg * (ai * .5 + .42), .95, .48, .62, "fenster") for sg in (-1, 1)]
    else:
        H.o.append((side, 0.0, 0.0, .95, 1.80, "tuer"))
    n_ = max(int(2 * ai / 1.35), 1)
    nz_ = 1.30
    for q in range(n_):                                            # niches in the back wall and the side walls
        H.o.append((1, (q - (n_ - 1) / 2) * 2 * ai / n_, nz_, .42, .56, "nische"))
    for w in (2, 3):
        if w != side and bi > .9:
            m_ = max(int(2 * bi / 1.5), 1)
            H.o += [(w, (q - (m_ - 1) / 2) * 2 * bi / m_, nz_, .42, .56, "nische") for q in range(m_)]
        if B_ > 4.6:
            H.o.append((w, 0.0, hh + .35, .45, .60, "fenster"))       # opening in the gable
    finish = None if royal else (("PUTZ_ROT", "PUTZ_OCKER"), None, ("PUTZ_DUNKELROT", "PUTZ_HELL"), None, ("PUTZ_ROT", "PUTZ_HELL"), None)[house_n % 6]
    H.o = [q for q in H.o if PF.fenster_ok(H, q, wid, list(ALLB.values()), h_keys, h_tree, ground)]
    for q in H.o:
        if q[5] == "tuer":
            tuer_merken(H, hn, q[0], q[1], 0, q[3])
    if royal:
        H.mauern("GRANIT_WEISS", "PUTZ_HELL", lambda w: BF.quader(-9, 9, (-4, [1] * 4 + [.42] * 24), .75, 200 + house_n * 9 + w), hoch=.028, fuge=.018)
    else:
        H.mauern("MAT_GRANITE_RUBBLE_MORTAR", "PUTZ_OCKER" if finish and house_n % 4 == 0 else "PUTZ_HELL", sturz="GRANIT_HELL", rahmen="MAT_PIGMENT_OCHRE" if finish else None,
                 baender=[(0, .62, finish[0]), (.62, .72, "PUTZ_WEISS"), (.72, .76, "PUTZ_SCHWARZ"), (.76, 99, finish[1])] if finish else None, sockel="MAT_GRANITE_RUBBLE_MORTAR")
    H.dach(house_n)
    netz_objekt(hn, H.N)["az"] = float(haz)
    netz_objekt(f"Dach_{house_n:03d}", H.D)["az"] = float(haz)
    BUILT_F.append((hn, H))
    # steps where the ground in front of a door lies lower
    for q in [q for q in DOORS if q[4] == hn]:
        gz_ = min(ground(*along(q[0], q[1], q[2], t_)) for t_ in (.5, .9, 1.25))
        dh = z_ - gz_
        if dh > .22:
            k_ = int(math.ceil(dh / .24))
            for e in range(k_):
                x_, y_ = along(q[0], q[1], q[2], .02 + .33 * (e + .5) + (.45 if e else 0) - (0 if e else -.22))
                top_ = z_ - .02 - e * dh / k_
                box(f"MP_05_Stufe_{stufen_n}", x_, y_, (top_ + gz_ - 2.2) / 2, 1.35, .34 if e else .80, top_ - gz_ + 2.2, q[2], MAT["STEINPLATTE"])
                STUFEN.append((x_, y_, top_, .34, hn))
                stufen_n += 1
    # contents
    use = "lager" if g.area < 27 or house_n % 7 == 6 else ("werkstatt" if house_n % 7 == 4 else "wohnen")
    USE[hn] = use
    if use == "wohnen":
        stelle(H, "lager", -ai + 1.08, -bi + .62)
        stelle(H, "herd", ai - .55, -bi + .52)
        for u_, v_, o_ in ((ai - .5, bi - .5, "urpu_gross"), (ai - .42, 0, "urpu"), (-ai + .5, bi - .5, "korb"), (ai - 1.5, -bi + .42, "feuerholz"), (0, -bi + .45, "reibstein"), (-ai + .5, .2, "decken"), (0, .1, "teppich"), (ai - 1.2, bi - .45, "korb")):
            stelle(H, o_, u_, v_, 90 if o_ in ("decken",) else 0)
    elif use == "lager":
        for u_ in np.arange(-ai + .55, ai - .3, 1.05):
            stelle(H, "urpu_gross", u_, -bi + .50)
        for u_, o_ in ((-ai + .65, "saecke"), (ai - .65, "saecke"), (-ai + 1.6, "korb"), (ai - 1.6, "korb")):
            stelle(H, o_, u_, bi - .42)
    else:
        for u_, v_, o_ in ((-ai + .55, -bi + .5, "korb"), (ai - .6, -bi + .45, "saecke"), (0, -bi + .5, "decken"), (-ai + .6, bi - .5, "decken"), (ai - .5, bi - .5, "urpu"), (0, 0, "teppich")):
            stelle(H, o_, u_, v_)
    for w, s_, z0_, b_, h_, k_ in H.o:
        if k_ == "nische" and rh_.random() < .45:
            in_nische(H, w, s_, z0_, rh_.choice(("kero", "krug", "teller")))
    house_n += 1
HOUSE_AREA = unary_union(list(allh.values()))
for k_, (n_, x_, y_, z0_, az_, p_, H_) in enumerate(INNEN):
    o = link(bpy.data.objects.new(f"Innen_{n_}_{k_:04d}", HR_ME[n_]))
    o.location = (x_, y_, z0_)
    o.rotation_euler = (0, 0, math.radians(-az_))


# ---------------------------------------------------------------- walls, Three Doorways front, city gate
def stone_wall(name, pts, h, th, gates=(), mat="MAT_GRANITE_RUBBLE_MORTAR", seg=2.6):
    """Wall along a polyline in level sections that follow the ground; gates = distances of double-jamb doorways."""
    l = LineString(pts)
    cuts = [0.0]
    for g_ in sorted(gates):
        cuts += [g_ - 1.7, g_ + 1.7]
    cuts.append(l.length)
    spans = []
    for q in range(len(cuts) - 1):
        a, b = cuts[q], cuts[q + 1]
        if q % 2:
            spans.append((a, b, True))
        else:
            k = max(int(round((b - a) / seg)), 1)
            spans += [(a + (b - a) * e / k, a + (b - a) * (e + 1) / k, False) for e in range(k)]
    parts = []
    for a, b, gate in spans:
        if b - a < 0.2:
            continue
        p, q = l.interpolate(a), l.interpolate(b)
        cx, cy, ln = (p.x + q.x) / 2, (p.y + q.y) / 2, math.dist((p.x, p.y), (q.x, q.y))
        if not gate and (HOUSE_AREA.buffer(.35).contains(Point(cx, cy)) or sun_area.buffer(1.0).contains(Point(cx, cy))):
            continue
        az = math.degrees(math.atan2(q.x - p.x, q.y - p.y)) + 90
        lo, hi = ground_range(cx, cy, ln, th, az)
        bs = (lo + hi) / 2 if not gate else hi
        w = tapered_block(name, cx, cy, bs, ln + 0.06, th * (1.3 if gate else 1), h + (0.5 if gate else 0), az, MAT["MAT_GRANITE_ASHLAR_INCA" if gate else mat], lean=1.5, foot=bs - lo + 0.5)
        if gate:
            for w_, h_, d_ in ((1.75, 2.45, th * 1.3), (1.25, 2.15, 5.0)):
                f_ = -1 if gate_out(az, cx, cy) else 1
                boolean_cut(w, pocket(f"{name}_Tor", cx, cy, az, bs, 0.0, f_ * th * 0.65 if d_ < 5 else 0.0, w_, h_, depth=d_))
        parts.append(w)
    return join(name, parts) if parts else None


gate_out = lambda az, x, y: False
n_walls = 0
for pr, pts in WAYS:
    if pr.get("barrier") == "wall" and CLIP.contains(LineString(pts).centroid):
        stone_wall(f"MP_10_Mauer_{n_walls:02d}", pts, 1.9, 0.75)
        n_walls += 1
# Three Doorways: west front about 50 m long with three double-jamb doorways, each into one kancha (Lumbreras, p. 220).
# The line runs along the west side of the mapped buildings; the spacing of the doors is an assumption.
front_doors = []
grp = [g for g in allh.values() if -26 < g.centroid.x < 16 and 12 < g.centroid.y < 68]
d_ = np.array([-16.0, 44.0]) / math.hypot(16, 44)
n_w = np.array([-d_[1], d_[0]])
pts = np.array([p for g in grp for p in g.exterior.coords])
off_, t_ = (pts @ n_w).max() + 0.55, pts @ d_
t0 = (t_.min() + t_.max()) / 2 - 25.0
front_ = [tuple(n_w * off_ + d_ * (t0 + e)) for e in (0.0, 50.0)]
gate_out = lambda az, x, y: math.sin(math.radians(az)) * n_w[0] + math.cos(math.radians(az)) * n_w[1] < 0
stone_wall("MP_11_Drei_Portale_Westfront", front_, 3.0, 0.85, gates=(8.5, 25.0, 41.5))
# city gate at the mapped point
gx, gy = NAMED["Puerta de la Ciudad"]
gate_out = lambda az, x, y: math.cos(math.radians(az)) > 0
stone_wall("MP_12_Stadttor", [(gx - 4.5, gy + 1.0), (gx + 4.5, gy - 1.0)], 2.7, 0.95, gates=(4.6,))

# ---------------------------------------------------------------- stairs, paths, fountains
inside = unary_union([HOUSE_AREA, USHNU, sun_area.buffer(-0.5), Polygon(by_id[ID_SACRISTY]), prin.minimum_rotated_rectangle, three_windows,
                      Polygon(by_id[ID_WAYRANA[0]]), Polygon(by_id[ID_WAYRANA[1]])])
PATHS, n_path = [], 0
for pr, pts in WAYS:
    kind = pr.get("highway")
    if kind not in ("steps", "footway", "path"):
        continue
    g = LineString(pts).intersection(CLIP)
    for q in (g.geoms if hasattr(g, "geoms") else [g]):
        if q.geom_type == "LineString" and q.length > 2:
            st_ = kind == "steps"
            try:
                stepped_path(f"MP_13_{'Treppe' if st_ else 'Weg'}_{n_path:02d}", list(q.coords), 1.5 if st_ else 1.3,
                             MAT["MAT_GRANITE_ASHLAR_INCA" if st_ else "MAT_GRANITE_RUBBLE_MORTAR"], tread=0.42 if st_ else 0.9, lift=0.1, skip=inside)
            except IndexError:
                continue
            PATHS.append(q)
            n_path += 1
# sixteen fountains beside the stair south of the Sun Temple, on along the mapped channel; 85 m in all (data file), basin size assumed
ditch = [p for pr, p in WAYS if pr.get("waterway") == "ditch"][0]
FOUNTAINS = LineString([(19.0, -97.2), (25.0, -96.3), (31.3, -96.6)] + ditch).difference(unary_union([HOUSE_AREA.buffer(1.2), condor_poly]))
FOUNTAINS = max(FOUNTAINS.geoms, key=lambda q: q.length) if hasattr(FOUNTAINS, "geoms") else FOUNTAINS
for kk in range(16):
    p, q = FOUNTAINS.interpolate((kk + 0.02) / 15.1, normalized=True), FOUNTAINS.interpolate(min((kk + 0.3) / 15.1, 1), normalized=True)
    faz = math.degrees(math.atan2(q.x - p.x, q.y - p.y)) % 360
    cx, cy = local_to_world(p.x, p.y, faz, 1.15, 0)
    lo, hi = ground_range(cx, cy, 1.6, 1.6, faz)
    tapered_block(f"MP_06_Brunnen_{kk+1:02d}", cx, cy, hi, 1.6, 1.6, 0.75, faz, MAT["MAT_GRANITE_ASHLAR_INCA"], lean=2.0, foot=hi - lo + 0.5)
    box(f"MP_06_Becken_{kk+1:02d}", cx, cy, hi + 0.76, 1.0, 1.0, 0.04, faz, MAT["WASSER"])
stepped_path("MP_06_Rinne", list(FOUNTAINS.coords), 0.6, MAT["MAT_GRANITE_ASHLAR_INCA"], tread=0.8, lift=0.14)
stepped_path("MP_06_Wasserrinne", list(FOUNTAINS.coords), 0.3, MAT["WASSER"], tread=0.8, lift=0.18)

# ---------------------------------------------------------------- granite chaos (quarry) and funerary rock at the mapped points
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
for vtx in bm.verts:
    vtx.co *= 1.0 + random.Random(int(vtx.co.x * 1000) ^ int(vtx.co.y * 1000)).uniform(-0.25, 0.25)
rock_me = bpy.data.meshes.new("Felsblock")
bm.to_mesh(rock_me)
bm.free()
planar_uv(rock_me)
rock_me.materials.append(MAT["MAT_GRANITE_BEDROCK_MP"])
rnd, n_rocks = random.Random(7), 0
house_keep = [b_[1].fussabdruck(2.4) for b_ in BUILT_F] + [Point(q[0], q[1]).buffer(2.5) for q in DOORS]
qx, qy = NAMED["Caos Granatico"]
KEEP = unary_union(house_keep + [inside.buffer(1.5)] + [p.buffer(1.6) for p in PATHS] + [FOUNTAINS.buffer(1.5)])
def boulder(x, y, sc):
    global n_rocks
    o = link(bpy.data.objects.new(f"Felsblock_{n_rocks:03d}", rock_me))
    o.scale = (sc, sc * rnd.uniform(0.65, 1.0), sc * rnd.uniform(0.55, 0.8))
    o.location = (x, y, ground(x, y) + 0.15 * sc)
    o.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 2 * math.pi))
    n_rocks += 1
while n_rocks < 90:
    x, y = qx + rnd.gauss(0, 13), qy + rnd.gauss(0, 13)
    if not KEEP.contains(Point(x, y)):
        boulder(x, y, rnd.uniform(0.7, 2.3))
while n_rocks < 140:
    x, y = rnd.uniform(-700, 700), rnd.uniform(-800, 800)
    if not CLIP.contains(Point(x, y)):
        boulder(x, y, rnd.uniform(0.7, 2.5))
fx, fy = NAMED["Roca Funeraria"]
boulder(fx, fy, 2.6)
for q in range(3):
    tapered_block(f"Roca_Funeraria_Stufe_{q}", *local_to_world(fx, fy, 300.0, 0.0, 2.9 - 0.4 * q), ground(fx, fy) - 0.2, 1.0, 0.42, 0.3 + 0.3 * (q + 1), 300.0, MAT["GRANIT_HELL"], lean=0.0, foot=1.5)

def verwittern(ob, kante, amp, f=1.1, glatt=True):
    """natural rock surface: fine mesh with fractal relief"""
    from mathutils import noise
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    sc_ = max(ob.scale)
    for _ in range(5):
        e_ = [e for e in bm.edges if e.calc_length() * sc_ > kante]
        if not e_ or len(bm.verts) > 9000:
            break
        bmesh.ops.subdivide_edges(bm, edges=e_, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.normal_update()
    N0 = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts:
        q = v.co * sc_ * f
        v.co += N0[v] * (noise.fractal(q, 1.0, 2.1, 5) * .75 + abs(noise.noise(q * .45)) * .5 - .12) * amp / sc_
    bm.normal_update()
    for fc in bm.faces:
        fc.smooth = glatt
    bm.to_mesh(ob.data)
    bm.free()


for nm_, k_, a_ in (("MP_02_Felskegel", .42, .34), ("MP_07_Kondor_Fluegel_R", .30, .22), ("MP_07_Kondor_Fluegel_L", .30, .22), ("MP_09_Heiliger_Felsen", .26, .16), ("MP_01_Intihuatana_Stein", .10, .022), ("Felsblock_000", .30, .16)):
    verwittern(bpy.data.objects[nm_], k_, a_, 2.5 if a_ < .05 else 1.1)

# ---------------------------------------------------------------- maize on the agricultural terraces, potatoes on the edges (crops: soil studies, en.wikipedia "Machu Picchu")
def mais(seed):
    r = random.Random(seed)
    N = BF.Netz()
    h = 1.75
    BF.rohr(N, "MAISBLATT", [(0, 0, -.1), (.01, 0, h * .6), (0, .01, h)], [.018, .014, .006], 4)
    for k in range(8):
        a = k * 2.4 + r.uniform(-.3, .3)
        z = .25 + k * .17
        l = .62 * (1 - abs(k - 3.5) * .09)
        dx, dy = math.cos(a), math.sin(a)
        P = [(0, z, .02), (.38 * l, z + .26, .045), (.75 * l, z + .22, .035), (l, z - .02, .004)]
        for (r0, z0, w0), (r1, z1, w1) in zip(P, P[1:]):
            q = [(dx * r0 - dy * w0, dy * r0 + dx * w0, z0), (dx * r1 - dy * w1, dy * r1 + dx * w1, z1), (dx * r1 + dy * w1, dy * r1 - dx * w1, z1), (dx * r0 + dy * w0, dy * r0 - dx * w0, z0)]
            N.quad("MAISBLATT", *q)
            N.quad("MAISBLATT", *q[::-1])
    for k in range(4):
        a = k * 1.6
        BF.rohr(N, "MAIS", [(0, 0, h - .05), (.09 * math.cos(a), .09 * math.sin(a), h + .20)], .010, 3)
    if seed % 2:
        BF.dreh(N, "MAIS", [(.0, .72), (.035, .76), (.035, .92), (.0, .99)], 6, (.045, 0, 0))
    return netz_objekt(f"Baum_Mais{seed}", N, True)


MAIS_ME = [mais(q) for q in range(3)]
rm_ = random.Random(77)
mais_n = 0
FIELD = Polygon([(55, -145), (100, -100), (165, -120), (185, -175), (165, -190), (60, -140)])
belegt_ = unary_union([HOUSE_AREA.buffer(1)] + [p.buffer(1.2) for p in PATHS])
for l in lines_:
    if not FIELD.contains(l.centroid):
        continue
    for off in (.9, 1.7, 2.5):
        for t_ in np.arange(.6, l.length - .4, .62):
            p, q = l.interpolate(t_), l.interpolate(t_ + .3)
            tx, ty = q.x - p.x, q.y - p.y
            n_ = math.hypot(tx, ty) or 1
            for sg in (1, -1):
                x, y = p.x - ty / n_ * off * sg + rm_.uniform(-.08, .08), p.y + tx / n_ * off * sg + rm_.uniform(-.08, .08)
                hit = [h_ for h_ in strip_tree.query(Point(x, y), predicate="intersects")]
                if not hit or ground(x, y) - ground(p.x + ty / n_ * sg * .4, p.y - tx / n_ * sg * .4) < .3 or belegt_.contains(Point(x, y)) or rm_.random() < .12:
                    continue
                o = link(bpy.data.objects.new(f"Baum_Mais_{mais_n:05d}", rm_.choice(MAIS_ME)))
                o.location = (x, y, ground(x, y))
                sc = rm_.uniform(.82, 1.12)
                o.scale = (sc, sc, sc)
                o.rotation_euler = (0, 0, rm_.uniform(0, 6.28))
                mais_n += 1

# ---------------------------------------------------------------- plants (shared meshes, alpha-tested foliage)
# Cloud forest edge: broadleaf trees, tree ferns, shrubs, ichu grass (data file: vegetation_and_ground_cover). Positions are random.
def plant(name, cards, stems):
    """cards: (centre, normal, up, width, height, atlas quarter, shading centre); stems: (p0, p1, r0, r1)."""
    verts, faces, uvs, mats, nrm = [], [], [], [], []
    quarter = {"blatt": (0.0, 0.5), "wedel": (0.5, 0.5), "gras": (0.0, 0.0), "klein": (0.5, 0.0)}
    for c, n, up, w, h, q, sc in cards:
        c, n, up = Vec(c), Vec(n).normalized(), Vec(up)
        side = up.cross(n)
        side = side.normalized() if side.length > 1e-4 else Vec((1, 0, 0))
        up = n.cross(side)
        k0 = len(verts)
        for a, b in ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1)):
            v = c + side * (a * w) + up * (b * h)
            verts.append(v)
            nrm.append(((v - Vec(sc)).normalized() + Vec((0, 0, 0.35))).normalized())
            uvs.append((quarter[q][0] + 0.004 + (a + 0.5) * 0.492, quarter[q][1] + 0.004 + b * 0.492))
        faces.append((k0, k0 + 1, k0 + 2, k0 + 3))
        mats.append(1)
        verts += verts[k0:k0 + 4]                  # back side as its own face, lit like the front (no dark rims)
        nrm += nrm[k0:k0 + 4]
        uvs += [uvs[-1], uvs[-2], uvs[-3], uvs[-4]]
        faces.append((k0 + 7, k0 + 6, k0 + 5, k0 + 4))
        mats.append(1)
    for p0, p1, r0, r1 in stems:
        p0, p1 = Vec(p0), Vec(p1)
        d = (p1 - p0).normalized()
        a = d.cross(Vec((0.3, 1, 0.1))).normalized()
        b = d.cross(a)
        k0, m = len(verts), 6
        for pp, r in ((p0, r0), (p1, r1)):
            for i in range(m):
                e = a * math.cos(2 * math.pi * i / m) + b * math.sin(2 * math.pi * i / m)
                verts.append(pp + e * r)
                nrm.append(e)
        for i in range(m):
            j = (i + 1) % m
            faces.append((k0 + i, k0 + j, k0 + m + j, k0 + m + i))
            uvs += [(i / m, 0), ((i + 1) / m, 0), ((i + 1) / m, 1), (i / m, 1)]
            mats.append(0)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new(name="UVMap")
    for lp, uv in zip(layer.data, uvs):
        lp.uv = uv
    me.materials.append(MAT["STAMM"])
    me.materials.append(MAT["LAUB"])
    for p, m_ in zip(me.polygons, mats):
        p.material_index = m_
        p.use_smooth = True
    me.update()
    me.normals_split_custom_set_from_vertices(nrm)
    return me


def broadleaf(seed):
    r = random.Random(seed)
    top = Vec((r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), 3.6))
    stems = [((0, 0, -0.6), top, 0.2, 0.12)]
    cards = []
    for k in range(6):
        a = k * 1.05 + r.uniform(-0.3, 0.3)
        c = Vec((math.cos(a) * r.uniform(1.1, 1.7), math.sin(a) * r.uniform(1.1, 1.7), r.uniform(3.8, 5.6))) if k else Vec((0, 0, 6.0))
        stems.append((top * r.uniform(0.7, 1.0), c, 0.08, 0.03))
        for _ in range(8):
            d = Vec((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0.25, 0.8))).normalized()
            w = r.uniform(1.7, 2.4)
            pos = c + d * r.uniform(0.35, 0.8)
            up = d.cross(Vec((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized()
            cards.append((pos - up * w / 2, d, up, w, w, "blatt", (0, 0, 4.4)))
    return plant(f"Baum_{seed}", cards, stems)


def tree_fern():
    r, cards = random.Random(5), []
    for k in range(14):
        a = k * 2 * math.pi / 14 + r.uniform(-0.15, 0.15)
        el = r.uniform(0.15, 0.6)
        out = Vec((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        n = Vec((-math.cos(a) * math.sin(el), -math.sin(a) * math.sin(el), math.cos(el)))
        cards.append((Vec((0, 0, 2.9)), n, out, 0.75, 1.1, "wedel", (0, 0, 1.8)))
        cards.append((Vec((0, 0, 2.9)) + out * 0.75, (n + out * 0.5), out - Vec((0, 0, 0.5)), 0.95, 1.2, "wedel", (0, 0, 1.8)))
    return plant("Baum_Farn", cards, [((0, 0, -0.5), (0, 0, 2.95), 0.13, 0.1)])


def shrub():
    r, cards = random.Random(8), []
    for _ in range(12):
        d = Vec((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0.5, 0.5)))).normalized()
        up = d.cross(Vec((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized()
        cards.append((d * 0.45 + Vec((0, 0, 0.45)) - up * 0.65, d, up, 1.3, 1.3, "klein", (0, 0, 0.2)))
    return plant("Baum_Strauch", cards, [])


def tuft():
    cards = [(Vec((0, 0, -0.08)), (math.cos(a), math.sin(a), 0), (0, 0, 1), 1.0, 0.85, "gras", (0, 0, -1.5)) for a in (0.2, 1.25, 2.3)]
    return plant("Baum_Grasbueschel", cards, [])


BUILT = unary_union([KEEP, FIELD, *[b_[1].fussabdruck(1.2) for b_ in BUILT_F],  unary_union(STRIP_POLY).buffer(0.2), condor_poly.buffer(2)])
BUILT = BUILT.buffer(0)
SITE = unary_union([HOUSE_AREA.buffer(14), FIELD.buffer(4), unary_union(lines_).buffer(7), unary_union(PATHS).buffer(6),
                    *[Polygon(p) for pr, p in WAYS if pr.get("landuse") == "grass" and CLIP.intersects(Polygon(p))]])
from shapely.prepared import prep
SITE_P, BUILT_P = prep(SITE), prep(BUILT)
rnd = random.Random(42)
trees = [broadleaf(q) for q in (1, 2, 3)]
fern, bush, grass = tree_fern(), shrub(), tuft()
counts = {}


def scatter(label, meshes, n, box_, accept, scale, sink):
    k = tries = 0
    while k < n and tries < n * 60:
        tries += 1
        x, y = rnd.uniform(box_[0], box_[1]), rnd.uniform(box_[2], box_[3])
        g = ground(x, y)
        st_ = math.degrees(math.atan(math.hypot(ground(x + 5, y) - ground(x - 5, y), ground(x, y + 5) - ground(x, y - 5)) / 10))
        if not accept(x, y, g, st_):
            continue
        o = link(bpy.data.objects.new(f"Baum_{label}_{k:04d}", rnd.choice(meshes)))
        sc = rnd.uniform(*scale)
        o.location = (x, y, g - sink * sc)
        o.rotation_euler = (0.0, 0.0, rnd.uniform(0, 2 * math.pi))
        o.scale = (sc, sc, sc * rnd.uniform(0.9, 1.15))
        k += 1
    counts[label] = k


away = lambda x, y: not SITE_P.contains(Point(x, y))
free_ = lambda x, y: not BUILT_P.contains(Point(x, y))
wood = lambda x, y, g, st_: st_ < 56 and rnd.random() < 0.05 + 0.95 * float(smooth(st_, 20, 34)) and away(x, y)
scatter("Laub", trees, 2400, (-560, 560, -620, 620), wood, (0.9, 2.1), 0.35)
scatter("LaubNah", trees, 900, (-330, 330, -380, 330), wood, (0.8, 1.6), 0.35)
scatter("Farn", [fern], 250, (-330, 330, -380, 330), wood, (0.8, 1.4), 0.3)
scatter("Strauch", [bush], 450, (-240, 240, -330, 260), lambda x, y, g, st_: st_ < 55 and free_(x, y), (0.6, 1.5), 0.1)
scatter("Gras", [grass], 600, (-150, 190, -290, 190), lambda x, y, g, st_: st_ < 48 and free_(x, y), (0.6, 1.3), 0.05)
n_trees = sum(counts.values())

# ================================================================ people and llamas (tools/figures/inka.py); places and routes are assumptions
import cv2
rp = random.Random(31)
INST = {}
LEUTE = []
walls_ = STRtree([b_[1].fussabdruck() for b_ in BUILT_F])
WPOLY = [b_[1].fussabdruck() for b_ in BUILT_F]


def person(name, x, y, az, z=None, sc=None):
    if z is None:
        r_ = 1.0 if name.startswith("lama") else .55
        if any(WPOLY[j].distance(Point(x, y)) < r_ for j in walls_.query(Point(x, y).buffer(r_))) or any(math.dist((x, y), q[1:3]) < r_ + .35 for q in LEUTE):
            return False
        g_ = [ground(x + dx, y + dy) for dx, dy in ((0, 0), (.3, 0), (-.3, 0), (0, .3), (0, -.3))]
        if max(g_) - min(g_) > (.35 if name.startswith("lama") else .22):
            return False
        if any(p_.distance(Point(x, y)) < .9 for p_ in PATHS) and name in ("frau_webt", "lama_liegt"):
            return False
        z = g_[0]
    INST.setdefault("Fig_" + name, []).append([round(x, 2), round(y, 2), round(z, 2), round(math.pi - math.radians(az), 3), round(sc or rp.uniform(.94, 1.05), 3)])
    LEUTE.append((name, x, y, z))
    return True


def gruppe(x, y, n, names, r=1.3):
    for k in range(n):
        a = k * 2 * math.pi / n + rp.uniform(-.3, .3)
        person(rp.choice(names), x + r * math.sin(a), y + r * math.cos(a), math.degrees(a) + 180 + rp.uniform(-25, 25))


ALLE = ["mann_uncu", "mann_zeigt", "mann_yacolla", "frau_lliclla", "frau_last", "alter", "mann_uncu", "frau_lliclla", "frau_spinnt"]
for _ in range(26):                                                    # groups on the main plaza
    t_ = rp.uniform(-55, 120)
    gruppe(-36 - .42 * t_ + rp.uniform(-13, 13) + 8, t_, rp.choice((2, 3, 3, 4)), ALLE)
for _ in range(9):
    gruppe(-35 + rp.uniform(-4, 5), -63 + rp.uniform(-6, 6), 3, ["mann_yacolla", "mann_uncu", "frau_lliclla", "alter"], 1.1)
for dx in (-2.2, 2.2):                                                 # guards at the city gate and the Principal Temple
    person("mann_wache", NAMED["Puerta de la Ciudad"][0] + dx, NAMED["Puerta de la Ciudad"][1] - 2.0, 180)
    x, y = PR.welt(dx * 3.0, PR.B / 2 + 1.2, 0)[:2]
    person("mann_wache", x, y, PRIN_AZ)
for k, d in enumerate(DOORS):                                          # daily work in front of and inside the houses
    if d[4] == "Sonnentempel" or not d[4].startswith("Haus"):
        continue
    a = d[2]
    for t_ in range(3):
        sg = rp.choice((-1, 1))
        x, y = local_to_world(d[0], d[1], a, sg * rp.uniform(1.4, 3.4), rp.uniform(1.0, 2.4))
        if rp.random() < .42:
            nm_ = rp.choice(("frau_spinnt", "frau_webt", "kind", "mann_uncu", "frau_lliclla", "alter", "frau_kniet", "kind", "frau_last"))
            person(nm_, x, y, a + rp.uniform(-60, 60))
for nm_, H in BUILT_F:
    if USE.get(nm_) == "wohnen" and rp.random() < .7:
        for q in INNEN:
            if q[6] is H and q[0] == "herd":
                x, y = local_to_world(q[1], q[2], q[4], 0, 1.02)
                if H.fussabdruck(-H.th - .3).contains(Point(x, y)) and not any(o_[6] is H and o_[0] not in ("herd", "teppich") and o_[5].distance(Point(x, y)) < .45 for o_ in INNEN) and not any(math.dist((x, y), d_[:2]) < 1.3 for d_ in DOORS):
                    person("frau_kniet", x, y, q[4] + 180, H.z + .02)
for l in lines_:                                                       # farmers with foot ploughs on the fields
    if FIELD.buffer(30).contains(l.centroid) and rp.random() < .45 and l.length > 8:
        p, q = l.interpolate(rp.uniform(2, l.length - 2)), l.interpolate(l.length / 2)
        for sg in (1, -1):
            n_ = np.array([-(l.coords[-1][1] - l.coords[0][1]), l.coords[-1][0] - l.coords[0][0]]) / math.dist(l.coords[0], l.coords[-1]) * sg
            x, y = p.x + n_[0] * 3.1, p.y + n_[1] * 3.1
            if strip_tree.query(Point(x, y), predicate="intersects").size and ground(x, y) - ground(p.x - n_[0] * .5, p.y - n_[1] * .5) > .3 and not FIELD.contains(Point(x, y)):
                person(rp.choice(("bauer", "bauer", "frau_kniet")), x, y, rp.uniform(0, 360))
for _ in range(60):                                                    # llamas on the plaza lawn and on the slope by the guardhouse
    if rp.random() < .55:
        t_ = rp.uniform(35, 135)
        x, y = -40 - .42 * t_ + 8 + rp.uniform(-14, 10), t_
    else:
        x, y = 40 + rp.uniform(-25, 40), -262 + rp.uniform(-18, 14)
    person(rp.choice(("lama_steht", "lama_grast", "lama_grast", "lama_liegt")), x, y, rp.uniform(0, 360), sc=rp.uniform(.86, 1.04))

# Everybody on one path walks at the same speed, evenly spaced, on the right-hand side; routes end before they meet another route or a standing person.
WAYS_F, benutzt = {}, []
steht_ = unary_union([Point(q[1], q[2]).buffer(1.75 if q[0].startswith("lama") else 1.4) for q in LEUTE])
for k, l in enumerate(sorted(PATHS, key=lambda l: -l.length)):
    frei_ = l.difference(steht_)
    if benutzt:
        frei_ = frei_.difference(unary_union(benutzt).buffer(2.8))
    for l in sorted(getattr(frei_, "geoms", [frei_]), key=lambda q: -q.length):
        if l.length < 14:
            continue
        benutzt.append(l)
        n_ = max(int(l.length / 1.0), 2)
        c = [l.interpolate(q / n_, normalized=True) for q in range(n_ + 1)]
        pts_ = []
        for q, p in enumerate(c):
            o_ = c[min(q + 1, n_)] if q < n_ else c[q - 1]
            az = math.degrees(math.atan2(o_.x - p.x, o_.y - p.y))
            pts_.append([round(p.x, 2), round(p.y, 2), round(ground_range(p.x, p.y, 1.3, .6, az)[1] + .1, 2)])
        anz, v_ = 1 + int(l.length / 40), round(rp.uniform(1.0, 1.25), 2)
        for e in range(anz):
            nm_ = ("geht_mann", "geht_frau", "geht_mann2", "geht_mann", "lama_geht")[(len(benutzt) * 2 + e) % 5]
            WAYS_F.setdefault(nm_, []).append(dict(w=pts_, v=v_, t=round(e / anz, 4), o=-.46))

# ---------------------------------------------------------------- fine city terrain with weights: dry, forest, rock, trodden earth
w_, _ = cover(RAW + Z0, 2.0, 8)
gy, gx = np.gradient(FINE, 2.0)
sl_ = np.degrees(np.arctan(np.hypot(gx, gy)))
near = shapely.distance(SITE, PTS)
w_[..., 1] *= np.clip(near / 25, 0, 1)
w_[..., 2] = np.clip(w_[..., 2] * np.clip(near / 25, 0, 1) + smooth(sl_, 55, 72) * .6, 0, 1)
tritt_ = unary_union([p.buffer(1.0) for p in PATHS] + [Point(*along(q[0], q[1], q[2], 1.2)).buffer(1.7) for q in DOORS] + [b_[1].fussabdruck(.6) for b_ in BUILT_F])
earth = np.clip(1.15 - shapely.distance(tritt_, PTS) / 1.6, 0, 1)
vs = [(float(x), float(y), float(FINE[i, j])) for i, y in enumerate(FY) for j, x in enumerate(FX)]
n_ = len(FX)
fs = []
for i in range(len(FY) - 1):
    for j in range(n_ - 1):
        a = i * n_ + j
        fs += [(a, a + 1, a + n_ + 1), (a, a + n_ + 1, a + n_)]
me = bpy.data.meshes.new("Gelaende_Stadt")
me.from_pydata(vs, [], fs)
for p in me.polygons:
    p.use_smooth = True
att = me.color_attributes.new("Farbe", "FLOAT_COLOR", "POINT")
att.data.foreach_set("color", np.dstack([w_, earth]).ravel().astype(np.float32))
me.color_attributes.active_color = att
me.materials.append(MAT["MAT_BODEN"])
link(bpy.data.objects.new("Gelaende_Stadt", me))

# ---------------------------------------------------------------- mask for the grass near the viewer: red = grass density, green and blue = height
VW = os.path.join(MP, "viewer")
os.makedirs(os.path.join(VW, "tex"), exist_ok=True)
D_ = .5
gx_, gy_ = np.arange(CITY[0], CITY[1], D_) + D_ / 2, np.arange(CITY[2], CITY[3], D_) + D_ / 2
hz = cv2.remap(FINE.astype(np.float32), *np.meshgrid(((gx_ - CITY[0]) / 2).astype(np.float32), ((gy_ - CITY[2]) / 2).astype(np.float32)), cv2.INTER_LINEAR)
dens = np.full(hz.shape, 255, np.uint8)
px_ = lambda g_: [np.round(((np.array(r.coords)[:, :2] - [CITY[0], CITY[2]]) / D_ - .5) * 16).astype(np.int32) for r in [g_.exterior]]
for p_, z_ in zip(STRIP_POLY, STRIP_Z):
    m_ = np.zeros(hz.shape, np.uint8)
    q_ = px_(p_)[0]
    x0, y0 = np.maximum(q_.min(0) // 16 - 1, 0)
    x1, y1 = q_.max(0) // 16 + 2
    sub = np.zeros((max(y1 - y0, 1), max(x1 - x0, 1)), np.uint8)
    cv2.fillPoly(sub, [q_ - [x0 * 16, y0 * 16]], 1, shift=4)
    t_ = hz[y0:y1, x0:x1]
    s_ = sub[:t_.shape[0], :t_.shape[1]]
    t_[s_ > 0] = np.maximum(t_[s_ > 0], z_)
no_ = unary_union([p.buffer(.95) for p in PATHS] + [b_[1].fussabdruck(.35) for b_ in BUILT_F] + [USHNU, sun_area, FOUNTAINS.buffer(1.4), condor_poly.buffer(-3)] + [Point(*along(q[0], q[1], q[2], 1.1)).buffer(1.2) for q in DOORS])
for g_ in BF.teile(no_):
    cv2.fillPoly(dens, px_(g_), 0, shift=4)
    for r in g_.interiors:
        cv2.fillPoly(dens, px_(Polygon(r)), 255, shift=4)
h16 = np.clip((hz - 300) / 200 * 65535, 0, 65535).astype(np.uint32)
from PIL import Image
Image.fromarray(np.dstack([dens, h16 >> 8, h16 & 255]).astype(np.uint8)[::-1]).save(os.path.join(VW, "tex", "boden.png"), optimize=True)
VI = {}                                                                # interior views: camera, target, labels
def innenblick(key, H, cu, cv, cz, tu, tv, tz, de, en):
    VI[key] = [[round(float(v), 2) for v in H.welt(cu, cv, cz)], [round(float(v), 2) for v in H.welt(tu, tv, tz)], de, en]


def haus_mit(use, flaeche_, tuer=1):
    c_ = [(sum(1 for q in INNEN if q[6] is H), n_, H) for n_, H in BUILT_F if USE.get(n_) == use and flaeche_[0] < H.L * H.B < flaeche_[1]]
    return max(c_, key=lambda q: q[0])[2]


H_ = haus_mit("wohnen", (40, 75))
innenblick("wohnhaus", H_, -H_.L / 2 + H_.th + .5, H_.B / 2 - H_.th - .4, 1.65, H_.L / 2 - 1.4, -H_.B / 2 + .9, .75, "Wohnhaus", "Dwelling")
H_ = haus_mit("lager", (15, 60))
innenblick("lagerhaus", H_, H_.L / 2 - H_.th - .45, H_.B / 2 - H_.th - .35, 1.65, -H_.L / 2 + 1.0, -H_.B / 2 + .8, .7, "Lagerhaus", "Storehouse")
innenblick("tempelinnen", PR, 2.9, 4.6, 1.7, -.6, -3.2, 1.6, "Haupttempel, innen", "Principal Temple, interior")
json.dump(dict(innen=VI, rect=list(CITY), z=[300, 200], inst=INST, ways=WAYS_F), open(os.path.join(VW, "szene.json"), "w"), separators=(",", ":"))

# ---------------------------------------------------------------- face orientation of the closed bodies
for ob in bpy.data.objects:
    if ob.type == "MESH" and ob.name[:4] not in ("Gela", "Umla", "Baum", "Inne", "Haus", "Dach") and "Terrassen" not in ob.name and not ob.get("netz"):
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data)
        bm.free()

# ---------------------------------------------------------------- checks
bpy.context.view_layer.update()
bad = []
for ob in bpy.data.objects:
    if ob.type != "MESH" or ob.get("netz") or ob.name[:4] in ("Gela", "Umla", "Inne", "Haus", "Dach") or any(w in ob.name for w in ("Dach", "Rahmen", "Becken", "Trittstein", "ltar", "Heiliger_Felsen", "Mauer", "Portale", "Stadttor", "Terrassen", "Weg_", "Rinne", "Kopf", "Schnabel", "Kragen", "Stein", "_2", "_3")):
        continue
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    if ob.name[:4] in ("Baum", "Fels") or "reppe" in ob.name or "Fels" in ob.name or "Kondor" in ob.name:
        worst = min(p.z - ground(p.x, p.y) for p in pts)
    else:
        zmin = min(p.z for p in pts)
        worst = max(p.z - ground(p.x, p.y) for p in pts if p.z < zmin + 0.01)
    if worst > 0.05:
        bad.append((ob.name, round(worst, 2)))
print("schwebend:", len(bad), bad[:12])
KRONE = {"Laub": 1.9, "LaubNah": 1.9, "Farn": 1.2, "Strauch": .7, "Mais": .3, "Gras": .2}
PF.laufprobe(WAYS_F, LEUTE)
PF.pruefe(BUILT_F, DOORS, INNEN, LEUTE, [(o.location.x, o.location.y, KRONE[o.name.split("_")[1]] * o.scale.x) for o in bpy.data.objects if o.name.startswith("Baum_") and abs(o.location.x) < 260], PATHS, ground, STRIP_POLY, NAMED["Puerta de la Ciudad"], STUFEN)

# ================================================================ compact glTF: merged by 50 m cells, instances kept, 16-bit positions, 8-bit normals
import re, struct


ALIGNED = set(re.findall(r'(\w+): \["\w+", [\d.]+, 1,', open(os.path.join(MP, "viewer", "extra.js"), encoding="utf-8").read()))      # materials mapped along the face


def flach_uv(P, n, m, az, own):
    """texture coordinates in metres: u along the wall, v upwards; packed into 0..1 for +-256 m"""
    if own is not None:
        uv = own.reshape(-1, 2).astype(float) - [0.0, 408.0]
    else:
        o = np.round(P.reshape(-1, 3).mean(0))
        t = np.stack([-n[:, 1], n[:, 0]], 1)
        flat = np.linalg.norm(t, axis=1) < (.05 if m.startswith("STROH") or "THATCH" in m else .6)
        a = np.degrees(np.arctan2(t[:, 1], t[:, 0]))
        if az is not None:                                          # snap to the axes of the building
            q = -az + 90 * np.round((a + az) / 90)
            a = np.where(np.abs(a - q) < 12, q, a)
        a = np.where(flat, -(az or 0), a)
        e = np.stack([np.cos(np.radians(a)), np.sin(np.radians(a))], 1)[:, None]
        d = P - o
        u = (d[..., :2] * e).sum(-1)
        v = np.where(flat[:, None], d[..., 1] * e[..., 0] - d[..., 0] * e[..., 1], d[..., 2] * (1.27 if m.startswith("STROH") else 1.0))
        uv = np.stack([u + (o[0] * 1.7) % 7, v], -1).reshape(-1, 2)
    return uv / 512 + .5


def bild(me, M=None, az=None):
    """per material: positions, normals, uv, colour of the triangle corners"""
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    li, mi = np.empty(nt * 3, np.int32), np.empty(nt, np.int32)
    me.loop_triangles.foreach_get("loops", li)
    me.loop_triangles.foreach_get("material_index", mi)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    no = np.empty(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get("vector", no)
    co, no = co.reshape(-1, 3).astype(float), no.reshape(-1, 3).astype(float)
    uv = None
    if me.uv_layers and any(m.name == "LAUB" for m in me.materials if m):
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
    col = None
    if me.color_attributes:
        col = np.empty(len(me.vertices) * 4, np.float32)
        me.color_attributes.active_color.data.foreach_get("color", col)
        col = col.reshape(-1, 4)
    if M is not None:
        R = np.array(M)
        co = co @ R[:3, :3].T + R[:3, 3]
        no = no @ np.linalg.inv(R[:3, :3])
        no /= np.maximum(np.linalg.norm(no, axis=1), 1e-9)[:, None]
    out = {}
    P3 = co[vi[li]].reshape(-1, 3, 3)
    fn = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0])
    fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    own = None
    if me.uv_layers and uv is None and "MP_04" in me.name:
        own = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", own)
        own = own.reshape(-1, 2)[li]
    for k in np.unique(mi):
        l = li.reshape(-1, 3)[mi == k].ravel()
        m = me.materials[k].name if len(me.materials) else "MAT_GRANITE_BEDROCK_MP"
        out[m] = (co[vi[l]], no[l], uv[l] if uv is not None else (flach_uv(P3[mi == k], fn[mi == k], m, az, own.reshape(-1, 3, 2)[mi == k] if own is not None else None) if M is not None and m in ALIGNED else None), col[vi[l]] if col is not None else None)
    return out


G = dict(asset=dict(version="2.0", generator="build_stufe_f.py"), extensionsUsed=["KHR_mesh_quantization"], extensionsRequired=["KHR_mesh_quantization"], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[])
BIN, OFF, MATI = [], 0, {}
YUP = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)


def view(a, target):
    global OFF
    b = a.tobytes()
    b += b"\0" * (-len(b) % 4)
    G["bufferViews"].append(dict(buffer=0, byteOffset=OFF, byteLength=a.nbytes, target=target, **({"byteStride": a.shape[1] * a.itemsize} if target == 34962 else {})))
    BIN.append(b)
    OFF += len(b)
    return len(G["bufferViews"]) - 1


def netz_gltf(parts, o, q, name):
    """parts: {material: (P, N, UV, C)} -> mesh index; integer positions = (p - o) / q"""
    prims = []
    for m, (P, N, U, C_) in parts.items():
        if m not in MATI:
            MATI[m] = len(G["materials"])
            G["materials"].append(dict(name=m, doubleSided=m not in ("LAUB", "MAISBLATT"), pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.9)))
        pi = np.round((P - o) / q).astype(np.int64)
        ni = np.round(N * 127).astype(np.int64)
        ok = np.ones(len(pi) // 3, bool)
        t = pi.reshape(-1, 3, 3)
        ok &= np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 0
        ok = np.repeat(ok, 3)
        cols = [pi, ni] + ([np.round(np.clip(U, 0, 1) * 65535).astype(np.int64)] if U is not None else []) + ([np.round(np.clip(C_, 0, 1) * 255).astype(np.int64)] if C_ is not None else [])
        A, inv = np.unique(np.hstack(cols)[ok], axis=0, return_inverse=True)
        if not len(A):
            continue
        inv = inv.ravel()
        p_ = np.zeros((len(A), 4), np.int16)
        p_[:, :3] = A[:, :3] @ YUP.T.astype(int)
        n4 = np.zeros((len(A), 4), np.int8)
        n4[:, :3] = A[:, 3:6] @ YUP.T.astype(int)
        acc = lambda bv, ct, n, ty, **k: G["accessors"].append(dict(bufferView=bv, componentType=ct, count=n, type=ty, **k)) or len(G["accessors"]) - 1
        at = dict(POSITION=acc(view(p_, 34962), 5122, len(A), "VEC3", min=[int(v) for v in p_[:, :3].min(0)], max=[int(v) for v in p_[:, :3].max(0)]), NORMAL=acc(view(n4, 34962), 5120, len(A), "VEC3", normalized=True))
        c = 6
        if U is not None:
            uvq = A[:, 6:8].astype(np.uint16)
            if m == "LAUB":
                uvq[:, 1] = 65535 - uvq[:, 1]
            at["TEXCOORD_0"] = acc(view(uvq, 34962), 5123, len(A), "VEC2", normalized=True)
            c = 8
        if C_ is not None:
            at["COLOR_0"] = acc(view(A[:, c:c + 4].astype(np.uint8), 34962), 5121, len(A), "VEC4", normalized=True)
        big = len(A) > 65535
        ix = inv.astype(np.uint32 if big else np.uint16)
        prims.append(dict(attributes=at, indices=acc(view(ix.reshape(-1, 1), 34963), 5125 if big else 5123, len(ix), "SCALAR"), material=MATI[m]))
    G["meshes"].append(dict(name=name, primitives=prims))
    return len(G["meshes"]) - 1


def knoten(name, mesh, M):
    """M: 4x4 in z-up model axes"""
    Y = np.eye(4)
    Y[:3, :3] = YUP
    W = Y @ M @ np.linalg.inv(Y)
    G["nodes"].append(dict(name=name, mesh=mesh, matrix=[round(float(v), 7) for v in W.T.ravel()]))
    G["scenes"][0]["nodes"].append(len(G["nodes"]) - 1)


GR, INS, tri = {}, {}, __import__("collections").Counter()
for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    M = np.array(ob.matrix_world)
    if ob.name.startswith(("Baum_", "Innen_", "Felsblock_")) or "Trittstein" in ob.name:
        if ob.data.name not in INS:
            parts = bild(ob.data)
            allp = np.concatenate([v[0] for v in parts.values()])
            q = max(abs(allp).max() / 32000, 1e-5)
            INS[ob.data.name] = (netz_gltf(parts, np.zeros(3), q, ob.data.name), q)
            tri[ob.data.name] += len(allp) // 3
        k, q = INS[ob.data.name]
        knoten(ob.name, k, M @ np.diag([q, q, q, 1]))
        continue
    if ob.name[:4] in ("Gela", "Umla"):
        key = (ob.name, 0, 0)
    else:
        bb = np.array([list(v) for v in ob.bound_box]).mean(0)
        c = M @ np.append(bb, 1)
        n_ = "Haus" if ob.name.startswith("Haus_") else "Dach" if "Dach" in ob.name else "Terrasse" if "Terrassen" in ob.name else "Weg" if ob.name.startswith("MP_13") else "Bau"
        key = (n_, int(c[0] // 50), int(c[1] // 50))
    for m, v in bild(ob.data, M, ob.get("az")).items():
        GR.setdefault(key, {}).setdefault(m, []).append(v)
for (n_, a, b), parts in GR.items():
    J_ = {m: tuple(np.concatenate([v[k] for v in l]) if l[0][k] is not None else None for k in range(4)) for m, l in parts.items()}
    allp = np.concatenate([v[0] for v in J_.values()])
    o = np.round((allp.min(0) + allp.max(0)) / 2)
    q = max(abs(allp - o).max() / 32000, 1 / 512)
    T_ = np.eye(4)
    T_[:3, 3] = o
    k_ = n_ if n_[:4] in ("Gela", "Umla") else f"{n_}_c{a + 9:02d}{b + 9:02d}"
    knoten(k_, netz_gltf(J_, o, q, k_), T_ @ np.diag([q, q, q, 1]))
    tri[n_] += len(allp) // 3
G["buffers"] = [dict(byteLength=OFF)]
js = json.dumps(G, separators=(",", ":")).encode()
js += b" " * (-len(js) % 4)
glb = b"glTF" + struct.pack("<II", 2, 28 + len(js) + OFF) + struct.pack("<I", len(js)) + b"JSON" + js + struct.pack("<I", OFF) + b"BIN\0" + b"".join(BIN)
open(os.path.join(MODELL, "machu_picchu_stufe_f.glb"), "wb").write(glb)
print("Dreiecke:", dict(tri.most_common(16)), "Dateigröße", round(len(glb) / 1e6, 1), "MB, Knoten", len(G["nodes"]))
print("fertig: Stufe F,", house_n, "Häuser,", len(dropped), "kartierte Rechtecke wegen Überlappung ausgelassen,", len(INNEN), "Gegenstände,", mais_n, "Maispflanzen,", len(LEUTE), "Figuren,", {k: len(v) for k, v in WAYS_F.items()}, "unterwegs;", counts)
