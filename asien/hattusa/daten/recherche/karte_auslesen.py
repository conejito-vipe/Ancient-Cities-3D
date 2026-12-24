#!/usr/bin/env python3
"""Misst zwei offene Karten von Hattusa aus und schreibt die Tabellen
bauwerke_plan.csv, raeume_masse_plan.csv, mauerzuege_osm.csv, stadtmauer.csv und gewaesser.csv.

Q01  OpenStreetMap-Auszug (ODbL 1.0, (c) OpenStreetMap-Mitwirkende): Mauerzuege, Felsen, Teiche, Baeche.
Q02  "Karte Hattusa.svg" (Wikimedia Commons), als PNG mit 1920 px Breite. Nur Messwerte, die Karte liegt nicht im Repo.
Q02 wird per affiner Abbildung auf die OSM-Mauern eingepasst (Median der Restabstaende 0,2 px = rund 0,3 m;
80 % unter 1,3 m, gemessen an Stellen, die beide Karten zeigen).
Modellkoordinaten: echte Meter um 40.0197 N, 34.6153 E (mittabstandstreu), x = Ost, y = Nord.
Aufruf: pip install numpy opencv-python-headless scipy shapely pyproj; python3 karte_auslesen.py [osm.xml karte.png]
"""
import csv, math, os, sys, urllib.request
import xml.etree.ElementTree as ET
import cv2, numpy as np, pyproj
from scipy.optimize import least_squares
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
LAT0, LON0 = 40.0197, 34.6153
OSM = "https://api.openstreetmap.org/api/0.6/map?bbox=34.600,39.998,34.640,40.032"
KARTE = "https://commons.wikimedia.org/wiki/Special:FilePath/Karte_Hattusa.svg?width=1600"  # liefert 1920 px


def hole(url, name):
    ziel = os.path.join("/tmp", name)
    req = urllib.request.Request(url, headers={"User-Agent": "AncientCities3D-research/1.0"})
    open(ziel, "wb").write(urllib.request.urlopen(req, timeout=120).read())
    return ziel


osm, karte = sys.argv[1:3] if len(sys.argv) > 2 else (hole(OSM, "hattusa_osm.xml"), hole(KARTE, "hattusa_karte.png"))
LOC = pyproj.Transformer.from_crs(4326, pyproj.CRS.from_proj4(
    f"+proj=aeqd +lat_0={LAT0} +lon_0={LON0} +ellps=WGS84"), always_xy=True)
geo = lambda x, y: LOC.transform(x, y, direction="INVERSE")[::-1]

# --- heutiges Gelaende (gleiche Gradumrechnung wie tools/new_city.py) ---
asc = open(os.path.join(HERE, "..", "hattusa_dem_cop30.asc")).read().split("\n")
kopf = dict(z.split() for z in asc[:6])
Z = np.array([[float(v) for v in z.split()] for z in asc[6:] if z.strip()])
X0, Y0, ST = float(kopf["xllcorner"]), float(kopf["yllcorner"]), float(kopf["cellsize"])


def hoehe(x, y):
    la, lo = geo(x, y)
    gx = (lo - LON0) * 111320 * math.cos(math.radians(LAT0)); gy = (la - LAT0) * 110574
    c, r = (gx - X0) / ST, Z.shape[0] - 1 - (gy - Y0) / ST
    if not (0 <= c <= Z.shape[1] - 1 and 0 <= r <= Z.shape[0] - 1):
        return ""  # ausserhalb des Gelaendegitters
    i, j = min(int(r), Z.shape[0] - 2), min(int(c), Z.shape[1] - 2); f, g = r - i, c - j
    return round(Z[i, j]*(1-f)*(1-g) + Z[i, j+1]*(1-f)*g + Z[i+1, j]*f*(1-g) + Z[i+1, j+1]*f*g, 1)


