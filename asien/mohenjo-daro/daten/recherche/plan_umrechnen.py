#!/usr/bin/env python3
"""Fits the published excavation plans of Mohenjo-daro to WGS84 and to the local metre system.

Input: plan pixels read by hand from the archive.org scans (no plan image is stored in this repository).
Output: plan_umrisse.csv (corners of buildings) and plan_einpassung.csv (transform of every plan).
Reference: Esri World Imagery, tile level 18, used only to read control points.

Local system as in ../standort.json: x = east, y = north, origin 27.3292, 68.1389.
Usage: python3 plan_umrechnen.py
"""
import csv, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
Z, X0, Y0 = 18, 46254080, 28253696          # mosaic of level-18 tiles: upper left corner in world pixels
N = 2 ** Z * 256
LAT0, LON0 = 27.3292, 68.1389
MLAT, MLON = 110800.0, 111320 * 1.0011 * math.cos(math.radians(27.3292))
M_PX = 40075016.686 * math.cos(math.radians(27.326)) / N   # metres per reference pixel


def latlon(u, v):
    x, y = (X0 + u) / N, (Y0 + v) / N
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y)))), x * 360 - 180


def local(u, v):
    a, b = latlon(u, v)
    return (b - LON0) * MLON, (a - LAT0) * MLAT


def similarity(P, S):
    A, B = [], []
    for (x, y), (u, v) in zip(P, S):
        A += [[x, -y, 1, 0], [y, x, 0, 1]]
        B += [u, v]
    p = np.linalg.lstsq(np.array(A, float), np.array(B, float), rcond=None)[0]
    res = [math.hypot(p[0]*x - p[1]*y + p[2] - u, p[1]*x + p[0]*y + p[3] - v) * M_PX for (x, y), (u, v) in zip(P, S)]
    return [float(q) for q in p], res


# plan: (source, scan width x height the pixels refer to, control points in the plan, the same points in the reference)
PLANS = {
    'HR': ('Q03 Pl. XXXIX (Scan 48270.pdf, S. 57)', '1950 x 1397',
           [(1108, 768), (400, 780), (420, 225), (1515, 535), (1560, 345)],
           [(1930, 2842), (1797, 2843), (1805, 2740), (2004, 2803), (2012, 2769)]),
    'SDS': ('Q03 Pl. XXVII (S. 35)', '1332 x 1767',
            [(322, 650), (545, 665), (308, 945), (545, 978)],
            [(1256, 2126), (1283, 2128), (1253, 2162), (1282, 2165)]),
    'L': ('Q03 Pl. XXX (S. 40)', '1309 x 1191',
          [(440, 352), (638, 392), (693, 520)], [(1164, 2350), (1204, 2359), (1213, 2387)]),
    'UEB': ('Q05 Pl. I, Gesamtplan (9954.pdf, S. 16)', '2303 x 2352',
            [(635, 958), (603, 958), (1273, 628), (1180, 618), (1116, 1494), (1016, 1490), (584, 1118), (1170, 1555)],
            [(1281, 2120), (1233, 2120), (2149, 1664), (2022, 1655), (1930, 2842), (1797, 2844), (1216, 2335), (2000, 2930)]),
}
# plans fitted by correlation of the wall edges with the reference (a, b, c, d of u = a*x - b*y + c, v = b*x + a*y + d)
FITTED = {
    'VS': ('Q03 Pl. LIII (S. 84)', '1546 x 2024', [0.116414, 0.001941, 1889.669754, 2408.440012]),
    'DKG': ('Q05 Pl. XVIII, Intermediate I (S. 50)', '1649 x 1142', [0.289023, 0.007008, 1705.065691, 1617.832779]),
}
# Great Bath: scale from the scale bar (5.05 px per foot), rotation 2.9 degrees, outer south-east corner as anchor
_s, _t = 1 / (5.05 / 0.3048 * M_PX), math.radians(2.9)
_a, _b = _s * math.cos(_t), _s * math.sin(_t)
FITTED['BAD'] = ('Q03 Pl. XXII (S. 27)', '1245 x 1822',
                 [_a, _b, 1227 - (_a * 966 - _b * 1070), 2121 - (_b * 966 + _a * 1070)])

# The fold of Pl. XXII hides a strip at y = 675. Tank: 39 ft 4 in in the text (198.6 px), 166 px on the scan.
FOLD_Y, FOLD_PX = 675, 32

# id: (name, plan, corners in plan pixels, note); plan 'REF' = read directly in the reference image
def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

