"""Lädt CC0-Texturen von ambientCG (1K-JPG), färbt sie auf die Farben der Datei und schreibt
modell/tex/<name>_color.jpg, <name>_rough.jpg, <name>_normal.jpg (512 px).

Aufruf: python3 skripte/prepare_textures.py
Quelle und Lizenz je Set: daten/QUELLEN_UND_ANNAHMEN.md (ambientCG, CC0 1.0).
"""
import io, json, os, subprocess, zipfile
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
CACHE = os.path.join(ROOT, "daten", "texturen", "_cache")   # Downloads, in .gitignore
OUT = os.path.join(ROOT, "modell", "tex")
J = json.load(open(os.path.join(ROOT, "daten", "angkor_wat_daten_v5.json"), encoding="utf-8"))["ephesus_3d_master"]
MAT = {m["id"]: m for m in J["pbr_materials"]}

# name: (ambientCG-Set, Farbe aus der Datei oder None, Quelle der Farbe)
SETS = {
    "sandstein": ("Bricks084", MAT["MAT_SANDSTONE_ANGKOR_GREY"]["base_color_rgb"]),
    "laterit":   ("Rock061",   MAT["MAT_LATERITE_KHMER"]["base_color_rgb"]),
    "stuck":     ("Plaster001", MAT["MAT_PLASTER_STUCCO_KHMER"]["base_color_rgb"]),
    "relief":    ("Plaster003", MAT["MAT_SANDSTONE_ANGKOR_GREY"]["base_color_rgb"]),
    "flora":     ("Grass004",  MAT["MAT_TROPICAL_JUNGLE_FLORA"]["base_color_rgb"]),
    "boden":     ("Ground054", MAT["MAT_SANDSTONE_ANGKOR_GREY"]["base_color_rgb"]),
}
SIZE = 512

def fetch(set_id):
    os.makedirs(CACHE, exist_ok=True)
    zpath = os.path.join(CACHE, f"{set_id}_1K-JPG.zip")
    if not os.path.exists(zpath):
        url = f"https://ambientcg.com/get?file={set_id}_1K-JPG.zip"
        subprocess.run(["curl", "-sfL", "-o", zpath, url], check=True, timeout=600)   # curl folgt der Weiterleitung
    return zipfile.ZipFile(zpath)

def member(zf, suffix):
    return next(n for n in zf.namelist() if n.endswith(suffix))

def load(zf, suffix):
    return Image.open(io.BytesIO(zf.read(member(zf, suffix)))).convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)

os.makedirs(OUT, exist_ok=True)
for name, (set_id, target) in SETS.items():
    zf = fetch(set_id)
    col = np.asarray(load(zf, "_Color.jpg")).astype(np.float32) / 255
    mean = col.reshape(-1, 3).mean(0)
    tint = np.clip(np.array(target) / mean, 0.0, 1.6)        # Mittelwert wird auf die Datei-Farbe gezogen
    col = np.clip(col * tint, 0, 1)
    Image.fromarray((col * 255).astype(np.uint8)).save(os.path.join(OUT, f"{name}_color.jpg"), quality=88)
    load(zf, "_Roughness.jpg").convert("L").save(os.path.join(OUT, f"{name}_rough.jpg"), quality=88)
    load(zf, "_NormalGL.jpg").save(os.path.join(OUT, f"{name}_normal.jpg"), quality=88)
    print(f"{name:9s} <- {set_id}  Tönung {np.round(tint, 2)}")
