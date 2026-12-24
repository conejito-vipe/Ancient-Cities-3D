#!/usr/bin/env python3
"""Misst die Karte "Jerash Maps" (Q01/Q02, map_2.tiff) aus und schreibt
bauwerke_plan.csv, raeume_masse_plan.csv, strassen.csv, stadtmauer.csv und wadi.csv.

Die Karte wird zur Laufzeit geladen und nicht im Repo abgelegt (Lizenzversion ungeklaert).
Stott, D. / Raja, R. / Lichtenberger, A. (2019): Jerash Maps, figshare, doi 10.6084/m9.figshare.7609859.v2
Kartenraster: UTM 36N (EPSG:32636, aus Rand und Lage erschlossen), 0,2716 m je Pixel.
Modellkoordinaten: echte Meter um 32.2806 N, 35.8972 E (mittabstandstreu), x = Ost, y = Nord.
Aufruf: pip install numpy opencv-python-headless pillow pyproj; python3 karte_auslesen.py [map_2.tiff]
"""
import csv, hashlib, io, math, os, statistics, sys, urllib.request
import cv2
import numpy as np
import pyproj
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
URL, MD5 = "https://ndownloader.figshare.com/files/14130902", "6c2b7db6ac2801ea29831faf99ad1e7b"
LAT0, LON0 = 32.2806, 35.8972
K = 3.6815  # Pixel je Meter, aus den Rasterstrichen 772000 bis 773000 und 3574500 bis 3575500
GEO = pyproj.Transformer.from_crs(32636, 4326, always_xy=True)
LOC = pyproj.Transformer.from_crs(4326, pyproj.CRS.from_proj4(
    f"+proj=aeqd +lat_0={LAT0} +lon_0={LON0} +ellps=WGS84"), always_xy=True)

X = lambda e: 678.5 + (e - 772000) * K
Y = lambda n: 896 + (3575500 - n) * K
EE = lambda x: 772000 + (x - 678.5) / K
NN = lambda y: 3575500 - (y - 896) / K


def pos(e, n):
    lon, lat = GEO.transform(e, n)
    x, y = LOC.transform(lon, lat)
    return f"{x:.1f}", f"{y:.1f}", f"{lat:.6f}", f"{lon:.6f}"


def az_true(az_grid, e, n):
    """Gitterazimut -> Azimut gegen geografisch Nord."""
    a = math.radians(az_grid)
    x1, y1 = map(float, pos(e, n)[:2]); x2, y2 = map(float, pos(e + 500 * math.sin(a), n + 500 * math.cos(a))[:2])
    return math.degrees(math.atan2(x2 - x1, y2 - y1)) % 360


DEM = None


def dem(lat, lon):
    global DEM
    if DEM is None:
        rows = open(os.path.join(HERE, "..", "gerasa_dem_cop30.asc")).read().split("\n")
        DEM = np.array([[float(v) for v in r.split()] for r in rows[6:] if r.strip()])
    x = (float(lon) - LON0) * 111320 * math.cos(math.radians(LAT0)); y = (float(lat) - LAT0) * 110574
    c = (x + 1500) / 15; r = (1500 - y) / 15
    c0 = min(max(int(c), 0), 199); r0 = min(max(int(r), 0), 199); fc, fr = c - c0, r - r0
    z = DEM[r0:r0 + 2, c0:c0 + 2]
    return f"{(z[0,0]*(1-fc)+z[0,1]*fc)*(1-fr)+(z[1,0]*(1-fc)+z[1,1]*fc)*fr:.1f}"


def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
    print(name, len(rows))


def rect(xs, ys):
    (cx, cy), wh, an = cv2.minAreaRect(np.column_stack([xs, ys]).astype(np.float32))
    b = cv2.boxPoints(((cx, cy), wh, an))
    ed = sorted(((math.dist(b[i], b[i + 1]), math.degrees(math.atan2(b[i + 1][0] - b[i][0], b[i][1] - b[i + 1][1])) % 180)
                 for i in range(2)), reverse=True)
    e, n = EE(cx), NN(cy)
    return ed[0][0] / K, ed[1][0] / K, az_true(ed[0][1], e, n) % 180, e, n


