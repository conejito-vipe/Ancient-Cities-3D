"""Machu Picchu, stage D. Stage C plus: sculpted rock, curved wall MP_02, painted door frames,
real boolean openings (pockets cut into the walls), a brighter overview, and a detail view of MP_02.

Input:  ../daten/machu_picchu_alles_komplett_v5.json, ../daten/machu_picchu_dem_cop30_10m.asc, ../daten/texturen/
Output: ../modell/machu_picchu_stufe_d.blend, ../modell/machu_picchu_stufe_d.glb, ../renderings/stufe_d_*.png
Run:    python3 -I build_stufe_d.py     (needs bpy; SAMPLES=n sets render samples; RENDER=0 skips renders)

Conventions as in stage A: metres, +X east, +Y north, Z = elevation - 2020 m; azimuth = compass degrees.
"""
import bpy, bmesh, json, math, os, random
import numpy as np
from mathutils import Matrix, Vector as Vec

HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.abspath(os.path.join(HERE, ".."))
DATA = os.path.join(MP, "daten")
TEX = os.path.join(DATA, "texturen")
MODELL = os.path.join(MP, "modell")
RENDER = os.path.join(MP, "renderings")
Z0 = 2020.0
STEP, X0, Y1 = 10.0, -800.0, 900.0
LEAN = 4.0
TERRACE_STEPS = 12

J = json.load(open(os.path.join(DATA, "machu_picchu_alles_komplett_v5.json")))["ephesus_3d_master"]
DEM = np.loadtxt(os.path.join(DATA, "machu_picchu_dem_cop30_10m.asc"), skiprows=6)
NY, NX = DEM.shape
S = {s["id"]: s for s in J["structures"]}


def ground(x, y):
    j = min(max(int(round((x - X0) / STEP)), 0), NX - 1)
    i = min(max(int(round((Y1 - y) / STEP)), 0), NY - 1)
    return float(DEM[i, j]) - Z0


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ---------------------------------------------------------------- materials
def image(folder, name, colorspace="sRGB"):
    img = bpy.data.images.load(os.path.join(TEX, folder, f"{folder}_1K-JPG_{name}.jpg"), check_existing=True)
    img.colorspace_settings.name = colorspace
    if img.size[0] > 512:            # 512 px is enough for the viewer and keeps the glb small
        img.scale(512, 512)
    return img


