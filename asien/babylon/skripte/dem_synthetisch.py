#!/usr/bin/env python3
"""Synthetisches 10-m-Geländemodell für Babylon (Stufe A).

    python3 asien/babylon/skripte/dem_synthetisch.py

Schreibt in asien/babylon/daten/:
  babylon_10m_dem.asc, babylon_10m_heightmap_16bit.png, babylon_dem_meta.json

Kein Original-Raster. Die Höhen sind eine Annahme aus den Angaben der Datensatz-JSON
(Schwemmebene ca. 24–32 m ü. NN, Euphrat-Flussbett ca. 21 m, Südburg-Terrasse).
Die Gebäude (Etemenanki u. a.) stehen als Körper auf dem Gelände, nicht im Raster.
"""
import json, os, struct, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "daten")

N = 201            # Knoten je Achse
STEP = 10.0        # m
X0 = -1000.0       # x des Knotens j=0
Y1 = 1000.0        # y des Knotens i=0 (Norden oben)
PLAIN = 27.5       # Schwemmebene, Mittelwert der Datensatz-Angaben
RIVER_BOTTOM = 21.0
from lage import RIVER_X, SUEDBURG_XY   # Euphrat 60 m westlich der Datensatz-Lage, siehe lage.py


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def hoehe(x, y):
    dx = np.abs(x - RIVER_X)
    bank = smooth((dx - 60.0) / 120.0)               # Flussbett -> Ebene
    z = RIVER_BOTTOM + (PLAIN - RIVER_BOTTOM) * bank
    z += 1.0 * np.sin(x / 200.0) * np.cos(y / 260.0) * bank   # leichte Unebenheit
    # Südburg-Terrasse: ca. 32 m Plattform um die Südburg (Lage siehe lage.py)
    d = np.hypot((x - SUEDBURG_XY[0]) / 230.0, (y - SUEDBURG_XY[1]) / 200.0)
    z += 4.5 * (1.0 - smooth((d - 0.8) / 0.4))
    return z


def write_asc(path, Z):
    with open(path, "w", encoding="ascii") as f:
        f.write(f"ncols {N}\nnrows {N}\nxllcorner {X0}\nyllcorner {Y1 - (N - 1) * STEP}\n")
        f.write(f"cellsize {STEP}\nNODATA_value -9999\n")
        for row in Z:
            f.write(" ".join(f"{v:.2f}" for v in row) + "\n")


def write_png16(path, arr):
    """Graustufen-PNG, 16 bit, ohne Zusatzbibliothek."""
    h, w = arr.shape
    raw = b"".join(b"\x00" + arr[r].astype(">u2").tobytes() for r in range(h))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 16, 0, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    xs = X0 + STEP * np.arange(N)
    ys = Y1 - STEP * np.arange(N)
    GX, GY = np.meshgrid(xs, ys)
    Z = np.round(hoehe(GX, GY), 2)
    zmin, zmax = float(Z.min()), float(Z.max())
    os.makedirs(DATA, exist_ok=True)
    write_asc(os.path.join(DATA, "babylon_10m_dem.asc"), Z)
    scaled = np.round((Z - zmin) / (zmax - zmin) * 65535).astype(np.uint16)
    write_png16(os.path.join(DATA, "babylon_10m_heightmap_16bit.png"), scaled)
    meta = {
        "description": "Synthetisches 10-m-Geländemodell für Babylon (Stufe A). Kein Original-Raster.",
        "source_note": "Höhen aus den Angaben der Datensatz-JSON (Schwemmebene 24–32 m, Flussbett ca. 21 m, Südburg-Terrasse). Annahme, keine Vermessung.",
        "grid_shape_ny_nx": [N, N],
        "step_m": STEP,
        "x_range_m": [X0, X0 + STEP * (N - 1)],
        "y_range_m": [Y1 - STEP * (N - 1), Y1],
        "elevation_range_m": [zmin, zmax],
        "heightmap_scale_m": [zmin, zmax],
        "water_level_reference_m": 22.0,
        "river_center_x_m": RIVER_X,
        "note_etemenanki": "Etemenanki steht als Körper auf dem Gelände (Basis ca. 28 m). Die Datensatz-Angabe 119 m ist die Gebäudespitze, nicht das Gelände.",
    }
    with open(os.path.join(DATA, "babylon_dem_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"DEM geschrieben: {N}x{N}, Höhe {zmin:.2f} bis {zmax:.2f} m")


if __name__ == "__main__":
    main()
