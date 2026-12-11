import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

# Stufe H: Innenräume Celsus-Bibliothek und Odeon (Punkt 2 aus 02, Innenräume).
# Die Gebäude sind Blockouts. Hier wird je ein Innenraum ausgeschnitten (Boolean DIFFERENCE),
# mit Eingangsöffnung versehen und mit Boden und Ausstattung gefüllt.
# Maße: Celsus-Hauptsaal 16,7 x 10,9 m, Boden ~17,0 m, Decke ~26,5 m (JSON, EP_01).
#       Odeon: Außenmaß 46 x 34 m (Stufe-G-Modell), Bodenhöhe ~52,6 m (Blick "Odeon, Innenraum").
# Aufruf: python3 -I build_stufe_h.py build <ausgabeordner>
OUT = sys.argv[-1]; SP = os.path.dirname(os.path.abspath(__file__)) + os.sep
SRC = os.path.join(SP, "..", "modell", "ephesos_stufe_g.blend")

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(SRC)); sc = bpy.context.scene
exec(compile(open(SP + "kit_b.py").read(), "kit", "exec"))
for k in list(MAT):
    old = bpy.data.materials.get("D_" + k); new = MAT[k]
    if old is not None and old is not new: MAT[k] = old; bpy.data.materials.remove(new)
if "plaster" not in MAT: MAT["plaster"] = bpy.data.materials["D_plaster"]

def box_obj(name, cx, cy, cz, sx, sy, sz):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o); return o

