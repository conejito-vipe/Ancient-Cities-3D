# Details 11: rebuild the Mazeus colonnade so its ends match the original cross-sections (Kuretenstrasse end, Marmorstrasse start): explicit wall/column polylines, heights graded 24.1 -> 23.0, roof sloped like the originals.
import bpy, sys, os, bmesh
from mathutils import Vector, Matrix
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
for o in list(bpy.data.objects):
    if o.name.startswith("Mazeus_Kolonnade") or o.name.startswith("Mazeus_Anschluss"): bpy.data.objects.remove(o, do_unlink=True)
V=lambda a:Vector(a)
Wl=[V(p) for p in [(17.9,-1.7),(22.8,5.0),(23.7,8.6),(24.6,12.6)]]   # Wandlinie (Innenkante)
Cl=[V(p) for p in [(15.8,-5.2),(20.6,3.0),(22.2,8.4),(20.3,13.2)]]   # Gebaelk-/Saeulenlinie
WT=[24.1,23.8,23.4,23.1]            # Wandoberkante
FL=[17.0,16.8,16.6,16.4]            # Boden
Wo=[]
for w,c in zip(Wl,Cl):
    d=(w-c).normalized(); Wo.append(w+d*0.4 if False else w+d*0.5)
objs={}
def B(m): return objs.setdefault(m,bmesh.new())
def loft(mat, rings):  # rings: list of lists of 4 Vector3 (cross-section quads, same orientation)
    bm=B(mat); R=[[bm.verts.new(p) for p in r] for r in rings]
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    for i in range(len(R)-1):
        for k in range(4): bm.faces.new((R[i][k],R[i][(k+1)%4],R[i+1][(k+1)%4],R[i+1][k]))
P=lambda p,z:Vector((p.x,p.y,z))
# Rueckwand
loft("D_stone",[[P(Wo[i],FL[i]),P(Wl[i],FL[i]),P(Wl[i],WT[i]),P(Wo[i],WT[i])] for i in range(4)])
# Boden
loft("D_stone",[[P(Wo[i],FL[i]),P(Cl[i],FL[i]),P(Cl[i],FL[i]+0.2),P(Wo[i],FL[i]+0.2)] for i in range(4)])
# Gebaelk (1 m hoch, unter der Dachkante)
def off(i,t): return Wl[i]+(Cl[i]-Wl[i])*t
loft("D_marble",[[P(off(i,0.85),WT[i]-2.0),P(off(i,1.0),WT[i]-2.0),P(off(i,1.0),WT[i]-1.0),P(off(i,0.85),WT[i]-1.0)] for i in range(4)])
# Dach: Wandseite WT, Saeulenseite WT-1.2, 0.2 dick, leicht ueber das Gebaelk hinaus
loft("D_terra",[[P(Wo[i],WT[i]-0.2),P(off(i,1.08),WT[i]-1.4),P(off(i,1.08),WT[i]-1.2),P(Wo[i],WT[i])] for i in range(4)])
# Saeulen auf der Saeulenlinie
bm=B("D_marble")
for i in range(3):
    p,q=Cl[i],Cl[i+1]; n=max(1,round((q-p).length/3.2))
    for k in range(n+(1 if i==2 else 0)):
        t=k/n; c=p+(q-p)*t; fl=FL[i]+(FL[i+1]-FL[i])*t+0.2; top=WT[i]+(WT[i+1]-WT[i])*t-2.0
        bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=0.38,radius2=0.32,depth=top-fl,matrix=Matrix.Translation((c.x,c.y,(fl+top)/2)))
for mat,b in objs.items():
    bmesh.ops.recalc_face_normals(b,faces=b.faces)
    me=bpy.data.meshes.new("Mazeus_Kolonnade_"+mat[2:]); b.to_mesh(me); b.free()
    o=bpy.data.objects.new("Mazeus_Kolonnade_"+mat[2:],me); o.data.materials.append(bpy.data.materials[mat]); bpy.context.scene.collection.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG")
