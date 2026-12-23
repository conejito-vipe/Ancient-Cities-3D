"""Karthago, Stufe A (Kulisse): Gelände, Küste, 6 Hauptbauten als Volumen, Straßenachsen,
Stadtmauer, Basis-PBR, Sonne und Kameras aus der Quelldatei.
Aufruf (Blender 5.x / bpy):
    python3 -I skripte/build_stufe_a.py build modell
    python3 -I skripte/build_stufe_a.py render renderings/stufe_a
Vereinfachungen und Platzhalter siehe daten/README.md."""
import bpy, bmesh, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karthago_boden as BD
from mathutils import Matrix, Vector

MODE, OUT = sys.argv[-2], sys.argv[-1]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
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


def hz(x, y):
    """Geländehöhe per Bilinear-Interpolation am Punkt (lokal, m)."""
    fj = min(max((x - X0) / STEP, 0), N - 1.001)
    fi = min(max((Y1 - y) / STEP, 0), N - 1.001)
    i, j = int(fi), int(fj); a, b = fi - i, fj - j
    return float((DEM[i, j] * (1 - a) * (1 - b) + DEM[i + 1, j] * a * (1 - b)
                  + DEM[i, j + 1] * (1 - a) * b + DEM[i + 1, j + 1] * a * b))


# ------------------------------------------------------------------ Szene & Material
bpy.ops.wm.read_factory_settings(use_empty=True)
coll = bpy.context.scene.collection
C_K = bpy.data.collections.new("Karthago_StufeA"); coll.children.link(C_K)


def mat(mid):
    if mid in bpy.data.materials: return bpy.data.materials[mid]
    m = MATS[mid]; md = bpy.data.materials.new(mid); md.use_nodes = True
    bsdf = md.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*m["base_color_rgb"], 1.0)
    bsdf.inputs["Roughness"].default_value = m["roughness"]
    bsdf.inputs["Metallic"].default_value = m["metallic"]
    if "ior" in m:
        try: bsdf.inputs["IOR"].default_value = m["ior"]
        except Exception: pass
    return md


def add(name, me, material):
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me); C_K.objects.link(ob); return ob


def box(name, cx, cy, z0, dx, dy, dz, az_deg, material):
    """Quader: dx = Breite (lokal X), dy = Länge (lokal Y), Drehung um Z, Fuß bei z0."""
    bm = bmesh.new()
    M = Matrix.Translation((cx, cy, z0 + dz / 2)) @ Matrix.Rotation(math.radians(az_deg), 4, "Z") \
        @ Matrix.Diagonal((dx, dy, dz, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M)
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

def segment(name, p, q, width, thick, material):
    """Straßensegment zwischen zwei Punkten (x, y, z)."""
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    cx, cy = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    z = (p[2] + q[2]) / 2
    # Länge liegt auf lokal Y; Drehung so, dass sie der Richtung p->q folgt
    return box(name, cx, cy, z - thick * 0.5, width, L, thick, ang - 90, material)


# ------------------------------------------------------------------ Hauptbauten (Volumen)
def struct_box(sid, mid, extra=""):
    s = S[sid]
    cx, cy = s["local_x_m"], s["local_y_m"]
    z0 = hz(cx, cy)
    ob = box(f"{sid}_{s['name'][:24]}", cx, cy, z0, s["width_m"], s["length_m"], s["height_m"],
             s["azimuth_deg"], mat(mid))
    print(f"{sid}: Fuß {z0:.1f} m, Quelle Höhe {s['elevation_m']} m, Volumen {s['width_m']}x{s['length_m']}x{s['height_m']}{extra}")
    return ob


struct_box("CAR_01", "MAT_SANDSTONE_CARTHAGE")                     # Byrsa-Zitadelle
struct_box("CAR_03", "MAT_MARBLE_CARTHAGE")                        # Antoninus-Pius-Thermen
struct_box("CAR_04", "MAT_SANDSTONE_CARTHAGE")                     # Theater (Volumen, ohne Cavea)
struct_box("CAR_05", "MAT_SANDSTONE_CARTHAGE")                     # Tophet / Viertel

# CAR_02 Häfen: Cothon-Becken (im Gelände), Ringkai und Zentralinsel als Zylinder
s = S["CAR_02"]; cx, cy = s["local_x_m"], s["local_y_m"]
ring("CAR_02_Ringkai", cx, cy, R_COTHON, R_COTHON + 12, Z_BECKEN, 3.0 - Z_BECKEN, mat("MAT_SANDSTONE_CARTHAGE"))
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=R_INSEL, radius2=R_INSEL, depth=4.0 - Z_BECKEN,
                      matrix=Matrix.Translation((cx, cy, (4.0 + Z_BECKEN) / 2)))
me = bpy.data.meshes.new("CAR_02_Insel"); bm.to_mesh(me); bm.free()
add("CAR_02_Insel", me, mat("MAT_SANDSTONE_CARTHAGE"))
print("CAR_02: Becken (r = 160 m, Tiefe 3,7 m), Ringkai, Insel")