OBJ = [
    ('B01', 'Großes Bad, Außenmauer', 'BAD', [(442, 226), (972, 250), (966, 1070), (442, 1048)], 'Nordkante ohne spätere Vormauer'),
    ('B01a', 'Großes Bad, Becken', 'BAD', box(605, 604, 720, 770), 'ohne Treppennischen; Falz berücksichtigt'),
    ('B01b', 'Brunnen in Raum 16', 'BAD', [(885, 658)], 'Mittelpunkt'),
    ('B02', 'Ziegelsockel westlich des Bades („Getreidespeicher“)', 'REF', [(1068, 2066), (1163, 2068), (1163, 2119), (1068, 2116)], 'sichtbare Reste'),
    ('B03', '„College“ (SD Block 1)', 'REF', [(1240, 1985), (1289, 1987), (1283, 2121), (1234, 2119)], ''),
    ('B04', 'Badehaus (SD Block 6)', 'REF', [(1194, 1949), (1240, 1953), (1236, 2015), (1190, 2011)], 'nur der auf Pl. VI gezeichnete Teil'),
    ('B05', 'Pfeilerhalle (L, Block 4)', 'L', [(693, 268), (910, 288), (900, 510), (693, 535)], 'Ostwand verloren'),
    ('B06', 'Stupa-Hügel, heutige Stupa', 'REF', [(1340, 2057)], 'Mitte; um 2300 v. Chr. nicht vorhanden'),
    ('B07', 'Großbau südlich des Bades (Block 3)', 'BAD', [(348, 1098), (1195, 1155), (1180, 1500), (340, 1335)], 'Teilweise freigelegt; Umriss grob'),
    ('B08', 'Südbauten Block 3', 'SDS', [(318, 648), (545, 662), (548, 985), (303, 950)], ''),
    ('B09', 'Südbauten Block 4', 'SDS', [(565, 662), (965, 722), (885, 990), (545, 978)], ''),
    ('B10', 'L-Areal, Sektion D, Block 1 und 2', 'L', [(440, 352), (638, 392), (640, 590), (420, 585)], ''),
    ('B11', 'L-Areal, Sektion A, Block 7', 'L', [(655, 815), (795, 830), (780, 1085), (640, 1080)], ''),
    ('B12', '„Palast“ (DK-G Block 1)', 'DKG', [(822, 563), (1170, 545), (1275, 570), (1270, 700), (1092, 775), (848, 765)], 'Kernbau, Umriss grob'),
    ('B13', 'DK-G Block 12', 'DKG', [(748, 320), (905, 310), (905, 455), (765, 460)], ''),
    ('B14', 'DK-G Block 11 („Khan“)', 'DKG', [(430, 235), (738, 255), (745, 402), (425, 392)], 'mit Hof'),
    ('B15', 'DK-G Block 10, Haus III', 'DKG', [(870, 470), (985, 467), (985, 543), (870, 547)], ''),
    ('B16', 'DK-G Block 18/19', 'REF', [(2027, 1500), (2090, 1505), (2085, 1664), (2023, 1655)], 'Spätzeit; Umriss grob'),
    ('B17', 'HR-A Haus I', 'HR', [(1510, 872), (1822, 915), (1800, 1140), (1512, 1140)], ''),
    ('B18', 'HR-A Haus VIII', 'HR', [(1562, 45), (1812, 45), (1816, 330), (1560, 337)], ''),
    ('B19', 'HR-B Haus V', 'HR', [(1100, 545), (1290, 555), (1255, 885), (1005, 840), (1015, 590)], ''),
    ('B19a', 'HR-B Haus V, Hof 70', 'HR', [(1015, 690), (1205, 705), (1195, 835), (1010, 828)], ''),
    ('B20', 'HR-B Haus XVIII (Block 4)', 'HR', [(515, 825), (788, 865), (690, 1228), (518, 1225)], ''),
    ('B21', 'HR-B Haus XXIII', 'HR', [(672, 632), (820, 660), (790, 845), (645, 815)], ''),
    ('B22', 'HR-B Haus XXX', 'HR', [(578, 265), (688, 285), (660, 525), (550, 500)], ''),
    ('B23', 'HR-B Reihenhäuser Ost (XXXII–XXXVIII)', 'HR', [(478, 228), (560, 240), (545, 600), (470, 590)], ''),
    ('B24', 'HR-B Reihenhäuser West (XLIII–XLVII)', 'HR', [(415, 282), (475, 290), (465, 582), (400, 575)], ''),
    ('B25', 'HR-B Haus LV (Fundort der Tänzerin)', 'HR', [(92, 648), (200, 660), (175, 750), (82, 725)], ''),
    ('B26', 'HR-B Häuser LXV und LXVI (Block 9)', 'HR', [(235, 1103), (380, 1108), (380, 1225), (230, 1220)], ''),
    ('B27', 'VS Haus XIII', 'VS', [(703, 500), (1083, 555), (1033, 835), (672, 770)], ''),
    ('B28', 'VS Häuser II bis V', 'VS', [(548, 1318), (968, 1378), (918, 1690), (490, 1665)], ''),
    ('B29', 'VS Haus I', 'VS', [(320, 1650), (915, 1700), (870, 1868), (320, 1840)], 'Südseite offen'),
    ('B30', 'VS Haus VIII', 'VS', [(885, 830), (1035, 850), (978, 1225), (845, 1215)], ''),
    ('B31', 'VS-B Haus III (Block 2)', 'VS', [(1096, 1229), (1298, 1258), (1280, 1378), (1082, 1355)], ''),
    ('B32', 'VS-B Häuser I und II (Block 1)', 'VS', [(1080, 1390), (1300, 1430), (1275, 1870), (1040, 1865)], ''),
    ('G01', 'Fuß des Zitadellenhügels heute', 'UEB', [(521, 776), (630, 727), (727, 739), (782, 824), (751, 945), (673, 1030), (727, 1127), (655, 1260), (424, 1260), (473, 1163), (442, 1067), (455, 945), (485, 836)], 'Höhenlinien 1927, grob ±15 m'),
    ('G02', 'Unterstadt: Rand der Hügel heute', 'UEB', [(1151, 418), (1406, 412), (1551, 436), (1588, 545), (1697, 715), (1782, 957), (1842, 1163), (1860, 1345), (1790, 1478), (1430, 1552), (1260, 1600), (945, 1648), (848, 1588), (885, 1442), (970, 1309), (957, 1188), (1042, 1091), (1127, 945), (1200, 897), (1139, 800), (1079, 679), (1079, 533)], 'Höhenlinien 1927, grob ±15 m'),
    ('S01', 'First Street, Achse', 'REF', [(1960, 2905), (1981, 2715), (2004, 2630), (2017, 2480), (2140, 1865), (2150, 1664)], 'zwischen VS und DK-G nicht ausgegraben'),
    ('S02', 'East Street, Achse', 'REF', [(1800, 2632), (2000, 2655), (2911, 2711)], 'Senke zwischen VS und HR, nicht ausgegraben'),
    ('S03', 'Central Street, Achse', 'REF', [(1978, 1655), (2149, 1667)], ''),
    ('S04', 'Low Lane, Achse', 'REF', [(2117, 1670), (2108, 1800)], ''),
    ('S05', 'HR Second Street, Achse', 'HR', [(885, 330), (810, 830), (795, 1040)], ''),
    ('S06', 'HR Third Street, Achse', 'HR', [(393, 280), (392, 1160)], ''),
    ('S07', 'Main Street der Zitadelle, Achse', 'REF', [(1242, 1880), (1230, 2125)], ''),
    ('S08', 'Divinity Street, Achse', 'REF', [(1292, 1990), (1285, 2125)], ''),
    ('P01', 'Möglicher Torbau Site 3', 'UEB', [(772, 685)], 'nur Lage'),
    ('P02', 'Moneer-Areal, Mitte', 'REF', [(2520, 2470)], 'im Luftbild'),
]


