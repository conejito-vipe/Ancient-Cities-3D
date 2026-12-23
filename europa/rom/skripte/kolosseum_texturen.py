"""Bakes the tiling ashlar (travertine blocks) and sand textures for the web Colosseum from ambientCG CC0 maps.
Usage: python3 -I kolosseum_texturen.py <texdir> <outdir>   (tile sizes: ashlar 6.20 x 4.96 m, sand 6 x 6 m)"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
T, O = sys.argv[1:3]; S = 1024; rng = np.random.default_rng(3)
L = lambda a, k, s: np.asarray(Image.open(os.path.join(T, f"{a}_2K-JPG_{k}.jpg")).convert("RGB").resize((s, s), Image.LANCZOS), float) / 255
base = np.tile(L("Travertine009", "Color", S // 2), (2, 2, 1)); nrm = np.tile(L("Travertine009", "NormalGL", S // 2), (2, 2, 1))
base = base / base.mean((0, 1)); tint = np.array([.80, .735, .64]); col = tint * (1 + (base - 1) * .75)
row, cols = S / 8, S / 4; y, x = np.mgrid[0:S, 0:S].astype(float); r = (y // row).astype(int); xs = (x + (r % 2) * cols / 2) % S; c = (xs // cols).astype(int)
tone = rng.normal(1, .055, (8, 4)); warm = rng.normal(0, .02, (8, 4)); col *= tone[r, c][..., None]; col[..., 2] *= 1 - warm[r, c]
fy, fx = np.minimum(y % row, row - y % row), np.minimum(xs % cols, cols - xs % cols); d = np.minimum(fy, fx)
j = np.clip(1 - d / 2.6, 0, 1); col *= (1 - .52 * j)[..., None]; col *= (1 - .10 * np.exp(-d / 9))[..., None]
n = rng.random((S // 64, S // 8)); st = np.asarray(Image.fromarray((np.tile(n, (3, 3)) * 255).astype("uint8")).resize((S * 3, S * 3), Image.BICUBIC).crop((S, S, 2 * S, 2 * S)), float) / 255
col *= (1 - .16 * np.clip((st - .45) * 2, 0, 1))[..., None]
h = 1 - j; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)); nrm = nrm * 2 - 1; nrm[..., 0] = nrm[..., 0] * .6 - gx * 1.1; nrm[..., 1] = nrm[..., 1] * .6 + gy * 1.1; nrm /= np.linalg.norm(nrm, axis=2)[..., None]
sv = lambda a, f, q: Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).save(os.path.join(O, f), quality=q)
sv(col, "k_ashlar.jpg", 82); sv(nrm * .5 + .5, "k_ashlar_n.jpg", 82)
s = L("Ground080", "Color", 512); s = np.array([.74, .60, .42]) * (1 + (s / s.mean((0, 1)) - 1) * .6); sv(s, "k_sand.jpg", 82)
