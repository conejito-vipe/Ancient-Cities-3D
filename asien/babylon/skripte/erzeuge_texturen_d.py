"""Babylon, stage D: tileable textures (512/1024 px), written to daten/texturen_d/.

Grain: the CC0-derived textures of Priene (asien/priene/daten/texturen/, from ambientCG photos, CC0 1.0) are copied or used
as a neutral grain. Drawn here (fixed seeds): Neo-Babylonian brick bond (bricks 33 cm, course 11 cm), baked brick,
blue glazed brick, glazed rosette frieze, limestone slabs 1.05 m and red breccia slabs 0.66 m (Koldewey 1914, ch. V),
palm trunk, palm frond in the plant atlas.
Relief photos (Wikimedia Commons, CC BY 2.0 / CC BY-SA 4.0) are copied from daten/relieffotos/ (licences there).
Run: python3 -I erzeuge_texturen_d.py
"""
import os, shutil
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.join(HERE, "..")
PRI = os.path.join(CITY, "..", "priene", "daten", "texturen")
OUT = os.path.join(CITY, "daten", "texturen_d")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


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


def grain(f, n):
    g = np.asarray(Image.open(os.path.join(PRI, f)).convert("L").resize((n, n), Image.LANCZOS), float)
    g = g - gaussian_filter(g, n / 12, mode="wrap")
    return g / (g.std() + 1e-6)


