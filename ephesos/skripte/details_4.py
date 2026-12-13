# Details 4: (1) Saeulen bis an das darueberliegende Gebaelk/Dach verlaengern (Luecken 0,05 bis 2,8 m),
#            (2) Arkadiane-Enden in das Hafentor hineinziehen (keine Luecke zwischen Tor und Hallen).
# EN: stretch columns up to the member above them (gaps 0.05-2.8 m); pull Arkadiane ends into the harbour gate.
# Aufruf: python3 -I details_4.py -- <modellordner>
import bpy, sys, os, re
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
isc = lambda n: re.search(r"_s\d+$", n)
# (2) zuerst, damit Hafentor-Saeulen danach richtig gemessen werden
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("Arkadiane_") and not isc(o.name):
        if o.data.users > 1: o.data = o.data.copy()
        n = 0; inv = o.matrix_world.inverted()
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            if w.x < -499.5: w.x = -503.0; v.co = inv @ w; n += 1
        o.data.update(); print("ENDE", o.name, n, flush=True)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
# (1) Saeulen
cols = [o for o in bpy.data.objects if o.type == "MESH" and isc(o.name) and not o.name.startswith(("Theater_t", "Hanghaus"))]
fixed = skipped = 0
for o in cols:
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    z0 = min(p.z for p in bb); top = max(p.z for p in bb); H = top - z0
    if H < 0.5: continue
    cx = sum(p.x for p in bb) / 8; cy = sum(p.y for p in bb) / 8; org = Vector((cx, cy, top - 0.05)); gap = None
    for _ in range(5):
        ok, loc, nrm, idx, ob, mat = sc.ray_cast(dg, org, Vector((0, 0, 1)), distance=6.0)
        if not ok: break
        if isc(ob.name) or ob.name.startswith(("Baum", "Gelaende")): org = loc + Vector((0, 0, 0.02)); continue
        gap = loc.z - top; break
    if gap is None or gap <= 0.05: continue
    if gap > 2.8: skipped += 1; continue
    o.scale.z *= (H + gap + 0.03) / H; fixed += 1
print("SAEULEN verlaengert", fixed, "uebersprungen (Luecke > 2,8 m)", skipped, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG", flush=True)