# CAR_06 Stadtmauer: Rechteck um den Ursprung, Außenmaße 850 (X) x 1100 (Y), 4 m dick, 12 m hoch
s = S["CAR_06"]; W, L, T, HW = s["width_m"], s["length_m"], 4.0, s["height_m"]
# Gelände unter den Bauten auf deren Unterkante einebnen, danach folgen Mauer und Straßen dem Gelände
print("Bodenanpassung:", BD.ground_pads(list(C_K.objects), DEM, X0, Y1, STEP, hz, skip=("CAR_02", "Meer", "Gelaende")))
for (px, py), (qx, qy), nm in [((-W / 2, L / 2), (W / 2, L / 2), "N"), ((-W / 2, -L / 2), (W / 2, -L / 2), "S"),
                                ((W / 2, -L / 2), (W / 2, L / 2), "O"), ((-W / 2, -L / 2), (-W / 2, L / 2), "W")]:
    BD.strip(f"CAR_06_Mauer_{nm}", (px, py), (qx, qy), T, HW, 1.5, mat("MAT_SANDSTONE_CARTHAGE"), hz, add)
print("CAR_06: Stadtmauer als Rechteck, Verlauf angenommen, folgt dem Gelände")

# ------------------------------------------------------------------ Straßen
for rid in J["road_axes"]:
    pts = [(w["x"], w["y"]) for w in rid["waypoints_local"]]
    for k in range(len(pts) - 1):
        BD.strip(f"{rid['id']}_{k}", pts[k], pts[k + 1], rid["width_m"], 0.3, 0.6, mat("MAT_LIMESTONE_PAVING_CARTHAGE"), hz, add)
print("Straßen: 2 Achsen, folgen dem Gelände; Raster (Cardo/Decumanus) nicht in Quelldaten, nicht gebaut")

# ------------------------------------------------------------------ Gelände
verts, faces = [], []
for i in range(N):
    for j in range(N):
        verts.append((X0 + STEP * j, Y1 - STEP * i, float(DEM[i, j])))
for i in range(N - 1):
    for j in range(N - 1):
        k = i * N + j
        faces.append((k, k + 1, k + N + 1, k + N))
me = bpy.data.meshes.new("Gelaende"); me.from_pydata(verts, [], faces); me.update()
for p in me.polygons: p.use_smooth = True
add("Gelaende", me, mat("MAT_SANDSTONE_CARTHAGE"))

# Meer: Ebene knapp unter 0 m, damit sie nicht mit dem Gelände flackert
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=N * STEP / 2)
me = bpy.data.meshes.new("Meer"); bm.to_mesh(me); bm.free()
for v in me.vertices: v.co.z = -0.2
add("Meer", me, mat("MAT_MEDITERRANEAN_SEA_CARTHAGE"))

# ------------------------------------------------------------------ Licht & Kameras
L_NOON = next(l for l in J["lighting_presets"] if l["id"] == "LIGHT_CAR_MEDITERRANEAN_NOON")
sun_d = bpy.data.lights.new("Sonne", "SUN")
sun_d.energy = L_NOON["sun_intensity_blender"]; sun_d.color = (1.0, 0.95, 0.9)
sun = bpy.data.objects.new("Sonne", sun_d); C_K.objects.link(sun)
el, az = math.radians(L_NOON["sun_elevation_deg"]), math.radians(L_NOON["sun_azimuth_deg"])
d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()

# Himmel (Welt) – ohne Welt wäre der Hintergrund schwarz
wd = bpy.data.worlds.new("Himmel"); wd.use_nodes = True
bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.72, 0.85, 1.0); bg.inputs[1].default_value = 1.0
bpy.context.scene.world = wd

for c in J["camera_presets"]:
    cd = bpy.data.cameras.new(c["id"]); cd.lens = c["lens_mm"]; cd.clip_end = 8000
    loc = list(c["location_local"])
    # Kamera liegt in Quelldatei im Byrsa-Block (Dach bei 80 m): auf 95 m anheben
    if c["id"] == "CAM_CAR_01_BYRSA_TO_HARBORS":
        loc[2] = max(loc[2], hz(loc[0], loc[1]) + S["CAR_01"]["height_m"] + 15.0)
        print("CAM_CAR_01: Quellposition im Block, angehoben auf", loc[2], "m")
    co = bpy.data.objects.new(c["id"], cd); co.location = loc; C_K.objects.link(co)
    co.rotation_euler = (Vector(c["target_local"]) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

scn = bpy.context.scene
scn.camera = bpy.data.objects["CAM_CAR_03_OVERVIEW_CITY_SEA"]
scn.view_settings.view_transform = "AgX"
scn.render.engine = "CYCLES"; scn.cycles.device = "CPU"

# ------------------------------------------------------------------ Ausgabe
if MODE == "build":
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "karthago_stufe_a.blend"))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "karthago_stufe_a.glb"), export_format="GLB",
                              export_apply=False, export_yup=True)
    print("fertig:", OUT, "Objekte:", len(bpy.data.objects))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True)
    scn.cycles.samples = 24; scn.render.resolution_x = 1600; scn.render.resolution_y = 900
    for c in J["camera_presets"]:
        scn.camera = bpy.data.objects[c["id"]]
        scn.render.filepath = os.path.join(OUT, f"{c['id']}.png")
        bpy.ops.render.render(write_still=True)
        print("render:", c["id"])
