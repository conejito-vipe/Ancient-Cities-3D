"""Athen-Viewer: baut europa/athen/viewer/index.html aus der Vorlage index.template.html.

Aufruf aus dem Repo-Wurzelordner (nach build_stufe_b.py build):
    python3 europa/athen/skripte/build_viewer.py

Erzeugt in europa/athen/viewer/:
    index.html          Viewer (Vorlage + Ansichten)
    views.json          Kameraansichten in glTF-Koordinaten (Y = Höhe)
    model.b64.txt       gzip + base64 der Stufe-B-glb
    tex/                triplanare Texturen (ambientCG, CC0), aus daten/texturen kopiert
Koordinaten: Blender (x Ost, y Nord, z Höhe) -> glTF (x, z, -y).
"""
import base64
import gzip
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.normpath(os.path.join(HERE, ".."))
VIEW_DIR = os.path.join(CITY, "viewer")
GLB = os.path.join(CITY, "modell", "athen_stufe_b.glb")
TEX_SRC = os.path.join(CITY, "daten", "texturen")

# Ansichten in lokalen Koordinaten: (Kamera p, Blickziel t)
VIEWS_LOCAL = {
    "Gesamtstadt": ((-1100, -1000, 1000), (100, 60, 60)),
    "Akropolis": ((-420, -160, 300), (0, 0, 156)),
    "Parthenon": ((-95, -80, 172), (0, 0, 162)),
    "Propylaeen": ((-170, -30, 165), (-96.5, 22, 152)),
    "Agora": ((-320, 180, 130), (-330, 400, 62)),
    "Theater": ((230, -260, 110), (96.5, -122, 118)),
    "Olympieion": ((640, -330, 120), (562, -244, 86)),
    "Hadrian": ((60, 330, 95), (-52.6, 410.7, 72)),
    "Hephaisteion": ((-380, 330, 100), (-456, 455, 68)),
}


def to_gl(v):
    x, y, z = v
    return [round(x, 2), round(z, 2), round(-y, 2)]


def main():
    views = {k: {"p": to_gl(p), "t": to_gl(t)} for k, (p, t) in VIEWS_LOCAL.items()}
    json.dump(views, open(os.path.join(VIEW_DIR, "views.json"), "w", encoding="utf-8"), ensure_ascii=False)

    tpl = open(os.path.join(VIEW_DIR, "index.template.html"), encoding="utf-8").read()
    html = tpl.replace("__VIEWS__", json.dumps(views, ensure_ascii=False))
    open(os.path.join(VIEW_DIR, "index.html"), "w", encoding="utf-8").write(html)

    raw = open(GLB, "rb").read()
    payload = base64.b64encode(gzip.compress(raw, 9)).decode("ascii")
    open(os.path.join(VIEW_DIR, "model.b64.txt"), "w", encoding="ascii").write(payload)

    tex_dir = os.path.join(VIEW_DIR, "tex")
    os.makedirs(tex_dir, exist_ok=True)
    # Viewer-Art -> Textur-Set aus daten/texturen (ambientCG CC0, 512 px)
    mapping = {"marble": "marble", "stone": "rock_light", "terrain": "ground", "boden": "ground",
               "paving": "gravel", "plaster": "plaster", "tile": "tiles", "brick": "rock_dark"}
    for kind, src in mapping.items():
        shutil.copyfile(os.path.join(TEX_SRC, f"{src}_color.jpg"), os.path.join(tex_dir, f"tex_{kind}.jpg"))
        shutil.copyfile(os.path.join(TEX_SRC, f"{src}_normal.jpg"), os.path.join(tex_dir, f"tex_{kind}_n.jpg"))
        shutil.copyfile(os.path.join(TEX_SRC, f"{src}_rough.jpg"), os.path.join(tex_dir, f"tex_{kind}_r.jpg"))
    print("Viewer gebaut:", os.path.join(VIEW_DIR, "index.html"), f"({len(payload) / 1e6:.1f} MB Payload)")


if __name__ == "__main__":
    main()
