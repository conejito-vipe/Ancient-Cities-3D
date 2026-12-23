import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix

# Stufe G: Wohnhäuser mit mehr Typen (Punkt 3 aus 02).
# Ersetzt die 320 schematischen Häuser aus Stufe C durch vier Typen:
#   flat (Flachdach mit Brüstung), gable_side (Giebel quer), shop (Laden mit Markise),
#   balcony (zweigeschossig mit Balkon). Position und Drehung bleiben erhalten.
# Aufruf: python3 -I build_stufe_g.py build <ausgabeordner>
OUT = sys.argv[-1]; SP = os.path.dirname(os.path.abspath(__file__)) + os.sep
SRC = os.path.join(SP, "..", "modell", "ephesos_stufe_f.blend")

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(SRC)); sc = bpy.context.scene
exec(compile(open(SP + "kit_b.py").read(), "kit", "exec"))
for k in list(MAT):
    old = bpy.data.materials.get("D_" + k); new = MAT[k]
    if old is not None and old is not new: MAT[k] = old; bpy.data.materials.remove(new)

if "plaster" not in MAT: MAT["plaster"] = bpy.data.materials["D_plaster"]   # Putz-Material aus Stufe C

# Wand- und Dachobjekte einsammeln (paarweise über gleiche Position)
walls, roofs = {}, {}
for o in bpy.data.objects:
    if not o.name.startswith("Haus") or o.type != "MESH": continue
    key = (round(o.location.x, 3), round(o.location.y, 3), round(o.location.z, 3))
    if o.data.name.startswith("HausW"): walls[key] = o
    elif o.data.name.startswith("HausR"): roofs[key] = o
pairs = [(k, walls[k], roofs.get(k)) for k in walls]
print("Häuser gefunden:", len(pairs))

C_ = C("Wohnhaeuser_G")
for key, wall, roof in pairs:
    rz = wall.rotation_euler.z; w, d, h = wall.dimensions.x, wall.dimensions.y, wall.dimensions.z
    base = Vector(key)
    for ob in ([wall] + ([roof] if roof else [])):
        bpy.data.objects.remove(ob, do_unlink=True)
    rng = random.Random(int(abs(key[0] * 7 + key[1] * 13)) % 100000)
    kind = rng.choice(["flat", "gable_side", "shop", "balcony"])

    B = newB()
    if kind == "flat":
        cube(B["plaster"], 0, 0, h / 2, w, d, h)
        for sx, sy, lx, ly in [(w, 0.4, 0, d / 2 - 0.2), (w, 0.4, 0, -d / 2 + 0.2), (0.4, d, w / 2 - 0.2, 0), (0.4, d, -w / 2 + 0.2, 0)]:
            cube(B["plaster"], lx, ly, h + 0.4, sx, sy, 0.8)
        cube(B["terra"], 0, 0, h + 0.85, w - 0.6, d - 0.6, 0.12)
    elif kind == "gable_side":
        cube(B["plaster"], 0, 0, h / 2, w, d, h)
        prism_xz(B["terra"], [(-d / 2 - .4, h), (d / 2 + .4, h), (0, h + 1.8)], -w / 2 - .4, w / 2 + .4)
    elif kind == "shop":
        cube(B["plaster"], 0, 0, h / 2, w, d, h)
        cube(B["marble"], 0, -d / 2 - 0.05, 1.2, w * 0.8, 0.3, 2.4)                 # Ladenfront
        cube(B["dark"], 0, -d / 2 - 0.12, 2.5, w * 0.7, 0.05, 0.4)                    # Öffnung
        cube(B["terra"], 0, -d / 2 - 0.6, 2.7, w * 0.9, 1.2, 0.15)                    # Markise
        cube(B["stone"], 0, -d / 2 - 0.1, 2.9, w * 0.85, 0.12, 0.35)                  # Schriftband
        prism_xz(B["terra"], [(-w / 2 - .4, h), (w / 2 + .4, h), (0, h + 1.8)], -d / 2 - .4, d / 2 + .4)
    else:  # balcony: zweigeschossig
        h2 = h * 1.5
        cube(B["plaster"], 0, 0, h2 / 2, w, d, h2)
        cube(B["dark"], 0, -d / 2 - 0.5, h2 * 0.62, w * 0.7, 1.0, 0.18)             # Balkonplatte
        for lx in (-w * 0.3, w * 0.3):
            cube(B["dark"], lx, -d / 2 - 0.9, h2 * 0.62 - 0.6, 0.08, 0.08, 1.0)      # Stützen
        prism_xz(B["terra"], [(-w / 2 - .4, h2), (w / 2 + .4, h2), (0, h2 + 1.8)], -d / 2 - .4, d / 2 + .4)

    hold = holder(f"Haus_{kind}_{len(pairs)}", base.x, base.y, base.z, -math.degrees(rz), C_)
    emit(f"Haus_{kind}", B, hold, C_)

bpy.context.view_layer.update()
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ephesos_stufe_g.blend"))
try: bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_g.glb"), export_format="GLB", export_cameras=False)
except Exception as ex: print("GLTF-Fehler:", ex)
print("fertig:", OUT)
