#!/usr/bin/env python3
"""Converts published plans of Meroe to local metres (origin of daten/standort.json, x = east, y = north).

Sources (IDs as in quellen.csv; the plans themselves are not in the repository, only measurements):
CITY   Q14 fig. 3 (north-up GPS map of the town, 100 m = 84 px at 170 dpi); points read on a 4x enlargement whose
       corner is pixel (360, 530), so 3.36 px/m. Control points from OpenStreetMap (Q21).
NORTH  Q07 fig. 2, PDF page 7 at 150 dpi. Ten pyramids from OpenStreetMap (Q21) as control points.
WEST   Q11 map "Meroe West Cemetery", PDF page 471, reduced; 11.07 px/m from the scale bar. Anchored on pyramid W 18
       (OSM node "Pyramid beg. w18"); rotation from the magnetic north arrow and the fit of the South Cemetery.
SOUTH  Q11 map "Meroe South Cemetery", PDF page 470, reduced; 10 px/m. Anchored on S 5, S 6, S 10 in the satellite image (Q22).
Usage: python3 plan_umrechnen.py            prints residuals and all converted points"""
import numpy as np

LAT0, LON0 = 16.9333, 33.7264
KX, KY = 111320 * np.cos(np.radians(LAT0)), 110574

CITY = {
    "M292": (768, 491), "M296": (797, 410), "M297/298 Nord": (778, 553), "M298 Süd": (762, 627), "M294": (638, 822),
    "M295": (417, 862), "Mauer NW": (565, 53), "Nordtor": (820, 170), "Mauer NE": (1155, 313), "Osttor Nord": (958, 670),
    "Osttor": (878, 770), "Mauer SE": (680, 1195), "Südtor": (603, 1190), "Mauer SW": (40, 1225), "Westtor": (290, 560),
    "M260 Pylon 1 Ost": (1207, 1072), "M260 Kern West": (865, 900), "M260 Mitte": (1036, 986), "M271 Mitte": (1100, 1015),
    "M279": (1103, 1020), "M280": (1300, 1110), "Temenos NE": (1247, 977), "Temenos SE": (1128, 1313),
    "Temenos NW": (880, 790), "Temenos SW": (668, 1203), "M750 Nord": (1222, 1395), "M750 Süd": (1160, 1530),
    "M282": (1420, 870), "Tempel A": (1458, 1035), "Tempel B": (1543, 1055), "Tempel C": (1640, 1105), "Bau D": (1388, 1245),
    "Hof E": (1205, 540), "Hof F Ost": (1985, 1628), "M600 Hügel": (1348, -760), "MIS4": (2280, 1856), "M6": (2284, 2128),
    "M70": (2448, 2064), "MIS6": (1104, 2008), "Nordhügel Mitte": (1920, 560), "Südhügel Mitte": (1540, 2240),
    "MIS8": (2120, 332), "MIS7": (2188, 1340)}
NORTH = {
    1: (265, 1073), 2: (222, 1038), 3: (230, 996), 4: (202, 950), 5: (159, 910), 6: (184, 862), 7: (209, 812), 8: (231, 744),
    9: (251, 672), 10: (277, 631), 11: (290, 574), 12: (313, 502), 13: (330, 449), 14: (285, 398), 15: (285, 366),
    16: (286, 806), 17: (349, 734), 18: (314, 680), 19: (401, 688), 20: (444, 444), 21: (706, 446), 22: (993, 324),
    24: (385, 977), 25: (399, 951), 26: (394, 920), 27: (412, 892), 28: (444, 827), 29: (437, 787), 30: (456, 741),
    32: (391, 712), 34: (402, 739), 35: (293, 860), 36: (307, 822), 37: (300, 974), 38: (325, 940), 40: (351, 641),
    41: (357, 618), 51: (363, 1007), 55: (316, 793), 56: (1055, 318), 57: (346, 240)}
WEST = {
    1: (1145, -526), 2: (1205, 258), 3: (1115, 417), 4: (925, 504), 5: (739, 467), 6: (591, 173), 7: (443, 212),
    8: (554, 343), 9: (501, 491), 10: (447, 576), 11: (640, 690), 12: (484, 764), 13: (720, 801), 14: (885, 821),
    15: (630, 885), 16: (834, 964), 17: (771, 1072), 18: (1030, 1133), 19: (308, 1039), 20: (497, 1008), 21: (746, 1221),
    22: (576, 1280), 23: (393, 1240), 24: (736, 1468), 25: (707, 1587), 26: (354, 1536), 27: (214, 768), 29: (1040, 582),
    30: (537, 953), 31: (623, 595), 32: (857, 425), 33: (-466, 289), 34: (-309, 34), 35: (-202, -6), 101: (1141, -736),
    102: (1379, -375), 104: (1096, -255), 105: (1096, -377), 106: (1522, -113), 110: (1759, 115), 111: (1716, 202),
    114: (1565, 372), 120: (1806, 752), 122: (1798, 919), 125: (1614, 783), 127: (1700, 1188), 129: (1558, 1083),
    131: (1361, 985), 140: (1294, 1072), 144: (1638, 1265), 145: (1194, 1390), 157: (303, 1423), 159: (588, 1708),
    162: (138, 1310), 225: (1323, 196), 240: (1037, 121), 241: (1049, 222), 258: (928, -472), 259: (843, -385),
    283: (217, 277), 329: (763, 380), 366: (811, 268), 434: (-755, -4), 435: (-1115, 460), 439: (-1309, 192),
    441: (-1273, 36), 442: (-724, -143), 443: (-692, -362), 444: (-398, -251), 445: (-890, -400), 460: (-898, -943),
    461: (-1041, -828), 462: (-911, -777), 464: (-1102, -1038), 466: (-1234, -685), 469: (-1319, -538), 472: (-1202, -434),
    476: (-1192, -287), 489: (-900, -1036), 790: (-1211, -111)}
