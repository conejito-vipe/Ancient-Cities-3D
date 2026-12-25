#!/usr/bin/env python3
"""Misst Lagen und Umrisse aus K. Schnaedelbach, Topographia Palmyrena 1 (Damaskus 2010), General Map 1:20 000.

Der Plan ist geschuetzt und liegt NICHT im Repo. Vorher herunterladen (Q01 in quellen.csv):
  https://www.asg.ed.tum.de/fileadmin/w00cip/gds/content_images/forschung/projekte/palmyra/TopographiaPalmyra.pdf
Aufruf: python3 plan_messen.py TopographiaPalmyra.pdf      (braucht pymupdf, numpy, pyproj, shapely)

Seite 3 ist eine Vektorzeichnung mit UTM-Gitter (Zone 37N, 500-m-Marken am Rand). Die Marken legen eine
affine Abbildung Papier -> UTM fest; danach UTM -> WGS84 -> lokale Meter (x Ost, y Nord, Nullpunkt aus standort.json).
Schreibt plan_umrisse.csv und graeber.csv neben dieses Skript.
"""
import csv, json, math, os, sys
import numpy as np, pymupdf
from pyproj import Transformer
from shapely.geometry import MultiPoint

HIER = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HIER, '..', 'standort.json')))
LA0, LO0 = O['lat'], O['lon']
KX, KY = 111320 * math.cos(math.radians(LA0)), 110930

# Randmarken des UTM-Gitters in PDF-Punkten (links/rechts: Ostwert, oben/unten: Nordwert)
YL = [155.03, 225.91, 296.85, 367.78, 438.63, 509.52, 580.42, 651.43, 722.33]
YR = [150.98, 221.87, 292.81, 363.70, 434.59, 505.51, 576.42, 647.29, 718.20]
XT = [140.22, 211.13, 282.02, 352.92, 423.81, 494.72, 565.62]
XB = [145.18, 216.10, 286.98, 357.85, 428.76, 499.67, 570.57]
E = [(74.2, y, 435000 - 500 * i) for i, y in enumerate(YL)] + [(579.63, y, 435000 - 500 * i) for i, y in enumerate(YR)]
N = [(x, 136.7, 3824500 - 500 * i) for i, x in enumerate(XT)] + [(x, 787.88, 3824500 - 500 * i) for i, x in enumerate(XB)]


def fit(o):
    A = np.array([[x, y, 1] for x, y, _ in o]); b = np.array([v for *_, v in o]); m = b.mean()
    s, *_ = np.linalg.lstsq(A, b - m, rcond=None)
    return s, m, abs(A @ s - (b - m)).max()


SE, ME, RE = fit(E); SN, MN, RN = fit(N)
T = Transformer.from_crs(32637, 4326, always_xy=True)


def lokal(x, y):
    lo, la = T.transform(SE @ [x, y, 1] + ME, SN @ [x, y, 1] + MN)
    return (lo - LO0) * KX, (la - LA0) * KY


def wgs(x, y):
    return round(LA0 + y / KY, 6), round(LO0 + x / KX, 6)


# Von Hand abgelesene Ecken; das Skript rastet auf den naechsten schwarzen Planpunkt ein. (ID, Name, Ecken, Fangradius)
UMRISSE = [
 ('P01', 'Bel, Umfassung', [(438, -346), (646, -360), (632, -563), (427, -550)], 4),
 ('P02', 'Bel, Unterkante Stufen', [(534, -421), (574, -425), (569, -490), (531, -488)], 3),
 ('P02', 'Bel, Cella', [(546, -436), (561, -437), (557, -477), (543, -476)], 2.5),
 ('P06', 'Tetrapylon, Plattform', [(-5, 21), (10, 7), (-4, -7), (-19, 5)], 2),
 ('P08', 'Nabu, Hof', [(204, -149), (246, -179), (218, -246), (180, -234)], 3),
 ('P09', 'Nabu, Podium', [(216, -177), (231, -182), (217, -216), (202, -211)], 3),
 ('P13', 'Agora', [(-73, -50), (-33, -97), (-83, -158), (-131, -108)], 3),
 ('P14', 'Basilika neben der Agora', [(-33, -97), (1, -126), (-51, -182), (-83, -157)], 3),
 ('P27', 'Grabtempel 86', [(-455, 449), (-443, 438), (-452, 427), (-464, 438)], 4),
 ('P30', 'Peristylbau Suedwestviertel', [(-473, -96), (-437, -93), (-434, -126), (-464, -131)], 4),
 ('P31', 'Hof am Museum', [(515, 381), (556, 380), (555, 352), (516, 350)], 4),
 ('P32', 'Peristylhof Osten', [(623, 236), (675, 198), (640, 153), (585, 190)], 4),
]


