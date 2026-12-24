"""Ephesos stage I: terrain (Copernicus DEM), building terraces, graded streets, harbour basin, exclusion zones.
Grid of the city: turned by G = -15 degrees (measured on the OSM footprints). Pads lie 0.4 m below the floor level."""
import json, math, os
import numpy as np
import hanghaus_plan as HP
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten"); G = math.radians(-15.0); X0, X1, Y0, Y1, ST = -1250.0, 2250.0, -1300.0, 1400.0, 10.0
DEM0 = np.loadtxt(os.path.join(DATA, "ephesos_dem_cop30_10m.asc"), skiprows=6); NY, NX = DEM0.shape; GX, GY = np.meshgrid(X0 + ST * np.arange(NX), Y1 - ST * np.arange(NY))
WATER = .8; CG, SG = math.cos(G), math.sin(G)
def W(x, y, c=(0, 0), r=G): return c[0] + x * math.cos(r) - y * math.sin(r), c[1] + x * math.sin(r) + y * math.cos(r)     # city grid -> world
def L(x, y, c=(0, 0), r=G): dx, dy = x - c[0], y - c[1]; return dx * math.cos(r) + dy * math.sin(r), -dx * math.sin(r) + dy * math.cos(r)
# name: centre (OSM), size along / across the grid, floor level, slope width of the embankment, turn (None = city grid)
PADS = {
    "Celsus": ((1.5, 18.0), 24, 26, 9.5, 10, None), "Celsusplatz": ((15, 13), 24, 26, 9.5, 8, None), "Tetragonos": ((-17.8, 106.7), 144, 142, 5.6, 16, None),
    "Theater": ((112, 233), 52, 100, 11.0, 10, None), "Theatergymnasium": ((82.2, 359.9), 76, 131, 8.4, 18, None),
    "Hafenthermen": ((-285.6, 522.7), 84, 162, 5.0, 25, None), "Hafengymnasium": ((-196, 496.0), 98, 136, 4.6, 25, None), "Xystoi": ((-42, 455), 200, 235, 4.2, 25, None),
    "Olympieion": ((-70, 770), 190, 270, 5.0, 25, None), "Vedius": ((410.3, 937.3), 130, 80, 18.6, 20, None), "Stadion": ((441, 797), 272, 78, 22.6, 14, None), "Macellum": ((248.4, 863.8), 62, 58, 28.6, 14, None),
    "Serapeion": ((-140.0, 82), 60, 96, 9.0, 22, None), "Badhaus": ((71.5, 14.0), 36, 48, 13.0, 8, None),
    "Varius": ((110.8, -37.0), 38, 74, 18.6, 9, None), "Prytaneion": ((320.4, -220.3), 32, 40, 47.0, 10, None), "Temenos": ((295.5, -209.4), 24, 46, 46.6, 10, None), "Hestiahaus": ((259.8, -209.8), 46, 27, 43.8, 10, None),
    "Odeon": ((354.5, -247), 50, 26, 45.0, 8, None), "Staatsagora": ((294.2, -300.5), 176, 104, 43.4, 14, None), "Oberthermen": ((433.3, -301.6), 72, 44, 45.4, 16, None),
    "Domitian": ((163.2, -281.8), 80, 45, 47.6, 6, None), "Domitianplatz": ((214, -232), 34, 40, 38.6, 10, None), "Memmius": ((217.3, -198.6), 15, 17, 37.4, 8, None), "Nymphaeum": ((309.6, -378), 42, 20, 45.6, 10, None),
    "Ostgymnasium": ((829.0, -405.4), 116, 146, 32.4, 25, None), "MagnesischesTor": ((842.0, -500.0), 44, 30, 28.2, 18, None), "Rundbau": ((484.4, -483.8), 26, 26, 45.4, 14, None),
    "Artemision": ((2021, 1184), 170, 120, 3.2, 40, math.radians(-12)), "Horrea": ((-478, 505), 40, 62, 3.0, 14, None)}
GROUND = {"Domitian": 42.6}                                  # terrain below hollow terraces
LEVEL = {k: v[3] for k, v in PADS.items()}
OSM = json.load(open(os.path.join(DATA, "osm", "ephesos_osm.geojson"), encoding="utf-8"))["features"]; KX, KY = math.cos(math.radians(37.93905)) * 111320, 110990
def osm(name):
    for f in OSM:
        if name in (f["properties"].get("name:en"), f["properties"].get("name")): c = f["geometry"]["coordinates"]; return [((a - 27.34085) * KX, (b - 37.93905) * KY) for a, b in (c[0] if f["geometry"]["type"] == "Polygon" else c)]
