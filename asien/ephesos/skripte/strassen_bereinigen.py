import bpy, bmesh, sys, os
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath="/home/claude/ancient-cities-3d/asien/ephesos/modell/ephesos_stufe_h.blend")
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
o = bpy.data.objects["STRASSE_VERBINDUNG"]
bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
SKIP = ("Gelaende", "ROAD", "STRASSE", "Strasse_", "Baum", "Saeule", "Huegel", "Mauer_V")
kill = []
for f in bm.faces:
    c = f.calc_center_median(); zc = c.z
    org = Vector((c.x, c.y, zc + 60.0)); hit_roof = None
    for _ in range(8):
        ok, loc, nrm, idx, obj, mat = sc.ray_cast(dg, org, Vector((0, 0, -1)))
        if not ok: break
        if obj.name.startswith(SKIP):
            org = Vector((loc.x, loc.y, loc.z - 0.01))
            if org.z < zc - 0.5: break
            continue
        if loc.z > zc + 1.5: hit_roof = obj.name
        break
    if hit_roof: kill.append((f, hit_roof))
names = sorted({n.split("_")[0] for _, n in kill})
print("GELOESCHT", len(kill), "von", len(bm.faces), names[:30], flush=True)
bmesh.ops.delete(bm, geom=[f for f, _ in kill], context="FACES")
bm.transform(o.matrix_world.inverted()); bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG", flush=True)
