#!/usr/bin/env python3
"""Horizon: averages the Copernicus GLO-30 tile N40 E014 (tif path as argument) to 150 m and 500 m grids around Pompeii -> daten/umland_cop30.npz.
Present-day relief: the summit of Vesuvius had another shape before AD 79."""
import os, sys
import numpy as np, tifffile
from scipy.ndimage import gaussian_filter, map_coordinates
from grundriss import KX, KY, LAT0, LON0, D
a = tifffile.imread(sys.argv[1]).astype(float); n = a.shape[0]
def grid(step, ext):
    g = gaussian_filter(a, step / 30 / 2.5); xs = np.arange(-ext, ext + 1, step); X, Y = np.meshgrid(xs, xs)
    return np.round(map_coordinates(g, [(41 - (LAT0 + Y / KY)) * n - .5, (LON0 + X / KX - 14) * n - .5], order=1, mode="nearest"), 1).astype(np.float32)
np.savez_compressed(os.path.join(D, "umland_cop30.npz"), fein=grid(150, 6000), grob=grid(500, 25000))