def cut_building(prefix, cavity, door):
    """Schneidet Hohlraum und Tür aus allen Mesh-Teilen mit dem Präfix."""
    cutters = [box_obj("CUT_" + prefix, *cavity), box_obj("CUT_door_" + prefix, *door)]
    targets = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(prefix) and "CUT_" not in o.name]
    n = 0
    for o in targets:
        if o.data.users > 1: o.data = o.data.copy()          # Mehrfachnutzung der Mesh-Daten aufheben
        for ct in cutters:
            mod = o.modifiers.new("cut", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = ct; mod.solver = "EXACT"
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.modifier_apply(modifier=mod.name)
        n += 1
    for ct in cutters: bpy.data.objects.remove(ct, do_unlink=True)
    print(f"{prefix}: {n} Teile geschnitten")
    return targets

def interior_group(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c

# ---------- Celsus ----------
# Hauptsaal: x ±8.35, y ±5.45, z 17.0 bis 26.5; Tür an der Ostseite (+x), 3 m breit, 6 m hoch
def cut_street_gap():
    """Durchgang in der Kuretenstraßen-Bebauung vor der Celsus-Bibliothek (x 9 bis 17, y ±3, z ab 16). Säulen bleiben."""
    import re
    X0, X1, Y0, Y1, Z0 = 9.0, 17.0, -3.0, 3.0, 16.0
    targets = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Kuretenstrasse_") and not re.match(r"Kuretenstrasse_s\d", o.name)]
    n = 0
    for o in targets:
        if o.data.users > 1: o.data = o.data.copy()
        bm = bmesh.new(); bm.from_mesh(o.data)
        inside = lambda p: X0 <= p.x <= X1 and Y0 <= p.y <= Y1 and p.z >= Z0
        faces = [f for f in bm.faces if inside(o.matrix_world @ f.calc_center_median())]
        if faces:
            bmesh.ops.delete(bm, geom=faces, context="FACES"); n += 1
        bm.to_mesh(o.data); bm.free(); o.data.update()
    print(f"Gasse: {n} von {len(targets)} Teilen geöffnet")
cut_street_gap()
cut_building("Celsus", (0, 0, 21.75, 16.7, 10.9, 9.5), (9.0, 0, 20.4, 3.0, 5.0, 8.0))   # Portal in der Fassade x 7.5 bis 10.5, z 16.4 bis 24.4

C_c = interior_group("Innenraum_Celsus")
B = newB()
cube(B["marble"], 0, 0, 17.1, 16.7, 10.9, 0.2)                 # Boden (Marmor)
for x in (-6.0, -2.0, 2.0, 6.0):                                # vier Nischenstatuen an der Südwand
    cube(B["marble"], x, -4.9, 17.3, 0.9, 0.5, 0.4)             # Sockel
    statue(B, x, -4.9, 17.5, 2.2)
for x in (-6.0, -2.0, 2.0, 6.0):                                # Gegenseite Nordwand
    cube(B["marble"], x, 4.9, 17.3, 0.9, 0.5, 0.4)
    statue(B, x, 4.9, 17.5, 2.2)
for y in (-3.6, 0.0, 3.6):                                       # Säulenreihen als Stützen
    for x in (-7.2, 7.2):
        cyl(B["marble"], x * 0.55, y, 21.1, 0.45, 0.42, 8.0, 14)   # Mitte = Höhe/2 über Boden
emit("Celsus_Innen", B, holder("Celsus_Innen_Halter", 0, 0, 0, 0, C_c), C_c)

# ---------- Odeon ----------
# Zuschauerraum: Innenmaß ca. 32 x 38 m, Boden 52,6 m, Decke bis 64 m; Eingang an der Südseite (-y)
cut_building("Odeon", (430.2, -255.3, 58.3, 32.0, 38.0, 11.4), (430.2, -255.3 - 19.0, 54.5, 6.0, 4.0, 5.0))

# Zentraler Raum: Sitzmasse im Inneren entfernen, nur die Randbereiche bleiben
cut_building("Odeon", (430.2, -255.3, 58.5, 26.0, 34.0, 11.0), (0.0, 0.0, -500.0, 0.1, 0.1, 0.1))

# Mittelgang durch die Sitzreihen (8 m breit, bis 60 m Höhe), vom Eingang bis zur Bühne
cut_building("Odeon", (430.2, -255.3, 56.5, 8.0, 40.0, 7.0), (0.0, 0.0, -500.0, 0.1, 0.1, 0.1))

C_o = interior_group("Innenraum_Odeon")
B = newB()
cube(B["stone"], 430.2, -255.3, 52.7, 32.0, 38.0, 0.25)          # Boden (Stein)
for i in range(6):                                              # Sitzstufen in Halbkreis-Annäherung
    r = 14.0 + i * 2.6
    w = 26.0 - i * 1.5                                          # Stufenbreite; der Mittelgang (8 m) bleibt frei
    yy, zz = -255.3 + 4.0 + i * 0.7, 52.7 + 0.2 + i * 0.45
    for side in (-1, 1):
        cube(B["stone"], 430.2 + side * (4.0 + (w - 8.0) / 4.0), yy, zz, (w - 8.0) / 2.0, 1.6, 0.5)
CX, CY = 430.2, -241.3                                           # Mitte der Bühne
for i in range(5):                                              # fünf Sitzreihen, Radius wächst, Höhe steigt
    r = 9.0 + 2.2 * i; z0 = 52.9 + 0.5 * i
    for k in range(int(r * 1.6)):
        a = math.radians(200 + 140 * (k + 0.5) / int(r * 1.6))  # Süd-Halbkreis (Zuschauer blicken nach Norden)
        x, y = CX + r * math.cos(a), CY + r * math.sin(a)
        if abs(x - 430.2) < 4.0: continue                         # Mittelgang frei lassen
        cube(B["stone"], x, y, z0 + 0.25, 1.5, 1.5, 0.5)
cube(B["marble"], CX, CY, 52.9 + 0.6, 16.0, 4.0, 1.2)              # Bühnenpodest
for x in (-9.0, 9.0):                                            # Bühnenstützen
    cyl(B["marble"], 430.2 + x, -255.3 + 14.0, 52.9 + 3.25, 0.4, 0.4, 6.5, 14)
emit("Odeon_Innen", B, holder("Odeon_Innen_Halter", 0, 0, 0, 0, C_o), C_o)

bpy.context.view_layer.update()
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_h.blend"))
try: bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_h.glb"), export_format="GLB", export_cameras=False)
except Exception as ex: print("GLTF-Fehler:", ex)
print("fertig:", OUT)
