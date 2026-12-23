# Details 9: remove Stadion seat-bank faces that lie inside the Vedius gymnasium footprint.
import bpy, sys, os, bmesh
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
o = bpy.data.objects["Stadion_stone"]; mw = o.matrix_world
X0, X1, Y0, Y1 = 237.6, 385.8, 693.9, 793.4
bm = bmesh.new(); bm.from_mesh(o.data)
bad = [f for f in bm.faces if any(X0 < (mw @ v.co).x < X1 and Y0 < (mw @ v.co).y < Y1 for v in f.verts)]
print("ENTFERNT", len(bad), "von", len(bm.faces))
bmesh.ops.delete(bm, geom=bad, context="FACES")
bm.to_mesh(o.data); bm.free()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
