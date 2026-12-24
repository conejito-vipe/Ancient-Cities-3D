#!/usr/bin/env python3
"""Rechnet Bildpunkte der beiden Bezirksplaene von Tomisti in Projektmeter um und schreibt lage_bezirksplaene.csv.

Quellen: Q52 Plan Delphi Sanctuary of Apollo colored.svg, Q53 Plan Delphi Sanctuary of Athena Pronaia colored.svg
(Tomisti, Wikimedia Commons, CC BY-SA 4.0), abgelesen in den 3840 Pixel breiten Fassungen des Nutzers.
Die Punkte stehen in einem verkleinerten Raster (Apollon 2170, Pronaia 2576 Einheiten breit).
Passpunkte: OpenStreetMap (Q01, ODbL 1.0) in bauwerke_plan.csv. Eingepasst werden Lage, Drehung und Massstab.
Aufruf: pip install numpy pyproj; python3 plaene_hochaufloesend.py [ordner_fuer_kontrollbilder Apollonbild Pronaiabild]
"""
import csv, math, os, sys
import numpy as np, pyproj
H = os.path.dirname(os.path.abspath(__file__))
T = pyproj.Transformer.from_crs(4326, pyproj.CRS.from_proj4("+proj=aeqd +lat_0=38.4823 +lon_0=22.5013 +ellps=WGS84"), always_xy=True)
osm = {r["osm_id"]: (float(r["x_m"]), float(r["y_m"])) for r in csv.DictReader(open(os.path.join(H, "bauwerke_plan.csv"), encoding="utf-8"))}
LEISTE = {"Apollon": 50 / (488 - 74), "Pronaia": 50 / (2480 - 1727)}
ORT = {
 "Apollon": {
  "1 Apollontempel": [(901, 728), (1394, 640), (1429, 831), (936, 922)],
  "2 Altar der Chier": [(1517, 686), (1563, 678), (1575, 755), (1527, 761)],
  "4 Buleuterion": [(1073, 1102), (1166, 1166), (1131, 1205), (1044, 1141)],
  "5 Bau XIV": [(1686, 1071), (1788, 1071), (1788, 1131), (1686, 1131)],
  "7 Schatzhaus West": [(1108, 412), (1149, 404), (1163, 473), (1120, 481)],
  "7 Schatzhaus Ost": [(1159, 410), (1199, 403), (1211, 466), (1171, 473)],
  "9 Bezirk des Neoptolemos": [(1597, 442), (1695, 433), (1701, 503), (1603, 511)],
  "10 Lesche der Knidier": [(1388, 97), (1537, 83), (1545, 156), (1396, 171)],
  "11 Halle der Athener": [(1328, 982), (1556, 960), (1538, 991), (1318, 1016)],
  "12 Stoa Attalos I.": [(1727, 447), (1995, 510), (1973, 605), (1705, 540)],
  "13 Westhalle": [(76, 710), (672, 754), (679, 876), (72, 829)],
  "14 Schatzhaus": [(983, 1173), (1063, 1186), (1055, 1236), (976, 1224)],
  "15 Schatzhaus": [(1033, 1418), (1101, 1437), (1089, 1479), (1023, 1461)],
  "16 Schatzhaus": [(1159, 1446), (1224, 1472), (1206, 1520), (1140, 1493)],
  "17 Schatzhaus": [(1230, 1314), (1290, 1327), (1277, 1394), (1217, 1381)],
  "18 Schatzhaus": [(861, 1326), (930, 1316), (937, 1358), (868, 1368)],
  "19 Schatzhaus": [(1158, 1245), (1210, 1228), (1226, 1270), (1173, 1287)],
  "20 Schatzhaus von Korinth": [(1552, 1029), (1600, 1033), (1594, 1138), (1545, 1134)],
  "21 Schatzhaus von Kyrene": [(1699, 1174), (1753, 1179), (1746, 1254), (1693, 1249)],
  "22 Schatzhaus": [(1053, 1320), (1118, 1337), (1111, 1371), (1045, 1353)],
  "23 Schatzhaus": [(871, 1227), (937, 1217), (945, 1266), (878, 1276)],
  "24 Schatzhaus": [(782, 1402), (873, 1402), (873, 1457), (782, 1457)],
  "30 Bau des Daochos": [(1482, 437), (1583, 429), (1588, 485), (1487, 493)],
  "Hufeisenbasis": [(1407, 445), (1473, 439), (1479, 493), (1413, 499)],
  "31 Nische des Krateros": [(841, 599), (974, 577), (985, 635), (852, 657)],
  "Schatzhaus bei der Stoa": [(1642, 558), (1690, 554), (1695, 622), (1648, 626)],
  "32 Pfeiler oestlich der Heiligen Strasse": [(1674, 695), (1731, 691), (1735, 754), (1678, 758)],
  "33 Halbrund Nord": [(1380, 1448), (1502, 1448), (1502, 1519), (1380, 1519)],
  "34 Halbrund Sued": [(1373, 1541), (1482, 1541), (1482, 1605), (1373, 1605)],
  "Halle mit acht Saeulen am Eingang": [(1505, 1465), (1684, 1458), (1686, 1518), (1507, 1525)],
  "Buehnengebaeude": [(824, 511), (984, 487), (995, 551), (838, 580)],
  "39 Agora, Nordhalle": [(1777, 1436), (2036, 1454), (2031, 1506), (1773, 1484)],
  "39 Agora, Suedhalle": [(1764, 1572), (2024, 1592), (2021, 1629), (1761, 1608)],
 },
 "Pronaia": {
  "1 Tuffsteintempel": [(1418, 407), (1624, 354), (1732, 775), (1527, 829)],
  "2 Kalksteintempel": [(543, 369), (709, 372), (702, 660), (537, 657)],
  "2 Kalksteintempel, Vorhalle": [(527, 638), (711, 644), (710, 704), (526, 699)],
  "3 Tholos": [(810, 510), (1044, 510), (1044, 744), (810, 744)],
  "4 Schatzhaus von Massalia": [(1110, 568), (1217, 556), (1235, 718), (1129, 730)],
  "5 Dorisches Schatzhaus": [(1224, 558), (1333, 543), (1353, 699), (1243, 713)],
  "6 Heroon klein": [(1742, 310), (1805, 307), (1810, 387), (1745, 390)],
  "6 Heroon gross": [(1818, 295), (1912, 291), (1919, 419), (1824, 423)],
  "7 Grosser Altar": [(1817, 452), (1899, 452), (1932, 620), (1856, 636)],
  "9 Kleiner Altar": [(1737, 508), (1753, 507), (1766, 613), (1750, 615)],
  "10 Zweiraumbau": [(347, 460), (541, 477), (533, 643), (335, 628)],
  "11 Statuensockel (Hadrian?)": [(1233, 734), (1279, 752), (1268, 782), (1222, 763)],
 }}