def lade(pdf):
    D = []
    for q in pymupdf.open(pdf)[2].get_drawings():
        P = []
        for it in q['items']:
            for a in it[1:]:
                if isinstance(a, pymupdf.Point): P.append((a.x, a.y))
                elif isinstance(a, pymupdf.Rect): P += [(a.x0, a.y0), (a.x1, a.y0), (a.x1, a.y1), (a.x0, a.y1)]
                elif isinstance(a, pymupdf.Quad): P += [(z.x, z.y) for z in (a.ul, a.ur, a.lr, a.ll)]
        f = q['color'] or q['fill']
        if P and f and max(f) < .2:
            D.append((len(q['items']), bool(q.get('closePath')), [lokal(*p) for p in P]))
    return D


def rechteck(P):
    h = MultiPoint(P).minimum_rotated_rectangle
    if h.geom_type != 'Polygon': return None
    c = list(h.exterior.coords); a, b = math.dist(c[0], c[1]), math.dist(c[1], c[2])
    u = (c[0], c[1]) if a >= b else (c[1], c[2])
    return h.centroid.x, h.centroid.y, max(a, b), min(a, b), math.degrees(math.atan2(u[1][0] - u[0][0], u[1][1] - u[0][1])) % 180


def main(pdf):
    D = lade(pdf); V = np.array([p for d in D for p in d[2]])
    print('Restfehler Gitter: Ost %.2f m, Nord %.2f m' % (RE, RN))
    with open(os.path.join(HIER, 'plan_umrisse.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['bau_id', 'name', 'ecke', 'x_m', 'y_m', 'lat', 'lon', 'seite_bis_naechste_ecke_m'])
        for i, n, c, r in UMRISSE:
            c = np.array(c, float); m = c.mean(0); Q = []
            for p in c:
                k = np.hypot(*(V - p).T) < r; e = (p - m) / np.hypot(*(p - m))
                Q.append(V[k][((V[k] - m) @ e).argmax()] if k.any() else p)
            for j, p in enumerate(Q):
                w.writerow([i, n, j + 1, round(p[0], 1), round(p[1], 1), *wgs(*p), round(math.dist(p, Q[(j + 1) % 4]), 1)])
    S = []
    for d in D:
        for a, b in zip(d[2][::2], d[2][1::2]):
            if math.dist(a, b) > .8: S.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 180))
    S = np.array(S); G = []
    for n, zu, P in D:
        if n in (4, 5) or (n <= 8 and zu):
            r = rechteck(P)
            if r and 4.5 <= r[2] <= 26 and r[3] / r[2] >= .72: G.append(r)
    G.sort(key=lambda r: -r[2]); H = []
    for r in G:
        if any(math.hypot(r[0] - h[0], r[1] - h[1]) < 4 for h in H): continue
        s = S[np.hypot(S[:, 0] - r[0], S[:, 1] - r[1]) < r[3] * .4][:, 2]
        if len(s) < 3: continue
        rel = np.abs(((s - s[0] + 45) % 180) - 45); quer = (rel > 60).sum(); laengs = (rel < 20).sum()
        H.append((*r, 'Kreuzschraffur' if min(quer, laengs) >= 2 else 'Streifen' if laengs == len(s) else 'unklar'))
    R = []
    for x, y, L, B, az, k in H:
        g = 'West (Tal der Graeber)' if x < -575 and -120 < y < 520 else 'Nord' if y > 480 or (y > 380 and x < -380) else 'Suedwest' if x < -800 else 'Suedost' if x > 900 else None
        if g: R.append((g, round(x, 1), round(y, 1), *wgs(x, y), round(L, 1), round(B, 1), round(az), k))
    R.sort()
    with open(os.path.join(HIER, 'graeber.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['id', 'nekropole', 'x_m', 'y_m', 'lat', 'lon', 'laenge_m', 'breite_m', 'achse_azimut_grad', 'schraffur_im_plan', 'quelle', 'konfidenz'])
        for i, r in enumerate(R, 1): w.writerow(['G%03d' % i, *r, 'Q01', 'A'])
    import collections; print(len(R), 'Graeber', collections.Counter((r[0], r[-1]) for r in R))


if __name__ == '__main__': main(sys.argv[1])