def rechteck(g):
    """Laenge, Breite, Azimut der Laengsachse, Mitte des kleinsten umschliessenden Rechtecks"""
    c = list(g.buffer(1e-3).minimum_rotated_rectangle.exterior.coords)
    k = 0 if math.dist(c[0], c[1]) >= math.dist(c[1], c[2]) else 1
    az = math.degrees(math.atan2(c[k+1][0]-c[k][0], c[k+1][1]-c[k][1])) % 180
    m = Polygon(c).centroid
    return round(math.dist(c[k], c[k+1]), 1), round(math.dist(c[k+1], c[k+2]), 1), round(az) % 180, m.x, m.y


def schreibe(name, kopf, zeilen):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(kopf); w.writerows(zeilen)
    print(name, len(zeilen))


# --- OSM ---
root = ET.parse(osm).getroot()
N = {n.get("id"): LOC.transform(float(n.get("lon")), float(n.get("lat"))) for n in root.iter("node")}
WEG = {}
for w in root.iter("way"):
    p = [N[n.get("ref")] for n in w.findall("nd") if n.get("ref") in N]
    if len(p) > 1:
        WEG[w.get("id")] = ({t.get("k"): t.get("v") for t in w.findall("tag")}, p)
MAUER = {i: LineString(p) for i, (t, p) in WEG.items() if t.get("barrier") in ("wall", "city_wall") and p[0][0] > -650}

# --- Einpassung der Karte Q02 ---
bild = cv2.imread(karte)
dt = cv2.distanceTransform(255 - ((bild.max(2) < 110).astype(np.uint8) * 255), cv2.DIST_L2, 5)
pts = np.array([l.interpolate(d).coords[0] for l in MAUER.values() for d in np.arange(0, l.length, 1.5)])
M = np.array([.838, .013, 816., -.013, -.838, 974.])
SK = np.array([1e-3, 1e-3, 1, 1e-3, 1e-3, 1])


def rest(m, cap):
    x = np.clip(m[0]*pts[:, 0] + m[1]*pts[:, 1] + m[2], 0, dt.shape[1]-2)
    y = np.clip(m[3]*pts[:, 0] + m[4]*pts[:, 1] + m[5], 0, dt.shape[0]-2)
    i, j = y.astype(int), x.astype(int); f, g = y - i, x - j
    return np.minimum(dt[i, j]*(1-f)*(1-g) + dt[i, j+1]*(1-f)*g + dt[i+1, j]*f*(1-g) + dt[i+1, j+1]*f*g, cap)


for cap in (40, 25, 12, 6, 4):
    M = M + least_squares(lambda z: rest(M + z*SK, cap), np.zeros(6), diff_step=.5).x * SK
r = rest(M, 99); MPX = 1 / math.sqrt(abs(M[0]*M[4] - M[1]*M[3]))
print(f"Einpassung: {MPX:.3f} m/px, Median {np.median(r)*MPX:.2f} m, 80 % unter {np.percentile(r, 80)*MPX:.2f} m")
INV = np.linalg.inv(np.array([[M[0], M[1], M[2]], [M[3], M[4], M[5]], [0, 0, 1]]))


def zellen(x0, x1, y0, y1, amax=170, z=4):
    """umschlossene Flaechen (Raeume) der Karte Q02 als Rechtecke bis zur Mitte der Mauerlinien"""
    P = lambda x, y: (M[0]*x + M[1]*y + M[2], M[3]*x + M[4]*y + M[5])
    a, b = P(x0, y1), P(x1, y0); ox, oy = int(a[0]), int(a[1])
    c = cv2.resize(bild[oy:int(b[1]), ox:int(b[0])], None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
    n, lab, st, _ = cv2.connectedComponentsWithStats((c.max(2) >= 150).astype(np.uint8), connectivity=4)
    out = []
    for i in range(1, n):
        if not 2 < st[i, 4] / z**2 * MPX**2 < amax:
            continue
        k = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0][0]
        m, (w, h), an = cv2.minAreaRect(k.astype(np.float32))
        out.append(Polygon([(INV @ [(u + .5)/z - .5 + ox, (v + .5)/z - .5 + oy, 1])[:2]
                            for u, v in cv2.boxPoints((m, (w + z*.9, h + z*.9), an))]))
    return out


