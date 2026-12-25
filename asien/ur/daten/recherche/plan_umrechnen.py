#!/usr/bin/env python3
"""Converts point readings from Woolley's plans of Ur to local metres and WGS84.

Usage: python3 plan_umrechnen.py            (writes plan_umrisse.csv and stadtmauer_haefen.csv)
Readings are pixel positions taken by eye in the archive.org scan of Ur Excavations VII
(200 dpi, page 1729 x 2528 px). The plans themselves are not in the repository.
Control points: ruins visible in Esri World Imagery (zoom 18) and the OpenStreetMap
outlines of the ziggurat and E-hursag ((c) OpenStreetMap contributors, ODbL 1.0).
Local metres: origin 30.9617, 46.1051 (standort.json), x east, y north.
"""
import csv, math, os

LAT0, LON0 = 30.9617, 46.1051
P = math.radians(LAT0)
MLAT = 111132.92 - 559.82 * math.cos(2 * P) + 1.175 * math.cos(4 * P)
MLON = 111412.84 * math.cos(P) - 93.5 * math.cos(3 * P)

# name, plan x, plan y, local x, local y
CTRL = {
 "T116": [("E-hursag N", 907.5, 1123.5, 4, 47), ("E-hursag E", 958.5, 1186, 38, 2),
          ("E-hursag S", 895, 1238.5, -4, -31), ("E-hursag W", 843.5, 1174, -41, 12),
          ("Ziggurat centre", 623, 1013, -188.3, 120.3), ("Foot of central stairs", 680, 971.5, -146, 144),
          ("E-nun-mah sanctuary", 805, 992.5, -62, 130),
          ("Paternoster Row, tip at Carfax", 1232.5, 1511, 229, -223),
          ("Paternoster Row, bend", 1192.5, 1541.5, 204, -242)],
 "T117": [("E-hursag N", 605, 828, 4, 47), ("E-hursag E", 620, 972, 38, 2),
          ("E-hursag S", 480, 988, -4, -31), ("E-hursag W", 463, 843, -41, 12),
          ("Ziggurat centre", 290, 395, -188.3, 120.3), ("Foot of central stairs", 412, 390, -146, 144),
          ("E-nun-mah sanctuary", 584, 540, -62, 130)],
 "T124": [("Paternoster Row, tip at Carfax", 850, 1060, 229, -223),
          ("Paternoster Row, bend", 600, 1290, 204, -242),
          ("Paternoster Row, west bend", 430, 1310, 187, -243)],
}


def fit(rows):
    """Least-squares similarity (rotation, scale, shift)."""
    n = len(rows)
    u = [r[1] for r in rows]; v = [-r[2] for r in rows]; x = [r[3] for r in rows]; y = [r[4] for r in rows]
    mu, mv, mx, my = (sum(q) / n for q in (u, v, x, y))
    d = sum((a - mu) ** 2 + (b - mv) ** 2 for a, b in zip(u, v))
    a = sum((p - mu) * (r - mx) + (q - mv) * (s - my) for p, q, r, s in zip(u, v, x, y)) / d
    b = sum((p - mu) * (s - my) - (q - mv) * (r - mx) for p, q, r, s in zip(u, v, x, y)) / d
    return a, b, mx - a * mu + b * mv, my - b * mu - a * mv


FIT = {k: fit(v) for k, v in CTRL.items()}


def local(plan, u, v):
    a, b, c, d = FIT[plan]
    v = -v
    return a * u - b * v + c, b * u + a * v + d


def wgs(x, y):
    return LAT0 + y / MLAT, LON0 + x / MLON


def q1(p): return [(250 + a / 2, 280 + b / 2) for a, b in p]
def q2(p): return [(900 + a / 2.1429, 280 + b / 2.1429) for a, b in p]
def q3(p): return [(250 + a / 1.2295, 980 + b / 1.2295) for a, b in p]
def q4(p): return [(900 + a / 1.2295, 980 + b / 1.2295) for a, b in p]
def c1(p): return [(420 + a / 2, 740 + b / 2) for a, b in p]
def c2(p): return [(1090 + a / 2, 1350 + b / 2) for a, b in p]


