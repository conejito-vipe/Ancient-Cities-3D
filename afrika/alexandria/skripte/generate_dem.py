#!/usr/bin/env python3
"""Geländemodell für Alexandria aus Copernicus DEM GLO-30 (reale Höhendaten, geglättet).

Quelle: Copernicus DEM GLO-30, Kachel N31_00_E029_00 (3600 × 3600 Pixel, ca. 30 m),
Bezug: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N31_00_E029_00_DEM/
Lizenz: Copernicus-Nutzungsbedingungen (frei, Nennung "Copernicus DEM" angeben).
Die Datei ist ein Oberflächenmodell (DSM): Gebäude und Vegetation sind enthalten. Deshalb wird
das Gelände geglättet (Gauß, ca. 80 m), damit es ungefähr das Bodenniveau zeigt.

Ausgabe in ../daten/:
  alexandria_10m_dem.asc            Gelände, 10 m, ±3500 m × ±3000 m (lokal, Knoten)
  alexandria_dem_meta.json          Metadaten
  alexandria_stadtmauer_trace.json  angenommener Mauerverlauf (aus Küste und See abgeleitet)

Aufruf:  python3 generate_dem.py   (liest daten/quellen/dem_n31e029.tif)
"""
import json
import math
import os

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "daten")
TIF = os.path.join(DATA, "quellen", "dem_n31e029.tif")

# Lokales System (wie Projektdatei): Ursprung 31,2001° N, 29,9187° O
LAT0, LON0 = 31.2001, 29.9187
X0, X1, Y0, Y1, STEP = -3500.0, 3500.0, -3000.0, 3000.0, 10.0
TILE_LAT_TOP, TILE_LON_LEFT, TILE_DEG = 32.0, 29.0, 1.0
SIGMA_M = 80.0

# Monumente: Höhen wie in der Projektdatei (ALX_01 … ALX_06)
FLAT = [  # (cx, cy, L, W, az, zt, margin, blend)
    (-2209.08, -2009.1, 150, 120, 0, 18.0, 40, 60),       # ALX_04 Serapeion
    (-1114.06, -399.6, 65, 55, 0, 11.0, 40, 60),          # ALX_05 Theater
    (-399.92, 488.4, 260, 190, 290, 7.0, 40, 60),         # ALX_03 Königsviertel
    (-3180.32, 1520.7, 60, 60, 0, 12.0, 0, 60),           # ALX_01 Pharos-Sockel
    (-2470.0, 60.0, 160, 100, 0, -2.0, 0, 15),            # ALX_24 Kibotos: künstliches Hafenbecken (Strabon 17.1.10), Lage geschätzt
    # ALX_06 Kanobos-Straße: nicht mehr eingeebnet, die Straße folgt dem Gelände (5,3 km)
]
CAUSEWAY = [(-1923.42, -11.1), (-2351.91, 599.4), (-2875.62, 1265.4)]
CAUSEWAY_HALF_W = 90.0
# Kanobos-Straße: Achse 65°15' (Ferro & Magli, Oxford Journal of Archaeology 2012, arXiv:1103.0939),
# Länge etwa 30 Stadien = 5,3 km (Strabon 17.1.8 und 17.1.10), Mitte im Ursprung
STREET_AZ = 65.25
STREET_LEN = 5300.0
STREET_CENTER_S = -450.0  # Mitte 450 m westlich des Ursprungs, damit das Serapeion (Rhakotis) innerhalb der Westmauer liegt (Annahme)
WALL_MAX = 675.0    # je Seite vom Tor aus: Strabon 7–8 Stadien ≈ 1350 m gesamt (Wasser im heutigen DEM fehlt an den Enden)


def ll_to_local(lat, lon):
    y = (lat - LAT0) * 111320.0
    x = (lon - LON0) * 111320.0 * math.cos(math.radians(LAT0))
    return x, y


def local_to_ll(x, y):
    return LAT0 + y / 111320.0, LON0 + x / (111320.0 * math.cos(math.radians(LAT0)))


def rowcol(lat, lon, n=3600):
    r = (TILE_LAT_TOP - lat) / TILE_DEG * n - 0.5
    c = (lon - TILE_LON_LEFT) / TILE_DEG * n - 0.5
    return r, c


def smooth_tile(raw):
    z = np.where(raw > 0, raw, 0.0)                 # Meer (0) und Seen (<0) gehen als 0 in die Glättung
    px_m = 30.9
    return gaussian_filter(z, SIGMA_M / px_m)


