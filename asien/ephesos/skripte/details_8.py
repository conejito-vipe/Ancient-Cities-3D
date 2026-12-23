# Details 8: Mazeus gate corner <-> Kuretenstrasse right colonnade end (wall + roof strip); Marmorstrasse start already touches the gate.
import bpy, sys, os, bmesh
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
def box(name, mat, c, s):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = (v.co.x*s[0]+c[0], v.co.y*s[1]+c[1], v.co.z*s[2]+c[2])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.data.materials.append(bpy.data.materials[mat])
    bpy.context.scene.collection.objects.link(o)
for _n in ("Mazeus_Anschluss_Wand_stone","Mazeus_Anschluss_Dach_terra"):
    _o = bpy.data.objects.get(_n)
    if _o: bpy.data.objects.remove(_o, do_unlink=True)
y0, y1 = -1.6, 9.6
n = 4
for i in range(n + 1):
    box("Mazeus_Anschluss_Saeule%d_marble" % i, "D_marble", (14.6, y0 + 0.5 + i*(y1-y0-1.0)/n, 20.4), (0.8, 0.8, 7.0))
box("Mazeus_Anschluss_Gebaelk_marble", "D_marble", (14.6, (y0+y1)/2, 23.7), (1.0, y1-y0, 0.7))
box("Mazeus_Anschluss_Dach_terra", "D_terra", (16.0, (y0+y1)/2, 24.25), (4.6, y1-y0, 0.3))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG")
