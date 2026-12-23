"""Terraces, river bed and exclusion zones for stage E (see planum.py for the principle). Levels: median terrain unless fixed.
The terrain lies 0.4 m below the floor level of each complex, so floors and terrain never coincide."""
import numpy as np
CX, CY = {"tr": -91.15, "pal": 182.31, "th": 910.0, "pan": -696.08, "ci": 33.15}, {"tr": 330.0, "pal": -377.4, "th": -70.0, "pan": 677.1, "ci": -710.4}
PADS = {  # cx, cy, width, depth, level, slope, ellipse
    "Forum": (-5, -8, 262, 182, 14.0, 45, False), "Trajansforum": (CX["tr"] + 8, CY["tr"], 200, 226, None, 55, False),
    "Circus": (CX["ci"] - 4, CY["ci"], 640, 126, None, 40, False), "Palatin": (CX["pal"], CY["pal"], 216, 166, None, 45, False),
    "Trajansthermen": (CX["th"], CY["th"], 336, 346, None, 55, False), "Pantheon": (CX["pan"], CY["pan"] + 47, 64, 158, None, 35, False),
    "Titusbogen": (265, -200, 20, 14, None, 25, False), "Kolosseum": (572, -255, 230, 197, 18.4, 45, True)}
RIVER = [(-906.0, 1140.0), (-681.0, 111.0), (-623.0, -144.0), (-565.0, -444.0), (-455.0, -1040.0)]; RIVER_W = 88.0; WATER = 4.6
LEVEL = {}


def seg_dist(X, Y, pts):
    d = np.full(np.shape(X), 1e9)
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        dx, dy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0, 1); d = np.minimum(d, np.hypot(X - x0 - t * dx, Y - y0 - t * dy))
    return d


def planiere(dem, x0=-1200.0, y1=1100.0, step=10.0):
    ny, nx = dem.shape; X, Y = np.meshgrid(x0 + step * np.arange(nx), y1 - step * np.arange(ny)); out = dem.copy()
    for name, (cx, cy, w, d, level, slope, ell) in PADS.items():
        dx, dy = np.abs(X - cx), np.abs(Y - cy); z = float(np.median(dem[(dx <= w / 2 + 5) & (dy <= d / 2 + 5)])) if level is None else level; LEVEL[name] = z
        dist = np.maximum(0, (np.hypot(dx / (w / 2), dy / (d / 2)) - 1) * (w + d) / 4 - step * 1.5) if ell else np.hypot(np.maximum(0, dx - w / 2 - step * 1.2), np.maximum(0, dy - d / 2 - step * 1.2))
        t = np.clip(dist / slope, 0, 1); k = t * t * (3 - 2 * t); out = (z - .4) * (1 - k) + out * k
    r = seg_dist(X, Y, RIVER); t = np.clip((r - RIVER_W / 2 + 4) / 16, 0, 1); out = np.where(r < RIVER_W / 2 + 40, 1.5 * (1 - t) + np.maximum(out, 8.5) * t, out)
    return out
