import bpy, bmesh, math, json, sys, os
import numpy as np
from mathutils import Vector, Matrix
OUT = sys.argv[-1]; SP = os.path.dirname(os.path.abspath(__file__)) + os.sep
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_d.blend")); sc = bpy.context.scene
exec(compile(open(SP + "kit_b.py").read(), "kit", "exec"))
for k in list(MAT):
    old = bpy.data.materials.get("D_" + k); new = MAT[k]
    if old is not None and old is not new: MAT[k] = old; bpy.data.materials.remove(new)
src = open(SP + "build_stufe_c.py").read(); exec(compile(src[src.index("def resample"):src.index("# ------------------------------------------------ Domitianstempel")], "hc", "exec"))
srb = open(SP + "build_stufe_b.py").read(); exec(compile(srb[srb.index("def sweep"):srb.index("c5 = C(")], "hb", "exec"))
Z = np.loadtxt(SP + "../daten/ephesus_10m_dem.asc", skiprows=6)
def h(x, y): return float(Z[int(np.clip(round((1350 - y) / 10), 0, Z.shape[0] - 1)), int(np.clip(round((x + 800) / 10), 0, Z.shape[1] - 1))])
cx, cy = 100.0, -50.0; angs = np.arange(0, 360, 4); rad = np.full(len(angs), np.nan)
for i, a in enumerate(angs):
    if 10 <= a <= 80 or 135 <= a <= 250:
        rs = np.arange(450, 1300, 10); es = [h(cx + r * math.sin(math.radians(a)), cy + r * math.cos(math.radians(a))) for r in rs]; rad[i] = rs[int(np.argmax(es))]
good = ~np.isnan(rad); rad = np.interp(angs, angs[good], rad[good], period=360)
k = np.ones(5) / 5; rad = np.convolve(np.r_[rad[-2:], rad, rad[:2]], k, "valid")
P = np.array([[cx + r * math.sin(math.radians(a)), cy + r * math.cos(math.radians(a))] for a, r in zip(angs, rad)]); P = np.vstack([P, P[:1]])
path = resample(np.c_[P, np.zeros(len(P))], 6.0)
path[:, 2] = [h(x, y) - 0.5 for x, y, _ in path]
print("Mauerlänge m:", round(float(np.sum(np.hypot(*np.diff(path[:, :2], axis=0).T)))))
c = C("Detail_Stadtmauer"); E = holder("Stadtmauer", 0, 0, 0, 0, c)
sweep("Stadtmauer_Wand", path, [(-1.6, -4), (1.6, -4), (1.6, 10.5), (-1.6, 10.5)], "stone", E, c)
sweep("Stadtmauer_Zinnen", path, [(-1.9, 10.5), (1.9, 10.5), (1.9, 11.0), (-1.9, 11.0)], "stone", E, c)
B = newB()
for i in range(0, len(path), 9):
    x, y, z = path[i]; cube(B["stone"], x, y, z + 6.5, 6.5, 6.5, 17); cube(B["terra"], x, y, z + 15.3, 7.2, 7.2, 0.6)
emit("Stadtmauer_Tuerme", B, E, c)
bpy.context.view_layer.update()
i0 = int(np.argmin(np.abs(np.degrees(np.arctan2(path[:, 0] - cx, path[:, 1] - cy)) % 360 - 200))); q = path[i0]
d = np.array([cx - q[0], cy - q[1]]); d /= np.hypot(*d)
v = {"p": [round(q[0] + d[0] * 70, 1), round(q[2] + 40, 1), round(-(q[1] + d[1] * 70), 1)], "t": [round(q[0], 1), round(q[2] + 6, 1), round(-q[1], 1)]}
json.dump({"Stadtmauer": v}, open(os.path.join(OUT, "views_e.json"), "w"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_e.blend"))
try: bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_e.glb"), export_format="GLB", export_cameras=False)
except Exception as ex: print("GLTF-Fehler:", ex)
