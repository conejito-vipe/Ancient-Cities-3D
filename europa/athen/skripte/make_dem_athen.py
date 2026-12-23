"""Athen: Copernicus-DEM (GLO-30) auf das 10-m-Raster des Datensatzes umrechnen.

Eingabe: Kachel Copernicus_DSM_COG_10_N37_00_E023_00_DEM.tif (1 Bogensekunde, WGS84),
  Download: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N37_00_E023_00_DEM/Copernicus_DSM_COG_10_N37_00_E023_00_DEM.tif
  (Lizenz: Copernicus DEM, frei nutzbar mit Namensnennung. Die Kachel selbst wird nicht ins Repo gelegt.)
Aufruf:  python3 europa/athen/skripte/make_dem_athen.py <pfad/zur/tif>
Ausgabe: europa/athen/daten/athen_dem_10m.asc (ESRI ASCII, Raster wie Datensatz: x -1000..1200, y -900..1000, 10 m)

Hinweis: Copernicus DEM ist ein Oberflächenmodell. Moderne Bebauung ist enthalten. Ein 3x3-Median (Quelle)
und ein 7x7-Median in der Unterstadt (unter 118 m) mindern Gebäudespitzen. Die Bauplätze übernehmen ohnehin
die Basishöhen der Bauwerke.
Umrechnung wie im Datensatz: 1 Grad Breite = 111 320 m, 1 Grad Länge = 111 320 m * cos(37.9715°).
Bezugspunkt (0,0): Parthenon 37.9715 N, 23.7267 E.
"""
import sys
import math
import numpy as np
import tifffile

LAT0, LON0 = 37.9715, 23.7267
M_DEG = 111320.0
COS0 = math.cos(math.radians(LAT0))
XS = np.arange(-1000, 1200 + 0.5, 10.0)    # 221, wie Datensatz
YS = np.arange(-900, 1000 + 0.5, 10.0)     # 191, wie Datensatz

def main(tif):
    a = tifffile.imread(tif).astype("float32")
    # Geotransformation der Kachel: obere linke Ecke 23.0 E / 38.0 N, Pixel 1/3600 Grad
    px = 1.0 / 3600.0
    # Ausschnitt um Athen (mit Rand)
    r0, r1 = int((38.0 - 37.99) / px), int((38.0 - 37.955) / px)
    c0, c1 = int((23.70 - 23.0) / px), int((23.75 - 23.0) / px)
    crop = a[r0:r1, c0:c1]
    # 3x3-Medianfilter (Gebäude mindern)
    pad = np.pad(crop, 1, mode="edge")
    stack = np.stack([pad[i:i + crop.shape[0], j:j + crop.shape[1]] for i in range(3) for j in range(3)])
    med = np.median(stack, axis=0)

    lon = LON0 + XS[None, :] / (M_DEG * COS0)
    lat = LAT0 + YS[:, None] / M_DEG
    lat, lon = np.broadcast_arrays(lat, lon)            # (ny, nx)
    fc = (lon - 23.0) / px - c0                         # Spaltenindex im Ausschnitt
    fr = (38.0 - lat) / px - r0                         # Zeilenindex
    ci = np.clip(np.floor(fc).astype(int), 0, med.shape[1] - 2)
    ri = np.clip(np.floor(fr).astype(int), 0, med.shape[0] - 2)
    tc, tr = fc - ci, fr - ri
    z = (med[ri, ci] * (1 - tc) * (1 - tr) + med[ri, ci + 1] * tc * (1 - tr)
         + med[ri + 1, ci] * (1 - tc) * tr + med[ri + 1, ci + 1] * tc * tr)
    # Unterstadt: moderne Bebauung im DSM mit 7x7-Median (ca. 70 m) glätten.
    # Akropolis-Fels (über 118 m) bleibt unverändert, damit Plateau und Felskante erhalten bleiben.
    zp = np.pad(z, 3, mode="edge")
    win = np.stack([zp[i:i + z.shape[0], j:j + z.shape[1]] for i in range(7) for j in range(7)])
    zs = np.median(win, axis=0)
    z = np.where((z > 118.0) | (zs > 118.0), z, zs)
    z = z[::-1]                                         # ESRI-ASCII: Nord zuerst
    out = "europa/athen/daten/athen_dem_10m.asc"
    with open(out, "w", encoding="ascii") as f:
        f.write(f"ncols {len(XS)}\nnrows {len(YS)}\nxllcorner {XS[0]}\nyllcorner {YS[0]}\n"
                f"cellsize 10\nNODATA_value -9999\n")
        for row in z:
            f.write(" ".join(f"{v:.2f}" for v in row) + "\n")
    print("geschrieben:", out, "min/max", round(float(z.min()), 1), round(float(z.max()), 1))

if __name__ == "__main__":
    main(sys.argv[1])
