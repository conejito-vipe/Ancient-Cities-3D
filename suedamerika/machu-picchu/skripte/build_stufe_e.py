"""Machu Picchu, stage E: the mapped city. Helpers, materials, monuments and plants come from stage D; positions are new.

Layout (ruins, retaining walls, stairs, paths): daten/osm/machu_picchu_osm.geojson, (c) OpenStreetMap contributors, ODbL.
Terrain: daten/machu_picchu_dem_cop30_10m.asc and the two umland grids (Copernicus GLO-30).
Monuments: see README.md, table of sources. Sizes without a source are assumptions and marked in the comments.

Output: ../modell/machu_picchu_stufe_e.blend and .glb, ../renderings/stufe_e_*.png
Run:    python3 -I build_stufe_e.py      (needs bpy, shapely, contourpy, scipy; SAMPLES=n, RENDER=0 skips renders)
Conventions: metres, +X east, +Y north, Z = elevation - 2020 m; azimuth = compass degrees.
"""
import bpy, bmesh, json, math, os, random
import numpy as np
import contourpy
from mathutils import Matrix, Vector as Vec
from mathutils.geometry import tessellate_polygon
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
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


def photo_material(name, tex, metres, rough, vertex_tint=False, normal=0.8, normal_tex=None):
    """Tiled colour and normal texture; one repeat covers `metres`. vertex_tint multiplies the colour attribute 'Farbe'."""
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    nt = mt.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / metres,) * 3
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    col = nt.nodes.new("ShaderNodeTexImage")
    col.image = image(tex + "_Color")
    nrm = nt.nodes.new("ShaderNodeTexImage")
    nrm.image = image((normal_tex or tex) + "_Normal", "Non-Color")
    for t in (col, nrm):
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = normal
    nt.links.new(nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    out = col.outputs["Color"]
    if vertex_tint:
        att = nt.nodes.new("ShaderNodeVertexColor")
        att.layer_name = "Farbe"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(out, mix.inputs[6])
        nt.links.new(att.outputs["Color"], mix.inputs[7])
        out = mix.outputs[2]
    nt.links.new(out, b.inputs["Base Color"])
    return mt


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


def rock_cone(name, cx, cy, z_top, r_top, r_bottom, mat, seed, N=26, levels=7):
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
verts = [(X0 + STEP * j, Y1 - STEP * i, float(DEM[i, j]) - Z0) for i in range(NY) for j in range(NX)]
faces = []
for i in range(NY - 1):
    for j in range(NX - 1):
        a = i * NX + j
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
    meadow = (1 - dry) * C("#647C41") + dry * C("#8C8450")
    rgb = (1 - forest) * meadow + forest * C("#3F582C")
    rgb = (1 - high) * rgb + high * C("#77705A")
    rgb = (1 - rock) * rgb + rock * C("#7F7D74")
    return np.clip(rgb * (1 + 0.10 * nz + 0.05 * fine)[..., None], 0, 1), slope


rgb, slope = cover(DEM, STEP, 3)
att = me.color_attributes.new("Farbe", "BYTE_COLOR", "POINT")
att.data.foreach_set("color", np.dstack([rgb, np.ones_like(slope)]).ravel().astype(np.float32))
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
    cols = [tuple(c) + (1.0,) for c in rgb.reshape(-1, 3)]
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
    att = me.color_attributes.new("Farbe", "BYTE_COLOR", "POINT")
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
OBST = [g.buffer(0.25) for g in ruins.values()] + [prin.minimum_rotated_rectangle.buffer(0.3), Polygon(by_id[ID_SACRISTY]).buffer(0.3),
        three_windows.buffer(0.5), sun_area, USHNU, condor_poly.buffer(-1.5)] + [Polygon(by_id[q]).buffer(0.3) for q in ID_WAYRANA]
OBSTACLES = unary_union(OBST)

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
        wall = arc_wall("MP_02_Sonnentempel", x, y, base, s["length_m"] / 2, 1.0, h, az, primary, foot)
        for k, turn in enumerate((-45.0, 0.0, 45.0)):    # windows NE, E, SE
            boolean_cut(wall, pocket(f"{sid}_Fenster{k+1}_Ausschnitt", x, y, az + turn, base + 1.5, 0.0, front, 0.7, 1.05, depth=4.0))
        R_, vb = s["length_m"] / 2, -(s["width_m"] - s["length_m"] / 2)       # straight vestibule: total depth = width_m
        for sg in (-1, 1):
            sx_, sy_ = local_to_world(x, y, az, sg * (R_ - 0.62), vb / 2)
            tapered_block(f"{sid}_Vorraum_{'S' if sg > 0 else 'N'}", sx_, sy_, base, 1.24, -vb + 0.3, h, az, primary, lean=2.0, foot=0.4)
        bx_, by_ = local_to_world(x, y, az, 0.0, vb + 0.4)
        back = tapered_block(f"{sid}_Vorraum_Westwand", bx_, by_, base, 2 * R_, 0.9, h, az, primary, lean=1.0, foot=0.4)
        for w_, h_, d_ in ((1.6, 2.35, 0.5), (1.1, 2.1, 4.0)):       # double-jamb doorway
            boolean_cut(back, pocket(f"{sid}_Tor_Ausschnitt", *local_to_world(x, y, az, 0.0, vb - 0.05), az, base, 0.0, 0.0, w_, h_, depth=d_))
        # conical thatch roof (Lumbreras, p. 203), carried on over the vestibule as a gable; pitch is an assumption
        re_, rh_ = R_ + 0.5, (R_ + 0.5) * math.tan(math.radians(ROOF_PITCH))
        n_ = 28
        vs = [(re_ * math.cos(math.pi * k / n_), re_ * math.sin(math.pi * k / n_), 0.0) for k in range(n_ + 1)]
        vs += [(0.0, 0.0, rh_), (0.0, vb - 0.4, rh_), (re_, vb - 0.4, 0.0), (-re_, vb - 0.4, 0.0)]
        A_, B_, E_, W_ = n_ + 1, n_ + 2, n_ + 3, n_ + 4
        fs = [(k, k + 1, A_) for k in range(n_)] + [(n_, W_, B_, A_), (0, A_, B_, E_), (E_, B_, W_), tuple(range(n_ + 1)) + (W_, E_)]
        dach = mesh_object(f"{sid}_Dach", vs, fs, MAT["MAT_THATCH_GRASS_ROOF"])
        dach.location = (x, y, base + h - 0.35)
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
def hall3(name, cx, cy, wid, dep, open_az, h, th, mat, roof=True, niches=0, windows=0, pillar=False, lift=0.0):
    """Three walls, open towards open_az; wid across, dep along open_az. Returns floor height."""
    lo, hi = ground_range(cx, cy, wid, dep, open_az)
    base = max(hi - 0.5, (lo + hi) / 2) + 0.05 + lift
    tapered_block(f"{name}_Boden", cx, cy, base - 0.25, wid, dep, 0.27, open_az, MAT["MAT_GRANITE_RUBBLE_MORTAR"], lean=0.0, foot=base - lo + 0.5)
    back = tapered_block(f"{name}_Rueckwand", *local_to_world(cx, cy, open_az, 0, -dep / 2 + th / 2), base, wid, th, h, open_az, mat, lean=1.5)
    for sg in (-1, 1):
        side = tapered_block(f"{name}_Seite{'R' if sg > 0 else 'L'}", *local_to_world(cx, cy, open_az, sg * (wid / 2 - th / 2), th / 2), base, th, dep - th, h, open_az, mat, lean=1.5)
        for k in range(5 if niches else 0):           # five niches on each side wall (Bingham; Lumbreras, p. 216)
            v = -dep / 2 + th + (dep - th) * (k + 0.6) / 5.2
            fx, fy = local_to_world(cx, cy, open_az, sg * (wid / 2 - th), v)
            boolean_cut(side, pocket(f"{name}_Nische", fx, fy, open_az + 90.0, base + 1.35, 0.0, 0.0, 0.5, 0.75, depth=0.7))
    for k in range(niches):
        u = (k - (niches - 1) / 2) * (wid - 2 * th) / niches
        fx, fy = local_to_world(cx, cy, open_az, u, -dep / 2 + th)
        boolean_cut(back, pocket(f"{name}_Nische", fx, fy, open_az, base + 1.9, 0.0, 0.0, 0.5, 0.75, depth=0.7))
    for k in range(windows):
        u = (k - (windows - 1) / 2) * (wid - 2 * th) / windows
        fx, fy = local_to_world(cx, cy, open_az, u, -dep / 2 + th / 2)
        boolean_cut(back, pocket(f"{name}_Fenster", fx, fy, open_az, base + 0.9, 0.0, 0.0, 1.25, 1.6, depth=4.0))
    if pillar:
        tapered_block(f"{name}_Pfeiler", *local_to_world(cx, cy, open_az, 0, dep / 2 - 0.35), base, 0.6, 0.55, h - 0.1, open_az, mat, lean=1.0)
    if roof:
        house_roof(name, cx, cy, base + h, dep, wid, open_az, stone=False)
    return base


# Principal Temple: three walls, open to the Sacred Plaza, 7 + 5 + 5 niches, altar 14 feet long (4.27 m), never roofed (Bingham 1922, p. 322);
# about 12 x 8 m (boletomachupicchu.com), mapped 10.8 x 9.3 m; wall height is an assumption
pp = by_id[ID_PRINCIPAL]
oaz = math.degrees(math.atan2(pp[7][0] - pp[0][0], pp[7][1] - pp[0][1])) % 360        # along the side wall towards the open front
c_ = prin.minimum_rotated_rectangle.centroid
b_ = hall3("MP_08_Haupttempel", c_.x, c_.y, 10.8, 9.0, oaz, 3.8, 1.1, MAT["MAT_GRANITE_ASHLAR_INCA"], roof=False, niches=7)
tapered_block("MP_08_Altar", *local_to_world(c_.x, c_.y, oaz, 0, -2.75), b_, 4.27, 1.2, 1.35, oaz, MAT["GRANIT_HELL"], lean=1.0)
tapered_block("MP_08_Altarstufe", *local_to_world(c_.x, c_.y, oaz, 0, -1.95), b_, 5.2, 0.6, 0.55, oaz, MAT["GRANIT_HELL"], lean=1.0)
# annex behind it (House of the Ornaments / sacristy)
g_ = Polygon(by_id[ID_SACRISTY])
cx, cy, L_, B_, a_ = oriented_rect(g_)
hall3("MP_08_Sakristei", cx, cy, L_, B_, (oaz + 180) % 360, 2.6, 0.75, MAT["MAT_GRANITE_ASHLAR_INCA"], roof=False)
# Temple of the Three Windows: windows in the east wall overlooking the citadel, open to the plaza (Bingham 1922, p. 322); 11 x 4.8 m (data file)
cx, cy, L_, B_, a_ = oriented_rect(three_windows)
px, py = NAMED["Plaza Sagrada"]
if (px - cx) * math.sin(math.radians(a_)) + (py - cy) * math.cos(math.radians(a_)) < 0:
    a_ += 180
hall3("MP_03_Drei_Fenster", cx, cy, L_, B_, a_ % 360, 3.4, 1.0, MAT["MAT_GRANITE_ASHLAR_INCA"], windows=3, pillar=True)

# Sacred Rock: natural slab about 3 m high (Lumbreras, p. 219), 7 m wide (boletomachupicchu.com), on a low pedestal,
# between two gabled wayranas facing a square court (Lumbreras, p. 218-219)
cs = [Polygon(by_id[q]).centroid for q in ID_WAYRANA]
mid = ((cs[0].x + cs[1].x) / 2, (cs[0].y + cs[1].y) / 2)
for q, wid in enumerate(ID_WAYRANA):
    cx, cy, L_, B_, a_ = oriented_rect(Polygon(by_id[wid]))
    if (mid[0] - cx) * math.sin(math.radians(a_)) + (mid[1] - cy) * math.cos(math.radians(a_)) < 0:
        a_ += 180
    hall3(f"MP_09_Wayrana_{q+1}", cx, cy, L_, B_, a_ % 360, 2.6, 0.7, MAT["MAT_GRANITE_RUBBLE_MORTAR"], pillar=True)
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
kz = ground_range(x, y, 5.0, 3.0, haz)[1] + 0.1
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
# ---------------------------------------------------------------- houses on the mapped footprints
# Doors on a long side facing the valley (or the free side). Wall height, roofs, openings and plaster are assumptions.
HOUSES = dict(sorted(ruins.items(), key=lambda kv: -kv[1].area))
house_n = 0
allh = {q: g.minimum_rotated_rectangle for q, g in HOUSES.items()}
h_tree, h_keys = STRtree(list(allh.values())), list(allh)
for wid, g in HOUSES.items():
    cx, cy, L_, B_, a_ = oriented_rect(g)

    def blocked(az_):
        probe = footprint(*local_to_world(cx, cy, az_, 0, B_ / 2 + 0.8), 1.6, 1.4, az_)
        return any(h_keys[h_] != wid and allh[h_keys[h_]].intersects(probe) for h_ in h_tree.query(probe))

    d1, d2 = local_to_world(cx, cy, a_, 0, B_ / 2 + 2), local_to_world(cx, cy, a_, 0, -B_ / 2 - 2)
    haz = a_ if ground(*d1) <= ground(*d2) else a_ + 180
    if blocked(haz) and not blocked(haz + 180):
        haz += 180
    haz %= 360
    lo, hi = ground_range(cx, cy, L_, B_, haz)
    base = max(hi - 1.4, (lo + hi) / 2) + 0.05
    hh = min(2.5 + 0.012 * g.area + 0.25 * ((house_n * 7) % 5) / 5, 3.8)
    hn = f"Haus_{house_n:03d}"
    pat = footprint(*local_to_world(cx, cy, haz, 0, B_ / 2 + 0.75), L_, 1.5, haz)
    if not any(h_keys[h_] != wid and allh[h_keys[h_]].intersects(pat) for h_ in h_tree.query(pat)):      # doorstep terrace
        px, py = local_to_world(cx, cy, haz, 0, B_ / 2 + 0.6)
        pl, ph = ground_range(px, py, L_, 1.4, haz)
        if ph < base + 0.1 and base - pl > 0.25:
            tapered_block(f"{hn}_Podest", px, py, base - 0.25, L_, 1.4, 0.25, haz, MAT["MAT_GRANITE_RUBBLE_MORTAR"], lean=0.0, foot=base - pl + 0.4)
    # traces of red, yellow and ochre paint are attested (Gibaja 2020, p. 329-330); which house is an assumption
    finish = ("PUTZ_OCKER", "MAT_GRANITE_RUBBLE_MORTAR", "PUTZ_ROT", "MAT_GRANITE_RUBBLE_MORTAR", "PUTZ_OCKER", "MAT_GRANITE_RUBBLE_MORTAR")[house_n % 6]
    if base - lo > 0.05:
        tapered_block(f"{hn}_Fundament", cx, cy, base - 0.02, L_ + 0.1, B_ + 0.1, 0.02, haz, MAT["MAT_GRANITE_RUBBLE_MORTAR"], lean=0.0, foot=base - lo + 0.5)
    wall = tapered_block(hn, cx, cy, base, L_, B_, hh, haz, MAT[finish], lean=2.0)
    house_roof(hn, cx, cy, base + hh, B_ - 0.2, L_ - 0.2, haz)
    doors = 3 if L_ > 10.5 else (2 if L_ > 8.6 else 1)
    frames = []
    for q in range(doors):
        u = (q - (doors - 1) / 2) * L_ / doors
        boolean_cut(wall, pocket(f"{hn}_Ausschnitt", cx, cy, haz, base, u, B_ / 2, 0.9, 1.75))
        painted_frame(f"{hn}_{q}", cx, cy, haz, base, u, B_ / 2, 0.9, 1.75)
        frames += [bpy.data.objects[f"{hn}_{q}_{e}"] for e in ("RahmenL", "RahmenR", "Rahmen_Sturz")]
    join(f"{hn}_Rahmen", frames)
    if doors == 1 and L_ > 6:
        for u in (-L_ * 0.3, L_ * 0.3):
            boolean_cut(wall, pocket(f"{hn}_Fenster", cx, cy, haz, base + 1.0, u, B_ / 2, 0.5, 0.7))
    house_n += 1
HOUSE_AREA = unary_union(list(allh.values()))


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
        if not gate and HOUSE_AREA.buffer(-0.3).contains(Point(cx, cy)):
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
qx, qy = NAMED["Caos Granatico"]
KEEP = unary_union([inside.buffer(1.5)] + [p.buffer(1.6) for p in PATHS] + [FOUNTAINS.buffer(1.5)])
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


BUILT = unary_union([KEEP, unary_union(STRIP_POLY).buffer(0.2), condor_poly.buffer(2)])
BUILT = BUILT.buffer(0)
SITE = unary_union([HOUSE_AREA.buffer(14), unary_union(lines_).buffer(7), unary_union(PATHS).buffer(6),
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
scatter("Laub", trees, 1500, (-790, 790, -890, 890), wood, (0.9, 2.1), 0.35)
scatter("LaubNah", trees, 500, (-330, 330, -380, 330), wood, (0.8, 1.6), 0.35)
scatter("Farn", [fern], 250, (-330, 330, -380, 330), wood, (0.8, 1.4), 0.3)
scatter("Strauch", [bush], 450, (-240, 240, -330, 260), lambda x, y, g, st_: st_ < 55 and free_(x, y), (0.6, 1.5), 0.1)
scatter("Gras", [grass], 600, (-150, 190, -290, 190), lambda x, y, g, st_: st_ < 48 and free_(x, y), (0.6, 1.3), 0.05)
n_trees = sum(counts.values())

# ---------------------------------------------------------------- world, sun, cameras
world = bpy.data.worlds.new("Welt")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.45, 0.55, 0.65, 1.0)
bg.inputs["Strength"].default_value = 0.8
scene.world = world

sun_data = bpy.data.lights.new("Sonne", type="SUN")
sun_data.energy = 6.0
sun_data.color = (1.0, 0.95, 0.88)
sun = link(bpy.data.objects.new("Sonne", sun_data))


def set_sun(el_deg, az_deg):
    el, az = math.radians(el_deg), math.radians(az_deg)
    d = Vec((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()


def aim(obj, origin, target):
    obj.rotation_euler = (Vec(target) - Vec(origin)).normalized().to_track_quat("-Z", "Y").to_euler()


cams = {}
for c in J["camera_presets"]:
    loc = (c["location_local"][0], c["location_local"][1], c["location_local"][2] - Z0 + 3.0)
    tgt = (c["target_local"][0], c["target_local"][1], c["target_local"][2] - Z0)
    cd = bpy.data.cameras.new(c["id"])
    cd.lens = c["lens_mm"]
    cd.clip_end = 10000.0
    cam = link(bpy.data.objects.new(c["id"], cd))
    cam.location = loc
    aim(cam, loc, tgt)
    cams[c["id"]] = cam

ov_d = bpy.data.cameras.new("CAM_UEBERSICHT_C")
ov_d.lens = 50
ov_d.clip_end = 10000.0
ov = link(bpy.data.objects.new("CAM_UEBERSICHT_C", ov_d))
ov.location = (-1100.0, 900.0, 1500.0)
aim(ov, ov.location, (0.0, 0.0, 420.0))

det_d = bpy.data.cameras.new("CAM_DETAIL_C")
det_d.lens = 35
det_d.clip_end = 10000.0
det = link(bpy.data.objects.new("CAM_DETAIL_C", det_d))
dz = m1["base"]
det.location = (m1["local_x_m"] - 30.0, m1["local_y_m"] - 35.0, dz + 7.0)
aim(det, det.location, (m1["local_x_m"], m1["local_y_m"], dz + 3.0))

b2 = m2["base"]
det2_d = bpy.data.cameras.new("CAM_DETAIL_SONNENTEMPEL")
det2_d.lens = 35
det2_d.clip_end = 10000.0
det2 = link(bpy.data.objects.new("CAM_DETAIL_SONNENTEMPEL", det2_d))
p2 = local_to_world(m2["local_x_m"], m2["local_y_m"], m2["azimuth_deg"], -9.0, 17.0)    # outside, facing the curve
det2.location = (p2[0], p2[1], max(b2 + 4.0, ground(*p2) + 2.0))
aim(det2, det2.location, (m2["local_x_m"], m2["local_y_m"], b2 + 2.5))

CLOSE = {}
for nm, loc, tgt, lens in (("CAM_WOHNVIERTEL", (62.0, 5.0, 424.0), (15.0, 45.0, 412.0), 32),
                           ("CAM_HEILIGER_PLATZ", (-37.5, -80.0, 433.0), (-40.5, -54.0, 422.5), 28),
                           ("CAM_KLASSISCH", (22.0, -262.0, 482.0), (-45.0, 120.0, 408.0), 30)):
    cd = bpy.data.cameras.new(nm)
    cd.lens, cd.clip_end = lens, 20000.0
    CLOSE[nm] = link(bpy.data.objects.new(nm, cd))
    CLOSE[nm].location = loc
    aim(CLOSE[nm], loc, tgt)

# ---------------------------------------------------------------- renders
os.makedirs(RENDER, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = int(os.environ.get("SAMPLES", 32))
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 960, 540
PRESETS = [
    ("CAM_UEBERSICHT_C", 56.0, 315.0, "stufe_e_uebersicht_nachmittag.png"),
    ("CAM_DETAIL_C", 45.0, 300.0, "stufe_e_detail_intihuatana.png"),
    ("CAM_DETAIL_SONNENTEMPEL", 35.0, 60.0, "stufe_e_sonnentempel.png"),
    ("CAM_HEILIGER_PLATZ", 45.0, 60.0, "stufe_e_heiliger_platz.png"),
    ("CAM_WOHNVIERTEL", 38.0, 60.0, "stufe_e_wohnviertel.png"),
    ("CAM_KLASSISCH", 35.0, 60.0, "stufe_e_klassischer_blick.png"),
]
ALL_CAMS = {**cams, "CAM_UEBERSICHT_C": ov, "CAM_DETAIL_C": det, "CAM_DETAIL_SONNENTEMPEL": det2, **CLOSE}
if os.environ.get("RENDER", "1") == "1":
    for cam_name, el, az, fn in PRESETS:
        scene.camera = ALL_CAMS[cam_name]
        set_sun(el, az)
        scene.render.filepath = os.path.join(RENDER, fn)
        bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- face orientation and culling
# Boolean cuts and mixed winding can leave faces pointing inwards; the browser then culls them.
# Recompute outward normals for every object except the open terrain grid, and show both sides in the viewer.
for ob in bpy.data.objects:
    if ob.type == "MESH" and ob.name[:4] not in ("Gela", "Umla", "Baum") and "Terrassen" not in ob.name:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data)
        bm.free()
for mt in bpy.data.materials:
    mt.use_backface_culling = mt.name == "LAUB"

# ---------------------------------------------------------------- save and export
os.makedirs(MODELL, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MODELL, "machu_picchu_stufe_e.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(MODELL, "machu_picchu_stufe_e.glb"),
                          export_format="GLB", export_cameras=False, export_image_format="AUTO",
                          export_vertex_color="MATERIAL")
# ---------------------------------------------------------------- check: nothing floats
bad = []
bpy.context.view_layer.update()
for ob in bpy.data.objects:
    if ob.type != "MESH" or ob.name[:4] in ("Gela", "Umla") or any(w in ob.name for w in ("Dach", "Giebel", "Rahmen", "Monolith", "Becken", "Trittstein", "Altar", "altar", "MP_02_Sonnentempel", "Seite", "Rueckwand", "Pfeiler", "Heiliger_Felsen", "Mauer", "Portale", "Stadttor", "Terrassen", "Weg_", "Rinne", "Kopf", "Schnabel", "Kragen", "Vorraum", "Stein")):
        continue
    if "Heiliger_Platz" in ob.name or "Intihuatana" in ob.name:
        if ob.name[-2:] in ("_2", "_3"):
            continue                                # upper tiers stand on the first one
    if ob.name.startswith("Haus_") and not ob.name.endswith(("Podest", "Fundament")):
        continue                                    # stands on its platform
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    if ob.name[:4] in ("Baum", "Fels") or "Treppe" in ob.name or "treppe" in ob.name or "Fels" in ob.name or "Kondor" in ob.name or "ROAD" in ob.name or "Gasse" in ob.name or "inne" in ob.name:
        worst = min(p.z - ground(p.x, p.y) for p in pts)             # free shapes and stepped paths: lowest point
    else:
        zmin = min(p.z for p in pts)                                  # walls: every point of the bottom edge
        worst = max(p.z - ground(p.x, p.y) for p in pts if p.z < zmin + 0.01)
    if worst > 0.05:
        bad.append((ob.name, round(worst, 2)))
print("schwebend:", len(bad), bad[:12])
print("Terrassenmauern:", terr_n, "Flaeche", round(sum(p.area for p in STRIP_POLY)), "m2; Mauern", n_walls, "Wege", n_path)
print("fertig: Stufe E,", house_n, "Haeuser,", n_rocks, "Felsbloecke,", n_trees, "Pflanzen", counts, n_step, "Trittstein-Treppen")
