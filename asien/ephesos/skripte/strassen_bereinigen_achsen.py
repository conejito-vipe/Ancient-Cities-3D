import bpy, bmesh, sys, os
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath="/home/claude/ancient-cities-3d/asien/ephesos/modell/ephesos_stufe_h.blend")
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
SKIP = ("Gelaende","ROAD","STRASSE","Strasse_","Baum","Saeule","Huegel","Mauer_V","Strassenmobiliar")
GROUPS = ("Ostgymnasium","Staatsagora","BasilikaStoa","EP_","Stadion")
D4 = (Vector((1,0,0)),Vector((-1,0,0)),Vector((0,1,0)),Vector((0,-1,0)))
def grp(n): return n.startswith(GROUPS)
for name in ("ROAD_UPPER_CITY_AXIS","ROAD_SACRED_WAY_ARTEMISION"):
    o = bpy.data.objects[name]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); kill = []
    for f in bm.faces:
        c = f.calc_center_median(); org = Vector((c.x, c.y, c.z + 60.0)); under = False
        for _ in range(8):
            ok, loc, n, i, ob, m = sc.ray_cast(dg, org, Vector((0, 0, -1)))
            if not ok: break
            if ob.name.startswith(SKIP):
                org = Vector((loc.x, loc.y, loc.z - 0.01))
                if org.z < c.z - 0.5: break
                continue
            if grp(ob.name) and loc.z > c.z + 1.5: under = True
            break
        inside = False
        if not under:
            cnt = 0
            for d in D4:
                ok, loc, n, i, ob, m = sc.ray_cast(dg, Vector((c.x, c.y, c.z + 3.0)), d, distance=150.0)
                if ok and grp(ob.name): cnt += 1
            inside = cnt == 4
        if under or inside: kill.append(f)
    print("ROAD", name, "geloescht", len(kill), "von", len(bm.faces), flush=True)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.transform(o.matrix_world.inverted()); bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG", flush=True)
