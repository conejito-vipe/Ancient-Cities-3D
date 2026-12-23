"""Build the Rome terrain grid from Copernicus DEM GLO-30 (real data, 30 m).

Input : cop_n41_e012.tif (Copernicus_DSM_COG_10_N41_00_E012_00_DEM, WGS84), passed as argument 1
Output: europa/rom/daten/rom_dem_copernicus_10m.asc (ESRI ASCII, local metres, 10 m grid)
        europa/rom/daten/rom_dem_copernicus_10m_heightmap_16bit.png
        europa/rom/daten/rom_dem_copernicus_meta.json
Grid: identical to rom_alles_komplett_v5.json: x -1200..1400 m (261 cols), y -1000..1100 m (211 rows),
origin Forum Romanum 41.8925 N, 12.4853 E. Bilinear sampling; 30 m data resampled to 10 m.
Caveat: GLO-30 is a surface model (DSM): buildings and trees are included.
"""
import json
import math
import os
import sys

import numpy as np
import tifffile
from PIL import Image

LAT0, LON0 = 41.8925, 12.4853
M_PER_DEG_LAT = 111320.0
M_PER_DEG_LON = 111320.0 * math.cos(math.radians(LAT0))
X0, X1, Y0, Y1, STEP = -1200.0, 1400.0, -1000.0, 1100.0, 10.0

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "daten"))


def main(tif_path):
    with tifffile.TiffFile(tif_path) as tf:
        page = tf.pages[0]
        arr = page.asarray().astype(np.float64)
        tags = page.tags
        scale = tags["ModelPixelScaleTag"].value
        tie = tags["ModelTiepointTag"].value
    lon_ul, lat_ul = tie[3], tie[4]
    dlon, dlat = scale[0], scale[1]
    nrows, ncols = arr.shape

    xs = np.arange(X0, X1 + STEP / 2, STEP)
    ys = np.arange(Y1, Y0 - STEP / 2, -STEP)  # north to south, like ESRI ASCII
    lons = LON0 + xs / M_PER_DEG_LON
    lats = LAT0 + ys / M_PER_DEG_LAT

    col_f = (lons - lon_ul) / dlon - 0.5
    row_f = (lat_ul - lats) / dlat - 0.5
    c0 = np.clip(np.floor(col_f).astype(int), 0, ncols - 2)
    r0 = np.clip(np.floor(row_f).astype(int), 0, nrows - 2)
    tc = np.clip(col_f - c0, 0, 1)
    tr = np.clip(row_f - r0, 0, 1)
    R, C = np.meshgrid(r0, c0, indexing="ij")
    TR, TC = np.meshgrid(tr, tc, indexing="ij")
    z = (arr[R, C] * (1 - TC) * (1 - TR) + arr[R, C + 1] * TC * (1 - TR)
         + arr[R + 1, C] * (1 - TC) * TR + arr[R + 1, C + 1] * TC * TR)
    nodata = arr < -1000
    z[nodata[R, C]] = np.nan

    valid = ~np.isnan(z)
    zmin, zmax = float(np.nanmin(z)), float(np.nanmax(z))
    nrows_g, ncols_g = z.shape

    asc = os.path.join(DATA, "rom_dem_copernicus_10m.asc")
    with open(asc, "w", encoding="ascii") as f:
        f.write(f"ncols {ncols_g}\nnrows {nrows_g}\nxllcorner {X0}\nyllcorner {Y0}\n"
                f"cellsize {STEP}\nNODATA_value -9999\n")
        for row in z:
            f.write(" ".join("-9999" if np.isnan(v) else f"{v:.2f}" for v in row) + "\n")

    zn = np.where(valid, (z - zmin) / max(zmax - zmin, 1e-6), 0.0)
    png = os.path.join(DATA, "rom_dem_copernicus_10m_heightmap_16bit.png")
    Image.fromarray((zn * 65535).round().astype(np.uint16)).save(png)

    meta = {
        "source": "Copernicus DEM GLO-30 (tile N41 E012), via AWS open data bucket copernicus-dem-30m",
        "type": "DSM (surface model, includes buildings and vegetation)",
        "native_resolution_m": 30,
        "grid_resolution_m": STEP,
        "resampling": "bilinear, 30 m -> 10 m",
        "grid_shape_ny_nx": [nrows_g, ncols_g],
        "x_range_m": [X0, X1], "y_range_m": [Y0, Y1],
        "origin": {"name": "Forum Romanum", "lat": LAT0, "lon": LON0, "elevation_m": 15.0},
        "elevation_range_m": [round(zmin, 2), round(zmax, 2)],
        "valid_cells": int(valid.sum()),
        "licence": "Copernicus DEM: free licence (Copernicus / EU and ESA)",
        "attribution": ("Produced using Copernicus WorldDEM-30 ... DLR e.V. (2010-2014) and Airbus Defence "
                        "and Space GmbH (2014-2018), provided under COPERNICUS by the European Union and ESA; "
                        "all rights reserved. (Modified data: this notice applies, see licence PDF.)"),
        "caveat_ancient_level": "Modern surface, not ancient ground level. Ancient Tiber level (c. 6-7 m) not verified.",
        "tool": "europa/rom/skripte/dem_aus_copernicus.py",
    }
    with open(os.path.join(DATA, "rom_dem_copernicus_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps({"shape": [nrows_g, ncols_g], "z": [zmin, zmax], "valid": int(valid.sum())}))


if __name__ == "__main__":
    main(sys.argv[1])