def object_mapping(nt, scale):
    """Object coordinates in metres, scaled so one texture repeat covers 1/scale metres."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def photo_material(name, folder, scale, brighten=1.0):
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    nt = mt.node_tree
    b = nt.nodes["Principled BSDF"]
    vec = object_mapping(nt, scale)
    col = nt.nodes.new("ShaderNodeTexImage")
    col.image = image(folder, "Color")
    nrm_t = nt.nodes.new("ShaderNodeTexImage")
    nrm_t.image = image(folder, "NormalGL", "Non-Color")
    rough_t = nt.nodes.new("ShaderNodeTexImage")
    rough_t.image = image(folder, "Roughness", "Non-Color")
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 0.6
    for t in (col, nrm_t, rough_t):
        nt.links.new(vec, t.inputs["Vector"])
    colour_out = col.outputs["Color"]
    if brighten != 1.0:          # gamma below 1 lifts dark photo colours (Rock035 is very dark)
        g = nt.nodes.new("ShaderNodeGamma")
        g.inputs["Gamma"].default_value = brighten
        nt.links.new(colour_out, g.inputs["Color"])
        colour_out = g.outputs["Color"]
    nt.links.new(colour_out, b.inputs["Base Color"])
    nt.links.new(nrm_t.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(rough_t.outputs["Color"], b.inputs["Roughness"])
    return mt


def procedural_material(name, rgb, rough, metallic=0.0):
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    b = mt.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    return mt


def pigment_plaster_material(name):
    """Plaster (Plaster001 normal and roughness) with horizontal pigment bands from MP_WALL_01."""
    mt = photo_material(name, "Plaster001", 0.5)
    nt = mt.node_tree
    b = nt.nodes["Principled BSDF"]
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 1.6
    wave.inputs["Distortion"].default_value = 2.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    pig = [("#8B3A2B", 0.0), ("#C28E36", 0.33), ("#E6E0D2", 0.66), ("#252422", 1.0)]
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = pig[0][1], srgb_hex(pig[0][0])
    els[1].position, els[1].color = pig[1][1], srgb_hex(pig[1][0])
    for hexc, pos in pig[2:]:
        e = els.new(pos)
        e.color = srgb_hex(hexc)
    ramp.color_ramp.elements[len(els) - 1].position = 1.0
    obj_vec = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(obj_vec.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    # pigment colour replaces the photo colour on the upper part of the wall only: keep it simple and visible
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return mt


def srgb_hex(h):
    h = h.lstrip("#")
    r, g, bl = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(bl), 1.0)


MAT = {
    "MAT_GRANITE_ASHLAR_INCA": photo_material("MAT_GRANITE_ASHLAR_INCA", "Granite002A", 0.25),
    "MAT_GRANITE_RUBBLE_MORTAR": photo_material("MAT_GRANITE_RUBBLE_MORTAR", "Rock035", 0.3),
    "MAT_GRANITE_BEDROCK_MP": photo_material("MAT_GRANITE_BEDROCK_MP", "Rock035", 0.06, brighten=0.6),
    "MAT_ANDEAN_TERRACE_GRASS": photo_material("MAT_ANDEAN_TERRACE_GRASS", "Grass005", 0.4),
    "MAT_THATCH_GRASS_ROOF": procedural_material("MAT_THATCH_GRASS_ROOF", (0.659, 0.545, 0.322), 0.88),
    "MAT_WALL_01": pigment_plaster_material("MAT_WALL_01"),
    "OEFFNUNG": procedural_material("OEFFNUNG", (0.05, 0.045, 0.04), 0.9),
    "WASSER": procedural_material("WASSER", (0.22, 0.32, 0.36), 0.05),
    "MAT_PIGMENT_OCHRE": procedural_material("MAT_PIGMENT_OCHRE", srgb_hex("#8B3A2B")[:3], 0.8),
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


def tapered_block(name, cx, cy, base_z, sx, sy, h, az, mat, lean=LEAN, top_scale=1.0):
    """Prism with base sx x sy at base_z, walls leaning inwards by `lean` degrees; top_scale narrows the top."""
    hx, hy = sx / 2, sy / 2
    inset = h * math.tan(math.radians(lean))
    tx = max(hx * top_scale - inset, 0.05)
    ty = max(hy - inset, 0.05)
    verts = [(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0),
             (-tx, -ty, h), (tx, -ty, h), (tx, ty, h), (-tx, ty, h)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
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
    rh = sx / 2 * math.tan(math.radians(40))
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


def box(name, cx, cy, cz, sx, sy, sz, az, mat):
    """Plain box (meters, no scale): sx across, sy along azimuth, sz high; centre at (cx, cy, cz)."""
    return tapered_block(name, cx, cy, cz - sz / 2, sx, sy, sz, az, mat, lean=0.0)


def along(cx, cy, az, t):
    return cx + t * math.sin(math.radians(az)), cy + t * math.cos(math.radians(az))


def local_to_world(cx, cy, az, u, v):
    """u across (right of azimuth), v along azimuth, relative to (cx, cy)."""
    a = math.radians(az)
    return cx + u * math.cos(a) + v * math.sin(a), cy - u * math.sin(a) + v * math.cos(a)


def pocket(name, cx, cy, az, base_z, u, v, width, height):
    """Cutter for a trapezoidal opening, centred on the wall face at local (u, v), 1 m deep (cuts 0.5 m)."""
    return tapered_block(name, *local_to_world(cx, cy, az, u, v), base_z - 0.1, width, 1.0, height + 0.1,
                         az, MAT["OEFFNUNG"], lean=8.0, top_scale=0.72)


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
        x, y = local_to_world(cx, cy, az, uu, v + 0.03)
        box(f"{prefix}_Rahmen{side}", x, y, base_z + h_fr / 2, 0.12, 0.06, h_fr, az, MAT["MAT_PIGMENT_OCHRE"])
    x, y = local_to_world(cx, cy, az, u, v + 0.03)
    box(f"{prefix}_Rahmen_Sturz", x, y, base_z + height + 0.06, width + 0.24, 0.06, 0.12, az, MAT["MAT_PIGMENT_OCHRE"])


def lintel(prefix, cx, cy, az, base_z, u, v, width, height, mat):
    x, y = local_to_world(cx, cy, az, u, v + 0.05)
    box(f"{prefix}_Sturz_Stein", x, y, base_z + height + 0.2, width + 0.5, 0.12, 0.35, az, mat)


def arc_wall(name, cx, cy, base_z, R, thick, h, az, mat, N=24):
    """Half-ring wall (curved tower wall): outer radius R, thickness thick, bulging toward +Y (azimuth)."""
    bm = bmesh.new()
    ro, ri = R, R - thick

    def pt(r, t, z):
        return bm.verts.new((r * math.cos(t), r * math.sin(t), z))

    ob = [pt(ro, math.pi * k / N, 0.0) for k in range(N + 1)]
    ot = [pt(ro, math.pi * k / N, h) for k in range(N + 1)]
    ib = [pt(ri, math.pi * k / N, 0.0) for k in range(N + 1)]
    it = [pt(ri, math.pi * k / N, h) for k in range(N + 1)]
    for k in range(N):
        bm.faces.new((ob[k], ob[k + 1], ot[k + 1], ot[k]))
        bm.faces.new((ib[k], it[k], it[k + 1], ib[k + 1]))
        bm.faces.new((ot[k], ot[k + 1], it[k + 1], it[k]))
    bm.faces.new((ob[0], ot[0], it[0], ib[0]))
    bm.faces.new((ob[N], ib[N], it[N], ot[N]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    planar_uv(me)
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.location = (cx, cy, base_z)
    o.rotation_euler = (0.0, 0.0, math.radians(-az))
    return o


def rock_mound(name, cx, cy, base_z, sx, sy, sh, seed):
    """Natural granite outcrop with irregular surface, used under the sacred sites."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    rnd = random.Random(seed)
    for v in bm.verts:
        v.co *= 1.0 + rnd.uniform(-0.18, 0.18)
        if v.co.z < 0:
            v.co.z *= 0.2
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    planar_uv(me)
    me.materials.append(MAT["MAT_GRANITE_BEDROCK_MP"])
    o = link(bpy.data.objects.new(name, me))
    o.scale = (sx, sy, sh)
    o.location = (cx, cy, base_z)
    return o