# Suchfelder in UTM (E, N); Farben: B Befund (schwarz), R rekonstruiert (rosa), M Mauer (violett)
FELD = [
 ("G01", "Hadriansbogen", "B", [(772307,3574297),(772358,3574297),(772358,3574276),(772307,3574276)]),
 ("G02", "Hippodrom", "B", [(772225,3574579),(772325,3574579),(772325,3574298),(772225,3574298)]),
 ("G03", "Südtor", "BM", [(772283,3574770),(772301,3574770),(772301,3574736),(772283,3574736)]),
 ("G04", "Zeustempel, Podium", "B", [(772168,3574746),(772207,3574771),(772225,3574747),(772189,3574719)]),
 ("G04", "Zeustempel, Cella", "B", [(772176,3574745),(772201,3574765),(772217,3574746),(772190,3574727)]),
 ("G05", "Zeusheiligtum, untere Terrasse", "B", [(772194,3574817),(772238,3574848),(772287,3574770),(772244,3574740),(772222,3574780)]),
 ("G06", "Südtheater", "B", [(772085,3574805),(772171,3574805),(772171,3574778),(772160,3574759),(772160,3574732),(772097,3574732)]),
 ("G08", "Macellum mit Ladenfront", "BR", [(772274,3575040),(772297,3575032),(772331,3575019),(772308,3574968),(772253,3574992)]),
 ("G08", "Macellum, innere Hofkante (Achteck)", "B", [(772276,3575017),(772289,3575019),(772300,3575006),(772287,3574994),(772275,3575005)]),
 ("G10", "Südliches Tetrakionion, vier Sockel", "B", [(772343,3575077),(772367,3575077),(772367,3575053),(772343,3575053)]),
 ("G11", "Südbrücke", "BR", [(772464,3575026),(772521,3575007),(772521,3574987),(772464,3575010)]),
 ("G12", "Große Ostthermen, Umfassung", "BR", [(772606,3575186),(772711,3575134),(772627,3574951),(772520,3574999)]),
 ("G12", "Große Ostthermen, stehender Kern", "B", [(772590,3575065),(772647,3575062),(772635,3575008),(772603,3575010),(772577,3575035)]),
 ("G13", "Nymphäum mit angebauten Mauern", "B", [(772392,3575222),(772409,3575219),(772401,3575185),(772387,3575195)]),
 ("G14", "Tempel C", "B", [(772204,3575236),(772224,3575219),(772214,3575205),(772197,3575215)]),
 ("G15", "Artemisheiligtum, Temenos", "R", [(772238,3575438),(772385,3575371),(772386,3575361),(772340,3575256),(772185,3575324)]),
 ("G17", "Westpropyläen, Front am Cardo", "B", [(772414,3575286),(772431,3575273),(772409,3575222),(772396,3575229)]),
 ("G18", "Ostpropyläen, Vorhof (Trapezplatz)", "BR", [(772460,3575290),(772484,3575280),(772469,3575241),(772443,3575253)]),
 ("G20", "Westthermen mit Hof", "BR", [(772525,3575422),(772591,3575400),(772555,3575317),(772487,3575354)]),
 ("G21", "Nördliches Tetrapylon", "B", [(772511,3575443),(772527,3575435),(772521,3575422),(772506,3575429)]),
 ("G22", "Nordtheater mit Bühnenhaus und Vorplatz", "B", [(772387,3575448),(772408,3575475),(772454,3575455),(772438,3575402),(772377,3575402),(772377,3575443)]),
 ("G23", "Nordforum mit Basilika", "BR", [(772453,3575574),(772557,3575538),(772515,3575443),(772412,3575480)]),
 ("G24", "Nordtor mit anschließenden Türmen", "M", [(772602,3575656),(772635,3575656),(772635,3575637),(772602,3575637)]),
 ("G25", "Kleine Ostthermen", "BR", [(772636,3575199),(772667,3575199),(772663,3575165),(772636,3575181)]),
]
RAUM = [("G08", "Macellum", "B", [(772256,3575034),(772331,3575034),(772331,3574966),(772256,3574966)]),
        ("G02", "Hippodrom", "B", FELD[1][3]),
        ("G26", "Läden an der Südtorstraße", "B", [(772255,3574824),(772277,3574824),(772327,3574752),(772306,3574750)]),
        ("G12", "Große Ostthermen", "BR", FELD[11][3])]