def sample(arr, xs, ys):
    lat = LAT0 + ys / 111320.0
    lon = LON0 + xs / (111320.0 * math.cos(math.radians(LAT0)))
    r, c = rowcol(lat, lon)
    return map_coordinates(arr, [r, c], order=1, mode="nearest")


def flatten(z, GX, GY, cx, cy, L, W, az, zt, margin, blend):
    r = math.radians(az)
    u = np.array([math.sin(r), math.cos(r)])
    v = np.array([-u[1], u[0]])
    dx, dy = GX - cx, GY - cy
    a = dx * u[0] + dy * u[1]
    b = dx * v[0] + dy * v[1]
    ex = np.maximum(np.abs(a) - L / 2 - margin, 0)
    ey = np.maximum(np.abs(b) - W / 2 - margin, 0)
    t = np.clip(np.hypot(ex, ey) / blend, 0, 1)
    w = 1 - (t * t * (3 - 2 * t))
    return z * (1 - w) + zt * w


def seg_dist(px, py, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((px - a[0]) * vx + (py - a[1]) * vy) / (vx * vx + vy * vy), 0, 1)
    return np.hypot(px - (a[0] + t * vx), py - (a[1] + t * vy))


def closure_wall(raw, x):
    """Mauerabschnitt am Schmalseiten-Schluss bei x: von der Küste (nördlich) nach Süden bis zum See."""
    ys = np.arange(1500, -3000 - 1, -10.0)
    vals = sample(raw, np.full_like(ys, x), ys)
    coast = next((y for y, v in zip(ys, vals) if v > 0.5), None)
    if coast is None:
        return None
    lake = next((y for y, v in zip(ys, vals) if y < coast - 50 and v <= 0.0 and v > -50), None)
    if lake is None:
        lake = -3000.0
    return {"x": x, "y_coast": float(coast), "y_lake": float(lake)}


