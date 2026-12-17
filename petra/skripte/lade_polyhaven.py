"""Lädt CC0-Texturen von Poly Haven (1k JPG) und legt sie als Petra-Materialien ab.

Lizenz: CC0 (https://polyhaven.com/license). Quelle je Material: polyhaven.com/a/<id>.
Run:  python3 -I lade_polyhaven.py
Out:  viewer/tex/petra_<name>.jpg (Farbe), petra_<name>_n.jpg (Normal, OpenGL), petra_<name>_r.jpg (Rauheit)
"""
import os, json, urllib.request, io
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "viewer", "tex")
MAP = {
    "sandstein":      "red_sandstone_wall",
    "sandstein_band": "old_sandstone_02",
    "pflaster":       "red_sandstone_pavement",
    "putz":           "white_plaster_rough_01",
    "gelaende":       "sand_01",
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Petra-Modell/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def save_jpg(data, path):
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im.thumbnail((512, 512))
    im.save(path, quality=90)


for name, asset in MAP.items():
    files = json.loads(get(f"https://api.polyhaven.com/files/{asset}"))
    for key, suffix in [("Diffuse", ""), ("nor_gl", "_n"), ("Rough", "_r")]:
        url = files[key]["1k"]["jpg"]["url"]
        save_jpg(get(url), os.path.join(OUT, f"petra_{name}{suffix}.jpg"))
    print("ok", name, "<-", asset)
