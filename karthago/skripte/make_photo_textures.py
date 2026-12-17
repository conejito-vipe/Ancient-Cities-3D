"""Erzeugt Foto-Texturen aus lizenzierten Fotos (CC BY-SA 4.0, Carole Raddato, siehe daten/bilder/LIZENZEN.md).
Ausgabe: tex/stele_* (color, normal, rough). Abgeleitete Texturen stehen unter CC BY-SA 4.0.
Aufruf: python3 -I skripte/make_photo_textures.py   (numpy, Pillow)"""
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
IMG, OUT = os.path.join(ROOT, "daten", "bilder"), os.path.join(ROOT, "tex")
N = 512

# (Name, Datei, Ausschnitt x0, y0, x1, y1 in Pixeln der Datei, Normalstärke, vertikal spiegeln und anfügen)
SETS = [
    ("stele", "raddato_tophet_54791741816.jpg", (900, 1320, 1100, 1520), 2.0, False),        # Kalksteinfläche einer Stele
    # Thermenfoto (raddato_thermen_54791037014.jpg) getestet: Mauerflächen zu klein und im Schatten, als Textur ungeeignet.
]


def seamless(a):
    """Kachelbar machen: um halbe Größe verschobene Kopie mit weicher Maske einblenden."""
    h, w = a.shape[:2]
    y = np.abs(np.linspace(-1, 1, h))[:, None]; x = np.abs(np.linspace(-1, 1, w))[None, :]
    m = np.clip(1 - np.maximum(x, y), 0, 1) ** 0.7                 # 1 in der Mitte, 0 am Rand
    b = np.roll(np.roll(a, h // 2, 0), w // 2, 1)
    return a * m[..., None] + b * (1 - m[..., None])


def normal(h, s):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s
    n = np.stack([-dx, dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)


for name, f, box, s, mirror in SETS:
    im = Image.open(os.path.join(IMG, f)).convert("RGB").crop(box)
    if mirror:                                                      # flachen Ausschnitt durch Spiegelung quadratisch machen
        w, h = im.size; m = Image.new("RGB", (w, 2 * h)); m.paste(im, (0, 0))
        m.paste(im.transpose(Image.FLIP_TOP_BOTTOM), (0, h)); im = m
    side = min(im.size); im = im.crop((0, 0, side, side))           # quadratisch, ohne Verzerrung
    im = im.resize((N, N), Image.LANCZOS)
    a = seamless(np.asarray(im).astype(float))
    lum = a.mean(-1) / 255.0
    blur = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24))).astype(float) / 255
    a = a / (blur[..., None] + 0.2) * (blur.mean() + 0.2)          # großflächige Licht- und Schattenverläufe abschwächen
    hgt = lum - blur                                                # Höhe aus feinem Helligkeitsrelief
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, f"{name}_color.jpg"), quality=90)
    Image.fromarray(normal(hgt * 8, s)).save(os.path.join(OUT, f"{name}_normal.png"))
    Image.fromarray((np.clip(0.8 + 0.4 * (0.5 - lum), 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, f"{name}_rough.jpg"), quality=90)
    print("ok", name)
