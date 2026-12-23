import bpy, bmesh, sys, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath="/home/claude/ancient-cities-3d/asien/ephesos/modell/ephesos_stufe_h.blend")
M = {n: bpy.data.objects[o].data.materials[0] for n, o in (("stone","Kuretenstrasse_Wand1_stone"),("terra","Kuretenstrasse_Dach1_terra"),("road","ROAD_MARBLE_STREET"))}
col = bpy.context.collection
# Mauer: von Ende Kuretenstrasse_Wand1 zu Anfang Marmorstrasse_Wand-1 (Quelle: Objektgrenzen im Modell)
A = Vector((17.98, -1.54)); B = Vector((24.85, 12.57))
zA0, zA1, zB0, zB1 = 16.92, 24.12, 16.38, 23.08
d = (B - A).normalized(); n = Vector((-d.y, d.x))
def prism(name, hw, zs_bot, zs_top, mat, extra=0.0):
    bm = bmesh.new()
    pts = []
    for P, zb, zt in ((A, zs_bot[0], zs_top[0]), (B, zs_bot[1], zs_top[1])):
        for s in (-1, 1):
            q = P + n * hw * s
            pts.append((bm.verts.new((q.x, q.y, zb)), bm.verts.new((q.x, q.y, zt + extra))))
    (a0,a1),(a2,a3),(b0,b1),(b2,b3) = pts[0],pts[1],pts[2],pts[3]
    for f in ((a0,a2,b2,b0),(a1,b1,b3,a3),(a0,b0,b1,a1),(a2,a3,b3,b2),(a0,a1,a3,a2),(b0,b2,b3,b1)):
        try: bm.faces.new(f)
        except Exception: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat); o = bpy.data.objects.new(name, me); col.objects.link(o); return o
prism("Mauer_Verbindung_stone", 0.25, (zA0, zB0), (zA1, zB1), M["stone"])
prism("Mauer_Verbindung_terra", 0.45, (zA1, zB1), (zA1, zB1), M["terra"], extra=0.15)
# Straße: gleiche Oberfläche wie Marmorstraße (Strasse_MAT_MARBLE_PAVEMENT), auf Gelände projiziert
g = bpy.data.objects["Gelaende"]
gb = bmesh.new(); gb.from_mesh(g.data); gb.transform(g.matrix_world); bvh = BVHTree.FromBMesh(gb)
xr = (13.4, 24.0); yr = (-1.54, 10.6)
def inside(x, y):
    # links x>=13.4, unten y>=-1.54, oben y<=10.6, rechts links der Mauerlinie A-B
    if x < xr[0] - 1e-6 or y < yr[0] - 1e-6 or y > yr[1] + 1e-6: return False
    return (B.x - A.x) * (y - A.y) - (B.y - A.y) * (x - A.x) <= 1e-6
step = 0.5
bm = bmesh.new(); vs = {}
nx = int((xr[1]-xr[0])/step)+1; ny = int((yr[1]-yr[0])/step)+1
def V(i, j):
    k=(i,j)
    if k not in vs:
        x = xr[0]+i*step; y = yr[0]+j*step
        h = bvh.ray_cast(Vector((x,y,200)), Vector((0,0,-1)))
        z = (h[0].z if h[0] else 16.9) + 0.06
        vs[k] = bm.verts.new((x,y,z))
    return vs[k]
for i in range(nx):
    for j in range(ny):
        cx = xr[0]+(i+0.5)*step; cy = yr[0]+(j+0.5)*step
        if inside(cx, cy):
            bm.faces.new((V(i,j),V(i+1,j),V(i+1,j+1),V(i,j+1)))
me = bpy.data.meshes.new("Strasse_Celsus_Mazeus"); bm.to_mesh(me); bm.free()
me.materials.append(M["road"]); ro = bpy.data.objects.new("Strasse_Celsus_Mazeus", me); col.objects.link(ro)
print("FAEHRE", len(me.polygons), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG", flush=True)