# (id, plan, closed, confidence, remark, points)
LINES = [
 ("rampe_west_nord", "T116", 0, "A", "Rampenfuß von der Einfahrt des Nordhafens nach Süden bis zur Mole des Westhafens",
  q1([(865,437),(848,430),(820,445),(630,630),(600,637),(560,630),(520,635),(480,660),(435,700),(425,740),(425,830),(420,845),(160,1115),(105,1180),(80,1230),(68,1280),(68,1330),(80,1400)])
  + q3([(75,75),(95,140),(145,262),(200,395),(250,530),(300,675)])),
 ("mole_westhafen_sued", "T116", 0, "A", "Mole südlich der Einfahrt", q3([(313,690),(338,775)])),
 ("rampe_sued_ost", "T116", 0, "A", "Rampenfuß von der Mole des Westhafens um den Süden bis zum Kassitenfort; im Osten zugleich Kanalufer",
  q3([(338,775),(325,800),(325,820),(340,860),(400,950),(480,1055),(560,1150),(670,1255),(750,1330)])
  + q4([(0,1355),(70,1385),(150,1425),(240,1460),(310,1470),(370,1465),(440,1440),(500,1395),(560,1310),(600,1240),(640,1155),(670,1065),(700,980),(725,900),(740,840),(740,540),(735,450),(725,330),(712,165),(690,90),(655,0)])),
 ("rampe_nordost", "T116", 0, "A", "Vorderkante der Rampe vom Kassitenfort zur Nordhafenmole; das Fort ist jünger als 1800 v. Chr.",
  q2([(1040,1393),(1020,1380),(900,1230),(800,1110),(620,905),(420,705),(318,600),(230,375),(185,270),(150,180),(100,175)])),
 ("aeussere_linie_nordost", "T116", 0, "B", "Äußerste Linie des Plans, teils ausgegraben (vermutlich Kanalufer); Deutung nicht im Text",
  q2([(215,162),(265,195),(300,235),(325,275),(370,370),(430,470),(510,570),(590,665),(660,730),(750,800),(800,860),(840,920),(900,1010),(970,1115),(1040,1215),(1100,1310),(1140,1370),(1185,1450),(1210,1500)])),
 ("mole_nordhafen_nordwest", "T116", 0, "A", "Schlammbank rund 30 m breit, mit Scherben befestigt", q1([(895,385),(905,370),(1138,150)])),
 ("mole_nordhafen_nord", "T116", 0, "A", "Nordmole; dazwischen eine Lücke von rund 20 m, ob zweite Einfahrt, bleibt offen", q1([(1190,65),(1250,125),(1295,155),(1500,155)])),
 ("becken_nordhafen", "T116", 1, "B", "Beckenrand laut Plan, Südseite nur ungefähr verfolgt",
  q1([(868,440),(912,492),(830,572),(885,620),(900,630),(1070,695),(1140,725),(1232,752)]) + q2([(150,715),(240,675),(245,660),(95,250)]) + q1([(1185,237),(950,453),(895,385)])),
 ("becken_westhafen", "T116", 1, "A", "Text: rund 105 m je Richtung, Einfahrt 9 m breit", q3([(286,543),(440,465),(532,606),(350,740),(333,687),(328,667)])),
 ("kanal_stadtmitte", "T116", 0, "B", "Achse nach dem Text (Planquadrate Y 27, EE 42, S 58), nicht ausgegraben",
  [(886, 676), (1119, 1246), (669, 1866)]),
]
# (id, name, plan, confidence, remark, corners)
AREAS = [
 ("B01", "Zikkurat, Hauptblock", "T116", c1([(297,507),(408,432),(515,585),(403,662)])),
 ("B02", "Zikkuratterrasse außen", "T117", [(188,238),(341,226),(425,215),(470,470),(470,590),(190,600)]),
 ("B03", "Bastion des Warad-Sîn", "T117", [(341,198),(426,195),(426,232),(341,234)]),
 ("B04", "Hof des Nanna außen", "T117", [(428,204),(668,196),(678,456),(440,464)]),
 ("B05", "E-nun-mah", "T117", [(511,480),(658,478),(658,627),(511,627)]),
 ("B06", "Giparku", "T117", [(184,620),(388,614),(396,828),(190,832)]),
 ("B07", "E-hursag", "T117", [(463,843),(605,828),(620,972),(480,988)]),
 ("B08", "Dublalmah", "T117", [(386,595),(505,603),(550,740),(405,745)]),
 ("B09", "Enki-Tempel", "T116", c2([(583,812),(625,685),(697,705),(665,835)])),
 ("B10", "Ningizzida-Tempel", "T116", q3([(595,1155),(615,1133),(655,1155),(645,1195)])),
 ("B11", "Mausoleen der 3. Dynastie, Ort der Larsa-Häuser", "T117", [(655,1030),(735,1030),(795,1170),(735,1205)]),
 ("B12", "EH-Gebiet, Streifen kleiner Räume", "T117", [(260,1075),(280,1065),(318,1180),(300,1188)]),
 ("W01", "Wohnviertel EM", "T116", c1([(480,1240),(600,1168),(705,1280),(655,1335)])),
 ("W02", "Wohnviertel AH", "T124", [(208,765),(310,505),(590,470),(740,240),(930,232),(910,420),(1060,540),(1065,680),(960,740),(1000,1060),(1140,1230),(1120,1360),(880,1430),(700,1480),(630,1525),(420,1390),(230,1240)]),
 ("W03", "Häuser auf der Nordostrampe", "T116", q2([(525,1040),(630,960),(860,1290),(820,1290),(640,1140)])),
]

