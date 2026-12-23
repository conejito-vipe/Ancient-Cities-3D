"""Surroundings of the model from Copernicus DEM GLO-30: two nested grids around the 10 m grid of lade_dem_copernicus.py.

Run: python3 -I lade_umland_copernicus.py <path/to/tile.tif>     (same tile and local grid as lade_dem_copernicus.py)
Out: daten/machu_picchu_umland_50m.asc (+-3 km), daten/machu_picchu_umland_200m.asc (+-9 km); row 0 = north, metres a.s.l.
"""
import math, os, sys
import numpy as np
import rasterio
from scipy.ndimage import gaussian_filter, map_coordinates

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten")
LAT0, LON0 = -13.1631, -72.545
with rasterio.open(sys.argv[1]) as src:
    arr, inv = src.read(1).astype(float), ~src.transform
for step, half, sigma in ((50, 3000, 0.0), (200, 9000, 2.0)):
    xs, ys = np.arange(-half, half + 1, step), np.arange(half, -half - 1, -step)
    X, Y = np.meshgrid(xs, ys)
    c, r = inv * (LON0 + X / (111320.0 * math.cos(math.radians(LAT0))), LAT0 + Y / 110574.0)
    a = gaussian_filter(arr, sigma) if sigma else arr
    # same index convention as lade_dem_copernicus.py (rowcol without half-pixel shift), so the grids join
    Z = map_coordinates(a, [r, c], order=1)
    out = os.path.join(DATA, f"machu_picchu_umland_{step}m.asc")
    with open(out, "w") as f:
        f.write(f"ncols {len(xs)}\nnrows {len(ys)}\nxllcorner {-half}\nyllcorner {-half}\ncellsize {step}\nNODATA_value -9999\n")
        np.savetxt(f, Z, fmt="%.1f")
    print(out, Z.shape, Z.min().round(1), Z.max().round(1))
