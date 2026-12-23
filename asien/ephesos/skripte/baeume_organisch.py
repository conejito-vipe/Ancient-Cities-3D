"""Ersetzt die geometrischen Baum-Formen in Stufe H durch organische Kronen.
Aufruf: python3 -I baeume_organisch.py <eingabe.blend> <ausgabeordner>
Ändert nur die Mesh-Daten der Objekte "Baum_*"; Positionen, Skalierung und Materialien bleiben."""
import bpy, bmesh, math, os, random, sys
from mathutils import Matrix, Vector

SRC, OUT = sys.argv[sys.argv.index("--") + 1:][:2] if "--" in sys.argv else (sys.argv[-2], sys.argv[-1])

def blob(bm, x, y, z, r, sx, sy, sz, rnd):
    """Unregelmäßige Krone: Ikosphäre mit zufällig verschobenen Eckpunkten."""
    res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0,
                                     matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((r * sx, r * sy, r * sz, 1)))
    c = Vector((x, y, z))
    for v in res["verts"]:
        v.co = c + (v.co - c) * (1.0 + rnd.uniform(-0.22, 0.22))
    return res

def trunk(bm, x, y, h0, h1, r0, r1):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r0, radius2=r1, depth=h1 - h0,
                          matrix=Matrix.Translation((x, y, (h0 + h1) / 2)))

def make_tree(kind, seed):
    rnd = random.Random(seed)
    bm = bmesh.new()
    if kind == "Olive":
        trunk(bm, 0, 0, 0, 2.6, 0.32, 0.18)
        for dx, dy, dz, r in [(0, 0, 3.4, 2.1), (-1.2, 0.5, 2.8, 1.5), (1.0, -0.6, 3.0, 1.6), (0.3, 1.1, 4.1, 1.3)]:
            blob(bm, dx, dy, dz, r, 1.0, 1.0, 0.75, rnd)
    elif kind == "Zypresse":
        trunk(bm, 0, 0, 0, 1.5, 0.22, 0.14)
        for z, r in [(2.6, 1.2), (4.6, 1.05), (6.5, 0.85), (8.2, 0.6)]:
            blob(bm, rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), z, r, 0.75, 0.75, 1.7, rnd)
    else:  # Pinie: schirmförmige Krone auf hohem Stamm
        trunk(bm, 0, 0, 0, 6.2, 0.3, 0.18)
        for dx, dy, z, r in [(0, 0, 6.6, 2.8), (1.4, 0.8, 7.4, 2.0), (-1.2, -0.6, 7.9, 1.7)]:
            blob(bm, dx, dy, z, r, 1.0, 1.0, 0.45, rnd)
    me = bpy.data.meshes.new(f"Baum_{kind}_organisch")
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

bpy.ops.wm.open_mainfile(filepath=SRC)
kinds = {}
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("Baum_") and o.data:
        old = o.data.name.split(".")[0]
        kind = "Zypresse" if "Zypresse" in old else ("Pinie" if "Pinie" in old else "Olive")
        if kind not in kinds:
            mats = [m for m in o.data.materials]
            new = make_tree(kind, 7 + len(kinds))
            for m in mats: new.materials.append(m)
            kinds[kind] = new
        o.data = kinds[kind]
print("BAUM: Arten ersetzt", list(kinds), flush=True)
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", export_cameras=False)
print("fertig", OUT, flush=True)