# single points: id, name, plan, x, y
POINTS = [
 ("P01", "Tempel des Hendursag (Church Lane 1)", "T124", 803, 968),
 ("P02", "Kapelle der Ninšubur (Carfax)", "T124", 820, 1110),
 ("P03", "Widderkapelle (Church Lane 11)", "T124", 800, 495),
 ("P04", "Basarkapelle (Paternoster Row)", "T124", 372, 1270),
 ("H01", "Paternoster Row 11, „Khan“, Hof", "T124", 548, 1395),
 ("H02", "Broad Street 1, Schule", "T124", 935, 1130),
 ("H03", "Old Street 1, Haus des Ea-nāṣir, Hof", "T124", 665, 675),
 ("H04", "Straight Street 3, Hof", "T124", 640, 860),
 ("H05", "Straight Street 4, Hof", "T124", 690, 1035),
 ("H06", "Store Street 5, Getreidehändler", "T124", 1010, 1265),
 ("H07", "Baker’s Square 1B, Kupferschmied", "T124", 345, 875),
 ("H08", "Boundary Street 1, Hof", "T124", 352, 600),
 ("H09", "Paternoster Row 14, Garküche", "T124", 375, 1205),
 ("S01", "Carfax, Ziegelsockel", "T124", 866, 1032),
 ("S02", "Baker’s Square", "T124", 310, 1080),
 ("S03", "Brunnen östlich des E-hursag", "T117", 667, 985),
 ("S04", "Altar vor der Haupttreppe", "T117", 421, 389),
]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    for k, rows in CTRL.items():
        a, b, *_ = FIT[k]
        print(k, "m/px %.4f rotation %.2f deg" % (math.hypot(a, b), math.degrees(math.atan2(b, a))))
        for n, u, v, x, y in rows:
            p = local(k, u, v)
            print("   %-32s error %.1f m" % (n, math.hypot(p[0] - x, p[1] - y)))
    with open(os.path.join(here, "stadtmauer_haefen.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("linie,punkt,lat,lon,x_m,y_m,geschlossen,konfidenz,quelle,bemerkung".split(","))
        for i, plan, closed, conf, rem, pts in LINES:
            for n, (u, v) in enumerate(pts, 1):
                x, y = local(plan, u, v); la, lo = wgs(x, y)
                w.writerow([i, n, "%.6f" % la, "%.6f" % lo, "%.0f" % x, "%.0f" % y, "ja" if closed else "nein", conf, "Q03 Taf. 116", rem if n == 1 else ""])
    with open(os.path.join(here, "plan_umrisse.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("id,name,ecke,lat,lon,x_m,y_m,quelle".split(","))
        for i, name, plan, pts in AREAS:
            q = [local(plan, u, v) for u, v in pts]
            for n, (x, y) in enumerate(q, 1):
                la, lo = wgs(x, y)
                w.writerow([i, name, n, "%.6f" % la, "%.6f" % lo, "%.1f" % x, "%.1f" % y, "Q03 Taf. " + plan[1:]])
            # area, side lengths and centre for the control printout
            A = sum(q[j][0] * q[(j + 1) % len(q)][1] - q[(j + 1) % len(q)][0] * q[j][1] for j in range(len(q))) / 2
            s = [math.dist(q[j], q[(j + 1) % len(q)]) for j in range(len(q))]
            cx = sum(p[0] for p in q) / len(q); cy = sum(p[1] for p in q) / len(q)
            print("%s %-30s centre %.0f %.0f  %.6f %.6f area %.0f sides %s" % (i, name, cx, cy, *wgs(cx, cy), abs(A), " ".join("%.1f" % t for t in s)))
        for i, name, plan, u, v in POINTS:
            x, y = local(plan, u, v); la, lo = wgs(x, y)
            w.writerow([i, name, "Punkt", "%.6f" % la, "%.6f" % lo, "%.1f" % x, "%.1f" % y, "Q03 Taf. " + plan[1:]])
            print("%s %-40s %.0f %.0f" % (i, name, x, y))


if __name__ == "__main__":
    main()
