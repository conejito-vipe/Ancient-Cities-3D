"""Streets: grid axes from the insulae, widths Q01/Q03 (carriageway about 5 m, kerbs 0.40 m), roads outside from DZ-194 (+-3 m)."""
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from gelaende import P, CF, cf, gz, g1
from kit import polys
from teile import BLAU
SAND = "#c2a67c"
ROADS = {"Weststrasse": ([(266, 484.5), (240, 487.5), (205, 497.5), (150, 526), (100, 552), (48, 583), (5, 621), (-21.7, 650), (-50, 685), (-95, 742), (-150, 812), (-300, 1010)], 5.6, 1), "Kapitolstrasse": ([(243.5, 478), (243.2, 430), (243.6, 380), (244.5, 345), (247.5, 318), (262, 281.5)], 4.2, 0),
         "Thermenstrasse": ([(262, 281.5), (300, 282), (345, 283), (405, 284.6), (422, 300), (430, 322)], 4.0, 0), "Heiligtumsstrasse": ([(332, 282.3), (326, 268), (316, 243), (305, 215), (297, 190), (290, 150), (285, 90), (280, 20), (272.4, -8.5)], 6.0, 0), "Kapitolplatz": ([(262, 281.5), (275, 240), (292, 203), (300, 200)], 3.4, 0),
         "Cardo_Nord_aussen": ([(402.7, 663), (401.6, 700), (397, 760), (392, 830), (394, 960), (350, 1100), (330, 1190)], 5.2, 1), "Oststrasse": ([(577, 492.3), (590, 492), (640, 482), (700, 470), (742, 458), (800, 440), (1000, 380), (1300, 300)], 5.0, 1), "Nordgasse": ([(258, 662), (244, 681), (205, 683), (170, 689), (110, 700)], 3.6, 0), "Marktweg": ([(151, 527), (163, 490), (155, 455), (153, 425), (134, 405), (132, 370)], 3.2, 0), "Kapitolweg": ([(243.5, 366), (200, 364.5), (133, 361), (110, 330), (100, 300), (40, 300), (0, 291)], 3.2, 0)}
def bauen(K, blocks):
    a0, a1, b0, b1 = *R4((255.5, 664.5), (577.7, 322)),; core = CF.rect(a0 + 6, a1 - 5, b0 + 5, b1 - 3); bl = unary_union(blocks).buffer(0)
    big = unary_union([CF.rect(*R4(*q)) for q in (((357, 484), (459.3, 417.2)), ((450.3, 409.6), (466, 378.4)), ((519.5, 531.4), (569, 500)), ((466.4, 489.2), (497, 440)), ((424.4, 487.5), (437, 481)), ((387, 409.4), (449, 348.6)))])
    axes = []; ins = {}
    from haeuser import INS, ecke
    E = {k: ecke(r) for k, r in INS.items() if r["sw_x"]}; med = lambda v: float(np.median(v)); X = []; Y = []
    for i in range(1, 11): u = [(E[j, i][1] + E[j, i + 1][0]) / 2 for j in range(1, 13) if (j, i) in E and (j, i + 1) in E]; X.append(med(u))
    for j in range(1, 12): u = [(E[j, i][3] + E[j + 1, i][2]) / 2 for i in range(1, 12) if (j, i) in E and (j + 1, i) in E]; Y.append(med(u))
    main, side = [], []
    for k, x in enumerate(X):
        if k == 4: main.append(CF.rect(x - 2.6, x + 2.6, b0 + 2, Y[5]))
        elif k == 1: side.append(CF.rect(x - 2.5, x + 2.5, b0 + 6, Y[5])); main.append(CF.rect(x - 2.5, x + 2.5, Y[5], b1 + 38))
        else: side.append(CF.rect(x - 2.5, x + 2.5, b0 + 6, b1 - 4))
    for k, y in enumerate(Y): (main if k == 5 else side).append(CF.rect(a0 + 6 if k != 5 else a0 + 4, a1 - 5 if k != 5 else a1, y - 2.5, y + 2.5))
    ring = CF.rect(a0 + 10 + 13, a1 - 4, b0 + 5.5, b1 - 2).difference(CF.rect(X[0] - 24, X[9] + 25, Y[0] - 24.5, Y[10] + 24.5))
    outr = {n: LineString([P(*q) for q in l]).buffer(w / 2, join_style="mitre", cap_style="flat") for n, (l, w, m) in ROADS.items()}
    main += [outr[n] for n, r in ROADS.items() if r[2]]; side += [outr[n] for n, r in ROADS.items() if not r[2]] + [ring, CF.rect(*R4((356, 416.4), (468, 410.2)))]
    KAP = Polygon([P(*q) for q in ((133.2, 337.1), (216, 361), (233.7, 300.5), (152.5, 273.5))]).buffer(8.5); M_ = Polygon([P(*q) for q in ((197, 492), (214, 489), (214, 467), (238.6, 467), (238, 414), (212, 414), (196, 463))])
    ex = unary_union([bl, big, KAP, M_, CF.rect(*R4((286, 776), (365.5, 709.5)))]).buffer(.02)
    main = unary_union(main).difference(ex).buffer(0); side = unary_union(side).difference(ex).difference(main).buffer(0)
    k = lambda g: unary_union([p for p in polys(g) if p.area > 3])
    main, side = k(main), k(side)
    for p in polys(main): K.drape("Strasse_Haupt", "pflaster", p.simplify(.05), gz(.05), BLAU, 6)
    for p in polys(side): K.drape("Strasse_Neben", "sandpflaster", p.simplify(.05), gz(.05), SAND, 6)
    allr = main.union(side)                          # walkways and yards between street and houses
    walk = core.union(allr.buffer(2.2)).difference(allr).difference(ex).intersection(core.union(bl.buffer(2.5))); walk = k(walk.buffer(-.1).buffer(.1))
    for p in polys(walk): K.drape("Gehweg", "erde", p.simplify(.08), gz(.16), "#bda883", 6)
    ed = allr.buffer(.02)
    for p in polys(walk):
        for r in [p.exterior] + list(p.interiors):
            q = r.intersection(ed.buffer(.12))
            for l in getattr(q, "geoms", [q]):
                if l.geom_type == "LineString" and l.length > 1.2:
                    for i in range(max(1, int(l.length // 6))):
                        s = __import__("shapely").ops.substring(l, i * l.length / max(1, int(l.length // 6)), (i + 1) * l.length / max(1, int(l.length // 6))); K.prism("Bordstein", "kalk", s.buffer(.2, cap_style="flat", join_style="mitre"), gz(-.2), gz(.2), "#b9b4a8")
    return dict(all=allr, main=main, side=side, walk=walk, ex=ex, core=core, X=X, Y=Y), None
def R4(p, q): (a0, b0), (a1, b1) = cf(*p), cf(*q); return min(a0, a1), max(a0, a1), min(b0, b1), max(b0, b1)
