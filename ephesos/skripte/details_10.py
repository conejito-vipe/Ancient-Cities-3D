# Details 10: one continuous L-shaped colonnade (back wall, columns, entablature, roof, floor) from the Kuretenstrasse end around the Mazeus gate corner to the Marmorstrasse start. Replaces details_8 connector.
import bpy, sys, os, bmesh, math
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
for o in list(bpy.data.objects):
    if o.name.startswith("Mazeus_Anschluss") or o.name.startswith("Mazeus_Kolonnade"):
        bpy.data.objects.remove(o, do_unlink=True)
C = [(18.0,-1.7),(24.2,6.6),(24.9,12.6)]
def off(d):
    out=[]
    for i,p in enumerate(C):
        t=Vector((0,0))
        for j in (i-1,i):
            if 0<=j<len(C)-1: t+= (Vector(C[j+1])-Vector(C[j])).normalized()
        t.normalize(); n=Vector((-t.y,t.x)); out.append(Vector(p)+n*d)
    return out
objs={}
def bmof(mat):
    if mat not in objs: objs[mat]=bmesh.new()
    return objs[mat]
def prism(mat, A, B, z0, z1):  # A,B: edge polylines (same length); builds slabs per segment
    bm=bmof(mat)
    for i in range(len(A)-1):
        pts=[A[i],A[i+1],B[i+1],B[i]]
        lo=[bm.verts.new((p.x,p.y,z0)) for p in pts]; hi=[bm.verts.new((p.x,p.y,z1)) for p in pts]
        bm.faces.new(lo[::-1]); bm.faces.new(hi)
        for k in range(4): bm.faces.new((lo[k],lo[(k+1)%4],hi[(k+1)%4],hi[k]))
W=off(-2.2); Cc=off(1.4); R=off(2.6); Wo=off(-2.7); Fl=off(2.0)
prism("D_stone", Wo, W, 17.0, 24.1)                     # Rueckwand
prism("D_stone", Wo, Fl, 16.9, 17.2)                    # Boden
prism("D_marble", off(1.0), off(1.8), 22.1, 23.1)       # Gebaelk ueber den Saeulen
prism("D_terra", Wo, R, 23.1, 23.5)                     # gemeinsames Dach
bm=bmof("D_marble")
for i in range(len(Cc)-1):
    p,q=Cc[i],Cc[i+1]; n=max(1,round((q-p).length/3.2))
    for k in range(n+(1 if i==len(Cc)-2 else 0)):
        c=p+(q-p)*k/n
        bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=0.38,radius2=0.32,depth=5.1,matrix=__import__("mathutils").Matrix.Translation((c.x,c.y,19.55)))
for mat,b in objs.items():
    me=bpy.data.meshes.new("Mazeus_Kolonnade_"+mat); b.to_mesh(me); b.free()
    o=bpy.data.objects.new("Mazeus_Kolonnade_"+mat[2:].lower()+"_"+mat[2:].lower() if False else "Mazeus_Kolonnade_"+mat[2:], me)
    o.data.materials.append(bpy.data.materials[mat]); bpy.context.scene.collection.objects.link(o)
    bm2=bmesh.new(); bm2.from_mesh(me); bmesh.ops.recalc_face_normals(bm2,faces=bm2.faces); bm2.to_mesh(me); bm2.free()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG")
