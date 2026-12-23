"""Vorschau-Renderings. Aufruf: python3 skripte/render_vorschau.py -- [a|b|c|d] [SAMPLES]
STUFE: a, b, c oder d (Standard d). Schreibt renderings/stufe_<x>_<ansicht>.png."""
import bpy, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
args = [a for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else sys.argv[1:]
STAGE = next((a for a in args if a in ("a", "b", "c", "d")), "d")
SAMPLES = next((int(a) for a in args if a.isdigit()), 24)
BLEND = os.path.join(ROOT, "modell", f"angkor_wat_stufe_{STAGE}.blend")
REND = os.path.join(ROOT, "renderings")
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.resolution_x = 1280; sc.render.resolution_y = 720
# Nahansicht: Zentralheiligtum von Südwesten, außerhalb der Galerie
cd = bpy.data.cameras.new("CAM_NAH_ZENTRUM"); cd.lens = 35; cd.clip_end = 4000
co = bpy.data.objects.new("CAM_NAH_ZENTRUM", cd); co.location = (-200, -170, 96)
co.rotation_euler = (Vector((0, 0, 92)) - co.location).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(co)
os.makedirs(REND, exist_ok=True)
for cam, tag in [("CAM_AW_03_AERIAL_QUINCUNX", "uebersicht"), ("CAM_AW_02_MOAT_CAUSEWAY_APPROACH", "dammweg"), ("CAM_NAH_ZENTRUM", "zentrum")]:
    if cam not in bpy.data.objects: continue
    sc.camera = bpy.data.objects[cam]
    sc.render.filepath = os.path.join(REND, f"stufe_{STAGE}_{tag}.png")
    bpy.ops.render.render(write_still=True)
    print("gerendert:", STAGE, tag)