# ---------------------------------------------------------------- terrain
verts = [(X0 + STEP * j, Y1 - STEP * i, float(DEM[i, j]) - Z0) for i in range(NY) for j in range(NX)]
faces = []
for i in range(NY - 1):
    for j in range(NX - 1):
        a = i * NX + j
        faces.append((a, a + NX, a + NX + 1, a + 1))   # winding so normals point up (rows run north to south)
me = bpy.data.meshes.new("Gelaende")
me.from_pydata(verts, [], faces)
me.update()
uv_xy(me)
for p in me.polygons:
    p.use_smooth = True
me.materials.append(MAT["MAT_GRANITE_BEDROCK_MP"])
link(bpy.data.objects.new("Gelaende", me))

# ---------------------------------------------------------------- structures
for s in J["structures"]:
    sid = s["id"]
    if sid in ("MP_04", "MP_05"):  # terraces (MP_04) and houses (MP_05) are built separately below
        continue
    x, y, h = s["local_x_m"], s["local_y_m"], s["height_m"]
    az = s["azimuth_deg"]
    base = ground(x, y)
    primary = MAT[s["material_primary"]]
    nm = f"{sid}_{s['name'][:24].replace(' ', '_')}"
    if sid == "MP_02":          # curved tower wall: half ring, radius = length / 2
        wall = arc_wall(nm, x, y, base, s["length_m"] / 2, 1.2, h, az, primary)
    else:
        wall = tapered_block(nm, x, y, base, s["width_m"], s["length_m"], h, az, primary)
    if s["material_accent"] == "MAT_THATCH_GRASS_ROOF":
        gable_roof(f"{sid}_Dach", x, y, base + h, s["width_m"], s["length_m"], az, MAT["MAT_THATCH_GRASS_ROOF"])

    front = s["length_m"] / 2 if sid != "MP_02" else s["length_m"] / 2   # MP_02: outer radius
    if sid == "MP_03":          # three trapezoidal windows, cut through the front wall
        for k, u in enumerate((-2.6, 0.0, 2.6)):
            boolean_cut(wall, pocket(f"{sid}_Fenster{k+1}_Ausschnitt", x, y, az, base, u, front, 1.1, 1.8))
            painted_frame(f"{sid}_Fenster{k+1}", x, y, az, base, u, front, 1.1, 1.8)
    elif sid == "MP_02":       # one door on the curve
        boolean_cut(wall, pocket(f"{sid}_Tuer_Ausschnitt", x, y, az, base, 0.0, front, 1.0, 1.9))
        painted_frame(f"{sid}_Tuer", x, y, az, base, 0.0, front, 1.0, 1.9)
    elif sid in ("MP_01", "MP_07"):    # two doors
        for k, u in enumerate((-s["width_m"] / 4, s["width_m"] / 4)):
            boolean_cut(wall, pocket(f"{sid}_Tuer{k+1}_Ausschnitt", x, y, az, base, u, front, 1.0, 1.9))
            painted_frame(f"{sid}_Tuer{k+1}", x, y, az, base, u, front, 1.0, 1.9)