# --- Bauwerke: ID, Name, Suchfenster (x0, x1, y0, y1), Quelle des Grundrisses ---
B = [
 ("H01", "Grosser Tempel, Tempelbau", (-22, 53, -8, 67), "Q01H", "1210999807"),
 ("H02", "Grosser Tempel mit Magazinen, Aussenumriss", (-72, 90, -72, 92), "Q01", None),
 ("H03", "Suedareal (Haus der Arbeitsleistung)", (-122, -4, -83, 14), "Q02", None),
 ("H04", "Bau suedlich des Suedareals (OSM)", (-38, -3, -109, -83), "Q01", None),
 ("H05", "Haus am Hang", (94, 142, -137, -82), "Q02L", None),
 ("H07", "Getreidespeicher an der Poternenmauer", (-15, 98, -418, -315), "Q02L", None),
 ("H10", "Buyukkale, Gebaeude A", (374, 414, -503, -470), "Q01", None),
 ("H12", "Buyukkale, Gebaeude C und H", (326, 372, -449, -399), "Q01", None),
 ("H13", "Buyukkale, Gebaeude D", (361, 421, -424, -368), "Q01R", None),
 ("H14", "Buyukkale, Gebaeude E", (392, 427, -377, -340), "Q01R", None),
 ("H15", "Buyukkale, Gebaeude F", (413, 462, -356, -309), "Q01R", None),
 ("H16", "Buyukkale, Gebaeude G", (343, 377, -512, -484), "Q01R", None),
 ("H17", "Buyukkale, Gebaeude K (Torbau)", (400, 433, -529, -495), "Q01R", None),
 ("H18", "Buyukkale, Gebaeude M", (290, 326, -482, -446), "Q01R", None),
 ("H19", "Buyukkale, Gebaeude N", (316, 338, -468, -447), "Q01R", None),
 ("H20", "Nordbau", (135, 200, -660, -595), "Q01", None),
 ("H22", "Tempel 31", (320, 362, -683, -628), "Q02R", None),
 ("H25", "Ostteich West", (300, 425, -850, -725), "Q01", None),
 ("H27", "Tempel 7", (35, 90, -830, -778), "Q01", None),
 ("H29", "Yenicekale, Mauerreste", (-262, -215, -1060, -1000), "Q02L", None),
 ("H30", "Tempel 30", (-358, -305, -1160, -1120), "Q01", None),
 ("H33", "Tempel 2", (305, 350, -1290, -1234), "Q01", None),
 ("H34", "Tempel 3", (195, 236, -1365, -1306), "Q01", None),
 ("H35", "Tempel 5, Hauptbau mit Anbauten", (455, 540, -1290, -1205), "Q01", None),
 ("H40", "Loewentor", (-458, -425, -1090, -1035), "Q01", None),
 ("H41", "Koenigstor", (622, 662, -1212, -1118), "Q01", None),
 ("H43", "Unteres Westtor, zwei Tuerme", (-285, -245, -205, -165), "Q01", None),
]
zeilen, raeume = [], []


def raum(bid, name, g, quelle, konf):
    l, b, az, x, y = rechteck(g)
    la, lo = geo(x, y)
    raeume.append([bid, name, l, b, round(g.area, 1), az, round(x, 1), round(y, 1), f"{la:.6f}", f"{lo:.6f}", quelle, konf])


