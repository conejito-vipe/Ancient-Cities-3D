"""Priene: tileable textures (512/1024 px), written to daten/texturen/.

Procedural (fixed seeds): bossed ashlar, rubble wall, irregular marble slabs, breccia paving, Corinthian roof tiles,
pebble mosaic, painted ornaments, plant atlas, water ripples.
From ambientCG (CC0, https://ambientcg.com): Marble012, Plaster001, Plaster003, Ground054, Rock051, Wood049, Grass004.
All photo textures are reduced to a neutral tone (high-pass) and tinted here or by vertex colours in the model.
Run: python3 -I erzeuge_texturen.py <folder with the unpacked ambientCG zips, one subfolder per material>
"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten", "texturen")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1)


def noise(n, sigma, amp=1.0):
    a = gaussian_filter(rng.standard_normal((n, n)), sigma, mode="wrap")
    return amp * a / a.std()


def save(name, rgb, q=86):
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + ".jpg"), quality=q, optimize=True)


def normal(name, h, k, q=82):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.dstack([-dx, dy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    save(name + "_n", (n * .5 + .5) * 255, q)


def grey(mat, n):
    f = glob.glob(os.path.join(SRC, mat, mat + "_*_Color.jpg"))[0]
    g = np.asarray(Image.open(f).convert("L").resize((n, n), Image.LANCZOS), float)
    g = g - gaussian_filter(g, n / 12, mode="wrap")
    return g / g.std()


def src_normal(mat, name, n, q=82):
    f = glob.glob(os.path.join(SRC, mat, mat + "_*_NormalGL.jpg"))[0]
    Image.open(f).convert("RGB").resize((n, n), Image.LANCZOS).save(os.path.join(OUT, name + "_n.jpg"), quality=q)


def tint(base, g, k):
    return np.array(base, float)[None, None] * (1 + k * g)[..., None]


def stones(name, ids, edge, joint, base, spread, dark, n, grain, boss=0.0, blue=0.02):
    k = ids.max() + 1
    tone, warm = 1 + rng.normal(0, spread, k), rng.normal(0, blue, k)
    f = np.clip(edge / joint, 0, 1); f = f * f * (3 - 2 * f)
    col = np.array(base, float)[None, None] * (tone[ids] * (1 + grain * .06 + noise(n, 9, .03) + noise(n, 40, .025)))[..., None]
    col[..., 0] *= 1 + warm[ids]; col[..., 2] *= 1 - warm[ids]
    save(name, col * (dark + (1 - dark) * f)[..., None])
    h = 1 - np.exp(-np.maximum(edge, 0) / (joint * 1.4))
    if boss:                                    # smooth drafted margin, raised rough face (bossed ashlar)
        b = np.clip((edge - joint * 2.6) / (joint * 2.2), 0, 1)
        h = h * 1.6 + b * boss + b * (grain * .35 + noise(n, 3, .5))
    normal(name, h * 3 + grain * .1, .55, 60 if n > 512 else 78)


def masonry(n, courses, per, wob=0.0, jitter=.0):
    """staggered ashlar: returns stone index and distance to the joint in pixels"""
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    w = noise(n, 14, wob) if wob else 0
    hs = 1 + rng.uniform(-jitter, jitter, courses)
    ys = np.concatenate([[0], np.cumsum(hs) / hs.sum() * n])
    ids, edge, c0 = np.zeros((n, n), int), np.zeros((n, n)), 0
    for c in range(courses):
        r = (yy >= ys[c]) & (yy < ys[c + 1])
        ws = 1 + rng.uniform(-.18, .18, per)
        xs = np.concatenate([[0], np.cumsum(ws) / ws.sum() * n])
        x = (xx + (c % 2) * n / per / 2 + c * 7 + w) % n
        j = np.clip(np.searchsorted(xs, x, side="right") - 1, 0, per - 1)
        e = np.minimum(np.minimum(x - xs[j], xs[j + 1] - x), np.minimum(yy - ys[c], ys[c + 1] - yy) + .5)
        ids[r], edge[r] = (c0 + j)[r], e[r]
        c0 += per
    return ids, edge


def voronoi(n, nx, ny, jit, ax=(1, 1), wob=1.5):
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    P = np.array([((q + .5 * (r % 2) + rng.uniform(-jit, jit)) / nx * n, (r + rng.uniform(-jit, jit)) / ny * n) for r in range(ny) for q in range(nx)]) % n
    A = np.array(ax, float)
    allp = np.concatenate([P + [dx * n, dy * n] for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    d, i = cKDTree(allp * A).query(np.stack([(xx + noise(n, 7, wob)).ravel(), (yy + noise(n, 7, wob)).ravel()], 1) * A, k=2)
    return (i[:, 0] % len(P)).reshape(n, n), ((d[:, 1] - d[:, 0]) / 2).reshape(n, n)


MB = (197, 198, 199)                                     # grey-bluish Mykale marble (hue: assumption)
n = 1024
g = grey("Marble012", n)
ids, e = masonry(n, 8, 4)                                 # tile 4 x 4 m: courses 0.5 m, blocks ~1 m (Q01 p. 40)
stones("quader", ids, e, 4, (186, 185, 182), .06, .42, n, g, boss=1.3)
n = 512
g5 = grey("Marble012", n)
ids, e = voronoi(n, 7, 11, .27, (1, 1.5))                 # rubble with clay, tile 2.6 m
stones("bruchstein", ids, e, 5, (172, 164, 150), .1, .45, n, g5)
n = 1024
ids, e = voronoi(n, 6, 7, .36, wob=3)                     # irregular marble slabs, tile 5 m
stones("platten", ids, e, 5, (178, 177, 174), .06, .5, n, grey("Marble012", n))
n = 512
ids, e = masonry(n, 8, 6, wob=1.2, jitter=.2)             # breccia blocks 40 x 50 cm, tile 3.2 m (Q01 p. 49)
stones("breccia", ids, e, 4.5, (166, 150, 134), .09, .5, n, grey("Rock051", n))
ids, e = masonry(n, 2, 2)                                 # smooth marble slabs / fine joints, tile 2.4 m
stones("marmorfugen", ids, e, 1.6, MB, .03, .72, n, g5 * .55)
save("marmor", tint((206, 207, 207), g5, .028)); normal("marmor", g5 * .25, .4)

# Corinthian tiles: pan tile 0.58 x 0.60 m; tile = 4 x 4 pans. The gabled cover tiles are real geometry.
yy, xx = np.mgrid[0:n, 0:n].astype(float)
p = n / 4
row, col = (yy // p).astype(int), (xx // p).astype(int)
ids = row * 4 + col
fy, fx = (yy % p) / p, (xx % p) / p
gp = grey("Plaster003", n)
tone = 1 + rng.normal(0, .1, 16)
warm = rng.normal(0, .05, 16)
c = np.array((168, 92, 62), float)[None, None] * (tone[ids] * (1 + .05 * gp + noise(n, 30, .05)))[..., None]
c[..., 1] *= 1 + warm[ids]
lap = np.clip((1 - fy) * 9, 0, 1)                         # shadow under the overlapping edge (image bottom = eaves)
c *= (.55 + .45 * np.clip(fy * 14, 0, 1))[..., None]
c *= (1 - .3 * np.exp(-np.minimum(fx, 1 - fx) * 14))[..., None]
save("ziegel", c); normal("ziegel", (fy * 3.0 + np.exp(-np.minimum(fx, 1 - fx) * 18) * 1.5 + gp * .08) * 2.2, .5)

save("putz", tint((226, 224, 219), grey("Plaster001", n) * .5 + gp * .6, .035)); src_normal("Plaster003", "putz", n)
save("boden", tint((214, 212, 208), grey("Ground054", n), .07)); src_normal("Ground054", "boden", n)
save("erde", tint((214, 213, 208), grey("Grass004", n) * .75 + noise(n, 22, .35), .15))
save("fels", tint((205, 203, 198), grey("Rock051", n), .17)); src_normal("Rock051", "fels", n)
save("holz", tint((150, 112, 78), grey("Wood049", n), .1)); src_normal("Wood049", "holz", n)
ids, e = voronoi(n, 40, 40, .3, wob=.4)                   # pebbles
stones("kiesel", ids, e, 2, (188, 180, 165), .2, .45, n, g5)
rip = noise(n, 6) + noise(n, 14, 1.5) + noise(n, 2.5, .25)
normal("wasser", rip, .35); save("wasser", tint((235, 240, 240), rip, .03))

# painted ornaments, 4 strips of 64 px, tile 512 px = 2 m: egg-and-dart on red, palmettes on blue, meander, bead-and-reel
S = 4
im = Image.new("RGB", (512 * S, 256 * S), (206, 206, 204)); d = ImageDraw.Draw(im)
W, RED, BLUE = (222, 220, 214), (158, 52, 40), (52, 84, 140)
d.rectangle([0, 0, 512 * S, 64 * S], fill=RED)
for i in range(16):
    x = (i * 32 + 16) * S
    d.ellipse([x - 13 * S, -14 * S, x + 13 * S, 58 * S], fill=W); d.ellipse([x - 9 * S, -12 * S, x + 9 * S, 50 * S], fill=(196, 195, 190))
    d.polygon([(x + 14 * S, 6 * S), (x + 18 * S, 6 * S), (x + 16 * S, 60 * S)], fill=W)
d.rectangle([0, 64 * S, 512 * S, 128 * S], fill=BLUE)
for i in range(16):
    x, y = (i * 32 + 16) * S, 122 * S
    for a in np.linspace(-1.1, 1.1, 7 if i % 2 else 5):
        L = (50 if i % 2 else 40) * S * (1 - .25 * abs(a))
        px, py = x + np.sin(a) * L * .5, y - np.cos(a) * L
        d.line([(x, y), (px, py)], fill=W, width=int(4.2 * S))
    d.arc([x - 16 * S, 108 * S, x + 16 * S, 140 * S], 180, 360, fill=W, width=3 * S)
d.rectangle([0, 128 * S, 512 * S, 192 * S], fill=RED)
for i in range(8):
    x, y = i * 64 * S, 134 * S
    pts = [(0, 48), (0, 4), (52, 4), (52, 38), (18, 38), (18, 20), (36, 20)]
    d.line([(x + a * S, y + b * S) for a, b in pts], fill=W, width=6 * S, joint="curve"); d.line([(x, y + 48 * S), (x + 64 * S, y + 48 * S)], fill=W, width=6 * S)
d.rectangle([0, 192 * S, 512 * S, 256 * S], fill=(178, 178, 176))
for i in range(8):
    x = i * 64 * S
    d.ellipse([x + 4 * S, 200 * S, x + 40 * S, 248 * S], fill=W); d.ellipse([x + 43 * S, 204 * S, x + 50 * S, 244 * S], fill=W); d.ellipse([x + 53 * S, 204 * S, x + 60 * S, 244 * S], fill=W)
im.resize((512, 256), Image.LANCZOS).save(os.path.join(OUT, "ornament.jpg"), quality=88)

# plants, RGBA atlas 4 x 2 cells of 256 px: broad leaves, small leaves (olive), pine/poplar, vine | grass, reeds, shrub, flowers
C, Q = 256, 3
at = Image.new("RGBA", (4 * C, 2 * C), (70, 84, 48, 0))
def cell(ix, iy, fn, bg):
    a = Image.new("RGBA", (C * Q, C * Q), bg + (0,)); fn(ImageDraw.Draw(a)); at.paste(a.resize((C, C), Image.LANCZOS), (ix * C, iy * C))
def leaf(d, x, y, a, L, w, col):
    t = np.linspace(0, 1, 8); b = w * np.sin(np.pi * t ** .8); ca, sa = np.cos(a), np.sin(a)
    d.polygon([(x + ca * L * u - sa * v, y + sa * L * u + ca * v) for u, v in zip(t, b)] + [(x + ca * L * u + sa * v, y + sa * L * u - ca * v) for u, v in zip(t[::-1], b[::-1])], fill=col)
def shade(c, lo=.62, hi=1.2):
    k = rng.uniform(lo, hi); return tuple(int(min(255, v * k * rng.uniform(.94, 1.06))) for v in c) + (255,)
def cluster(cnt, L, w, col, r0=.46):
    def f(d):
        M = C * Q / 2
        for k in range(cnt):
            r, a = M * 2 * r0 * np.sqrt(rng.uniform(0, 1)), rng.uniform(0, 6.283)
            r *= .9 + .1 * np.sin(a * 7 + 1)
            leaf(d, M + r * np.cos(a) * .86, M + r * np.sin(a) * .86, rng.uniform(0, 6.283), L * Q * rng.uniform(.7, 1.2), w * Q, shade(col, .55 + .3 * k / cnt, .85 + .4 * k / cnt))
    return f
def blades(cnt, h, w, col, tip=None):
    def f(d):
        for k in range(cnt):
            x = C * Q * rng.uniform(.12, .88); dx = C * Q * rng.normal(0, .1); H = C * Q * h * rng.uniform(.6, 1)
            d.polygon([(x - w * Q, C * Q), (x + w * Q, C * Q), (x + dx, C * Q - H)], fill=shade(col))
            if tip and rng.random() < .5: d.ellipse([x + dx - 5 * Q, C * Q - H - 6 * Q, x + dx + 5 * Q, C * Q - H + 26 * Q], fill=shade(tip))
    return f
cell(0, 0, cluster(260, 34, 9, (92, 116, 52)), (70, 92, 42))
cell(1, 0, cluster(620, 19, 3, (122, 134, 98)), (100, 112, 80))
cell(2, 0, cluster(420, 22, 4.5, (84, 112, 60)), (66, 90, 48))
cell(3, 0, cluster(170, 38, 14, (104, 128, 56)), (80, 102, 44))
cell(0, 1, blades(110, .95, 2.4, (152, 144, 88)), (140, 132, 82))
cell(1, 1, blades(70, .98, 2.6, (128, 138, 78), (140, 112, 76)), (120, 128, 74))
cell(2, 1, cluster(480, 17, 4, (98, 108, 62)), (82, 92, 52))
def fl(d):
    blades(70, .7, 2, (110, 124, 70))(d)
    for k in range(60):
        x, y = C * Q * rng.uniform(.12, .88), C * Q * rng.uniform(.12, .6); r = rng.uniform(3, 6) * Q
        d.ellipse([x - r, y - r, x + r, y + r], fill=shade((222, 206, 214), .85, 1.1))
cell(3, 1, fl, (118, 128, 82))
a = np.asarray(at).copy(); a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
Image.fromarray(a).quantize(255, method=2).save(os.path.join(OUT, "pflanzen.png"), optimize=True)