# Intihuatana monolith on top of MP_01
m1 = S["MP_01"]
b1 = ground(m1["local_x_m"], m1["local_y_m"])
tapered_block("MP_01_Intihuatana_Monolith", m1["local_x_m"], m1["local_y_m"], b1 + m1["height_m"],
              1.2, 1.2, 2.4, 0.0, MAT["MAT_GRANITE_ASHLAR_INCA"], lean=2.0, top_scale=0.8)
rock_mound("MP_01_Felsbasis", m1["local_x_m"], m1["local_y_m"], b1 - 2.5, 14.0, 11.0, 3.0, 11)
m7 = S["MP_07"]
rock_mound("MP_07_Kondorfels", m7["local_x_m"], m7["local_y_m"], ground(m7["local_x_m"], m7["local_y_m"]) - 2.0,
           16.0, 10.0, 4.0, 12)

# ---------------------------------------------------------------- kancha houses (MP_05): pigment plaster, one door each
k = S["MP_05"]
house_n = 0
for iu in range(-5, 6):
    for iv in range(-4, 5):
        if (iu + iv) % 3 == 0:
            continue
        u, v = iu * 13.0, iv * 10.0
        x, y = local_to_world(k["local_x_m"], k["local_y_m"], k["azimuth_deg"], u, v)
        base = ground(x, y)
        wall = tapered_block(f"Haus_{house_n:02d}", x, y, base, 6.0, 9.0, 2.8, k["azimuth_deg"], MAT["MAT_WALL_01"])
        gable_roof(f"Haus_{house_n:02d}_Dach", x, y, base + 2.8, 6.0, 9.0, k["azimuth_deg"], MAT["MAT_THATCH_GRASS_ROOF"])
        boolean_cut(wall, pocket(f"Haus_{house_n:02d}_Ausschnitt", x, y, k["azimuth_deg"], base, 0.0, 4.5, 0.9, 1.7))
        painted_frame(f"Haus_{house_n:02d}", x, y, k["azimuth_deg"], base, 0.0, 4.5, 0.9, 1.7)
        house_n += 1

