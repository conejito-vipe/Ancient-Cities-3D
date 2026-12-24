"""Priene: terrain. In the city the surveyed heights of 1904 correct Copernicus; streets and terraces are exact flat pieces,
the natural ground runs below them. Outside: Copernicus, with the ancient lagoon (west), lake/marsh (east) and river arms."""
import csv, math, os
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter, distance_transform_edt, minimum_filter
from shapely.geometry import Polygon, box as sbox
from kern import *

DAT = os.path.join(HERE, "..", "daten")
REC = os.path.join(DAT, "recherche")
WASSER = 0.5                                             # water level (assumption, near ancient sea level)


def lade(f):
    k = {}
    with open(os.path.join(DAT, f)) as h:
        for _ in range(6):
            a, b = h.readline().split(); k[a] = float(b)
        Z = np.loadtxt(h)
    return Z[::-1], k["xllcorner"] + 0, k["yllcorner"] + 0, k["cellsize"]


Zc, X0, Y0, DC = lade("priene_dem_cop30.asc")
X0 = Y0 = -1500.
Zu, _, _, DU = lade("priene_umland_200m.asc")
P = [(float(r["x_m"]), float(r["y_m"]), float(r["hoehe_1904_m"])) for r in csv.DictReader(open(os.path.join(REC, "hoehenpunkte.csv"), encoding="utf-8"))]
P += [(-145.5, 112.2, 129.0), (-120., -95., 78.8), (-95., -100, 79.3), (-280, 32, 82), (-85., -78., 81.5), (-125., -78., 82.0), (-12., 1., 91.7), (4., 1., 91.45), (22., 1., 91.45), (36., 1., 91.7)]   # Demeter terrace; Westtorstrasse below the temple is cut into the rock
P = np.array(P)


def cop(x, y):
    x, y = np.atleast_1d(x), np.atleast_1d(y)
    return map_coordinates(Zc, [(np.asarray(y, float) - Y0) / DC, (np.asarray(x, float) - X0) / DC], order=1, mode="nearest")


def _k(d):
    return np.exp(-(d / 45.) ** 1.3)


_D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
_w = np.linalg.solve(_k(_D) + np.eye(len(P)) * .02, P[:, 2] - cop(P[:, 0], P[:, 1]))
_rng = np.random.default_rng(4)
_nz = [gaussian_filter(_rng.standard_normal((512, 512)), s, mode="wrap") for s in (2, 6)]
_nz = [a / a.std() for a in _nz]


def rausch(x, y, m, k=0):
    """periodic noise, m = metres per cell"""
    return map_coordinates(_nz[k], [np.asarray(y, float) / m % 512, np.asarray(x, float) / m % 512], order=1, mode="wrap")