SOUTH = {
    1: (1654, 577), 2: (1621, 680), 3: (1531, 724), 4: (1554, 815), 5: (1533, 915), 6: (1375, 984), 7: (1209, 1220),
    8: (1275, 1285), 9: (1392, 1267), 10: (1135, 1703), 11: (1145, 1350), 12: (1076, 1266), 13: (951, 1449), 14: (886, 1210),
    15: (771, 1577), 16: (619, 1603), 18: (891, 1094), 19: (860, 1027), 20: (842, 977), 22: (806, 842), 24: (821, 708),
    25: (700, 700), 26: (592, 676), 27: (616, 473), 28: (652, 412), 29: (614, 762), 31: (735, 900), 32: (843, 930),
    51: (1377, 1198), 52: (1373, 1088), 53: (1099, 1448), 54: (1087, 1536), 55: (1160, 1579), 62: (563, 579), 63: (577, 361),
    65: (588, 246), 66: (543, 185), 67: (537, 282), 68: (558, 433), 69: (532, 502), 84: (153, 1607), 85: (182, 1759),
    91: (277, 145), 92: (243, 227), 93: (169, 188), 97: (259, 640), 95: (408, 683), 100: (270, 942), 502: (323, 905),
    501: (294, 1023), 503: (-1575, 1525)}
OSM_CITY = {"M292": (16.938026, 33.710429), "M260 Pylon 1 Ost": (16.936515, 33.711680), "M260 Kern West": (16.936935, 33.710709)}
OSM_NORTH = {22: (16.939374, 33.751180), 21: (16.939037, 33.750281), 20: (16.939034, 33.749456), 13: (16.939030, 33.749079),
             12: (16.938870, 33.749017), 11: (16.938648, 33.748945), 14: (16.939196, 33.748918), 8: (16.938133, 33.748756),
             7: (16.937921, 33.748682), 4: (16.937494, 33.748674)}
W18 = (16.9323549, 33.7289222)
# S 10, S 6, S 5 in a 660 x 660 m satellite clip of 1400 px centred on 16.9345, 33.7510
SAT = {10: (652, 785), 6: (735, 650), 5: (779, 652)}
ROT = -18.4  # degrees, both Reisner maps


def loc(la, lo):
    return np.array([(lo - LON0) * KX, (la - LAT0) * KY])


def geo(v):
    return LAT0 + v[1] / KY, LON0 + v[0] / KX


def fit(src, dst, scale=None, rot=None):
    """Similarity transform from pixels (y down) to metres; scale in m/px and rot in degrees can be fixed."""
    s, d = np.array(src, float) * [1, -1], np.array(dst, float)
    sm, dm = s.mean(0), d.mean(0)
    a, b = (s - sm) @ [1, 1j], (d - dm) @ [1, 1j]
    c = (np.conj(a) @ b) / (np.conj(a) @ a) if len(src) > 1 else 1
    k = scale if scale else abs(c)
    w = np.radians(rot) if rot is not None else np.angle(c)
    R = k * np.array([[np.cos(w), -np.sin(w)], [np.sin(w), np.cos(w)]])

    def f(q):
        return R @ (np.array([q[0], -q[1]]) - sm) + dm
    res = [round(float(np.linalg.norm(f(p) - q)), 1) for p, q in zip(src, d)]
    return f, "m/px %.4f, rotation %.1f deg, residuals m %s" % (k, np.degrees(w), res)


def transforms():
    c = loc(16.9345, 33.7510)
    sat = {k: c + np.array([x - 700, 700 - y]) * 660 / 1400 for k, (x, y) in SAT.items()}
    return {"CITY": fit([CITY[k] for k in OSM_CITY], [loc(*v) for v in OSM_CITY.values()], scale=1 / 3.36),
            "NORTH": fit([NORTH[k] for k in OSM_NORTH], [loc(*v) for v in OSM_NORTH.values()]),
            "WEST": fit([WEST[18]], [loc(*W18)], scale=1 / 11.07, rot=ROT),
            "SOUTH": fit([SOUTH[k] for k in SAT], list(sat.values()), scale=0.1, rot=ROT)}


if __name__ == "__main__":
    for name, (f, info) in transforms().items():
        print("\n" + name, info)
        for k, q in globals()[name].items():
            v = f(q)
            print("%-18s x %6.0f  y %6.0f  lat %.5f  lon %.5f" % (k, *v, *geo(v)))
