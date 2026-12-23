"""Relief-Texturen je Szene aus den Fotos in daten/relief_foto/ (Lizenzen: daten/relief_foto/LIZENZEN.md).

Je Foto: quadratischer Ausschnitt aus der Mitte, 512 px, teilweise entsättigt und zum Sandstein-Ton
der Datei hin getönt, Normal-Map aus der Helligkeit (Annahme), konstante Rauheit 0,72.
Ausgabe: modell/tex/relief_<motiv>_{color,normal,rough}.jpg
Aufruf: python3 skripte/prepare_relief_textures.py
"""
import os
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "daten", "relief_foto")
OUT = os.path.join(ROOT, "modell", "tex")
FILES = {
    "kurukshetra": "kurukshetra_anandajoti_ccby30.jpg",
    "lanka": "lanka_photodharma_ccby20.jpg",
    "prozession": "prozession_gunther_ccbysa40.jpg",
    "himmel_hoelle": "himmel_hoelle_peterpak_ccby20.jpg",
    "milchozean": "milchozean_markalexander100_ccbysa30.jpg",
    "vishnu_asura": "vishnu_asura_gunther_ccbysa40.jpg",
    "deva_asura": "agni_nashorn_gunther_ccbysa40.jpg",
    "bana": "bana_militaerorchester_gunther_ccbysa40.jpg",
}
SAND = np.array([0.62, 0.576, 0.494]) ** 0.5   # Sandstein-Farbe der Datei (wie relieffoto)
N = 512

def square(im):
    w, h = im.size; s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((N, N), Image.LANCZOS)

for key, fn in FILES.items():
    im = square(Image.open(os.path.join(SRC, fn)).convert("RGB"))
    a = np.asarray(im).astype(float) / 255.0
    lum = a @ np.array([0.299, 0.587, 0.114])
    grey = np.repeat(lum[..., None], 3, axis=2)
    col = 0.5 * a + 0.5 * grey                       # 50 % entsättigt, Farbreste bleiben sichtbar
    col = col / max(col.mean(), 1e-6) * SAND * 0.55 + col * 0.45
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, f"relief_{key}_color.jpg"), quality=88)
    h = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float) / 255.0
    gx = np.gradient(h, axis=1) * 6.0; gy = np.gradient(h, axis=0) * 6.0
    n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(os.path.join(OUT, f"relief_{key}_normal.jpg"), quality=90)
    Image.fromarray(np.full((64, 64), int(0.72 * 255), np.uint8)).save(os.path.join(OUT, f"relief_{key}_rough.jpg"))
    print("ok", key)