HARBOUR = osm("Ancient Harbour")
# streets: name -> (points (x, y, z), carriageway width)
_c = osm("Curetes Street"); _m = osm("Marble Street")
HGATE = W(-619, 0, (108.8, 270.0))
STREETS = {
    "Kuretenstrasse": ([(x, y, z) for (x, y), z in zip(_c[:7] + [(197.0, -190.0), (200.0, -203.0), (204.5, -214.0), (209.0, -223.0)], (10.8, 11.6, 16.0, 17.8, 18.3, 20.0, 29.0, 35.4, 36.5, 37.4, 38.2))] + [], 10.0),
    "Marmorstrasse": ([(38.7, -12.8, 10.8), (43.6, -5.2, 10.6), (86.4, 166.0, 9.4), (97.4, 235.6, 8.7), (108.8, 270.0, 8.4)], 9.5),
    "Arkadiane": ([(108.8, 270.0, 8.4), (*W(-150, 0, (108.8, 270)), 6.2), (*W(-330, 0, (108.8, 270)), 4.6), (*HGATE, 3.0), (*W(-674, 0, (108.8, 270)), 3.0)], 11.0),
    "Koressosstrasse": ([(108.8, 270.0, 8.4), (118, 297, 8.8), (155, 425, 10.6), (186, 560, 11.4), (190, 690, 12.6), (212, 762, 17.0), (290, 812, 22.2), (318, 890, 20.0), (338, 1000, 12.5)], 7.0),
    "Prozessionsstrasse": ([(338, 1000, 12.5), (520, 1050, 6.0), (800, 1075, 4.2), (1250, 1110, 3.6), (1700, 1150, 3.4), (1940, 1184, 3.2)], 7.0),
    "Suedstrasse": ([(209, -223, 38.2), (213.5, -246, 39.2), (210.8, -271, 41.0), (199.6, -312, 43.2), (194.5, -331, 43.6), (203, -338.3, 43.8), (310, -365, 44.6), (372, -382.5, 45.0), (430, -398, 45.6), (500, -424, 45.9), (600, -443, 43.0), (700, -462, 36.8), (780, -483, 31.4), (824, -495, 28.6)], 6.0),
    "Hafenstrasse": ([(*W(-589, -14, (108.8, 270)), 3.2), (*W(-470, -40, (108.8, 270)), 4.2), (-330, 260, 8.0), (-200, 215, 9.5), (-112, 172, 7.0)], 6.0)}
WALL_PTS = [(x, y) for x, y in osm("Wall of Lysimachus") if x > X0 - 300] + []
WALL = WALL_PTS + []
WALL_E = [(497.9, -1219.3), (640, -1010), (770, -740), (832, -560)]; WALL_N = [(872, -474), (925, -400), (925, -300), (860, -170), (812, 0), (800, 230), (770, 470), (700, 650), (640, 800), (600, 930), (520, 1005), (362, 1024)]; WALL_NW = [(316, 1020), (120, 1015), (-120, 935), (-330, 820), (-440, 735), (-478, 700)]


BOWLS = [((129.0, 225.9), G - math.pi / 2, 11.0, 13.0, 73.0, 28.0, 88.0), (W(0, 0, (354.6, -243.5)), G, 45.0, 5.0, 21.0, 8.8, 31.0)]
def dens(pts, st=4.0):
    P = np.array(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; s = np.linspace(0, d[-1], max(2, int(d[-1] / st) + 1)); return np.stack([np.interp(s, d, P[:, k]) for k in range(P.shape[1])], 1)
def smooth(P, n, keep=True):
    P = P.copy()
    for _ in range(n): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    return P
STREET = {k: (np.c_[smooth(dens(p, 3.5), 25)], w) for k, (p, w) in STREETS.items()}
def inside(X, Y, poly):
    c = np.zeros(np.shape(X), bool); n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[i - 1]; h = (y0 > Y) != (y1 > Y); c ^= h & (X < (x1 - x0) * (Y - y0) / ((y1 - y0) or 1e-9) + x0)
    return c
def pdist(X, Y, pts, closed=False):
    d = np.full(np.shape(X), 1e9); pts = list(pts) + ([pts[0]] if closed else [])
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        dx, dy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); d = np.minimum(d, np.hypot(X - x0 - t * dx, Y - y0 - t * dy))
    return d
