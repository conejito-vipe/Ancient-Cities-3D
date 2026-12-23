#!/usr/bin/env python3
"""Downloads the CC0 textures (Poly Haven, ambientCG) for the Pompeii viewer and writes viewer/tex/tex_<kind>{,_n,_r}.jpg.
Colour maps are levelled to one mean brightness: the hue comes from the vertex colours of the model (keep=0) or partly from the texture (keep>0)."""
import io, json, os, subprocess, zipfile
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "viewer", "tex")
PH = {"dach": ("clay_roof_tiles_02", 1024, .25), "lava": ("volcanic_rock_tiles", 1024, .3), "bruch": ("stone_wall_04", 1024, .5),
      "tuff": ("rock_wall_08", 1024, .15), "mosaik": ("marble_mosaic_tiles", 512, .3)}
AC = {"putz": ("Plaster001", 512, 0.), "marmor": ("Marble012", 512, .1), "travertin": ("Travertine009", 1024, .2), "erde": ("Ground048", 1024, .5)}

def get(u):
    return subprocess.run(["curl", "-sfL", "-A", "ancient-cities-3d", u], check=True, capture_output=True).stdout

def save(kind, size, keep, col, nor, rou):
    s = (size, size)
    a = np.asarray(Image.open(io.BytesIO(col)).convert("RGB").resize(s, Image.LANCZOS)).astype(float) / 255
    lum = a.mean(2, keepdims=True)
    a = lum * (1 - keep) + a * keep / np.maximum(a.mean((0, 1)) / a.mean(), 1e-3) ** (0 if keep > .8 else 1)
    a = np.clip(a / a.mean() * .80, 0, 1) if keep < .8 else np.clip(a * 1.25, 0, 1)
    Image.fromarray((a * 255).astype("uint8")).save(f"{OUT}/tex_{kind}.jpg", quality=82)
    Image.open(io.BytesIO(nor)).convert("RGB").resize(s, Image.LANCZOS).save(f"{OUT}/tex_{kind}_n.jpg", quality=80)
    Image.open(io.BytesIO(rou)).convert("L").resize((size // 2,) * 2, Image.LANCZOS).save(f"{OUT}/tex_{kind}_r.jpg", quality=70)
    print(kind, "ok")

os.makedirs(OUT, exist_ok=True)
for k, (n, size, keep) in PH.items():
    f = json.loads(get("https://api.polyhaven.com/files/" + n))
    pick = lambda *names: next(f[x]["1k"]["jpg"]["url"] for x in names if x in f)
    save(k, size, keep, get(pick("Diffuse", "diffuse", "coll1", "Color")), get(pick("nor_gl")), get(pick("Rough", "rough", "arm")))
for k, (n, size, keep) in AC.items():
    z = zipfile.ZipFile(io.BytesIO(get(f"https://ambientcg.com/get?file={n}_1K-JPG.zip")))
    r = lambda part: z.read(next(x for x in z.namelist() if part in x and x.endswith(".jpg")))
    save(k, size, keep, r("_Color"), r("_NormalGL"), r("_Roughness"))
