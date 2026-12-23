"""Resamples Copernicus DEM GLO-30 (30 m, surface model) to the stage A grid: 10 m, 161 x 181, same extent as the data file.

Source tile: Copernicus_DSM_COG_10_S14_00_W073_00_DEM.tif
  https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S14_00_W073_00_DEM/Copernicus_DSM_COG_10_S14_00_W073_00_DEM.tif
  (listed at https://registry.opendata.aws/copernicus-dem, free for the general public under the Copernicus licence)

Run:  python3 -I lade_dem_copernicus.py <pfad/zum/tile.tif>
Out:  daten/machu_picchu_dem_cop30_10m.asc   (ESRI ASCII grid, row 0 = north)

Local grid: origin at Hauptplatz (-13.1631, -72.545), equirectangular approximation
(1 m = 1/110574 deg lat, 1/(111320 cos lat) deg lon). Values are bilinearly interpolated.
Note: GLO-30 is a surface model (includes vegetation and buildings), not a bare-earth DTM.
"""
import os, sys, math
import numpy as np
import rasterio
from rasterio.transform import rowcol

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "daten")
TIF = sys.argv[1]
LAT0, LON0 = -13.1631, -72.545
STEP, X0, X1, Y0, Y1 = 10.0, -800.0, 800.0, -900.0, 900.0
xs = np.arange(X0, X1 + STEP / 2, STEP)
ys = np.arange(Y1, Y0 - STEP / 2, -STEP)
X, Y = np.meshgrid(xs, ys)
LAT = LAT0 + Y / 110574.0
LON = LON0 + X / (111320.0 * math.cos(math.radians(LAT0)))

with rasterio.open(TIF) as src:
    arr = src.read(1).astype(np.float64)
    tr = src.transform
    rows, cols = rowcol(tr, LON.ravel(), LAT.ravel(), op=lambda v: v)
    rows = np.asarray(rows, dtype=float).reshape(LAT.shape)
    cols = np.asarray(cols, dtype=float).reshape(LAT.shape)
    rows, cols = rows - 0.5, cols - 0.5      # pixel edges -> pixel centres (fixed 23.12.2026: the grid was about 15 m off)

r0 = np.clip(np.floor(rows).astype(int), 0, arr.shape[0] - 2)
c0 = np.clip(np.floor(cols).astype(int), 0, arr.shape[1] - 2)
fr = np.clip(rows - r0, 0, 1)
fc = np.clip(cols - c0, 0, 1)
Z = (arr[r0, c0] * (1 - fr) * (1 - fc) + arr[r0, c0 + 1] * (1 - fr) * fc
     + arr[r0 + 1, c0] * fr * (1 - fc) + arr[r0 + 1, c0 + 1] * fr * fc)

out = os.path.join(DATA, "machu_picchu_dem_cop30_10m.asc")
header = (f"ncols {len(xs)}\nnrows {len(ys)}\nxllcorner {X0}\nyllcorner {Y0}\n"
          f"cellsize {STEP}\nNODATA_value -9999\n")
with open(out, "w") as f:
    f.write(header)
    np.savetxt(f, Z, fmt="%.2f")
print("geschrieben:", out, "min", round(float(Z.min()), 1), "max", round(float(Z.max()), 1))
