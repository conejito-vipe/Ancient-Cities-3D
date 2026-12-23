"""Verbindet die Straßenachsen: Pflasterflächen entlang aller Straßenachsen (ca. alle 3 m),
damit Kreuzungen, Knicke und Enden zusammenpassen. Nur Nachbearbeitung auf Stufe H.
Aufruf: python3 -I strassen_verbinden.py <eingabe.blend> <ausgabeordner>
Quelle der Achsen: daten/ephesus_alles_komplett_v5.json (Schlüssel road_axes)."""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SRC, OUT = sys.argv[sys.argv.index("--") + 1:][:2] if "--" in sys.argv else (sys.argv[-2], sys.argv[-1])
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "daten", "ephesus_alles_komplett_v5.json")
J = json.load(open(DATA, encoding="utf-8"))["ephesus_3d_master"]

bpy.ops.wm.open_mainfile(filepath=SRC)
dg = bpy.context.evaluated_depsgraph_get()
terr = bpy.data.objects["Gelaende"]
bvh = BVHTree.FromObject(terr, dg)

def ground(x, y):
    hit = bvh.ray_cast(Vector((x, y, 200.0)), Vector((0, 0, -1)))
    return hit[0].z if hit[0] is not None else None

# Material der vorhandenen Straßenfläche übernehmen
mat = None
for o in bpy.data.objects:
    if o.name.startswith("ROAD_") and o.data.materials:
        mat = o.data.materials[0]; break

bm = bmesh.new(); n_quads = 0; step = 3.0
for r in J["road_axes"]:
    hw = r["width_m"] / 2 + 0.6
    pts = [(p["x"], p["y"]) for p in r["waypoints_local"]]
    samples = []
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        L = math.hypot(bx - ax, by - ay); k = max(int(L / step), 1)
        for i in range(k): samples.append((ax + (bx - ax) * i / k, ay + (by - ay) * i / k, (bx - ax) / max(L, 1e-9), (by - ay) / max(L, 1e-9)))
    samples.append((pts[-1][0], pts[-1][1], 1.0, 0.0))
    for x, y, dx, dy in samples:
        z = ground(x, y)
        if z is None: continue
        nx, ny = -dy * hw, dx * hw          # Querrichtung
        ex, ey = dx * step * 0.6, dy * step * 0.6  # Überlappung in Längsrichtung
        corners = [(x + nx + ex, y + ny + ey), (x - nx + ex, y - ny + ey), (x - nx - ex, y - ny - ey), (x + nx - ex, y + ny - ey)]
        vs = [bm.verts.new((cx, cy, z + 0.06)) for cx, cy in corners]
        try: bm.faces.new(vs)
        except ValueError: pass
        n_quads += 1

me = bpy.data.meshes.new("STRASSE_VERBINDUNG"); bm.to_mesh(me); bm.free()
if mat: me.materials.append(mat)
for p in me.polygons: p.use_smooth = False
ob = bpy.data.objects.new("STRASSE_VERBINDUNG", me); bpy.context.collection.objects.link(ob)
print(f"VERBINDUNG: {n_quads} Flächen", flush=True)

os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", export_cameras=False)
print("fertig", OUT, flush=True)
