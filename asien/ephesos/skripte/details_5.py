# Details 5: Memmiusbau: Gesims-Sockel fuer die Frontsaeulen und Satteldach; schwebende Saeulen (Luecke 0,15 bis 3,1 m) bekommen einen Sockel bis zur Auflage.
# EN: Memmius: projecting ledge for the front columns + gabled roof; every column floating 0.15-3.1 m above its support gets a plinth down to it.
# Aufruf: python3 -I details_5.py -- <modellordner>
import bpy, bmesh, sys, os, re, json
from mathutils import Matrix, Vector
OUT = sys.argv[sys.argv.index("--") + 1]; SP = os.path.dirname(os.path.abspath(__file__)) + os.sep
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
S = {s["id"]: s for s in json.load(open(SP + "../daten/ephesus_alles_komplett_v5.json"))["ephesus_3d_master"]["structures"]}
Wm, Lm = S["EP_17"]["width_m"], S["EP_17"]["length_m"]; E = bpy.data.objects["Memmius"]; coll = E.users_collection[0]
M = lambda n: bpy.data.materials[n]
def local_obj(name, bm, mat):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); o.parent = E; coll.objects.link(o); return o
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, -Lm / 2 + 0.425, 7.7)) @ Matrix.Diagonal((Wm - 1.5, 0.85, 0.6, 1)))
local_obj("Memmius_Gesims_marble", bm, M("D_marble"))
bm = bmesh.new(); hw = (Wm - 3) / 2 + 0.3; y0, y1 = -(Lm - 3) / 2 - 0.3, (Lm - 3) / 2 + 0.3
a = [bm.verts.new((-hw, y0, 13.0)), bm.verts.new((hw, y0, 13.0)), bm.verts.new((0, y0, 14.9))]; b = [bm.verts.new((v.co.x, y1, v.co.z)) for v in a]
bm.faces.new(a); bm.faces.new(b[::-1])
for i in range(3): bm.faces.new((a[i], a[(i + 1) % 3], b[(i + 1) % 3], b[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
local_obj("Memmius_Dach_terra", bm, M("D_terra"))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
isc = lambda n: re.search(r"_s\d+$", n)
cols = [o for o in bpy.data.objects if o.type == "MESH" and isc(o.name) and not o.name.startswith(("Theater_t", "Hanghaus"))]
pb = bmesh.new(); n = 0
for o in cols:
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; z0 = min(p.z for p in bb)
    cx = sum(p.x for p in bb) / 8; cy = sum(p.y for p in bb) / 8; wd = max(max(p.x for p in bb) - min(p.x for p in bb), max(p.y for p in bb) - min(p.y for p in bb))
    org = Vector((cx, cy, z0 + 0.05)); gap = None; hit = None
    for _ in range(5):
        ok, loc, nrm, idx, ob, mat = sc.ray_cast(dg, org, Vector((0, 0, -1)), distance=60.0)
        if not ok: break
        if isc(ob.name): org = loc - Vector((0, 0, 0.02)); continue
        gap = z0 - loc.z; hit = ob.name; break
    if gap is None or gap <= 0.15 or gap > 3.1 or hit == "Wasser": continue
    s = max(0.7, wd * 0.8)
    bmesh.ops.create_cube(pb, size=1, matrix=Matrix.Translation((cx, cy, z0 - gap / 2 + 0.03)) @ Matrix.Diagonal((s, s, gap + 0.06, 1))); n += 1
me = bpy.data.meshes.new("Saeulensockel_marble"); pb.to_mesh(me); pb.free(); me.materials.append(M("D_marble"))
so = bpy.data.objects.new("Saeulensockel_marble", me); bpy.context.scene.collection.objects.link(so)
print("SOCKEL", n, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG", flush=True)
