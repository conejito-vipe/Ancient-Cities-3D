"""Surroundings of Timgad from Copernicus DEM GLO-30: 300 m grid, +-21 km, for the Aures mountains and the plain around the model.

Run: python3 -I lade_umland_copernicus.py <Copernicus_DSM_COG_10_N35_00_E006_00_DEM.tif>
Tile: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E006_00_DEM/Copernicus_DSM_COG_10_N35_00_E006_00_DEM.tif
Out: daten/timgad_umland_300m.asc (row 0 = north, metres above sea level)
Copernicus DEM: (c) DLR e.V. 2010-2014, (c) Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the EU and ESA.
"""
import math, os, sys
import numpy as np
import rasterio
from scipy.ndimage import gaussian_filter, map_coordinates

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten")
LAT0, LON0 = 35.4842, 6.4686
with rasterio.open(sys.argv[1]) as src:
    arr, inv = src.read(1).astype(float), ~src.transform
step, half = 300, 21000
xs, ys = np.arange(-half, half + 1, step), np.arange(half, -half - 1, -step)
X, Y = np.meshgrid(xs, ys)
R = 6371008.8
c, r = inv * (LON0 + np.degrees(X / (R * math.cos(math.radians(LAT0)))), LAT0 + np.degrees(Y / R))
Z = map_coordinates(gaussian_filter(arr, 2.0), [r - 0.5, c - 0.5], order=1, mode="nearest")
out = os.path.join(DATA, "timgad_umland_300m.asc")
with open(out, "w") as f:
    f.write(f"ncols {len(xs)}\nnrows {len(ys)}\nxllcorner {-half}\nyllcorner {-half}\ncellsize {step}\nNODATA_value -9999\n")
    np.savetxt(f, Z, fmt="%.1f")
print(out, Z.shape, Z.min().round(1), Z.max().round(1))
