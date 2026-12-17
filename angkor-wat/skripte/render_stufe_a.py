"""Vorschau-Renderings für Stufe A. Aufruf: python3 skripte/render_stufe_a.py [SAMPLES]"""
import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
BLEND = os.path.join(ROOT, "modell", "angkor_wat_stufe_a.blend")
REND = os.path.join(ROOT, "renderings")
SAMPLES = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 24
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.resolution_x = 1280; sc.render.resolution_y = 720
os.makedirs(REND, exist_ok=True)
for cam, tag in [("CAM_AW_03_AERIAL_QUINCUNX", "uebersicht"), ("CAM_AW_02_MOAT_CAUSEWAY_APPROACH", "dammweg")]:
    sc.camera = bpy.data.objects[cam]
    sc.render.filepath = os.path.join(REND, f"stufe_a_{tag}.png")
    bpy.ops.render.render(write_still=True)
    print("gerendert:", tag)
