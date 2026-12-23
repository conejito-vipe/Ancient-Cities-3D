"""Building terraces in the control-point terrain: each large building stands on level ground (cut and fill), so nothing floats
or sinks. DE: Bauterrassen; eben unter dem Gebäude, mit Böschung zum Hang.

Assumption: outlines follow the model footprints. Levels are the median terrain height under the building, except the Forum
(14 m, project file) and the Colosseum (18 m, same as kolosseum_viewer.js). The ancient surface levels are not sourced here.
"""
import numpy as np

# name: (centre x, centre y, width, depth, level or None = median, slope length in m, ellipse)
PADS = {
    "Forum": (0, 0, 240, 90, 14.0, 45, False),
    "Trajansforum": (-91, 366.5, 300, 185, None, 60, False),
    "Palatin": (182.31, -377.4, 210, 160, None, 45, False),
    "Trajansthermen": (910, -70, 330, 340, None, 60, False),
    "Pantheon": (-696, 671, 57, 72, None, 30, False),
    "Titusbogen": (265, -200, 16, 8, None, 25, False),
    "Kolosseum": (572, -255, 230, 197, 18.0, 45, True),
}


def planiere(dem, x0=-1200.0, y1=1100.0, step=10.0):
    ny, nx = dem.shape
    X, Y = np.meshgrid(x0 + step * np.arange(nx), y1 - step * np.arange(ny))
    out = dem.copy()
    for name, (cx, cy, w, d, level, slope, ell) in PADS.items():
        dx, dy = np.abs(X - cx), np.abs(Y - cy)
        inside = (dx <= w / 2) & (dy <= d / 2)
        z = float(np.median(dem[inside])) if level is None else level
        if ell:
            dist = np.maximum(0, (np.hypot(dx / (w / 2), dy / (d / 2)) - 1) * (w + d) / 4 - step * 1.5)
        else:                                   # one and a half grid cells of margin keep the footprint exactly level
            dist = np.hypot(np.maximum(0, dx - w / 2 - step * 1.5), np.maximum(0, dy - d / 2 - step * 1.5))
        t = np.clip(dist / slope, 0, 1)
        k = t * t * (3 - 2 * t)
        out = z * (1 - k) + out * k
    return out