# ---------------------------------------------------------------- terraces with grass tops (MP_04)
t = S["MP_04"]
row = t["length_m"] / TERRACE_STEPS
for kk in range(TERRACE_STEPS):
    off = -t["length_m"] / 2 + row * (kk + 0.5)
    cx, cy = along(t["local_x_m"], t["local_y_m"], t["azimuth_deg"], off)
    thick = t["height_m"] / TERRACE_STEPS
    top = ground(cx, cy) + (kk + 1) * thick
    tapered_block(f"MP_04_Terrasse_{kk+1:02d}", cx, cy, top - thick, t["width_m"], row, thick,
                  t["azimuth_deg"], MAT["MAT_GRANITE_RUBBLE_MORTAR"])
    box(f"MP_04_Grasdecke_{kk+1:02d}", cx, cy, top + 0.03, t["width_m"] * 0.98, row * 0.98, 0.06,
        t["azimuth_deg"], MAT["MAT_ANDEAN_TERRACE_GRASS"])

# ---------------------------------------------------------------- fountain cascade (MP_06): 16 basins and a water channel
f = S["MP_06"]
for kk in range(16):
    off = -f["length_m"] / 2 + f["length_m"] / 15 * kk
    cx, cy = along(f["local_x_m"], f["local_y_m"], f["azimuth_deg"], off)
    box(f"MP_06_Brunnen_{kk+1:02d}", cx, cy, ground(cx, cy) + 0.6, 2.0, 2.0, 1.2, f["azimuth_deg"],
        MAT["MAT_GRANITE_ASHLAR_INCA"])
cx, cy = f["local_x_m"], f["local_y_m"]
box("MP_06_Wasserrinne", cx, cy, ground(cx, cy) + 1.25, 0.4, f["length_m"], 0.1, f["azimuth_deg"], MAT["WASSER"])

# ---------------------------------------------------------------- roads; treads on the terrace stair road
for r in J["road_axes"]:
    wp = r["waypoints_local"]
    for kk in range(len(wp) - 1):
        p, q = wp[kk], wp[kk + 1]
        dx, dy = q["x"] - p["x"], q["y"] - p["y"]
        length = math.hypot(dx, dy)
        az = math.degrees(math.atan2(dx, dy)) % 360
        cx, cy = (p["x"] + q["x"]) / 2, (p["y"] + q["y"]) / 2
        cz = (p["z"] + q["z"]) / 2 - Z0
        if r["id"] == "ROAD_INCA_TERRACE_STAIRS_MP":
            n = max(int(length / 0.35), 1)
            for s_i in range(n):
                tt = (s_i + 0.5) / n
                sx_, sy_ = p["x"] + dx * tt, p["y"] + dy * tt
                sz_ = (p["z"] + (q["z"] - p["z"]) * tt) - Z0
                box(f"{r['id']}_Stufe_{s_i:03d}", sx_, sy_, sz_ + 0.09, r["width_m"], length / n, 0.18, az,
                    MAT[r["material"]])
        else:
            box(f"{r['id']}_{kk+1:02d}", cx, cy, cz + 0.12, r["width_m"], length, 0.25, az, MAT[r["material"]])

# ---------------------------------------------------------------- boulders (shared mesh)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
for vtx in bm.verts:
    vtx.co *= 1.0 + random.Random(int(vtx.co.x * 1000) ^ int(vtx.co.y * 1000)).uniform(-0.25, 0.25)
rock_me = bpy.data.meshes.new("Felsblock")
bm.to_mesh(rock_me)
bm.free()
planar_uv(rock_me)
rock_me.materials.append(MAT["MAT_GRANITE_RUBBLE_MORTAR"])
rnd = random.Random(7)
n_rocks = 0
while n_rocks < 40:
    x, y = rnd.uniform(-800, 800), rnd.uniform(-900, 900)
    g = ground(x, y)
    if abs(x) < 200 and abs(y) < 200:
        continue
    if not (300 < g < 800):
        continue
    o = link(bpy.data.objects.new(f"Felsblock_{n_rocks:02d}", rock_me))
    sc = rnd.uniform(0.6, 2.2)
    o.scale = (sc, sc * rnd.uniform(0.7, 1.0), sc * 0.7)
    o.location = (x, y, g + 0.2 * sc)
    o.rotation_euler = (0.0, 0.0, rnd.uniform(0, 2 * math.pi))
    n_rocks += 1

