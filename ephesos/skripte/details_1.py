# Details 1 (Nachbearbeitung von ephesos_stufe_h.blend). Aufruf: python3 -I details_1.py -- <modellordner>
# 1) Odeon: Mesh-Daten aus Stufe G wiederherstellen (der Innenraum-Boolean von Stufe H hat Waende und Sitzreihen weggeschnitten, das Dach schwebte).
# 2) Memmiusbau: fehlendes Mittelgeschoss (z 8 bis 11,4) ergaenzen, sonst schwebt das Gebaelk auf den Frontsaeulen.
# EN: restore Odeon meshes from stage G (stage H boolean cut removed walls/seats, roof floated); add the missing middle storey of the Memmius monument.
import bpy, bmesh, sys, os, json
from mathutils import Matrix
OUT = sys.argv[sys.argv.index("--") + 1]; SP = os.path.dirname(os.path.abspath(__file__)) + os.sep
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
G = os.path.join(OUT, "ephesos_stufe_g.blend")
targets = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Odeon_") and not o.name.startswith("Odeon_Innen")]
with bpy.data.libraries.load(G, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith("Odeon_") and not n.startswith("Odeon_Innen")]
new = {o.name: o for o in dst.objects if o is not None}
n = 0
for t in targets:
    cands = [o for k, o in new.items() if o.type == "MESH" and k.split(".")[0] == t.name]
    if not cands: print("KEIN QUELLOBJEKT", t.name); continue
    m = cands[0].data
    for i, mat in enumerate(m.materials):
        base = mat.name.split(".")[0] if mat else None
        if base and bpy.data.materials.get(base): m.materials[i] = bpy.data.materials[base]
    t.data = m; n += 1
print("ODEON_REPARIERT", n, "von", len(targets), flush=True)
for o in list(new.values()): bpy.data.objects.remove(o, do_unlink=True)
for o in [o for o in bpy.data.objects if o.name.startswith("Odeon_Innen")]: bpy.data.objects.remove(o, do_unlink=True)
for c in [c for c in bpy.data.collections if c.name == "Innenraum_Odeon"]: bpy.data.collections.remove(c)
# Memmiusbau
J = json.load(open(SP + "../daten/ephesus_alles_komplett_v5.json"))["ephesus_3d_master"]; S = {s["id"]: s for s in J["structures"]}
s = S["EP_17"]; Lm, Wm = s["length_m"], s["width_m"]
E = bpy.data.objects["Memmius"]
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 0, 9.7)) @ Matrix.Diagonal((Wm - 3, Lm - 3, 3.4, 1)))
me = bpy.data.meshes.new("Memmius_Mittelgeschoss_stone"); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials["D_stone"])
o = bpy.data.objects.new("Memmius_Mittelgeschoss_stone", me); o.parent = E; bpy.data.collections["Detail_Memmius"].objects.link(o)
print("MEMMIUS", Wm, Lm, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG", flush=True)
