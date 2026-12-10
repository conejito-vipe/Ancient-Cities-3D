import bpy, bmesh, math, json, sys, os
import numpy as np
from mathutils import Vector, Matrix

# Stufe F: Straßenmobiliar und Statuen entlang der Straßenachsen (Punkt 2 aus 02)
# Aufruf: blender -b -P build_stufe_f.py -- <ausgabeordner>   (oder: python3 -I build_stufe_f.py build <ausgabeordner>)
OUT = sys.argv[-1]; SP = os.path.dirname(os.path.abspath(__file__)) + os.sep
SRC = os.path.join(SP, "..", "modell", "ephesos_stufe_e.blend")
JSON = os.path.join(SP, "..", "daten", "ephesus_alles_komplett_v5.json")

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(SRC)); sc = bpy.context.scene
exec(compile(open(SP + "kit_b.py").read(), "kit", "exec"))
for k in list(MAT):
    old = bpy.data.materials.get("D_" + k); new = MAT[k]
    if old is not None and old is not new: MAT[k] = old; bpy.data.materials.remove(new)

J = json.load(open(JSON))["ephesus_3d_master"]
roads = {r["id"]: r for r in J["road_axes"]}

def polyline(pts, step):
    """Punkte entlang eines Polylinienzugs im Abstand step, mit Richtung."""
    P = np.array(pts, dtype=float); out = []
    seg = np.diff(P, axis=0); L = np.hypot(seg[:, 0], seg[:, 1]); acc = 0.0
    s_total = L.sum(); s = 0.0
    while s <= s_total:
        i = int(np.searchsorted(np.r_[0, np.cumsum(L)], s, side="right") - 1); i = min(max(i, 0), len(L) - 1)
        t = (s - np.r_[0, np.cumsum(L)][i]) / max(L[i], 1e-9); p = P[i] + seg[i] * t
        d = seg[i][:2] / max(L[i], 1e-9)
        out.append((p, d)); s += step
    return out

def wp(road):
    return [(w["x"], w["y"], w["z"]) for w in road["waypoints_local"]]

C_ = C("Detail_Strassenmobiliar"); E = holder("Strassenmobiliar", 0, 0, 0, 0, C_)
B = newB()

# Straßenlaternen beidseits, Abstand 24 m; Statuen auf Sockeln im Wechsel, Abstand 48 m
for rid, road in roads.items():
    w = road["width_m"]; off = w / 2 + 1.4
    for n, (p, d) in enumerate(polyline(wp(road), 24.0)):
        x, y, z = p[0], p[1], p[2]
        nx, ny = -d[1], d[0]
        for side in (-1, 1):
            lx, ly = x + side * nx * off, y + side * ny * off
            cyl(B["stone"], lx, ly, z + 0.15, 0.22, 0.22, 0.3, 12)              # Sockel
            cyl(B["stone"], lx, ly, z + 1.9, 0.09, 0.12, 3.4, 10)               # Mast
            cube(B["dark"], lx, ly, z + 3.7, 0.36, 0.36, 0.5)                    # Laterne
            ball(B["gold"], lx, ly, z + 4.1, 0.14, 0.14, 0.14, sub=1)           # Leuchtkopf

    for n, (p, d) in enumerate(polyline(wp(road), 48.0)):
        if n % 2 == 1: continue
        x, y, z = p[0], p[1], p[2]
        nx, ny = -d[1], d[0]; side = 1 if (n // 2) % 2 == 0 else -1
        lx, ly = x + side * nx * (off + 1.6), y + side * ny * (off + 1.6)
        cube(B["marble"], lx, ly, z + 0.55, 1.1, 1.1, 1.1)                       # Sockel
        cube(B["marble"], lx, ly, z + 1.18, 1.3, 1.3, 0.16)                      # Sockelplatte
        statue(B, lx, ly, z + 1.26, 2.2)                                         # Figur

emit("Strassenmobiliar", B, E, C_)
bpy.context.view_layer.update()

os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_f.blend"))
try: bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_f.glb"), export_format="GLB", export_cameras=False)
except Exception as ex: print("GLTF-Fehler:", ex)
print("fertig:", OUT)
