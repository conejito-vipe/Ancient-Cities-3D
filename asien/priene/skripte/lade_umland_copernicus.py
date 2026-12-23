"""Surroundings of Priene from Copernicus DEM GLO-30: 200 m grid, +-13 km, for mountains, plain and coast around the model.

Run: python3 -I lade_umland_copernicus.py <Copernicus_DSM_COG_10_N37_00_E027_00_DEM.tif>
Tile: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N37_00_E027_00_DEM/Copernicus_DSM_COG_10_N37_00_E027_00_DEM.tif
Out: daten/priene_umland_200m.asc (row 0 = north, metres above sea level)
Copernicus DEM: (c) DLR e.V. 2010-2014, (c) Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the EU and ESA.
"""
import math, os, sys
import numpy as np
import rasterio
from scipy.ndimage import gaussian_filter, map_coordinates

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten")
LAT0, LON0 = 37.6597, 27.2978
with rasterio.open(sys.argv[1]) as src:
    arr, inv = src.read(1).astype(float), ~src.transform
step, half = 200, 13000
xs, ys = np.arange(-half, half + 1, step), np.arange(half, -half - 1, -step)
X, Y = np.meshgrid(xs, ys)
R = 6371008.8
c, r = inv * (LON0 + np.degrees(X / (R * math.cos(math.radians(LAT0)))), LAT0 + np.degrees(Y / R))
Z = map_coordinates(gaussian_filter(arr, 2.0), [r - 0.5, c - 0.5], order=1, mode="nearest")
out = os.path.join(DATA, "priene_umland_200m.asc")
with open(out, "w") as f:
    f.write(f"ncols {len(xs)}\nnrows {len(ys)}\nxllcorner {-half}\nyllcorner {-half}\ncellsize {step}\nNODATA_value -9999\n")
    np.savetxt(f, Z, fmt="%.1f")
print(out, Z.shape, Z.min().round(1), Z.max().round(1))