def main():
    raw = np.array(Image.open(TIF), dtype=np.float32)
    smooth = smooth_tile(raw)

    xs = np.arange(X0, X1 + STEP / 2, STEP)
    ys = np.arange(Y0, Y1 + STEP / 2, STEP)
    GX, GY = np.meshgrid(xs, ys)
    flat_x, flat_y = GX.ravel(), GY.ravel()

    z_s = sample(smooth, flat_x, flat_y).reshape(GX.shape)
    z_raw = sample(raw, flat_x, flat_y).reshape(GX.shape)
    z = z_s.copy()
    sea = z_raw == 0.0
    lake = (z_raw < 0.0)
    z = np.where(sea, -2.0, z)
    z = np.where(lake, -1.0, z)
    z = np.where(lake | sea, z, np.maximum(z, 0.5))   # Land mindestens 0,5 m

    for cx, cy, L, W, az, zt, margin, blend in FLAT:
        z = flatten(z, GX, GY, cx, cy, L, W, az, zt, margin, blend)

    # Heptastadion: Damm auf die mittlere Höhe seiner Mittellinie einebnen
    d_cw = np.min([seg_dist(GX, GY, CAUSEWAY[i], CAUSEWAY[i + 1]) for i in range(2)], axis=0)
    strip = d_cw < CAUSEWAY_HALF_W
    causeway_z = float(np.median(z[strip & ~sea])) if np.any(strip & ~sea) else 3.0
    z = np.where(strip, causeway_z, z)

    # Mauer: an beiden Straßenenden senkrecht zur Kanobos-Straße, vom Tor nach Norden bis zum Meer
    # und nach Süden bis zum See (Strabon 17.1.8: Schmalseiten sind Landengen zwischen Meer und See).
    ux, uy = math.sin(math.radians(STREET_AZ)), math.cos(math.radians(STREET_AZ))
    nx, ny = -uy, ux                                     # senkrecht, zeigt nach Nordwesten
    zgrid = z

    def zat(x, y):
        c = int(round((x - X0) / STEP)); r = int(round((y - Y0) / STEP))
        if not (0 <= c < zgrid.shape[1] and 0 <= r < zgrid.shape[0]):
            return None
        return float(zgrid[r, c])

    def walk(x, y, dx, dy, water):
        last = 0.0
        for t in np.arange(0, WALL_MAX + 1, 10.0):
            v = zat(x + dx * t, y + dy * t)
            if v is None or v <= water:
                return last, v is not None
            last = float(t)
        return last, False

    walls, gates = [], []
    for name, sgn in (("Mondtor (Westen)", -1), ("Sonnentor / Kanobisches Tor (Osten)", 1)):
        s_end = STREET_CENTER_S + sgn * STREET_LEN / 2
        ex, ey = s_end * ux, s_end * uy
        t_sea, hit_sea = walk(ex, ey, nx, ny, -1.5)
        t_lake, hit_lake = walk(ex, ey, -nx, -ny, -0.5)
        walls.append({"x1": round(ex + nx * t_sea, 1), "y1": round(ey + ny * t_sea, 1),
                      "x2": round(ex - nx * t_lake, 1), "y2": round(ey - ny * t_lake, 1),
                      "laenge_m": round(t_sea + t_lake, 1),
                      "bis_meer": hit_sea, "bis_see": hit_lake})
        gates.append({"name": name, "x": round(ex, 1), "y": round(ey, 1)})
    check = [w["laenge_m"] for w in walls]

    # Schreiben: ESRI-ASCII, Zeile 0 = Norden
    os.makedirs(DATA, exist_ok=True)
    asc = os.path.join(DATA, "alexandria_10m_dem.asc")
    header = (f"ncols {len(xs)}\nnrows {len(ys)}\nxllcenter {X0:.1f}\nyllcenter {Y0:.1f}\n"
              f"cellsize {STEP:.1f}\nNODATA_value -9999\n")
    with open(asc, "w", encoding="ascii") as f:
        f.write(header)
        for row in np.flipud(z):
            f.write(" ".join(f"{v:.2f}" for v in row) + "\n")

    meta = {
        "description": "Gelände aus Copernicus DEM GLO-30, geglättet (Gauß ca. 80 m), mit Wasserflächen und eingeebneten Bauflächen.",
        "source": "Copernicus DEM GLO-30, Kachel N31_00_E029_00, https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N31_00_E029_00_DEM/",
        "licence": "Copernicus-Nutzungsbedingungen (frei, Nennung 'Copernicus DEM' angeben)",
        "dsm_note": "Oberflächenmodell; Gebäude und Vegetation sind durch die Glättung nur grob enthalten.",
        "grid_shape_ny_nx": [len(ys), len(xs)],
        "step_m": STEP,
        "x_range_m": [X0, X1],
        "y_range_m": [Y0, Y1],
        "anchor": "Knoten, lokales System der Projektdatei (Ursprung 31,2001° N, 29,9187° O)",
        "elevation_range_m": [round(float(z.min()), 2), round(float(z.max()), 2)],
        "sea_floor_m": -2.0,
        "lake_floor_m": -1.0,
        "water_level_reference_m": 0.5,
        "causeway_z_m": round(causeway_z, 2),
        "flattened_structures": [f[:2] for f in FLAT],
    }
    with open(os.path.join(DATA, "alexandria_dem_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    trace = {
        "description": "Stadtmauer an den Schmalseiten (Westen und Osten), senkrecht zur Kanobos-Straße an deren Enden, vom Meer bis zum See. Die langen Seiten liegen laut Strabon 17.1.8 an Meer und See.",
        "basis": "Strabon 17.1.8 (Schmalseiten 7–8 Stadien, Landengen zwischen Meer und See), Strabon 17.1.10 (Längsstraße bis zum Kanobischen Tor), Achilles Tatius 5.1 (Sonnentor und Mondtor an den Enden der Längsstraße), Achse 65°15' nach Ferro & Magli 2012. Genauer Mauerverlauf nicht belegt. Das heutige DEM zeigt an den Straßenenden kein Wasser (Verlandung), daher Länge nach Strabon (1350 m), mittig auf dem Tor (Annahme).",
        "street_azimuth_deg": STREET_AZ,
        "street_length_m": STREET_LEN,
        "street_center_xy": [round(STREET_CENTER_S * math.sin(math.radians(STREET_AZ)), 1), round(STREET_CENTER_S * math.cos(math.radians(STREET_AZ)), 1)],
        "wall_length_m_from_dem": check,
        "strabo_short_side_m": [1240, 1420],
        "walls": walls,
        "gates": gates,
    }
    with open(os.path.join(DATA, "alexandria_stadtmauer_trace.json"), "w", encoding="utf-8") as f:
        json.dump(trace, f, ensure_ascii=False, indent=2)

    print("DEM:", asc, z.shape, meta["elevation_range_m"], "Heptastadion-Höhe", round(causeway_z, 2))
    print("Mauer:", walls)


if __name__ == "__main__":
    main()
