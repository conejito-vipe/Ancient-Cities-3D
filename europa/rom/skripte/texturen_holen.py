"""Lädt CC0-Texturen von ambientCG (1K-JPG) und legt Color, NormalGL und Roughness als 512-px-JPG ab.

Lizenz: CC0 (ambientCG, keine Nennungspflicht). Quelle: https://ambientcg.com/
Ausgabe: europa/rom/modell/textures/<MAT_ID>_{color,normal,rough}.jpg
"""
import io
import os
import urllib.request
import zipfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "modell", "textures"))
SETS = {
    "MAT_TRAVERTINE_ROMAN": "Travertine001",
    "MAT_BRICK_OPUS_LATERICIUM": "Bricks060",
    "MAT_MARBLE_WHITE_CARRARA": "Marble001",   # hell; Marble006 war fast schwarz (Mittel 25/25/25)
    "MAT_MARBLE_COLORED_IMPERIAL": "Marble012",
    "MAT_BASALT_SELCIO_PAVEMENT": "PavingStones141",
    "MAT_PLASTER_ROMAN": "Plaster001",
    "GELAENDE_GROUND": "Ground037",   # nur im Viewer (Gelände-Textur), Blender-Modell nutzt MAT_BASALT
}
KIND = {"Color": "color", "NormalGL": "normal", "Roughness": "rough"}


def main():
    os.makedirs(OUT, exist_ok=True)
    for mid, asset in SETS.items():
        url = f"https://ambientcg.com/get?file={asset}_1K-JPG.zip"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=120).read()
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for name in z.namelist():
                for key, short in KIND.items():
                    if f"_{key}." in name and name.lower().endswith(".jpg"):
                        im = Image.open(io.BytesIO(z.read(name))).convert("RGB").resize((512, 512))
                        im.save(os.path.join(OUT, f"{mid}_{short}.jpg"), quality=88)
        print(mid, asset, "ok")


if __name__ == "__main__":
    main()
