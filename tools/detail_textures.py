"""Neutral tiling textures for the detail standard (colour comes from the material), from ambientCG CC0 maps and procedural patterns.
Usage: python3 -I detail_textures.py <folder with *_Color.jpg/_NormalGL.jpg> <viewer/tex>
Sources (CC0, ambientCG): Travertine009, Bricks060, Plaster003, Marble001, Grass004, Ground037, Ground054, Rock030"""
import glob, os, sys
import numpy as np
from PIL import Image
T, O = sys.argv[1:3]; S = 1024; rng = np.random.default_rng(3)
def L(a, k, s):
    f = [x for x in glob.glob(os.path.join(T, "**", f"{a}_*_{k}.jpg"), recursive=True)]; return np.asarray(Image.open(sorted(f)[0]).convert("RGB").resize((s, s), Image.LANCZOS), float) / 255
def neutral(c, k=1.0, m=.80, chroma=.6):
    c = c / c.mean((0, 1)); g = c.mean(2, keepdims=True); return np.clip(m * (1 + (g + (c - g) * chroma - 1) * k), 0, 1)
def save(kind, col, nrm, q=80):
    sv = lambda a, f: Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).save(os.path.join(O, f), quality=q)
    sv(col, f"tex_{kind}.jpg"); sv(nrm, f"tex_{kind}_n.jpg"); Image.new("RGB", (4, 4), (160, 160, 160)).save(os.path.join(O, f"tex_{kind}_r.jpg"))
def relief(h, base=None, k=1.0):
    gx = np.roll(h, -1, 1) - np.roll(h, 1, 1); gy = np.roll(h, -1, 0) - np.roll(h, 1, 0); n = np.dstack([-gx * k, gy * k, np.ones_like(h)])
    if base is not None: n[..., :2] += (base * 2 - 1)[..., :2] * .7
    return n / np.linalg.norm(n, axis=2)[..., None] * .5 + .5
y, x = np.mgrid[0:S, 0:S].astype(float)
def blocks(rows, cols, joint, var, edge=9):
    rh, cw = S / rows, S / cols; r = (y // rh).astype(int); xs = (x + (r % 2) * cw / 2) % S; c = (xs // cw).astype(int); d = np.minimum(np.minimum(y % rh, rh - y % rh), np.minimum(xs % cw, cw - xs % cw))
    j = np.clip(1 - d / joint, 0, 1); return rng.normal(1, var, (rows, cols))[r, c] * (1 - .5 * j) * (1 - .10 * np.exp(-d / edge)), 1 - j
t2 = lambda a, k: np.tile(L(a, k, S // 2), (2, 2, 1))
f, h = blocks(8, 4, 2.6, .06); save("ashlar", neutral(t2("Travertine009", "Color"), .7) * f[..., None], relief(h, t2("Travertine009", "NormalGL"), 1.2))
save("brick", neutral(L("Bricks060", "Color", S), .9, .78), L("Bricks060", "NormalGL", S))
n = rng.random((9, 60)); st = np.asarray(Image.fromarray((np.tile(n, (3, 3)) * 255).astype("uint8")).resize((S * 3, S * 3), Image.BICUBIC).crop((S, S, 2 * S, 2 * S)), float) / 255
save("plaster", neutral(L("Plaster003", "Color", S), 1.3, .82) * (1 - .22 * np.clip((st - .5) * 2, 0, 1))[..., None], L("Plaster003", "NormalGL", S))
f, h = blocks(5, 3, 1.8, .025, 5); save("marble", neutral(L("Marble001", "Color", S), 1.1, .86) * (f ** .6)[..., None], relief(h, None, .7))
# roof: flat pans with round cover tiles running down the slope (y), 8 columns x 6 rows on 2.7 m
cw, rh = S / 8, S / 6; u = (x % cw) / cw; cover = np.clip(1 - ((u - .5) / .22) ** 2, 0, 1) ** .5; lap = (y % rh) / rh; h = cover * 26 + lap * 7; tone = rng.normal(1, .10, (6, 8))[(y // rh).astype(int), (x // cw).astype(int)]
col = .80 * tone * (1 - .45 * np.clip(1 - np.abs(np.abs(u - .5) - .24) / .05, 0, 1)) * (1 - .35 * (lap > .955)); nz = neutral(L("Travertine009", "Color", S), .8, 1.0)
c = np.clip(col[..., None] * nz, 0, 1); nr = relief(h, None, .22); save("tile", c, nr)
c2 = np.rot90(c); n2 = np.rot90(nr).copy(); n2 = np.dstack([1 - np.rot90(nr)[..., 1], np.rot90(nr)[..., 0], np.rot90(nr)[..., 2]]); save("tilez", c2, n2)
f, h = blocks(6, 4, 3.2, .05); save("slab", neutral(t2("Travertine009", "Color"), .6) * f[..., None], relief(h, t2("Travertine009", "NormalGL"), 1.0))
# basalt road: irregular polygonal stones (Voronoi, tiling)
g = 9; P = (np.stack(np.meshgrid(np.arange(g), np.arange(g)), -1).reshape(-1, 2) + rng.uniform(.12, .88, (g * g, 2))) * S / g; d1 = np.full((S, S), 1e9); d2 = d1.copy(); idx = np.zeros((S, S), int)
for i, (px, py) in enumerate(P):
    dx = np.abs(x - px); dy = np.abs(y - py); d = np.hypot(np.minimum(dx, S - dx), np.minimum(dy, S - dy)); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idx = np.where(m, i, idx); d1 = np.where(m, d, d1)
e = np.clip((d2 - d1) / 9, 0, 1); save("basalt", neutral(L("Rock030", "Color", S), .55, .80, .3) * (rng.normal(1, .09, g * g)[idx] * (.42 + .58 * e))[..., None], relief(np.minimum(e * 9 + np.clip((d2 - d1) / 60, 0, 1) * 6, 15), L("Rock030", "NormalGL", S), .35))
for k, a, ch, con in (("grass", "Grass004", .35, 1.0), ("dry", "Ground037", .12, 1.0), ("earth", "Ground054", .6, 1.0), ("rock", "Rock030", .4, .8)): save(k, neutral(L(a, "Color", S), con, .72, ch), L(a, "NormalGL", S), 76)
print("ok")
