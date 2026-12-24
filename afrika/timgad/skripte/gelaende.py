"""Timgad: ground heights and coordinate helpers.
Local metres: x east, y north, z above sea level, origin 35.4842 / 6.4686 (daten/standort.json).
P(e, n): point of the boundary plan DZ-194 (E - 270000, N - 3929000) -> local metres; affine form of the fit in
daten/recherche/stadtplan_gelaende.md, error below 2 cm. CF: city frame, a = east along the decumanus, b = south."""
import csv, math, os
import numpy as np
import shapely
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter
from kit import Frame
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten")
rows = lambda f: list(csv.DictReader(open(os.path.join(D, "recherche", f), encoding="utf-8")))
AF = ((.9972280751880372, -.052626683347097636, -362.82799220699815), (.05250813324029763, .9949816540824296, -400.7643176129377))
P = lambda e, n: tuple(q[0] * e + q[1] * n + q[2] for q in AF)
def azp(p, q): (x0, y0), (x1, y1) = P(*p), P(*q); return math.degrees(math.atan2(x1 - x0, y1 - y0)) % 360
AZ = azp((0, 0), (1000, 1000 * math.tan(math.radians(1.888)))); CF = Frame(0, 0, AZ)
cf = lambda e, n: CF.inv(*P(e, n))
def _asc(f): t = open(os.path.join(D, f)).read().split("\n"); return np.array([list(map(float, l.split())) for l in t[6:] if l.strip()])[::-1]
_z = _asc("timgad_dem_cop30.asc"); _z = gaussian_filter(_z, 1.4); _n = np.linspace(-1500, 1500, len(_z)); _dem = RegularGridInterpolator((_n, _n), _z, bounds_error=False, fill_value=None)
_u = _asc("timgad_umland_300m.asc"); _m = np.linspace(-21000, 21000, len(_u)); umland = RegularGridInterpolator((_m, _m), _u, bounds_error=False, fill_value=None)
FLAT = []                                            # (polygon, level, feather width): levelled terraces, filled by bauten.ebenen()
def ground(x, y):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); z = _dem(np.stack([y, x], -1)); z = np.array(z, float).reshape(x.shape)
    for g, h, f in FLAT:
        x0, y0, x1, y1 = g.bounds; k = (x > x0 - f) & (x < x1 + f) & (y > y0 - f) & (y < y1 + f)
        if not np.any(k): continue
        d = shapely.distance(shapely.points(x[k], y[k]), g) if x.ndim else np.array(shapely.distance(shapely.Point(float(x), float(y)), g)); w = np.clip(1 - d / f, 0, 1); w = w * w * (3 - 2 * w)
        if x.ndim: z[k] = z[k] * (1 - w) + h * w
        else: z = z * (1 - w) + h * w
    return z
g1 = lambda x, y: float(ground(float(x), float(y)))
gz = lambda dz: (lambda x, y: ground(x, y) + dz)