def bond(n, rows, cols, joint_px, stagger=.5):
    """running bond: returns brick id, distance to joint (px), joint mask"""
    y, x = np.mgrid[0:n, 0:n].astype(float)
    rh, cw = n / rows, n / cols
    r = (y // rh).astype(int)
    xs = (x + (r % 2) * cw * stagger) % n
    c = (xs // cw).astype(int)
    d = np.minimum(np.minimum(y % rh, rh - y % rh), np.minimum(xs % cw, cw - xs % cw))
    return r * cols + c, d, d < joint_px


def brickwall(name, base, joint_col, n=512, rows=18, cols=6, spread=.07, grain_f="boden.jpg", gk=.10, gloss=False):
    """tile 1.98 m: 6 bricks of 33 cm, 18 courses of 11 cm (8 cm brick + 3 cm joint, Koldewey: bricks 32-33 cm)"""
    ids, d, j = bond(n, rows, cols, 2.2)
    tone = 1 + rng.normal(0, spread, ids.max() + 1)
    g = grain(grain_f, n)
    col = np.array(base, float)[None, None] * (tone[ids] * (1 + gk * g + noise(n, 30, .03)))[..., None]
    f = np.clip(d / 2.6, 0, 1)
    col = col * f[..., None] + np.array(joint_col, float)[None, None] * (1 - f)[..., None]
    if gloss:                                                   # glaze: lighter edges, slight sheen
        col = col * (1 + .10 * np.exp(-d / 4))[..., None]
    save(name, col)
    normal(name, np.clip(d, 0, 3) * 1.0 + g * .15, 1.3)


def slabs(name, base, joint_col, n, k, grain_f, spread=.06, veins=False):
    """k x k square slabs per tile, joints filled with asphalt (Koldewey ch. V)"""
    y, x = np.mgrid[0:n, 0:n].astype(float)
    s = n / k
    ids = (y // s).astype(int) * k + (x // s).astype(int)
    d = np.minimum(np.minimum(y % s, s - y % s), np.minimum(x % s, s - x % s))
    tone = 1 + rng.normal(0, spread, k * k)
    g = grain(grain_f, n)
    col = np.array(base, float)[None, None] * (tone[ids] * (1 + .08 * g + noise(n, 20, .03)))[..., None]
    if veins:                                                   # white veins of the breccia
        v = np.abs(noise(n, 6)) < .08
        col[v] = col[v] * .3 + np.array((235, 225, 210)) * .7
    f = np.clip((d - 1) / 3, 0, 1)
    col = col * f[..., None] + np.array(joint_col, float)[None, None] * (1 - f)[..., None]
    save(name, col)
    normal(name, np.clip(d, 0, 4) + g * .2, 1.0)


# ---- copies (CC0-derived, Priene)
for f in ("boden", "erde", "kiesel", "holz", "wasser", "putz", "fels"):
    for s in ("", "_n"):
        p = os.path.join(PRI, f + s + ".jpg")
        if os.path.isfile(p):
            shutil.copyfile(p, os.path.join(OUT, f + s + ".jpg"))

# ---- brickwork
brickwall("lehmziegel", (150, 118, 84), (118, 96, 70))                       # mud brick (sun-dried)
brickwall("brannt", (196, 160, 104), (70, 58, 48), spread=.09)                # baked brick, bitumen in the joints
brickwall("glasur", (34, 78, 140), (196, 186, 160), spread=.06, grain_f="putz.jpg", gk=.05, gloss=True)   # blue glazed brick

# ---- glazed frieze: one row of white rosettes with yellow centres on blue (Ishtar Gate, Pergamon Museum)
n = 512
ids, d, j = bond(n, 6, 6, 2.0)
img = np.zeros((n // 4, n, 3)) + np.array((34, 78, 140))
im = Image.fromarray(img.astype(np.uint8)); dr = ImageDraw.Draw(im)
for i in range(4):
    cx, cy, r = (i + .5) * n / 4, n / 8, n / 8 * .78
    for k in range(16):
        a = k / 16 * 2 * np.pi
        dr.ellipse([cx + .55 * r * np.cos(a) - r * .22, cy + .55 * r * np.sin(a) - r * .22, cx + .55 * r * np.cos(a) + r * .22, cy + .55 * r * np.sin(a) + r * .22], fill=(236, 232, 220))
    dr.ellipse([cx - r * .28, cy - r * .28, cx + r * .28, cy + r * .28], fill=(214, 164, 48))
fries = np.asarray(im, float) * (1 + noise(n, 6, .03)[:n // 4][..., None])
save("fries", fries)
Image.fromarray(np.full((4, 4, 3), 128, np.uint8)).save(os.path.join(OUT, "fries_n.jpg"))

# ---- paving
slabs("pflaster", (196, 188, 170), (30, 28, 26), 1024, 4, "putz.jpg")  # 4 x 1.05 m
slabs("brekzie", (150, 64, 52), (30, 28, 26), 512, 6, "fels.jpg", spread=.10, veins=True)                                                      # 6 x 0.66 m

# ---- palm trunk: rings of old leaf bases
n = 512
y, x = np.mgrid[0:n, 0:n].astype(float)
ring = np.abs(((y + 18 * np.sin(x / n * 2 * np.pi * 3)) % 32) - 16) / 16
h = 1 - ring
col = np.array((120, 96, 70), float)[None, None] * (0.78 + .35 * h + noise(n, 3, .05))[..., None]
save("palmstamm", col); normal("palmstamm", h * 3, 1.0)

# ---- plant atlas (4 x 2 cells): Priene atlas with a palm frond in cell (3, 0)
at = Image.open(os.path.join(PRI, "pflanzen.png")).convert("RGBA")
W, H = at.size; cw, ch = W // 4, H // 2
cell = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); dr = ImageDraw.Draw(cell)
# frond along the cell's vertical axis: rachis bottom to top, leaflets in V pairs (Phoenix dactylifera, assumption on shape)
for k in range(44):
    t = k / 44; yy = ch * (1 - t) * .97; L = cw * .47 * np.sin(np.pi * (.06 + .9 * t)) ** .5
    for s in (-1, 1):
        g = int(92 + 34 * rng.random()); colr = (int(60 + 22 * rng.random()), g, int(38 + 14 * rng.random()), 255)
        dr.line([(cw / 2, yy), (cw / 2 + s * L * .75, yy - L * .95)], fill=colr, width=max(3, cw // 70))
dr.line([(cw / 2, ch), (cw / 2, 2)], fill=(120, 110, 60, 255), width=4)
at.paste(cell, (3 * cw, 0))
at.save(os.path.join(OUT, "pflanzen.png"))

# ---- relief photos
for m in ("loewe", "stier", "muschhusch"):
    shutil.copyfile(os.path.join(CITY, "daten", "relieffotos", f"relief_{m}.jpg"), os.path.join(OUT, f"relief_{m}.jpg"))
print("Texturen:", sorted(os.listdir(OUT)))