LIN = {
 "Apollon": {
  "Umfassungsmauer": [(1054, 116), (1545, 70), (1787, 62), (1794, 465), (1796, 690), (1793, 930), (1793, 1130), (1784, 1260), (1771, 1440), (1764, 1528), (1755, 1657), (1648, 1662), (1290, 1584), (1063, 1484), (899, 1458), (731, 1452), (726, 1400), (712, 1086), (702, 895), (690, 532)],
  "Stuetzmauer der Attalosterrasse": [(1989, 555), (1994, 648), (2072, 665)], "Vormauer der Attalosterrasse": [(1796, 659), (2020, 711), (2030, 660)],
  "Terrassenmauer vor der Westhalle": [(66, 885), (194, 921), (504, 950), (678, 925)],
  "Polygonalmauer": [(878, 912), (891, 1022), (1583, 957), (1568, 797)],
  "Heilige Strasse, Mittellinie grob": [(2090, 1590), (2030, 1545), (1765, 1548), (1640, 1537), (1500, 1530), (1370, 1510), (1230, 1446), (1100, 1395), (1010, 1360), (990, 1310), (1040, 1255), (1130, 1225), (1220, 1195), (1330, 1130), (1480, 1080), (1590, 1010), (1612, 930), (1600, 800), (1590, 690), (1605, 600), (1560, 565), (1480, 550)],
 },
 "Pronaia": {"Umfassungsmauer": [(141, 385), (128, 637), (118, 735), (297, 862), (1130, 945), (1335, 979), (1648, 975), (1911, 921), (2383, 750), (2381, 456)],
  "Nordmauer West": [(516, 303), (920, 315), (920, 360), (1320, 392)], "Nordmauer Ost": [(1745, 168), (2381, 398)],
  "Nische um den Tuffsteintempel": [(1387, 516), (1355, 342), (1620, 278), (1690, 445), (1924, 445)]}}