def main():
    fits, rows = {}, []
    with open(os.path.join(HERE, 'plan_einpassung.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['plan', 'quelle', 'scangroesse_px', 'a', 'b', 'c', 'd', 'px_je_m', 'drehung_grad', 'methode', 'restfehler_max_m'])
        for k, (q, size, P, S) in PLANS.items():
            p, r = similarity(P, S)
            fits[k] = p
            w.writerow([k, q, size, *[f'{v:.7g}' for v in p], round(1 / math.hypot(p[0], p[1]) / M_PX, 3),
                        round(math.degrees(math.atan2(p[1], p[0])), 2), f'{len(P)} Passpunkte', round(max(r), 1)])
        for k, (q, size, p) in FITTED.items():
            fits[k] = p
            m = 'Maßstabsbalken und Passpunkt' if k == 'BAD' else 'Mauerkanten mit Luftbild korreliert'
            w.writerow([k, q, size, *[f'{v:.7g}' for v in p], round(1 / math.hypot(p[0], p[1]) / M_PX, 3),
                        round(math.degrees(math.atan2(p[1], p[0])), 2), m, ''])
    with open(os.path.join(HERE, 'plan_umrisse.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['id', 'name_de', 'plan', 'ecke', 'lat', 'lon', 'x_m', 'y_m', 'bemerkung'])
        for i, name, plan, pts, note in OBJ:
            for n, (x, y) in enumerate(pts, 1):
                if plan == 'BAD' and y < FOLD_Y:
                    y -= FOLD_PX
                if plan != 'REF':
                    a, b, c, d = fits[plan]
                    x, y = a * x - b * y + c, b * x + a * y + d
                la, lo = latlon(x, y)
                X, Y = local(x, y)
                w.writerow([i, name, plan, n, f'{la:.6f}', f'{lo:.6f}', f'{X:.1f}', f'{Y:.1f}', note])


if __name__ == '__main__':
    main()
