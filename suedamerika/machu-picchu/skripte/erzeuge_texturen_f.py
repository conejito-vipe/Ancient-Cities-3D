"""Machu Picchu, stage F: 1024 px textures for the viewer, written to ../viewer/tex/.

bruch, platten, stroh, putz, holz   procedural layout; stone faces take their grain from ambientCG Granite002A and Rock035 (CC0)
granit                              ambientCG Granite002A (CC0), evened out; joints are geometry (bau_f.py)
erde, gras, trocken, fels           ambientCG textures already used for Rome (CC0), copied from europa/rom/viewer/tex/
laub.png                            plant atlas of stage D (daten/texturen/Inka/Laub_Color.png)
Run: python3 -I erzeuge_texturen_f.py"""
import os, shutil
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, "..", "daten", "texturen"); O = os.path.join(H, "..", "viewer", "tex"); os.makedirs(O, exist_ok=True)
N = 1024; rng = np.random.default_rng(9); yy, xx = np.mgrid[0:N, 0:N]
noise = lambda s, a=1.0: (lambda n: a * n / n.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def photo(d):
    g = np.asarray(Image.open(os.path.join(T, d, d + "_1K-JPG_Color.jpg")).convert("RGB").resize((N, N)), float); m = gaussian_filter(g, (60, 60, 0), mode="wrap"); q = np.clip(g / np.maximum(m, 1), .3, 1.9); return .3 * q + .7 * q.mean(2, keepdims=True)


def save(n, c): Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(os.path.join(O, f"tex_{n}.jpg"), quality=86)


def nmap(n, h, k):
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; v = np.dstack([-dx, dy, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True); save(n + "_n", (v * .5 + .5) * 255)


G, R = photo("Granite002A"), photo("Rock035")


def zellen(nx, ny, flach, seed, wob):
    r = np.random.default_rng(seed); P = np.array([((q + .5 * (j % 2) + r.uniform(-.3, .3)) / nx * N, (j + r.uniform(-.27, .27)) / ny * N) for j in range(ny) for q in range(nx)]) % N; A = np.array([1.0, flach]); Q = np.concatenate([P + [a * N, b * N] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    d, i = cKDTree(Q * A).query(np.stack([(xx + wob).ravel(), (yy + np.roll(wob, 300, 1)).ravel()], 1) * A, k=2); a, b = Q[i[:, 0]] * A, Q[i[:, 1]] * A; e = (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(a - b, axis=1)); return (i[:, 0] % len(P)).reshape(N, N), e.reshape(N, N), len(P)


def steine(name, ids, e, n, base, fuge, tief, mix, spread=.11):
    r = np.random.default_rng(3); tone = 1 + r.normal(0, spread, n); warm = r.normal(.02, .028, n); f = np.clip(e / fuge, 0, 1); f = f * f * (3 - 2 * f); sh = r.integers(0, N, (n, 2)); gx, gy = (xx + sh[ids, 0]) % N, (yy + sh[ids, 1]) % N; ph = mix * G[gy, gx] + (1 - mix) * R[gy, gx]
    moos = np.clip(noise(40) * .5 + noise(9) * .4 - .9, 0, 1) * .55; c = base * tone[ids][..., None] * ph; c[..., 0] *= 1 + warm[ids]; c[..., 2] *= 1 - warm[ids]; c = c * (1 - moos[..., None]) + rgb("#6A6B45") * ph * moos[..., None]; c = c * (tief + (1 - tief) * f)[..., None]; save(name, c); g = ph.mean(2)
    nmap(name, (1 - np.exp(-np.maximum(e, 0) / (fuge * 1.7))) * 9 + gaussian_filter(g, 1.2) * 4 + r.uniform(-1, 1, n)[ids], .42)


ids, e, n = zellen(11, 16, 1.45, 5, noise(14, 4) + noise(4, 1.2)); steine("bruch", ids, e, n, rgb("#85827A"), 7, .34, .55)
ids, e, n = zellen(6, 6, 1.0, 8, noise(18, 5) + noise(5, 1.4)); steine("platten", ids, e, n, rgb("#8E8A80"), 8, .42, .7, .07)
save("granit", rgb("#B2AEA4") * G * (1 + noise(50, .05) + noise(12, .02))[..., None]); nmap("granit", gaussian_filter(G.mean(2), 1.0) * 5, .35)
st = gaussian_filter(rng.standard_normal((N, N)), (34, .8), mode="wrap") + .6 * gaussian_filter(rng.standard_normal((N, N)), (14, .6), mode="wrap"); st /= st.std(); lay = ((yy + 10 * noise(16)) % 128) / 128
c = rgb("#A5894F") * (1 + .17 * st + .07 * noise(30))[..., None] * (.66 + .34 * np.clip((1 - lay) * 5, 0, 1))[..., None]; g = np.clip(noise(45) * .5 - .1, 0, 1)[..., None] * .5; save("stroh", c * (1 - g) + rgb("#8C826C") * (1 + .17 * st)[..., None] * g); nmap("stroh", st * 1.3 - lay * 5, .5)
p = 1 + noise(1.2, .025) + noise(8, .02) + noise(80, .03); riss = np.clip(1 - np.abs(noise(24)) * 26, 0, 1) * (noise(60) > .8); save("putz", np.full((N, N, 3), 222.) * (p - .25 * riss)[..., None]); nmap("putz", noise(2.5, .6) + noise(14, 2.2) - riss * 2, .4)
w = gaussian_filter(rng.standard_normal((N, N)), (60, 1.6), mode="wrap"); w /= w.std(); save("holz", rgb("#8A6A48") * (1 + .16 * w + .06 * noise(20))[..., None]); nmap("holz", w * 1.6, .5)
rom = os.path.join(H, "..", "..", "..", "europa", "rom", "viewer", "tex")
for a, b in (("earth", "erde"), ("grass", "gras"), ("dry", "trocken"), ("rock", "fels")):
    for s in ("", "_n"): shutil.copyfile(os.path.join(rom, f"tex_{a}{s}.jpg"), os.path.join(O, f"tex_{b}{s}.jpg"))
shutil.copyfile(os.path.join(T, "Inka", "Laub_Color.png"), os.path.join(O, "laub.png")); print(sum(os.path.getsize(os.path.join(O, f)) for f in os.listdir(O)) // 1000, "kB")