for bid, name, (x0, x1, y0, y1), q, weg in B:
    F = box(x0, y0, x1, y1)
    if weg:
        g = Polygon(WEG[weg][1]); rs = []
    elif q.startswith("Q01"):
        ls = [l for l in MAUER.values() if F.contains(l.centroid) and l.within(F.buffer(3))]
        alle = [l for l in MAUER.values() if l.intersects(F)]
        rs = [p for p in polygonize(unary_union(alle)) if F.contains(p) and p.area > 1.5]
        g = unary_union(rs) if q.endswith("R") and rs else unary_union(ls)
    else:
        rs = [p for p in zellen(x0-6, x1+6, y0-6, y1+6) if F.contains(p.centroid) and p.area > 2.5]
        if q.endswith("L"):  # dunkle Linien statt nur geschlossener Raeume
            P = lambda x, y: (M[0]*x + M[1]*y + M[2], M[3]*x + M[4]*y + M[5])
            a, b = P(x0, y1), P(x1, y0)
            yy, xx = np.nonzero(bild[int(a[1]):int(b[1]), int(a[0]):int(b[0])].max(2) < 110)
            g = unary_union([Point(*(INV @ [u + int(a[0]), v + int(a[1]), 1])[:2]) for u, v in zip(xx, yy)]).convex_hull
        else:
            g = unary_union(rs)
    for p in rs:
        raum(bid, name, p, q[:3], "A" if q.startswith("Q01") else "B")
    l, b, az, x, y = rechteck(g); la, lo = geo(x, y)
    zeilen.append([bid, name, l, b, az, round(x, 1), round(y, 1), f"{la:.6f}", f"{lo:.6f}", hoehe(x, y), len(rs) or "", q[:3], "B"])

# Tempelbau innen (Q02), Wohnviertel (Q02), Oberstadt-Tempel ohne Nummer (Q01)
T1 = Polygon(WEG["1210999807"][1]).buffer(2)
for p in zellen(-30, 60, -15, 75):
    if T1.contains(p.centroid) and p.area > 5:
        raum("H01", "Grosser Tempel, Tempelbau", p, "Q02", "B")
VIERTEL = Polygon([(-150, 62), (-112, 50), (-92, 28), (-108, 25), (-92, 5), (-55, 25), (-55, 80), (-15, 55), (0, 88), (14, 92),
                   (0, 140), (-60, 142), (-75, 130), (-100, 118), (-160, 78)])
for p in zellen(-190, 30, -5, 160, 110):
    if VIERTEL.contains(p.centroid) and p.area > 4:
        raum("H06", "Wohnviertel nordwestlich des Tempels", p, "Q02", "B")
for p in zellen(-150, -70, -780, -695):
    if p.area > 4:
        raum("H28", "Quadrathaeuser westlich Sarikale", p, "Q02", "B")
OBER = box(20, -1360, 300, -975)
ob = [l for l in MAUER.values() if OBER.contains(l) and not box(195, -1365, 236, -1306).contains(l)]
nr = 0
for g in sorted(unary_union([l.buffer(1.2) for l in ob]).geoms, key=lambda g: -g.centroid.y):
    u = unary_union([l for l in ob if l.intersects(g)])
    rs = [p for p in polygonize(u) if p.area > 1.5]
    if len(rs) < 5:
        continue
    nr += 1; bid = f"H32-{nr:02d}"
    l, b, az, x, y = rechteck(u); la, lo = geo(x, y)
    zeilen.append([bid, "Tempelviertel, Bau ohne gepruefte Nummer", l, b, az, round(x, 1), round(y, 1), f"{la:.6f}", f"{lo:.6f}", hoehe(x, y), len(rs), "Q01", "B"])
    for p in rs:
        raum(bid, "Tempelviertel, Bau ohne gepruefte Nummer", p, "Q01", "A")
