# Details 3: Strassenteile (Kureten-, Marmorstrasse, Arkadiane) dort entfernen, wo sie in Gebaeuden stecken oder unter deren Dach liegen.
# EN: remove street portico faces (walls, roofs, cornices, floors) that lie inside another building or under its roof.
# Aufruf: python3 -I details_3.py -- <modellordner>
import bpy, bmesh, sys, os, re
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
OWN = ("Kuretenstrasse", "Marmorstrasse", "Arkadiane")
SKIP = OWN + ("STRASSE", "ROAD", "Strasse_", "Gelaende", "Baum", "Saeule", "Huegel", "Mauer_V", "Stadtmauer", "Haus")
tg = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(OWN) and not re.search(r"_s\d+$", o.name)]
for o in tg:
    bm = bmesh.new(); bm.from_mesh(o.data); kill = []
    for f in bm.faces:
        c = o.matrix_world @ f.calc_center_median(); n = (o.matrix_world.to_3x3() @ f.normal).normalized()
        org = c + n * 0.05 + Vector((0, 0, 0.02)); hit = None
        for _ in range(6):
            ok, loc, nrm, idx, ob, mat = sc.ray_cast(dg, org, Vector((0, 0, 1)), distance=40.0)
            if not ok: break
            if ob.name.startswith(SKIP) or re.search(r"_s\d+$", ob.name):
                org = loc + Vector((0, 0, 0.02)); continue
            hit = ob.name; break
        if not hit:                                   # liegt auf/in einem fremden Dach oder Boden (Durchdringung): Strahl nach unten
            org = c + n * 0.05 + Vector((0, 0, 0.02))
            for _ in range(4):
                ok, loc, nrm, idx, ob, mat = sc.ray_cast(dg, org, Vector((0, 0, -1)), distance=2.0)
                if not ok: break
                if ob.name.startswith(SKIP) or re.search(r"_s\d+$", ob.name): org = loc - Vector((0, 0, 0.02)); continue
                hit = ob.name; break
        if hit: kill.append(f)
    if kill:
        bmesh.ops.delete(bm, geom=kill, context="FACES"); print("GELOESCHT", o.name, len(kill), "von", len(bm.faces) + len(kill), flush=True)
        o.data = o.data.copy() if o.data.users > 1 else o.data; bm.to_mesh(o.data); o.data.update()
    bm.free()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG", flush=True)
