#!/usr/bin/env python3
"""Fits the sketch plan of Han Chang'an (Q01, p. 5, fig. 2) to the terrain and writes the plan tables.

    python3 plan_umrechnen.py      # needs numpy

Plan pixels: page 5 of the PDF rendered at 170 dpi, downscaled to 1426 x 2000 px (read by eye, +-2 px = +-16 m).
Control points: city wall ridges, moat and Weiyang front hall mound seen in Copernicus GLO-30 (Q30).
Only measured values are stored here, not the plan itself. x = east, y = north, metres from standort.json.
Writes plan_einpassung.csv, plan_umrisse.csv."""
import csv, math, os
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
LAT0, LON0 = 34.3083, 108.8583
KX = 111320.0 * math.cos(math.radians(LAT0)); KY = 110574.0   # same constants as tools/new_city.py

# (name, plan px, terrain m, note)
CX = [("Westmauer Höhe Weiyang", 298, -1250, "Graben im DGM bei -1350, Mauer rund 90 m innen angenommen"),
      ("Westmauer Höhe Guigong", 331, -1095, "Graben im DGM bei -1185, Mauer rund 90 m innen angenommen"),
      ("Südvorsprung Westseite", 661, 1590, "Wallrücken im DGM"),
      ("Südvorsprung Ostseite", 778, 2500, "Wallrücken im DGM"),
      ("Ostmauer", 1093, 5050, "Wallrücken im DGM bei 5040 bis 5060"),
      ("Vorderhalle Mitte Ost-West", 454, 35, "Hügel im DGM")]
CY = [("Südmauer bei Weiyang", 1657, -1440, "Wallrücken im DGM"),
      ("Südmauer Vorsprung (Anmen)", 1690, -1690, "Wallrücken im DGM bei -1670 bis -1710"),
      ("Südmauer bei Changle", 1570, -740, "Wallrücken im DGM"),
      ("Nordmauer Ostende", 825, 5080, "Wallrücken im DGM bei 5040 bis 5100, unsicher"),
      ("Vorderhalle Mitte Nord-Süd", 1511, -440, "Hügel im DGM von -240 bis -640")]
def fit(c):
    p = np.array([k[1] for k in c], float); m = np.array([k[2] for k in c], float)
    a, b = np.polyfit(p, m, 1); return a, b, a * p + b - m
ax, bx, rx = fit(CX); ay, by, ry = fit(CY)
X = lambda p: ax * p + bx
Y = lambda p: ay * p + by
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)

