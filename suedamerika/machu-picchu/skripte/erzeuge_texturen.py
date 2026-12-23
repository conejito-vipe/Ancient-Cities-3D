"""Machu Picchu: tileable 512 px textures for stage D, written to ../daten/texturen/Inka/.

Quader / Bruchstein  procedural masonry (fitted ashlar courses / irregular rubble), colours from the data file
                     (slightly darkened: the site viewer lights brightly)
Ichu                 procedural thatch
Gras, Fels, Boden    ambientCG Grass005 and Rock035 (CC0), recoloured to the data file's base colours
Run: python3 -I erzeuge_texturen.py     (numpy, scipy, Pillow; fixed seeds, reproducible)
"""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "daten", "texturen")
OUT = os.path.join(TEX, "Inka")
os.makedirs(OUT, exist_ok=True)
N = 512
rng = np.random.default_rng(5)


def noise(sigma, amp=1.0):
    n = gaussian_filter(rng.standard_normal((N, N)), sigma, mode="wrap")
    return amp * n / n.std()


def save(name, rgb):
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + ".jpg"), quality=88)


def normal_map(name, h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(h)])            # OpenGL convention (green up, image rows run down)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    save(name, (n * 0.5 + 0.5) * 255)


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def stone(name, ids, edge, joint_px, base, spread, joint_dark):
    """ids: stone index per pixel; edge: distance to the joint in pixels."""
    k = ids.max() + 1
    tone = 1 + rng.normal(0, spread, k)
    warm = rng.normal(0, 0.025, k)
    face = np.clip(edge / joint_px, 0, 1)
    face = face * face * (3 - 2 * face)
    grain = 1 + noise(0.7, 0.05) + noise(5, 0.045) + noise(30, 0.03)
    col = base[None, None, :] * (tone[ids] * grain)[..., None]
    col[..., 0] *= 1 + warm[ids]
    col[..., 2] *= 1 - warm[ids]
    save(name + "_Color", col * (joint_dark + (1 - joint_dark) * face)[..., None])
    pillow = 1 - np.exp(-edge / (joint_px * 2.2))        # slightly cushioned faces, typical of Inca stonework
    normal_map(name + "_Normal", pillow * 6 + noise(1.2, 0.12), 0.5)


# ashlar: 10 courses per tile, staggered joints
yy, xx = np.mgrid[0:N, 0:N]
hs = rng.uniform(0.85, 1.15, 10)
ys = np.concatenate([[0], np.cumsum(hs) / hs.sum() * N])
ids, edge, count = np.zeros((N, N), int), np.zeros((N, N)), 0
wob = noise(14, 1.0)
for c in range(10):
    rows = (yy >= ys[c]) & (yy < ys[c + 1])
    ws = rng.uniform(0.7, 1.4, 7)
    xs = np.concatenate([[0], np.cumsum(ws) / ws.sum() * N])
    x = (xx + rng.uniform(0, N) + wob) % N
    j = np.clip(np.searchsorted(xs, x, side="right") - 1, 0, 6)
    e = np.minimum(np.minimum(x - xs[j], xs[j + 1] - x), np.minimum(yy - ys[c], ys[c + 1] - yy) + 0.5)
    ids[rows], edge[rows] = (count + j)[rows], e[rows]
    count += 7
stone("Quader", ids, np.maximum(edge, 0), 2.6, hexrgb("#8B8A84") * 0.88, 0.075, 0.38)

# rubble: periodic Voronoi cells, flattened
pts = []
for r in range(13):
    for q in range(9):
        pts.append(((q + 0.5 * (r % 2) + rng.uniform(-.27, .27)) / 9 * N, (r + rng.uniform(-.25, .25)) / 13 * N))