PASS = {"Apollon": {"1 Apollontempel": "145690079", "10 Lesche der Knidier": "145690075", "14 Schatzhaus": "145690064", "15 Schatzhaus": "145690070", "16 Schatzhaus": "145690082", "24 Schatzhaus": "145690066", "2 Altar der Chier": "145690076", "20 Schatzhaus von Korinth": "145690068"},
        "Pronaia": {"1 Tuffsteintempel": "145690141", "3 Tholos": "145690071", "4 Schatzhaus von Massalia": "145690133", "5 Dorisches Schatzhaus": "145690152"}}
out = []
for b in ORT:
    A = []; B = []; M = {n: np.mean(np.array(e, float), axis=0) for n, e in ORT[b].items()}
    for n, i in PASS[b].items():
        u, v = M[n][0], -M[n][1]; A += [[u, -v, 1, 0], [v, u, 0, 1]]; B += list(osm["way/" + i])
    s = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)[0]
    f = lambda p, s=s: np.array([s[0]*p[0] + s[1]*p[1] + s[2], s[1]*p[0] - s[0]*p[1] + s[3]])
    d = {n: float(np.hypot(*(f(M[n]) - osm["way/" + i]))) for n, i in PASS[b].items()}
    print(b, "m/Einheit %.4f (Leiste %.4f), Drehung %.1f Grad, Rest Mittel %.1f, max %.1f m" % (math.hypot(s[0], s[1]), LEISTE[b], math.degrees(math.atan2(s[1], s[0])), np.mean(list(d.values())), max(d.values())), {k: round(v, 1) for k, v in d.items()})
    for n, e in list(ORT[b].items()) + [(k + " (Linie)", v) for k, v in LIN[b].items()]:
        P = [f(p) for p in e]; m = sum(P) / len(P); lo, la = T.transform(m[0], m[1], direction="INVERSE"); lin = "(Linie)" in n
        if lin: l, br, az = sum(math.dist(P[i], P[i+1]) for i in range(len(P)-1)), "", ""
        else:
            d1, d2 = (P[1]-P[0] + P[2]-P[3]) / 2, (P[2]-P[1] + P[3]-P[0]) / 2
            a, c = (d1, d2) if np.hypot(*d1) >= np.hypot(*d2) else (d2, d1)
            l, br, az = float(np.hypot(*a)), round(float(np.hypot(*c)), 1), round(math.degrees(math.atan2(a[0], a[1])) % 180, 1)
        out.append([b, n, round(la, 6), round(lo, 6), round(m[0], 1), round(m[1], 1), round(l, 1), br, az, " ".join(f"{x:.1f}/{y:.1f}" for x, y in P), "Q52" if b == "Apollon" else "Q53", "C"])
with open(os.path.join(H, "lage_bezirksplaene.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow("bezirk,name,lat,lon,x_m,y_m,laenge_m,breite_m,achse_azimut_grad,ecken_xy_m,quelle,konfidenz".split(",")); w.writerows(out)
if len(sys.argv) > 3:
    from PIL import Image, ImageDraw
    for b, bild, br in (("Apollon", sys.argv[2], 2170), ("Pronaia", sys.argv[3], 2576)):
        im = Image.open(bild).convert("RGB"); im = im.resize((br, im.height * br // im.width)); z = ImageDraw.Draw(im)
        for e in ORT[b].values(): z.line(e + e[:1], fill=(255, 0, 0), width=2)
        for e in LIN[b].values(): z.line(e, fill=(0, 0, 255), width=2)
        im.save(os.path.join(sys.argv[1], b + ".png"))