def ss(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


NAT = [None, None]                                                # terrain before and after the cut for the Terrace Houses
def _z(Z, x, y):
    fj, fi = (x - X0) / ST, (Y1 - y) / ST; j, i = int(fj), int(fi); a, b = fj - j, fi - i; p, q = Z[i, j], Z[i + 1, j + 1]
    return float(p + b * (Z[i + 1, j] - p) + a * (q - Z[i + 1, j]) if a <= b else p + a * (Z[i, j + 1] - p) + b * (q - Z[i, j + 1]))
def nat(x, y): return _z(NAT[0], x, y)
def jetzt(x, y): return _z(NAT[1], x, y)
def zonen():
    """cut rectangles of the Terrace Houses in their own grid with their lowest level"""
    l = [(*p[0], q["z"]) for q in HP.PLAENE for p in q["parts"]] + [(u0, u1, v0, 104 - .6 * u0, z) for u0, u1, v0, z in HP.TERRASSEN]
    for u0, u1, pr in HP.GASSEN.values(): l += [(u0, u1, b[0], a[0], a[1] or 11.0) for a, b in zip(pr[:-1], pr[1:])]
    return l
def in_schnitt(u, v): return .45 < u < 106.05 and -.85 < v and (u < 97.25 or v < 16.75) and v < 117 - .6 * u
def terrain():
    Z = DEM0.copy()
    d = pdist(GX, GY, HARBOUR, True); ins = inside(GX, GY, HARBOUR); sd = np.where(ins, -d, d)
    Z = np.where(sd > 0, np.maximum(Z, 2.1), Z); Z = np.where(sd < 60, np.where(sd < 0, -2.8, 2.4 + (np.maximum(Z, 2.4) - 2.4) * ss(sd / 60)), Z)
    best = np.zeros_like(Z); tgt = np.zeros_like(Z); inn = np.zeros_like(Z, bool)       # terraces: the nearest pad wins
    for name, (c, wx, wy, lv, sl, r) in PADS.items():
        a, b = L(GX, GY, c, G if r is None else r); dist = np.hypot(np.maximum(0, np.abs(a) - wx / 2 - 2), np.maximum(0, np.abs(b) - wy / 2 - 2)); k = 1 - ss(dist / sl); m = k > best; best[m] = k[m]; tgt[m] = GROUND.get(name, lv) - .4
        inn |= (np.abs(a) < wx / 2) & (np.abs(b) < wy / 2)
    Z = tgt * best + Z * (1 - best); sb = np.zeros_like(Z); st = np.zeros_like(Z)
    for name, (P, w) in STREET.items():                         # cut and fill along the streets, outside the terraces
        D2 = (GX[..., None] - P[:, 0]) ** 2 + (GY[..., None] - P[:, 1]) ** 2; k = D2.argmin(-1); dist = np.sqrt(D2.min(-1)); t = 1 - ss((dist - w / 2 - 9) / 14); m = t > sb; sb[m] = t[m]; st[m] = P[k, 2][m] - .45
    sb = np.where(inn | (sd < -6), 0, sb); Z = st * sb + Z * (1 - sb)
    for name, br, ti in (("Kuretenstrasse", 19, .1), ("Marmorstrasse", 19, .1), ("Suedstrasse", 11.5, .45), ("Prozessionsstrasse", 11.5, .45)):       # no slope inside the colonnades, no terrace edge under the street
        P, w = STREET[name]; D2 = (GX[..., None] - P[:, 0]) ** 2 + (GY[..., None] - P[:, 1]) ** 2; k = D2.argmin(-1); Z = np.where(np.sqrt(D2.min(-1)) < w / 2 + br, np.minimum(Z, P[k, 2] - ti), Z)
    for (cx, cy), rot, lv, r0, r1, hh, R in BOWLS:              # hollow out the hillside under curved seating
        a, b = L(GX, GY, (cx, cy), rot); r = np.hypot(a, b); s = lv - 2.2 + np.clip((np.minimum(r, r1) - 16 - r0) / (r1 - r0), 0, 1) * hh; Z = np.where((r < R) & (b > -r * .35 - 4), np.minimum(Z, s), Z)
    NAT[0] = Z.copy(); u, v = L(GX, GY, HP.O); low = np.full_like(Z, 1e9)                          # cut for the Terrace Houses, rebuilt as a finer slope around them by hang_boden()
    for a, b, c, d, z in zonen(): m = (np.maximum(0, np.maximum(a - u, u - b)) ** 2 + np.maximum(0, np.maximum(c - v, v - d)) ** 2) < 14.6 ** 2; low = np.where(m, np.minimum(low, z - 1.0), low)
    P, w = STREET["Kuretenstrasse"]; D2 = (GX[..., None] - P[:, 0]) ** 2 + (GY[..., None] - P[:, 1]) ** 2; low = np.where(np.sqrt(D2.min(-1)) < w / 2 + 14, 1e9, low)
    Z = np.minimum(Z, low); NAT[1] = Z; return Z