P = np.array(pts) % N
A = np.array([1.0, 1.45])
allp = np.concatenate([P + [dx * N, dy * N] for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
d, i = cKDTree(allp * A).query(np.stack([(xx + noise(6, 1.5)).ravel(), (yy + noise(6, 1.5)).ravel()], 1) * A, k=2)
stone("Bruchstein", (i[:, 0] % len(P)).reshape(N, N), ((d[:, 1] - d[:, 0]) / 2).reshape(N, N), 5.0,
      hexrgb("#76736B") * 0.92, 0.11, 0.33)

# thatch: vertical straw streaks with layered courses
st = gaussian_filter(rng.standard_normal((N, N)), (22, 0.7), mode="wrap")
st /= st.std()
layer = (yy % 64) / 64
save("Ichu_Color", (hexrgb("#A88B52") * 0.8)[None, None, :] * (1 + 0.13 * st + 0.05 * noise(20))[..., None]
     * (0.72 + 0.28 * np.clip((1 - layer) * 6, 0, 1))[..., None])
normal_map("Ichu_Normal", st * 0.8 - layer * 3, 0.4)


def recolour(src, dst, base, contrast, high_pass=True):
    g = np.asarray(Image.open(os.path.join(TEX, src, src + "_1K-JPG_Color.jpg")).convert("L").resize((N, N)), float)
    if high_pass:                                       # remove large blotches so tiling is not visible from afar
        g = g - gaussian_filter(g, 40, mode="wrap")
    g = (g - g.mean()) / g.std()
    save(dst + "_Color", base[None, None, :] * (1 + contrast * g)[..., None])
    Image.open(os.path.join(TEX, src, src + "_1K-JPG_NormalGL.jpg")).convert("RGB").resize((N, N)).save(
        os.path.join(OUT, dst + "_Normal.jpg"), quality=88)


recolour("Grass005", "Gras", hexrgb("#4E6B38") * 0.92, 0.22)
recolour("Rock035", "Fels", hexrgb("#696A64") * 1.0, 0.16)
recolour("Granite002A", "Granit", hexrgb("#8B8A84") * 1.05, 0.09)
recolour("Grass005", "Boden", np.array([205., 205., 205.]), 0.13)    # neutral: tinted by the terrain's vertex colours

# painted clay plaster: light ochre, or red over a darker base, with the horizontal bands of MP_WALL_01 (data file).
# v = height above the floor, one tile = 3 m (image bottom = floor)
h = (N - 1 - yy) / N * 3.0
grain = (1 + noise(1.0, 0.035) + noise(18, 0.06) + noise(60, 0.05))[..., None]
edge_ = noise(10, 0.012)
for nm, wall_, base_ in (("Putz_Ocker", "#C9A566", "#8B3A2B"), ("Putz_Rot", "#9A4A36", "#C28E36")):
    img = np.where((h + edge_ < 0.62)[..., None], hexrgb(base_), hexrgb(wall_))
    img = np.where(((h + edge_ > 0.62) & (h + edge_ < 0.72))[..., None], hexrgb("#E6E0D2"), img)
    img = np.where(((h + edge_ > 0.72) & (h + edge_ < 0.76))[..., None], hexrgb("#252422"), img)
    img = np.where(((h + edge_ > 2.35) & (h + edge_ < 2.45))[..., None], hexrgb("#E6E0D2"), img)
    save(nm + "_Color", img * 0.85 * grain * (1 - 0.18 * np.exp(-h / 0.25))[..., None])
normal_map("Putz_Normal", noise(1.5, 0.25) + noise(8, 0.6), 0.5)

# plants: one RGBA atlas, quarters = leaves, fern frond, grass tuft, small leaves
from PIL import ImageDraw
A2 = 1024
atlas = Image.new("RGBA", (A2, A2), (52, 74, 34, 0))
dr = ImageDraw.Draw(atlas)
H2 = A2 // 2


def leaf(x, y, ang, ln, wd, col):
    t = np.linspace(0, 1, 9)
    w = wd * np.sin(np.pi * t ** 0.8)
    ca, sa = np.cos(ang), np.sin(ang)
    up = [(x + ca * ln * a - sa * b, y + sa * ln * a + ca * b) for a, b in zip(t, w)]
    lo = [(x + ca * ln * a + sa * b, y + sa * ln * a - ca * b) for a, b in zip(t, w)]
    dr.polygon(up + lo[::-1], fill=col)


def green(lo=0.6, hi=1.15, base=(70, 98, 42)):
    k = rng.uniform(lo, hi)
    return tuple(int(min(255, c * k * rng.uniform(0.93, 1.07))) for c in base) + (255,)


for ox, oy, n, ln in ((0, 0, 420, 46), (H2, H2, 520, 30)):            # leaf clusters
    order = np.sort(rng.uniform(0, 1, n))[::-1]
    for q, rr in enumerate(order):
        a = rng.uniform(0, 2 * np.pi)
        x, y = ox + H2 / 2 + np.cos(a) * rr * H2 * 0.40, oy + H2 / 2 + np.sin(a) * rr * H2 * 0.40
        leaf(x, y, a + rng.normal(0, 0.8), ln * rng.uniform(0.7, 1.1), ln * 0.2, green(0.5 + 0.35 * q / n, 0.75 + 0.5 * q / n))
for k in range(58):                                                    # fern frond, stem at the bottom centre
    t = k / 57
    y = H2 - 6 - t * (H2 - 16)
    for sg in (-1, 1):
        leaf(H2 + H2 / 2, y, np.pi / 2 + sg * (-np.pi / 2 + 0.0) + (-sg * 0.45), H2 * 0.40 * np.sin(np.pi * (0.12 + 0.86 * t)) + 4, 5.5,
             green(0.8, 1.2, (78, 112, 44)))
dr.line([(H2 * 1.5, H2 - 2), (H2 * 1.5, 12)], fill=(92, 84, 44, 255), width=5)
for k in range(150):                                                   # grass tuft (ichu), roots at the bottom
    x0, lean_ = H2 / 2 + rng.normal(0, 26), rng.normal(0, 0.42)
    ln = H2 * rng.uniform(0.55, 0.95)
    pts = [(x0 + lean_ * ln * t * t * 0.95, A2 - 2 - ln * t * (1 - 0.18 * abs(lean_) * t)) for t in np.linspace(0, 1, 8)]
    pts = [(min(max(p, 3), H2 - 4), q) for p, q in pts]
    c = green(0.75, 1.2, (138, 132, 66))
    for a, b, w in zip(pts, pts[1:], (6, 6, 5, 5, 4, 3, 2)):
        dr.line([a, b], fill=c, width=w)
atlas.resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, "Laub_Color.png"), optimize=True)
save("Rinde_Color", hexrgb("#5E5242")[None, None, :] * (1 + 0.2 * st + noise(10, 0.1))[..., None])
print("fertig:", sorted(os.listdir(OUT)))
