# Details 7: (1) manuell eingefuegte Mauer zwischen Kuretenstrasse und Marmorstrasse entfernen (Nutzerwunsch),
#            (2) Arkadiane_Dach-1 war gegenueber Dach1 verkehrt geneigt (hoch an der Strasse, tief an der Wand): Neigung spiegeln.
# EN: remove the hand-added connecting wall; the Arkadiane roof on the -1 side sloped the wrong way (gap above the cornice) - mirror its slope from the +1 side.
# Aufruf: python3 -I details_7.py -- <modellordner>
import bpy, sys, os
from mathutils import Vector
from mathutils.kdtree import KDTree
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
for n in ("Mauer_Verbindung_stone", "Mauer_Verbindung_terra"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True); print("GELOESCHT", n)
W = lambda o: [o.matrix_world @ v.co for v in o.data.vertices]
def kd(o):
    vs = [Vector((p.x, p.y, 0)) for p in W(o)]; k = KDTree(len(vs)); [k.insert(p, i) for i, p in enumerate(vs)]; k.balance(); return k
def side(o, kg, kw): return ["g" if kg.find(Vector((p.x, p.y, 0)))[2] < kw.find(Vector((p.x, p.y, 0)))[2] else "w" for p in W(o)]
r1, r2 = bpy.data.objects["Arkadiane_Dach1_terra"], bpy.data.objects["Arkadiane_Dach-1_terra"]
g1, w1 = kd(bpy.data.objects["Arkadiane_Gebaelk1_marble"]), kd(bpy.data.objects["Arkadiane_Wand1_marble"])
g2, w2 = kd(bpy.data.objects["Arkadiane_Gebaelk-1_marble"]), kd(bpy.data.objects["Arkadiane_Wand-1_marble"])
p1, p2 = W(r1), W(r2); s1, s2 = side(r1, g1, w1), side(r2, g2, w2)
def mean_z(pts, sd, t, x, win=0.6):
    z = [p.z for p, s in zip(pts, sd) if s == t and abs(p.x - x) < win]; return sum(z) / len(z) if z else None
if r2.data.users > 1: r2.data = r2.data.copy()
inv = r2.matrix_world.inverted(); n = 0
for v, p, t in zip(r2.data.vertices, p2, s2):
    m_old = mean_z(p2, s2, t, p.x); m_ref = mean_z(p1, s1, t, p.x)
    if m_old is None or m_ref is None: continue
    # +1-Seite: Strassenseite 'g' liegt tief, Wandseite 'w' hoch. -1-Seite wird auf deren Mittelwerte gesetzt, Schichtdicke bleibt
    w = Vector((p.x, p.y, m_ref + (p.z - m_old))); v.co = inv @ w; n += 1
r2.data.update(); print("DACH-1 gespiegelt", n, "von", len(p2), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", use_visible=True)
print("FERTIG", flush=True)