# ---------------------------------------------------------------- trees (shared mesh: trunk and crown)
tree_bm = bmesh.new()
bmesh.ops.create_cone(tree_bm, cap_ends=True, segments=6, radius1=0.25, radius2=0.15, depth=3.0,
                      matrix=Matrix.Translation((0, 0, 1.5)))
bmesh.ops.create_icosphere(tree_bm, subdivisions=2, radius=1.6, matrix=Matrix.Translation((0, 0, 4.2)))
for fc in tree_bm.faces:
    fc.material_index = 0 if fc.calc_center_median().z < 3.0 else 1
tree_me = bpy.data.meshes.new("Baum")
tree_bm.to_mesh(tree_me)
tree_bm.free()
planar_uv(tree_me)
tree_me.materials.append(MAT["MAT_THATCH_GRASS_ROOF"])
tree_me.materials.append(MAT["MAT_ANDEAN_TERRACE_GRASS"])
rnd = random.Random(42)
n_trees = 0
while n_trees < 260:
    x, y = rnd.uniform(-800, 800), rnd.uniform(-900, 900)
    g = ground(x, y)
    if abs(x) < 200 and abs(y) < 200:
        continue
    if not (150 < g < 800):
        continue
    o = link(bpy.data.objects.new(f"Baum_{n_trees:03d}", tree_me))
    o.location = (x, y, g)
    o.rotation_euler = (0.0, 0.0, rnd.uniform(0, 2 * math.pi))
    sc = rnd.uniform(0.8, 1.3)
    o.scale = (sc, sc, sc)
    n_trees += 1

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
dz = ground(m1["local_x_m"], m1["local_y_m"])
det.location = (m1["local_x_m"] - 30.0, m1["local_y_m"] - 35.0, dz + 7.0)
aim(det, det.location, (m1["local_x_m"], m1["local_y_m"], dz + 3.0))

m2 = S["MP_02"]
b2 = ground(m2["local_x_m"], m2["local_y_m"])
det2_d = bpy.data.cameras.new("CAM_DETAIL_SONNENTEMPEL")
det2_d.lens = 35
det2_d.clip_end = 10000.0
det2 = link(bpy.data.objects.new("CAM_DETAIL_SONNENTEMPEL", det2_d))
p2 = local_to_world(m2["local_x_m"], m2["local_y_m"], m2["azimuth_deg"], 10.0, -7.0)
det2.location = (p2[0], p2[1], b2 + 5.0)
aim(det2, det2.location, (m2["local_x_m"], m2["local_y_m"], b2 + 2.5))

# ---------------------------------------------------------------- renders
os.makedirs(RENDER, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = int(os.environ.get("SAMPLES", 32))
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 960, 540
PRESETS = [
    ("CAM_MP_01_CLASSIC_RIDGE_VIEW", 22.0, 75.0, "stufe_d_kamera01_morgen.png"),
    ("CAM_MP_02_INTIHUATANA_PLAZA", 56.0, 315.0, "stufe_d_kamera02_nachmittag.png"),
    ("CAM_UEBERSICHT_C", 56.0, 315.0, "stufe_d_uebersicht_nachmittag.png"),
    ("CAM_DETAIL_C", 45.0, 300.0, "stufe_d_detail_intihuatana.png"),
    ("CAM_DETAIL_SONNENTEMPEL", 40.0, 300.0, "stufe_d_sonnentempel.png"),
]
ALL_CAMS = {**cams, "CAM_UEBERSICHT_C": ov, "CAM_DETAIL_C": det, "CAM_DETAIL_SONNENTEMPEL": det2}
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
    if ob.type == "MESH" and ob.name != "Gelaende":
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data)
        bm.free()
for mt in bpy.data.materials:
    mt.use_backface_culling = False

# ---------------------------------------------------------------- save and export
os.makedirs(MODELL, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MODELL, "machu_picchu_stufe_d.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(MODELL, "machu_picchu_stufe_d.glb"),
                          export_format="GLB", export_cameras=False, export_image_format="JPEG")
print("fertig: Stufe D,", house_n, "Haeuser,", n_rocks, "Felsbloecke,", n_trees, "Baeume")