STR = [("Cardo, Ovalplatz bis Südtetrakionion", (772287.8,3574907.3), (772352.5,3575065.1)),
       ("Cardo, Südtetrakionion bis Nordtetrapylon", (772355.2,3575071.6), (772516.3,3575431.8)),
       ("Cardo, Nordtetrapylon bis Nordtor", (772516.3,3575431.8), (772610.7,3575649.8)),
       ("Süddecumanus West", (772207.4,3575130.3), (772348.4,3575067.0)),
       ("Süddecumanus Ost", (772360.6,3575063.0), (772431.3,3575033.1)),
       ("Norddecumanus", (772419.6,3575474.9), (772509.6,3575435.9))]


def main():
    data = open(sys.argv[1], "rb").read() if len(sys.argv) > 1 else urllib.request.urlopen(URL, timeout=300).read()
    assert hashlib.md5(data).hexdigest() == MD5, "andere Kartenfassung"
    a = np.array(Image.open(io.BytesIO(data)).convert("RGB")).astype(int)
    near = lambda c: np.abs(a - np.array(c)).sum(2) < 60
    L = {"B": (a.sum(2) < 130) & (np.abs(a[..., 2] - a[..., 0]) < 40), "R": near((225, 92, 141)),
         "M": near((90, 0, 98)), "W": near((37, 35, 131))}
    layer = lambda s: np.logical_or.reduce([L[c] for c in s])

    def area(poly):
        m = np.zeros(a.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.array([(X(e), Y(n)) for e, n in poly], np.int32)], 1)
        return m > 0

    art = lambda s: "A" if "R" not in s else "B"
    rows = []
    for i, name, s, poly in FELD:
        ys, xs = np.where(layer(s) & area(poly)); l, b, az, e, n = rect(xs, ys); p = pos(e, n)
        rows.append([i, name, f"{l:.1f}", f"{b:.1f}", f"{az:.0f}", *p, dem(p[2], p[3]),
                     "Befund" if "R" not in s else "teils rekonstruiert", "Q02", art(s)])
    # Ovalplatz: Laenge auf der Achse, groesste Breite quer dazu
    ys, xs = np.where(L["B"] & area([(772234,3574914),(772311,3574914),(772311,3574819),(772293,3574816),(772234,3574856)]))
    e, n = EE(xs), NN(ys); u = np.array([math.sin(math.radians(10)), math.cos(math.radians(10))])
    q = e * u[1] - n * u[0]
    p = pos(772268, 3574864)
    rows.append(["G07", "Ovalplatz, größte Breite über die Säulenreihen", "", f"{q.max()-q.min():.1f}", "", *p, dem(p[2], p[3]), "Befund", "Q02", "A"])
    write("bauwerke_plan.csv", ["id","teil","laenge_m","breite_m","achse_azimut_grad","x_m","y_m","lat","lon","copernicus_m","stand","quelle","konfidenz"], rows)

    rows = []
    for i, name, s, poly in RAUM:
        ar = area(poly); free = (~cv2.dilate(layer(s).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)) & ar
        cnt, lab, st, _ = cv2.connectedComponentsWithStats(free.astype(np.uint8), connectivity=4)
        edge = cv2.morphologyEx(ar.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
        rand = set(np.unique(lab[edge]))
        for k in range(1, cnt):
            m2 = st[k][4] / K / K
            if k in rand or not 4 <= m2 <= 700: continue
            ys, xs = np.where(lab == k); l, b, az, e, n = rect(xs, ys); p = pos(e, n)
            rows.append([i, name, f"{l+.5:.1f}", f"{b+.5:.1f}", f"{m2:.0f}", f"{az:.0f}", p[0], p[1],
                         "rechteckig" if m2 / max(l * b, .1) > .8 else "unregelmäßig", "Q02", art(s)])
    write("raeume_masse_plan.csv", ["id","bauwerk","laenge_m","breite_m","flaeche_m2","achse_azimut_grad","x_m","y_m","form","quelle","konfidenz"], rows)

    rows = []
    for name, p0, p1 in STR:
        d = math.dist(p0, p1); u = ((p1[0]-p0[0])/d, (p1[1]-p0[1])/d); v = (u[1], -u[0]); w = []; mid = []
        for t in np.arange(3, d - 3, .5):
            hit = []
            for sg in (-1, 1):
                for r in np.arange(1.5, 10, .1):
                    e, n = p0[0]+t*u[0]+sg*r*v[0], p0[1]+t*u[1]+sg*r*v[1]
                    if L["B"][round(Y(n)), round(X(e))]: hit.append(sg * r); break
            if len(hit) == 2: w.append(hit[1] - hit[0]); mid.append(sum(hit) / 2)
        o = statistics.median(mid); a0 = pos(p0[0]+o*v[0], p0[1]+o*v[1]); b0 = pos(p1[0]+o*v[0], p1[1]+o*v[1])
        g = az_true(math.degrees(math.atan2(*u)), *p0)
        qn = statistics.quantiles(w, n=10)
        rows.append([name, *a0[:2], *b0[:2], f"{d:.0f}", f"{g:.1f}", f"{statistics.median(w):.1f}", f"{qn[0]:.1f}–{qn[-1]:.1f}", "Q02", "A"])
    write("strassen.csv", ["name","x1_m","y1_m","x2_m","y2_m","laenge_m","azimut_grad","lichte_weite_saeulenlinien_m","streuung_10_90_m","quelle","konfidenz"], rows)

    # Stadtmauer: Innenkante des geschlossenen Rings und Tuerme
    pu = L["M"].astype(np.uint8); g = cv2.morphologyEx(pu, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
    cv2.line(g, (int(X(772634.9)), int(Y(3575645.5))), (int(X(772665.5)), int(Y(3575607.2))), 1, 8)  # Luecke am Wadi
    ff = g.copy(); cv2.floodFill(ff, np.zeros((g.shape[0]+2, g.shape[1]+2), np.uint8), (int(X(772480)), int(Y(3575150))), 2)
    c = max(cv2.findContours((ff == 2).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    ring = cv2.approxPolyDP(c, 2.5 * K, True)[::-1, 0]
    print(f"Mauer: {cv2.arcLength(ring[:,None], True)/K:.0f} m, Flaeche {cv2.contourArea(ring[:,None])/K/K/1e4:.1f} ha")
    rows = []
    for k, (x, y) in enumerate(ring, 1):
        p = pos(EE(x), NN(y)); rows.append(["Mauer Innenkante", k, *p, dem(p[2], p[3]), "Q02 nach Kraeling 1938", "B"])
    o = cv2.morphologyEx(pu, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    cnt, _, _, ce = cv2.connectedComponentsWithStats(o)
    for k in range(1, cnt):
        p = pos(EE(ce[k][0]), NN(ce[k][1])); rows.append(["Turm oder Torpfeiler", k, *p, dem(p[2], p[3]), "Q02 nach Kraeling 1938", "B"])
    write("stadtmauer.csv", ["art","nr","x_m","y_m","lat","lon","copernicus_m","quelle","konfidenz"], rows)

    rows = []
    for k, n in enumerate(range(3575700, 3574280, -40), 1):
        xs = np.where(L["W"][round(Y(n)), int(X(772400)):int(X(772750))])[0]
        if len(xs):
            e = EE(xs.mean() + int(X(772400))); p = pos(e, n); rows.append([k, *p, dem(p[2], p[3]), "Q02", "A heutiger Lauf"])
    write("wadi.csv", ["nr","x_m","y_m","lat","lon","copernicus_m","quelle","konfidenz"], rows)


if __name__ == "__main__":
    main()