schreibe("bauwerke_plan.csv", "id,teil,laenge_m,breite_m,achse_azimut_grad,x_m,y_m,lat,lon,copernicus_m,raeume_geschlossen,quelle,konfidenz".split(","), zeilen)
schreibe("raeume_masse_plan.csv", "id,bauwerk,laenge_m,breite_m,flaeche_m2,achse_azimut_grad,x_m,y_m,lat,lon,quelle,konfidenz".split(","), raeume)
schreibe("mauerzuege_osm.csv", ["osm_way", "art", "punkte_x_y_m", "quelle"],
         [[i, "Stadtmauer" if WEG[i][0]["barrier"] == "city_wall" else "Mauer", " ".join(f"{x:.1f},{y:.1f}" for x, y in l.coords), "Q01 (ODbL)"] for i, l in MAUER.items()])

# --- Stadtmauer: von Hand aus Q02 abgelesene Mittellinie, rund +-4 m ---
F_, S_, V_ = "freigelegt oder restauriert", "im Gelaende sichtbar", "vermutet oder Bodenradar"
SM = [
 ("Oberstadt West", S_, [(-262,-180),(-303,-203),(-312,-305),(-346,-335)]),
 ("Oberstadt West", F_, [(-346,-335),(-403,-440)]),
 ("Oberstadt West", S_, [(-403,-440),(-411,-510),(-392,-590)]),
 ("Taanikkaya Westseite", V_, [(-392,-590),(-447,-665),(-478,-750),(-456,-850)]),
 ("Oberstadt West", F_, [(-456,-850),(-449,-880),(-472,-958)]),
 ("Oberstadt West", S_, [(-472,-958),(-470,-1000),(-447,-1050)]),
 ("Oberstadt Sued", F_, [(-447,-1050),(-436,-1090),(-398,-1150),(-345,-1200),(-248,-1282),(-150,-1362),(-70,-1430),(0,-1478),(50,-1497),(100,-1500),(150,-1497),(200,-1487),(300,-1443),(400,-1396),(500,-1337),(575,-1283),(612,-1230),(632,-1180),(636,-1150)]),
 ("Oberstadt Ost", F_, [(636,-1150),(642,-950)]),
 ("Oberstadt Ost", S_, [(642,-950),(655,-925),(690,-898)]),
 ("Oberstadt Ost", F_, [(690,-898),(698,-865),(686,-785)]),
 ("Oberstadt Ost", V_, [(686,-785),(706,-745),(700,-650),(716,-578)]),
 ("Ostplateau", F_, [(716,-578),(712,-548),(582,-552)]),
 ("Ostplateau bis Buyukkale", S_, [(582,-552),(512,-495)]),
 ("Poternenmauer", F_, [(-86,-268),(-40,-338),(8,-378)]),
 ("Poternenmauer", S_, [(8,-378),(100,-432),(200,-480),(262,-508)]),
 ("Buyukkale Sued", F_, [(262,-508),(320,-518),(390,-520),(420,-500)]),
 ("Buyukkale Ost", F_, [(430,-540),(455,-495),(478,-470),(488,-420),(503,-388),(484,-352),(447,-315),(447,-298)]),
 ("Buyukkale Nordwest", F_, [(262,-508),(262,-470),(296,-420)]),
 ("Buyukkale Nordwest", S_, [(296,-420),(395,-311),(425,-297),(447,-298)]),
 ("Buyukkale bis Buyukkaya", V_, [(447,-298),(446,-225),(455,-190),(420,-130),(405,-100),(366,-68),(388,-35),(392,50),(415,130),(440,135),(445,210),(462,255)]),
 ("Buyukkaya Ost", F_, [(462,255),(500,300),(530,352),(588,418),(607,445),(612,480),(596,520)]),
 ("Nordmauer", V_, [(596,520),(550,570),(490,610),(400,638),(300,658),(150,677),(0,655),(-100,603),(-174,520),(-255,400),(-310,290),(-333,215),(-359,150),(-350,85),(-312,30),(-265,-10)]),
 ("Nordmauer bis Kesikkaya", S_, [(-265,-10),(-200,-62),(-145,-112),(-115,-200),(-86,-268)]),
 ("Abschnittsmauer Buyukkaya", F_, [(612,484),(530,489),(456,470)]),
 ("Abschnittsmauer Buyukkaya", S_, [(456,470),(410,440),(380,424),(300,366),(264,330)]),
 ("Abschnittsmauer Buyukkaya", V_, [(264,330),(120,270)]),
 ("Abschnittsmauer Unterstadt", S_, [(-250,-175),(-205,-50),(-181,66)]),
 ("Abschnittsmauer Unterstadt", F_, [(-181,66),(-172,86),(-120,125),(-75,152),(-70,178),(-90,232)]),
 ("Abschnittsmauer Unterstadt", V_, [(-90,232),(-96,275),(0,300),(65,340)]),
 ("Abschnittsmauer Nord", V_, [(-174,520),(-50,435),(65,340),(95,278)]),
]
sm = []
for n, (name, stand, p) in enumerate(SM, 1):
    lg = round(LineString(p).length)
    for k, (x, y) in enumerate(p, 1):
        la, lo = geo(x, y); sm.append([n, name, stand, lg, k, x, y, f"{la:.6f}", f"{lo:.6f}", hoehe(x, y), "Q02", "B" if stand != V_ else "C"])