def natur(x, y, detail=True):
    """natural ground (m a.s.l.), arrays allowed"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = cop(x, y)
    r = np.zeros_like(z)
    for (px, py, _), w in zip(P, _w):
        r = r + w * _k(np.hypot(x - px, y - py))
    z = z + r
    if detail:
        e = 7.
        s = np.hypot(cop(x + e, y) - cop(x - e, y), cop(x, y + e) - cop(x, y - e)) / (2 * e)
        st = np.clip((s - .55) / .6, 0, 1)
        z = z + st * (5.5 * np.abs(rausch(x, y * .25, 2.4)) - 3.5) + np.clip(s * 1.5, .05, .5) * rausch(x, y, 1.6) * .6     # cliff ribs, small relief
    return ebene(x, y, z)


def ebene(x, y, z):
    """ancient plain: shallow lagoon in the west, marshy lake in the east, silt land with river arms between (assumption after Q15, Q17)"""
    nz = rausch(x, y, 28., 1)
    west = 1 / (1 + np.exp((x + 330 + 160 * nz + .18 * y) / 60))
    ost = np.clip((x - 420 + 130 * nz) / 200, 0, 1) * np.clip((nz + .55) * 1.6, 0, 1)
    w = np.maximum(west, ost * .9)
    for a, b, c, L in ((-520, .10, 85, 640), (-980, -.06, 130, 900)):           # meander arms
        d = np.abs(y - (a + b * x + c * np.sin(x / L * 6.283 + a) + 35 * np.sin(x / L * 17)))
        w = np.maximum(w, np.clip(1.25 - d / 26, 0, 1))
    t = np.clip((7.2 - z) / 3.2, 0, 1); t = t * t * (3 - 2 * t)
    return z - t * w * (z + 1.6) - t * (1 - w) * (z - np.clip(z * .35 + .9 + .25 * nz, 1.0, 4))


# ------------------------------------------------------------------ streets
GX = {16: -301.6, 15: -262.5, 14: -222.5, 13: -184.3, 12: -145.3, 11: -104.8, 10: -64.8, 9: -23.3, 8: 16.7, 7: 58.5, 6: 98.0, 5: 138.7, 4: 178.2, 3: 218.2, 2: 258.4}
GW = {16: 3.35, 15: 3.4, 14: 3.3, 13: 3.6, 12: 3.7, 11: 3.5, 10: 3.8, 9: 5.6, 8: 3.5, 7: 4.3, 6: 3.5, 5: 3.5, 4: 3.5, 3: 3.5, 2: 3.5}
SY = dict(O=50.3, T=0.6, A=-51.5, W=-104.3, Q=-158.6, U=-210.3)
SW = dict(O=3.6, T=4.3, A=4.4, W=7.0, Q=5.9, U=4.2)


class Boden:
    """registry of all flat pieces and streets; makes their meshes with walls down to the lower neighbour"""
    X0, X1, Y0, Y1, D = -480., 345., -345., 190., .5

    def __init__(self):
        self.nx, self.ny = int((self.X1 - self.X0) / self.D), int((self.Y1 - self.Y0) / self.D)
        self.F = np.full((self.ny, self.nx), np.nan)
        self.st = []                                     # (polygon, z or (z along axis), kind)
        xs, ys = self.X0 + (np.arange(self.nx) + .5) * self.D, self.Y0 + (np.arange(self.ny) + .5) * self.D
        self.GX_, self.GY_ = np.meshgrid(xs, ys)

    def _maske(self, poly):
        import cv2
        m = np.zeros(self.F.shape, np.uint8)
        for g in (poly.geoms if hasattr(poly, "geoms") else [poly]):
            for i, r in enumerate([g.exterior, *g.interiors]):
                c = np.array(r.coords)[:, :2]
                cv2.fillPoly(m, [np.round(((c - [self.X0, self.Y0]) / self.D - .5) * 16).astype(np.int32)], 0 if i else 1, shift=4)
        return m.astype(bool)

    def flach(self, poly, z, mat="Erde", col=W1, wand="Bruchstein", gruppe="Boden", wcol=W1, ueber=False):
        m = self._maske(poly)
        if not ueber: m &= np.isnan(self.F)
        self.F[m] = z
        self.st.append((poly, z, mat, col, wand, gruppe, wcol))

    def mulde(self, poly, z):
        """keeps the natural ground below z without making a floor (the building has its own)"""
        self.F[self._maske(poly)] = z

    def schraeg(self, x0, x1, y0, y1, achse, prof, mat, col, wand, gruppe, stufen=False):
        """street strip; prof = [(s, z)] along the axis ('x' or 'y'); stufen: real steps instead of a slope"""
        prof = np.array(prof, float)
        m = self._maske(sbox(x0, y0, x1, y1)) & np.isnan(self.F)
        s = self.GX_ if achse == "x" else self.GY_
        self.F[m] = np.interp(s[m], prof[:, 0], prof[:, 1])
        self.st.append(((x0, x1, y0, y1, achse, prof, stufen), None, mat, col, wand, gruppe, W1))

    def hoehe(self, x, y):
        """floor or natural ground at a point"""
        i, j = int((y - self.Y0) / self.D), int((x - self.X0) / self.D)
        if 0 <= i < self.ny and 0 <= j < self.nx and not np.isnan(self.F[i, j]):
            return float(self.F[i, j])
        return float((self.gel if hasattr(self, "T") else natur)(np.array([x]), np.array([y]))[0])

    def belegt(self, x, y):
        i, j = int((y - self.Y0) / self.D), int((x - self.X0) / self.D)
        return 0 <= i < self.ny and 0 <= j < self.nx and not np.isnan(self.F[i, j])

    def abschluss(self):
        """natural ground adapted to the floors: below them, and meeting their edges"""
        F = self.F; fest = ~np.isnan(F)
        N = natur(self.GX_, self.GY_)
        d, idx = distance_transform_edt(~fest, return_indices=True)
        d = d * self.D
        Fn = np.where(fest, F, 0)[idx[0], idx[1]]
        Fn = gaussian_filter(Fn, 5) * .5 + Fn * .5
        t = np.clip((d - 1) / 11, 0, 1); t = t * t * (3 - 2 * t)
        aus = (Fn - .12) * (1 - t) + N * t
        big = np.where(fest, F, 1e4)
        innen = minimum_filter(big, size=int(12 / self.D)) - .5
        self.T = np.where(fest, innen, aus)
        # close to a floor edge never above that floor's level beside it
        self.T = np.where(~fest & (d < 3.2), np.minimum(self.T, minimum_filter(big, size=int(5 / self.D)) - .08 + d * .02), self.T)

    def gel(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        z = natur(x, y)
        c, r = (x - self.X0) / self.D - .5, (y - self.Y0) / self.D - .5
        ins = (c > 0) & (r > 0) & (c < self.nx - 1) & (r < self.ny - 1)
        if ins.any():
            zi = map_coordinates(self.T, [r[ins], c[ins]], order=1)
            rand = np.minimum.reduce([c[ins], r[ins], self.nx - 1 - c[ins], self.ny - 1 - r[ins]]) * self.D
            k = np.clip(rand / 10, 0, 1)
            z = z.copy(); z[ins] = zi * k + z[ins] * (1 - k)
        return z

    def _unten(self, a, b, nrm, z):
        """lowest neighbour along an edge (points 0.6 m outside); None if no wall is needed"""
        L = math.dist(a, b); lo = 1e9
        for t in np.linspace(.04, .96, max(2, int(L / 1.2) + 1)):
            x, y = a[0] + (b[0] - a[0]) * t + nrm[0] * .6, a[1] + (b[1] - a[1]) * t + nrm[1] * .6
            i, j = int((y - self.Y0) / self.D), int((x - self.X0) / self.D)
            if 0 <= i < self.ny and 0 <= j < self.nx:
                lo = min(lo, self.T[i, j] if np.isnan(self.F[i, j]) else self.F[i, j])
        return None if lo > z - .01 else lo - .9

    def netze(self, szene):
        G = {}
        for poly, z, mat, col, wand, gr, wcol in self.st:
            n = G.setdefault(gr, Netz())
            if z is not None:
                n.polygon(poly, z, mat, col)
                for g in (poly.geoms if hasattr(poly, "geoms") else [poly]):
                    c = list(orient(g).exterior.coords)
                    for p, q in zip(c, c[1:]):
                        L = math.dist(p[:2], q[:2])
                        if L < .05: continue
                        k = max(1, int(L / 6)); nr = ((q[1] - p[1]) / L, -(q[0] - p[0]) / L)
                        for i in range(k):
                            a = [p[j] + (q[j] - p[j]) * i / k for j in (0, 1)]; b = [p[j] + (q[j] - p[j]) * (i + 1) / k for j in (0, 1)]
                            u = self._unten(a, b, nr, z)
                            if u is not None: n.flaeche([(*a, u), (*b, u), (*b, z), (*a, z)], wand, wcol)
                continue
            x0, x1, y0, y1, ax, prof, stufen = poly
            pts = [tuple(prof[0])]
            for (s0, z0), (s1, z1) in zip(prof, prof[1:]):
                dz = z1 - z0
                if stufen and abs(dz) / max(s1 - s0, .01) > .13:
                    k = max(1, round(abs(dz) / .19))
                    for i in range(k):
                        s = s0 + (s1 - s0) * i / k
                        a, b = (z0 + dz * i / k, z0 + dz * (i + 1) / k)
                        pts += [(s, a), (s, b)] if dz > 0 else [(s, a), (s, b)]
                    pts.append((s1, z1))
                else:
                    m = max(1, int((s1 - s0) / 8))
                    pts += [(s0 + (s1 - s0) * i / m, z0 + dz * i / m) for i in range(1, m + 1)]
            for (s0, z0), (s1, z1) in zip(pts, pts[1:]):
                if ax == "x": q = [(s0, y0, z0), (s1, y0, z1), (s1, y1, z1), (s0, y1, z0)]
                else: q = [(x0, s0, z0), (x1, s0, z0), (x1, s1, z1), (x0, s1, z1)]
                if s1 - s0 < 1e-6:
                    if abs(z1 - z0) < 1e-6: continue
                    if z1 < z0: q = q[::-1]
                    n.flaeche(q, "Marmor" if stufen else mat, (.8, .8, .8)); continue
                P_ = np.array(q); s = MAT[mat][1]
                n.flaeche(q, mat, col, uv=P_[:, :2] / s)
                if s1 - s0 < .02: continue
                for side in (0, 1):                      # side walls
                    if ax == "x": a, b, nr = ((s0, y0), (s1, y0), (0, -1)) if side == 0 else ((s1, y1), (s0, y1), (0, 1))
                    else: a, b, nr = ((x1, s0), (x1, s1), (1, 0)) if side == 0 else ((x0, s1), (x0, s0), (-1, 0))
                    za, zb = (z0, z1) if (side == 0) else (z1, z0)
                    if s1 - s0 < 1.2 and int(s0 * 7) % 1: continue
                    u = self._unten(a, b, nr, min(za, zb))
                    if u is not None: n.flaeche([(*a, u), (*b, u), (*b, zb), (*a, za)], wand)
        for k, n in G.items():
            szene.teil(k, n)


def strassenhoehen():
    """heights of the street crossings"""
    H = {}
    for k, y in SY.items():
        for g, x in GX.items():
            H[k, g] = float(natur(np.array([x]), np.array([y]), False)[0])
    return H


if __name__ == "__main__":
    H = strassenhoehen()
    print("      " + " ".join(f"{g:6d}" for g in GX))
    for k in SY: print(k, SY[k], " ".join(f"{H[k, g]:6.1f}" for g in GX))
