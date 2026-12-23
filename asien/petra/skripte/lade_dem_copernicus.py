"""Resamples Copernicus DEM GLO-30 (30 m, surface model) to the Petra grid: 10 m, 281 x 281, extent +-1400 m around the origin.

Source tile: Copernicus_DSM_COG_10_N30_00_E035_00_DEM.tif
  https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N30_00_E035_00_DEM/Copernicus_DSM_COG_10_N30_00_E035_00_DEM.tif
  (https://registry.opendata.aws/copernicus-dem, Copernicus licence, free use)

Run:  python3 -I lade_dem_copernicus.py <pfad/zum/tile.tif>
Out:  daten/petra_dem_cop30_10m.asc   (ESRI ASCII grid, row 0 = north)

Local grid: origin Kolonnadenstrasse (30.3285 N, 35.4444 E), equirectangular approximation.
Hinweis: v5 nennt 201 x 201 Zellen, aber x_range +-1400 m; bei 10 m ergibt das 281 Zellen. Hier wird der x_range genommen.
"""
import os, sys, math
import numpy as np
import rasterio
from rasterio.transform import rowcol

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "daten")
TIF = sys.argv[1]
LAT0, LON0 = 30.3285, 35.4444
STEP, EXT = 10.0, 1400.0
xs = np.arange(-EXT, EXT + STEP / 2, STEP)
ys = np.arange(EXT, -EXT - STEP / 2, -STEP)
X, Y = np.meshgrid(xs, ys)
LAT = LAT0 + Y / 110574.0
LON = LON0 + X / (111320.0 * math.cos(math.radians(LAT0)))

with rasterio.open(TIF) as src:
    arr = src.read(1).astype(np.float64)
    tr = src.transform
    rows, cols = rowcol(tr, LON.ravel(), LAT.ravel(), op=lambda v: v)
    rows = np.asarray(rows, dtype=float).reshape(LAT.shape)
    cols = np.asarray(cols, dtype=float).reshape(LAT.shape)

r0 = np.clip(np.floor(rows).astype(int), 0, arr.shape[0] - 2)
c0 = np.clip(np.floor(cols).astype(int), 0, arr.shape[1] - 2)
fr = np.clip(rows - r0, 0, 1)
fc = np.clip(cols - c0, 0, 1)
Z = (arr[r0, c0] * (1 - fr) * (1 - fc) + arr[r0, c0 + 1] * (1 - fr) * fc
     + arr[r0 + 1, c0] * fr * (1 - fc) + arr[r0 + 1, c0 + 1] * fr * fc)

out = os.path.join(DATA, "petra_dem_cop30_10m.asc")
os.makedirs(DATA, exist_ok=True)
header = (f"ncols {len(xs)}\nnrows {len(ys)}\nxllcorner {-EXT}\nyllcorner {-EXT}\n"
          f"cellsize {STEP}\nNODATA_value -9999\n")
with open(out, "w") as f:
    f.write(header)
    np.savetxt(f, Z, fmt="%.2f")
print("geschrieben:", out, "min", round(float(Z.min()), 1), "max", round(float(Z.max()), 1))
