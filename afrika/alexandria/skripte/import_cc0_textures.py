"""Übernimmt CC0-Materialsets von ambientCG (1K-JPG) in viewer/tex/ als tex_<art>.jpg, _n.jpg, _r.jpg (1024 px).

Aufruf: python3 skripte/import_cc0_textures.py <Ordner mit entpackten Sets>
Die Sets lädt man von https://ambientcg.com/get?file=<ID>_1K-JPG.zip und entpackt jedes in einen Unterordner <ID>.
Lizenz und Zuordnung: daten/texturen/LIZENZ.md
"""
import glob
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "viewer", "tex")
SETS = {   # Materialart im Viewer -> ambientCG-ID
    "marble": "Marble012",
    "stone": "Bricks084",
    "granite": "Granite005A",
    "plaster": "Plaster001",
    "paving": "PavingStones153",
    "terrain": "Ground109",
    "brick": "Bricks085",
    "tile": "RoofingTiles006",
    "boden": "Travertine009",
}


def pick(folder, key):
    f = sorted(glob.glob(os.path.join(folder, f"*_{key}.jpg")))
    if not f:
        raise SystemExit(f"fehlt: {folder} {key}")
    return f[0]


def main(src):
    os.makedirs(OUT, exist_ok=True)
    for art, aid in SETS.items():
        d = os.path.join(src, aid)
        for key, suffix in (("Color", ""), ("NormalGL", "_n"), ("Roughness", "_r")):
            im = Image.open(pick(d, key)).convert("RGB" if key != "Roughness" else "L")
            im = im.resize((1024, 1024), Image.LANCZOS)
            im.save(os.path.join(OUT, f"tex_{art}{suffix}.jpg"), quality=85, optimize=True)
        print(art, "<-", aid)


if __name__ == "__main__":
    main(sys.argv[1])
