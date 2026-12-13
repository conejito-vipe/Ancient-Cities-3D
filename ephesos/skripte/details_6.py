# Details 6: Memmiusbau: Architrav ueber den Frontsaeulen (Saeulen tragen sonst nichts). Aufruf: python3 -I details_6.py -- <modellordner>
# EN: Memmius: entablature beam above the front columns.
import bpy, bmesh, sys, os, json
from mathutils import Matrix
OUT = sys.argv[sys.argv.index("--") + 1]; SP = os.path.dirname(os.path.abspath(__file__)) + os.sep
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
S = {s["id"]: s for s in json.load(open(SP + "../daten/ephesus_alles_komplett_v5.json"))["ephesus_3d_master"]["structures"]}
Wm, Lm = S["EP_17"]["width_m"], S["EP_17"]["length_m"]; E = bpy.data.objects["Memmius"]
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, -Lm / 2 + 0.8, 12.0)) @ Matrix.Diagonal((Wm - 1.5, 1.6, 0.8, 1)))
me = bpy.data.meshes.new("Memmius_Architrav_marble"); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials["D_marble"])
o = bpy.data.objects.new("Memmius_Architrav_marble", me); o.parent = E; E.users_collection[0].objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG", flush=True)
