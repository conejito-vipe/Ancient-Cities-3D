#!/usr/bin/env python3
"""Textures of the Timgad viewer: CC0 material from Poly Haven and ambientCG, plus own procedural paving (pflaster, sandpflaster).
Writes viewer/tex/tex_<kind>{,_n,_r}.jpg."""
import io, json, os, subprocess, zipfile
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "viewer", "tex")
PH = {"dach": ("clay_roof_tiles_02", 1024, .25), "sandstein": ("sandstone_blocks_05", 1024, .3), "bruch": ("stone_wall_04", 1024, .5), "mosaik": ("marble_mosaic_tiles", 512, .3)}
AC = {"putz": ("Plaster001", 512, 0.), "marmor": ("Marble012", 512, .1), "kalk": ("Travertine009", 1024, .2), "erde": ("Ground048", 1024, .5)}
def get(u): return subprocess.run(["curl", "-sfL", "-A", "ancient-cities-3d", u], check=True, capture_output=True).stdout
def save(kind, size, keep, col, nor, rou):
    s = (size, size); a = np.asarray(Image.open(io.BytesIO(col)).convert("RGB").resize(s, Image.LANCZOS)).astype(float) / 255
    a = a.mean(2, keepdims=True) * (1 - keep) + a * keep / np.maximum(a.mean((0, 1)) / a.mean(), 1e-3); a = np.clip(a / a.mean() * .80, 0, 1)
    Image.fromarray((a * 255).astype("uint8")).save(f"{OUT}/tex_{kind}.jpg", quality=82)
    Image.open(io.BytesIO(nor)).convert("RGB").resize(s, Image.LANCZOS).save(f"{OUT}/tex_{kind}_n.jpg", quality=80)
    Image.open(io.BytesIO(rou)).convert("L").resize((size // 2,) * 2, Image.LANCZOS).save(f"{OUT}/tex_{kind}_r.jpg", quality=70); print(kind, "ok")
def paving(kind, rows, seed, joint=5):
    """large slabs in rows with offset joints, slightly worn edges; tileable"""
    r = np.random.default_rng(seed); n = 1024; H = np.zeros((n, n)); C = np.ones((n, n)); ys = np.linspace(0, n, rows + 1).astype(int)
    for y0, y1 in zip(ys, ys[1:]):
        k = r.integers(2, 4); xs = np.sort((np.arange(k) / k + r.uniform(-.1, .1, k) + r.random()) % 1 * n).astype(int); xs = np.r_[xs, xs[0] + n]
        for x0, x1 in zip(xs, xs[1:]):
            X = np.arange(x0, x1); dx = np.minimum(X - x0, x1 - 1 - X); dy = np.minimum(np.arange(y1 - y0), y1 - y0 - 1 - np.arange(y1 - y0)); e = np.minimum(dx[None], dy[:, None]).astype(float)
            H[np.ix_(range(y0, y1), X % n)] = np.clip((e - joint) / 14, -.6, 1) ** 1 + r.uniform(-.1, .1); C[np.ix_(range(y0, y1), X % n)] = np.where(e < joint, .55, r.uniform(.86, 1.06))
    f = np.fft.fft2(r.normal(size=(n, n))); k = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)); z = np.real(np.fft.ifft2(f / (1 + (k / 14) ** 1.6))); z /= z.std(); H += z * .10; C *= 1 + z * .045 + r.normal(0, .025, (n, n))
    gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * 2.2, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * 2.2; N = np.dstack([-gx, gy, np.ones_like(H)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
    J = lambda a, s: Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).save(f"{OUT}/tex_{kind}{s}.jpg", quality=82)
    J(np.dstack([C * .8] * 3), ""); J(N * .5 + .5, "_n"); J(np.clip(.62 + .12 * (H < 0) - z * .04, 0, 1), "_r"); print(kind, "own")
os.makedirs(OUT, exist_ok=True); paving("pflaster", 7, 3); paving("sandpflaster", 8, 8, 7)
for k, (n, size, keep) in PH.items():
    f = json.loads(get("https://api.polyhaven.com/files/" + n)); pick = lambda *names: next(f[x]["1k"]["jpg"]["url"] for x in names if x in f)
    save(k, size, keep, get(pick("Diffuse", "diffuse", "coll1", "Color")), get(pick("nor_gl")), get(pick("Rough", "rough", "arm")))
for k, (n, size, keep) in AC.items():
    z = zipfile.ZipFile(io.BytesIO(get(f"https://ambientcg.com/get?file={n}_1K-JPG.zip"))); r = lambda part: z.read(next(x for x in z.namelist() if part in x and x.endswith(".jpg")))
    save(k, size, keep, r("_Color"), r("_NormalGL"), r("_Roughness"))