with open("plan_einpassung.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow("achse,passpunkt,plan_px,gelaende_m,rest_m,massstab_m_je_px,bemerkung".split(","))
    for n, c, r, a in (("x", CX, rx, ax), ("y", CY, ry, ay)):
        for k, q in zip(c, r): w.writerow([n, k[0], k[1], k[2], round(q), round(a, 3), k[3]])

# outlines in plan pixels
P = {
 "stadtmauer": ("Stadtmauer", 1, [(298,1657),(298,1388),(331,1388),(329,1085),(344,1071),(361,1066),(434,1006),(568,1001),(568,958),(624,956),(767,864),(817,864),(817,832),(1089,825),(1091,1190),(1093,1370),(1096,1570),(778,1571),(777,1689),(661,1688),(659,1657)]),
 "weiyang": ("Palast Weiyang, Mauer", 1, [(306,1394),(585,1390),(585,1649),(306,1648)]),
 "vorderhalle": ("Vorderhalle, Terrasse", 1, [(442,1487),(468,1487),(468,1538),(442,1538)]),
 "changle": ("Palast Changle, Mauer", 1, [(718,1243),(986,1243),(986,1255),(1072,1256),(1074,1555),(906,1555),(904,1533),(781,1535),(780,1551),(718,1552)]),
 "guigong": ("Palast Gui, Mauer", 1, [(345,1140),(445,1140),(447,1364),(345,1366)]),
 "beigong": ("Nordpalast, Mauer", 1, [(603,1137),(684,1137),(684,1354),(603,1353)]),
 "wuku": ("Zeughaus, Mauer", 1, [(594,1416),(682,1415),(682,1453),(594,1453)]),
 "shiqu": ("Shiqu-Pavillon", 1, [(384,1400),(397,1400),(397,1416),(384,1416)]),
 "tianlu": ("Tianlu-Pavillon", 1, [(456,1398),(468,1398),(468,1409),(456,1409)]),
 "cangchi": ("Teich Cang", 1, [(388,1566),(409,1562),(431,1571),(447,1586),(446,1608),(430,1624),(414,1629),(398,1617),(389,1600)]),
 "kanal_weiyang": ("Kanal durch Weiyang", 0, [(306,1583),(325,1569),(349,1558),(375,1562),(396,1568),(404,1555),(406,1500),(414,1460),(434,1425),(443,1395),(443,1360),(447,1334),(470,1320),(480,1300),(490,1290)]),
 "bau_hengmen": ("Bau auf der Hengmen-Straße", 1, [(455,1040),(481,1040),(481,1070),(455,1070)]),
 "str_anmen": ("Anmen-Straße", 0, [(696,1688),(696,980)]),
 "str_hengmen": ("Hengmen-Straße", 0, [(465,1005),(466,1375)]),
 "str_chucheng": ("Chuchengmen-Straße", 0, [(590,957),(590,1376)]),
 "str_luocheng": ("Luochengmen-Straße", 0, [(796,864),(796,968)]),
 "str_xuanping": ("Xuanpingmen-Straße", 0, [(596,981),(700,977),(1090,963)]),
 "str_qingming": ("Qingmingmen-Straße", 0, [(701,1189),(1091,1188)]),
 "str_yongmen": ("Yongmen-Straße", 0, [(330,1127),(691,1124)]),
 "str_zhicheng": ("Zhichengmen-Straße", 0, [(331,1379),(691,1376)]),
 "str_bacheng": ("Bachengmen-Straße", 0, [(701,1375),(1093,1374)]),
 "str_fuang": ("Weg vom Fu'ang-Tor durch Changle", 0, [(954,1571),(954,1379)]),
}
G = {"tor_xuanping":("Xuanpingmen",1090,963),"tor_qingming":("Qingmingmen",1091,1187),"tor_bacheng":("Bachengmen",1093,1374),
 "tor_fuang":("Fu'angmen",954,1571),"tor_an":("Anmen",696,1689),"tor_xian":("Xi'anmen",472,1657),
 "tor_zhangcheng":("Zhangchengmen",298,1572),"tor_zhicheng":("Zhichengmen",331,1379),"tor_yong":("Yongmen",330,1127),
 "tor_heng":("Hengmen",465,1005),"tor_chucheng":("Chuchengmen",590,957),"tor_luocheng":("Luochengmen",796,864)}
rows, stat = [], {}
for k, (n, closed, pts) in P.items():
    q = [(X(a), Y(b)) for a, b in pts]
    s = q + q[:1] if closed else q
    L = sum(math.dist(s[i], s[i+1]) for i in range(len(s)-1))
    A = abs(sum(s[i][0]*s[i+1][1]-s[i+1][0]*s[i][1] for i in range(len(s)-1)))/2 if closed else 0
    xs, ys = zip(*q); stat[k] = (n, (min(xs)+max(xs))/2, (min(ys)+max(ys))/2, max(xs)-min(xs), max(ys)-min(ys), L, A)
    for i, (a, b) in enumerate(q, 1): rows.append([k, n, "Fläche" if closed else "Linie", i, *("%.6f" % v for v in ll(a, b)), round(a), round(b)])
for k, (n, a, b) in G.items():
    rows.append([k, n, "Punkt", 1, *("%.6f" % v for v in ll(X(a), Y(b))), round(X(a)), round(Y(b))])
with open("plan_umrisse.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow("id,name,typ,nr,lat,lon,x_m,y_m".split(",")); w.writerows(rows)
print("m/px", ax, ay, "Reste x", rx.round(), "y", ry.round())
for k, v in stat.items(): print(f"{k:14s} Mitte {v[1]:6.0f} {v[2]:6.0f}  {v[3]:5.0f} x {v[4]:5.0f} m  Länge {v[5]:6.0f}  Fläche {v[6]/1e6:.2f} km2")
s = [(X(a), Y(b)) for a, b in P["stadtmauer"][2]]
seg = lambda i, j: sum(math.dist(s[k % 21], s[(k+1) % 21]) for k in range(i, j))
print("Mauer West", round(seg(0,3)), "Nord", round(seg(3,13)), "Ost", round(seg(13,16)), "Süd", round(seg(16,21)))
