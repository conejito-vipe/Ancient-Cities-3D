#!/usr/bin/env python3
"""Prozedurale, nahtlose PBR-Texturen für Alexandria (eigene Erzeugung, keine externen Lizenzfragen).

Ausgabe je Art in ../viewer/tex/:  tex_<art>.jpg (Farbe), tex_<art>_n.jpg (Normal), tex_<art>_r.jpg (Rauheit)
Auflösung 512 px. Die Namen entsprechen dem Viewer aus dem Ephesos-Projekt.

Aufruf:  python3 generate_textures.py
"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "viewer", "tex")
S = 512
K = np.fft.fftfreq(S) * S
KX, KY = np.meshgrid(K, K)
KR = np.hypot(KX, KY) / S   # Zyklen pro Pixel


def fnoise(scale, seed):
    """Periodisches (nahtloses) Rauschen; scale in Pixeln ungefähr Strukturgröße."""
    white = np.random.default_rng(seed).standard_normal((S, S))
    filt = np.exp(-((KR * scale) ** 2) * 2.0)
    n = np.real(np.fft.ifft2(np.fft.fft2(white) * filt))
    return (n - n.mean()) / (n.std() + 1e-9)


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def combo(seed, base_scale=60):
    return fnoise(base_scale, seed) + 0.5 * fnoise(base_scale / 4, seed + 1) + 0.25 * fnoise(base_scale / 16, seed + 2)


def tiles(cell, cols_offset=False):
    """Zellenindex (Zeile, Spalte) für Mauerwerk."""
    yy, xx = np.mgrid[0:S, 0:S]
    row = yy // cell
    off = (row % 2) * (cell // 2) if cols_offset else 0
    col = (xx + off) // cell
    return row, col, yy % cell, (xx + off) % cell


def hash01(a, b, seed):
    h = np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453
    return h - np.floor(h)


# ------------------------------------------------------------------ Arten
def marble():
    n = combo(10, 90)
    yy, xx = np.mgrid[0:S, 0:S] / S
    vein = np.abs(np.sin((xx * 9 + yy * 3 + n * 1.4) * np.pi))
    v = np.exp(-vein * 45)
    base = np.array([0.93, 0.91, 0.86])
    rgb = base * (1 - 0.10 * v[..., None]) * (1 + 0.02 * n[..., None])
    h = 0.3 * n + 0.4 * v
    rough = np.clip(0.34 + 0.05 * fnoise(20, 11), 0, 1)
    return rgb, h, rough


def stone():
    n = combo(20, 60)
    pores = (fnoise(2.5, 21) > 1.1).astype(float)
    base = np.array([0.86, 0.81, 0.72])
    rgb = base * (1 + 0.05 * n[..., None]) * (1 - 0.18 * pores[..., None])
    h = 0.6 * fnoise(8, 22) + 0.4 * n - 0.5 * pores
    rough = np.clip(0.75 + 0.06 * fnoise(12, 23), 0, 1)
    return rgb, h, rough


def granite():
    dark = (fnoise(2, 30) > 0.9).astype(float)
    light = (fnoise(3, 31) < -0.9).astype(float)
    base = np.array([0.62, 0.40, 0.34])
    rgb = base * (1 + 0.08 * fnoise(40, 32)[..., None])
    rgb = mix(rgb, np.array([0.18, 0.17, 0.17]), dark * 0.9)
    rgb = mix(rgb, np.array([0.86, 0.82, 0.78]), light * 0.8)
    h = 0.5 * dark - 0.3 * light + 0.2 * fnoise(4, 33)
    rough = np.clip(0.42 + 0.08 * fnoise(6, 34), 0, 1)
    return rgb, h, rough


def plaster():
    n = fnoise(90, 40)
    base = np.array([0.94, 0.92, 0.87])
    rgb = base * (1 + 0.03 * n[..., None])
    h = 0.15 * fnoise(10, 41)
    rough = np.clip(0.60 + 0.04 * fnoise(15, 42), 0, 1)
    return rgb, h, rough


def paving():
    row, col, yy, xx = tiles(128)
    joint = ((yy < 3) | (xx < 3)).astype(float)
    tint = hash01(row, col, 3) * 0.12 - 0.06
    n = combo(50, 40)
    base = np.array([0.80, 0.76, 0.67])
    rgb = base * (1 + tint[..., None] + 0.04 * n[..., None]) * (1 - 0.35 * joint[..., None])
    h = 0.25 * n - 0.4 * joint
    rough = np.clip(0.62 + 0.05 * n, 0, 1)
    return rgb, h, rough


def terrain():
    n = combo(70, 60)
    grain = fnoise(3, 61)
    a = np.array([0.52, 0.47, 0.36])
    b = np.array([0.36, 0.38, 0.22])
    t = np.clip(0.5 + 0.25 * n, 0, 1)
    rgb = mix(a, b, t) * (1 + 0.05 * grain[..., None])
    h = 0.4 * n + 0.1 * grain
    rough = np.clip(0.92 + 0.03 * grain, 0, 1)
    return rgb, h, rough


def brick():
    # Ziegel 64 × 32 px, Mörtelfugen 3 px, jede zweite Reihe versetzt
    yy_, xx_ = np.mgrid[0:S, 0:S]
    rr = yy_ // 32
    off = (rr % 2) * 32
    cc = (xx_ + off) // 64
    jy = (yy_ % 32) < 3
    jx = ((xx_ + off) % 64) < 3
    mortar = (jx | jy).astype(float)
    tint = hash01(rr, cc, 5) * 0.14 - 0.07
    n = combo(12, 30)
    base = np.array([0.66, 0.50, 0.36])
    rgb = base * (1 + tint[..., None] + 0.08 * n[..., None])
    rgb = mix(rgb, np.array([0.74, 0.70, 0.64]), mortar)
    h = 0.5 * n - 0.6 * mortar
    rough = np.clip(0.85 + 0.05 * n, 0, 1)
    return rgb, h, rough


def tile():
    yy, xx = np.mgrid[0:S, 0:S]
    row = yy // 24
    f = (yy % 24) / 24.0
    arc = np.sin(np.pi * f)               # Ziegel mit gewölbtem Profil
    off = (row % 2) * 16
    seg = ((xx + off) % 32) / 32.0
    shade = np.sin(np.pi * seg) * 0.5 + 0.5
    n = combo(30, 80)
    base = np.array([0.62, 0.32, 0.20])
    rgb = base * (0.85 + 0.2 * arc[..., None]) * (0.92 + 0.12 * shade[..., None]) * (1 + 0.05 * n[..., None])
    h = arc * 0.7 + shade * 0.3
    rough = np.clip(0.70 + 0.05 * n, 0, 1)
    return rgb, h, rough


def boden():
    cell = 16
    row, col, yy, xx = tiles(cell)
    pal = np.array([[0.12, 0.35, 0.66], [0.82, 0.62, 0.22], [0.65, 0.20, 0.16], [0.92, 0.90, 0.85], [0.10, 0.10, 0.10]])
    pick = (hash01(row, col, 7) * len(pal)).astype(int) % len(pal)
    rgb = pal[pick]
    grout = ((yy < 1) | (xx < 1)).astype(float)
    rgb = mix(rgb, np.array([0.35, 0.33, 0.30]), grout)
    h = 0.3 * (1 - grout) + 0.05 * fnoise(4, 71)
    rough = np.clip(0.40 + 0.05 * fnoise(6, 72), 0, 1)
    return rgb, h, rough


ARTEN = {"marble": marble, "stone": stone, "granite": granite, "plaster": plaster, "paving": paving,
         "terrain": terrain, "brick": brick, "tile": tile, "boden": boden}


# ------------------------------------------------------------------ Schreiben
def to_img(a):
    a = np.clip(a, 0, 1)
    return Image.fromarray((a * 255 + 0.5).astype(np.uint8))


def normal_map(h, strength=2.5):
    dhdx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dhdy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx, ny, nz = -dhdx * strength, dhdy * strength, np.ones_like(h)
    L = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / L * 0.5 + 0.5, ny / L * 0.5 + 0.5, nz / L * 0.5 + 0.5], axis=-1)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in ARTEN.items():
        rgb, h, rough = fn()
        h = (h - h.min()) / (h.max() - h.min() + 1e-9)
        to_img(rgb).save(os.path.join(OUT, f"tex_{name}.jpg"), quality=88)
        to_img(normal_map(h)).save(os.path.join(OUT, f"tex_{name}_n.jpg"), quality=88)
        to_img(np.repeat(rough[..., None], 3, axis=-1)).save(os.path.join(OUT, f"tex_{name}_r.jpg"), quality=88)
        print("Textur:", name)


if __name__ == "__main__":
    main()