schreibe("stadtmauer.csv", "abschnitt,name,stand,abschnitt_laenge_m,punkt,x_m,y_m,lat,lon,copernicus_m,quelle,konfidenz".split(","), sm)
L = lambda namen: sum(LineString(p).length for n, s, p in SM if any(n.startswith(k) for k in namen))
aussen = L(["Oberstadt", "Taanik", "Ostplateau", "Buyukkale Ost", "Buyukkale bis", "Buyukkaya Ost", "Nordmauer"])
print("Mauern gesamt", round(sum(LineString(p).length for _, _, p in SM)), "m; Aussenring etwa", round(aussen), "m")

# --- Teiche und Baeche ---
gw = []
for i, (t, p) in WEG.items():
    art = t.get("natural") if t.get("natural") in ("water", "bare_rock", "cliff") else t.get("waterway")
    if not art or not any(-1500 < x < 1500 and -2100 < y < 900 for x, y in p):
        continue
    if art == "stream":
        p = [q for q in p if -1500 < q[0] < 1500 and -2100 < q[1] < 900]
        p = list(LineString(p).simplify(3).coords)
    g = Polygon(p) if len(p) > 3 and p[0] == p[-1] else LineString(p)
    l, b, az, x, y = rechteck(g)
    gw.append([i, {"water": "Teich", "bare_rock": "Fels", "cliff": "Felskante", "stream": "Bach heute"}.get(art, art), t.get("name", ""), l, b, round(x, 1), round(y, 1), hoehe(x, y),
               " ".join(f"{a:.1f},{c:.1f}" for a, c in p), "Q01 (ODbL)"])
schreibe("gewaesser_felsen.csv", "osm_way,art,name,laenge_m,breite_m,x_m,y_m,copernicus_m,punkte_x_y_m,quelle".split(","), gw)

if os.environ.get("BILD"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f, ax = plt.subplots(figsize=(16, 20)); h, w = bild.shape[:2]
    e = [(INV @ [u, v, 1])[:2] for u, v in ((0, h), (w, 0))]
    ax.imshow(bild[..., ::-1], extent=[e[0][0], e[1][0], e[0][1], e[1][1]], alpha=.7)
    for _, s, p in SM: ax.plot(*zip(*p), color={F_: "red", S_: "blue", V_: "green"}[s], lw=1)
    for z in zeilen: ax.text(z[5], z[6], z[0], color="m", fontsize=7)
    ax.set_xlim(-600, 900); ax.set_ylim(-1600, 750); plt.tight_layout(); plt.savefig(os.environ["BILD"], dpi=75)
