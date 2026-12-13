# Details 2 (Nachbearbeitung von ephesos_stufe_h.blend). Aufruf: python3 -I details_2.py -- <modellordner>
# EN: 1) Celsus: restore columns and facade from stage G (stage H boolean ruined them), cut only a ground-floor door into the facade wall.
#     2) Baths (Scholastikia, Varius): close the open barrel-vault ends with brick lunettes.
#     3) Vedius imperial hall: fill the barrel solid (it was an open tube floating on the block).
#     4) Door/niche material 'dark' from pure black to dark umber.
import bpy, bmesh, sys, os, json, math
from mathutils import Matrix, Vector
OUT = sys.argv[sys.argv.index("--") + 1]; SP = os.path.dirname(os.path.abspath(__file__)) + os.sep
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
J = json.load(open(SP + "../daten/ephesus_alles_komplett_v5.json"))["ephesus_3d_master"]; S = {s["id"]: s for s in J["structures"]}
M = lambda n: bpy.data.materials[n]

# 1) Celsus
G = os.path.join(OUT, "ephesos_stufe_g.blend")
targets = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Celsus_") and not o.name.startswith("Celsus_Innen") and "Dach" not in o.name and not o.name.endswith(("_blue",))]
with bpy.data.libraries.load(G, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith("Celsus_") and not n.startswith("Celsus_Innen")]
new = {o.name: o for o in dst.objects if o is not None}
for t in targets:
    c = [o for k, o in new.items() if k.split(".")[0] == t.name and o.type == "MESH"]
    if not c: print("KEIN QUELLOBJEKT", t.name); continue
    m = c[0].data
    for i, mat in enumerate(m.materials):
        b = mat.name.split(".")[0] if mat else None
        if b and bpy.data.materials.get(b): m.materials[i] = bpy.data.materials[b]
    t.data = m
for o in list(new.values()): bpy.data.objects.remove(o, do_unlink=True)
E1 = bpy.data.objects["Celsus"]            # Hallenmasse sind lokal (Gebaeude um -72 Grad gedreht, Ursprung z 14,7)
def box(name, cx, cy, cz, sx, sy, sz):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); o.parent = E1; bpy.context.collection.objects.link(o); return o
cut = [box("CUT_h", 0, 0, 7.05, 16.7, 10.9, 9.5), box("CUT_d", 0, 6.0, 4.6, 3.0, 2.2, 4.6)]    # Saal z 2,3 bis 11,8; Tuer z 2,3 bis 6,9
bpy.context.view_layer.update()
for nm in ("Celsus_Fassade_marble", "Celsus_Fassade_dark"):
    o = bpy.data.objects[nm]
    for ct in cut:
        mod = o.modifiers.new("cut", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = ct; mod.solver = "EXACT"
        with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier=mod.name)
for ct in cut: bpy.data.objects.remove(ct, do_unlink=True)
print("CELSUS_OK", flush=True)

# 2/3) Lunetten und Tonnen
def halfdisc(name, holder, coll, mat, xc, z0, r, ya, yb):
    bm = bmesh.new(); vs = [bm.verts.new((xc + r * math.cos(t), ya, z0 + r * math.sin(t))) for t in [math.pi * i / 16 for i in range(17)]]
    f = bm.faces.new(vs); ret = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in ret["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, yb - ya, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); o.parent = holder; coll.objects.link(o); return o
for nm, sid in (("Scholastikia", "EP_14"), ("VariusBad", "EP_24")):
    s = S[sid]; L, W = s["length_m"], s["width_m"]; E = bpy.data.objects[nm]; coll = E.users_collection[0]
    n = 3; vw = (W - 2) / n
    for i in range(n):
        xc = -W / 2 + 1 + vw * (i + .5); ro = (vw - 1.0) / 2 + 0.8
        halfdisc(f"{nm}_Stirn_S{i}_brick", E, coll, M("D_brick"), xc, 9.0, ro, -L / 2, -L / 2 + 1.4)
        halfdisc(f"{nm}_Stirn_N{i}_brick", E, coll, M("D_brick"), xc, 9.0, ro, L / 2 - 1.4, L / 2)
s = S["EP_10"]; L = s["length_m"]; E = bpy.data.objects["Vedius"]; coll = E.users_collection[0]
halfdisc("Vedius_Kaisersaal_Tonne_brick", E, coll, M("D_brick"), 0, 14.0, 9.8, L / 2 - 16, L / 2 - 2)
print("GEWOELBE_OK", flush=True)

# 4) 'dark' als dunkles Umbra statt Schwarz
d = M("D_dark"); d.diffuse_color = (0.17, 0.12, 0.09, 1)
if d.use_nodes:
    for nd in d.node_tree.nodes:
        if nd.type == "BSDF_PRINCIPLED": nd.inputs["Base Color"].default_value = (0.17, 0.12, 0.09, 1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG", flush=True)
