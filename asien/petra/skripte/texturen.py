"""Erzeugt nahtlose PBR-Texturen (Farbe, Normal, Rauheit) für Petra, 512 px, prozedural.

Keine externen Bilder, daher keine Lizenzfrage. Gleiches Verfahren wie bei Ephesos.
Run:  python3 -I texturen.py
Out:  viewer/tex/petra_<name>.jpg, petra_<name>_n.jpg, petra_<name>_r.jpg
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "viewer", "tex")
N = 512
rng = np.random.default_rng(7)


def noise(scale, seed):
    """Periodisches Wertrauschen, nahtlos kachelbar."""
    r = np.random.default_rng(seed)
    g = r.random((scale, scale))
    # bilinear-periodic upsampling
    x = np.linspace(0, scale, N, endpoint=False)
    xi = np.floor(x).astype(int) % scale
    xf = x - np.floor(x)
    xf = xf * xf * (3 - 2 * xf)
    x1 = (xi + 1) % scale
    a = g[np.ix_(xi, xi)]; b = g[np.ix_(xi, x1)]
    c = g[np.ix_(x1, xi)]; d = g[np.ix_(x1, x1)]
    fx = xf[None, :]; fy = xf[:, None]
    return (a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy)


def fbm(seed, octaves=(4, 8, 16, 32), w=(0.5, 0.25, 0.15, 0.1)):
    return sum(wi * noise(o, seed + i) for i, (o, wi) in enumerate(zip(octaves, w)))


def normal_from_height(h, strength=2.0):
    dy = np.gradient(h, axis=0)
    dx = np.gradient(h, axis=1)
    nx = -dx * strength; ny = -dy * strength; nz = np.ones_like(h)
    l = np.sqrt(nx**2 + ny**2 + nz**2)
    n = np.stack([nx / l, ny / l, nz / l], -1)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)


def save(name, color, height, rough, strength=2.0):
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(np.clip(color, 0, 255).astype(np.uint8)).save(os.path.join(OUT, f"petra_{name}.jpg"), quality=90)
    Image.fromarray(normal_from_height(height, strength)).save(os.path.join(OUT, f"petra_{name}_n.jpg"), quality=90)
    g = np.clip(rough, 0, 1) * 255
    Image.fromarray(np.stack([g] * 3, -1).astype(np.uint8)).save(os.path.join(OUT, f"petra_{name}_r.jpg"), quality=90)
    print("ok", name)


def lerp(c1, c2, t):
    c1 = np.array(c1, float); c2 = np.array(c2, float)
    return c1[None, None, :] * (1 - t[..., None]) + c2[None, None, :] * t[..., None]


# Sandstein Fels (rosa mit Bändern) – Petra-Fassaden
yy = np.linspace(0, 1, N)[:, None] * np.ones((1, N))
band = 0.5 + 0.5 * np.sin((yy * 14 + fbm(11) * 2.2) * np.pi)
f = fbm(21)
t = np.clip(0.55 * band + 0.45 * f, 0, 1)
col = lerp((184, 93, 67), (206, 128, 90), t)
rough = 0.80 + 0.08 * (f - 0.5)
save("sandstein", col, f + 0.3 * band, rough, 3.0)

# Gebänderter Sandstein (Königsgräber): ocker, violett, creme
band2 = 0.5 + 0.5 * np.sin((yy * 22 + fbm(31) * 3) * np.pi)
f2 = fbm(41)
col2 = lerp((194, 120, 75), (230, 215, 190), np.clip(band2 * 0.7 + f2 * 0.3, 0, 1))
save("sandstein_band", col2, f2 + 0.4 * band2, 0.82 + 0.05 * (f2 - 0.5), 3.0)

# Behauener Quader / Kalkstein-Pflaster mit Fugen
cell = 64
xx = (np.arange(N) % cell)
yy2 = (np.arange(N) % cell)
joint = ((xx[None, :] < 3) | (yy2[:, None] < 3)).astype(float)
f3 = fbm(51)
col3 = lerp((205, 190, 165), (226, 214, 192), np.clip(f3, 0, 1))
col3 = col3 * (1 - 0.35 * joint[..., None])
hgt3 = f3 - 0.6 * joint
save("pflaster", col3, hgt3, 0.72 + 0.1 * joint, 2.0)

# Kalkputz / Stuck (hell, leicht fleckig)
f4 = fbm(61)
col4 = lerp((226, 214, 192), (240, 230, 214), f4)
save("putz", col4, f4, 0.70 + 0.08 * (f4 - 0.5), 1.0)

# Gelände / Wüstenboden (sandig, Felsbrocken)
f5 = fbm(71)
col5 = lerp((150, 115, 85), (205, 175, 135), np.clip(f5 * 1.2 - 0.1, 0, 1))
save("gelaende", col5, f5, 0.88, 2.5)
