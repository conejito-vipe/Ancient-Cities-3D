#!/usr/bin/env python3
"""Rechnet am Lageplan Q02 abgelesene Bildpunkte in Projektmeter um und schreibt lage_plan.csv.

Quelle Q02: Tomisti, Plan Delphi full.svg (CC BY-SA 4.0), abgelesen in der 1920 Pixel breiten Fassung.
Quelle Q03: Bommelaer/Laroche (EFA), Sanct Apollon plan restitué.JPG (CC BY-SA 3.0 / GFDL), abgelesen in der 1280 Pixel breiten Fassung,
            schreibt lage_restitution.csv; die Nummern sind die im Plan gedruckten.
Passpunkte: gleichnamige Bauten in bauwerke_plan.csv (Q01, OpenStreetMap, ODbL 1.0).
Jeder Bezirk wird fuer sich eingepasst (Drehung, Massstab, Verschiebung), weil der Plan nicht ueberall gleich massstaeblich ist.
Koordinaten: Meter um 38.4823 N, 22.5013 E, x = Ost, y = Nord. Aufruf: pip install numpy pyproj; python3 plan_umrechnen.py
"""
import csv, math, os
import numpy as np, pyproj
H = os.path.dirname(os.path.abspath(__file__))
T = pyproj.Transformer.from_crs(4326, pyproj.CRS.from_proj4("+proj=aeqd +lat_0=38.4823 +lon_0=22.5013 +ellps=WGS84"), always_xy=True)
osm = {r["osm_id"]: (float(r["x_m"]), float(r["y_m"])) for r in csv.DictReader(open(os.path.join(H, "bauwerke_plan.csv"), encoding="utf-8"))}
# Bezirk: (Faktor, Versatz x, Versatz y) der Ausschnitte, aus denen abgelesen wurde
AUS = {"Apollon": (3, 500, 90), "Gymnasion": (4, 1330, 280), "Pronaia": (4, 1397.5, 650)}
PASS = {
 "Apollon": [("way/145690079", (695, 651)), ("way/145690075", (635, 185)), ("way/145690086", (988, 274)), ("way/145690064", (762, 938)),
             ("way/145690070", (868, 1057)), ("way/145690082", (948, 1037)), ("way/145690066", (735, 1135)), ("way/145690076", (885, 486)), ("way/145690068", (1028, 680))],
 "Pronaia": [("way/145690071", (1271, 237)), ("way/145690140", (1152, 178)), ("way/145690141", (1541, 270)), ("way/145690152", (1420, 265)), ("way/145690133", (1370, 260))],
}
FORM = [  # Bezirk, Name, Ecken im Ausschnitt
 ("Apollon", "Westhalle (Aitolerhalle)", [(55, 998), (412, 812), (455, 862), (105, 1055)]),
 ("Apollon", "Stoa Attalos I", [(892, 270), (1062, 215), (1085, 278), (915, 332)]),
 ("Apollon", "Lesche der Knidier", [(580, 195), (660, 133), (690, 175), (610, 235)]),
 ("Apollon", "Apollontempel (Unterbau)", [(530, 715), (775, 495), (857, 587), (620, 808)]),
 ("Apollon", "Nische des Krateros (Alexanderjagd)", [(455, 660), (522, 612), (545, 655), (480, 705)]),
 ("Apollon", "Theater, Buehnengebaeude", [(415, 622), (560, 530), (572, 555), (440, 650)]),
 ("Apollon", "Roemische Agora, Nordhalle", [(1265, 803), (1420, 725), (1433, 752), (1280, 830)]),
 ("Apollon", "Halle beim Eingang (Lysander-Denkmal oder Stoa)", [(1125, 912), (1220, 850), (1242, 885), (1145, 945)]),
 ("Apollon", "Halbrund der Argiver, Nordseite", [(1060, 925), (1135, 925), (1135, 970), (1060, 970)]),
 ("Apollon", "Halbrund der Argiver, Suedseite", [(1075, 975), (1145, 975), (1145, 1025), (1075, 1025)]),
 ("Gymnasion", "Xystos", [(75, 102), (115, 72), (790, 1062), (748, 1092)]),
 ("Gymnasion", "Palaestra, Hof (Peristyl)", [(372, 1005), (445, 955), (498, 1020), (425, 1077)]),
 ("Gymnasion", "Palaestra, Nordsaele", [(280, 960), (410, 868), (450, 915), (322, 1005)]),
 ("Gymnasion", "Rundbecken", [(267, 777), (343, 777), (343, 853), (267, 853)]),
 ("Gymnasion", "Roemische Thermen", [(172, 602), (250, 560), (315, 685), (230, 742)]),
 ("Pronaia", "Tholos", [(1222, 188), (1320, 188), (1320, 286), (1222, 286)]),
 ("Pronaia", "Kalksteintempel", [(1133, 103), (1198, 117), (1180, 255), (1100, 238)]),
 ("Pronaia", "Tuffsteintempel", [(1490, 185), (1578, 180), (1591, 358), (1505, 364)]),
 ("Pronaia", "Zweiraumbau (sogenanntes Priesterhaus)", [(1040, 125), (1125, 145), (1108, 212), (1028, 192)]),
 ("Pronaia", "Heroon klein", [(1630, 167), (1655, 170), (1652, 203), (1627, 200)]),
 ("Pronaia", "Heroon gross", [(1664, 167), (1700, 172), (1693, 223), (1657, 217)]),
]
LINIE = [("Pronaia", "Umfassungsmauer Pronaia", [(965, 80), (940, 180), (930, 218), (995, 290), (1410, 412), (1535, 435), (1665, 430), (1862, 396), (1885, 275)]),
         ("Pronaia", "Nordmauer Pronaia West", [(1125, 73), (1290, 108), (1290, 128), (1450, 168)]),
         ("Pronaia", "Nordmauer Pronaia Ost", [(1640, 107), (1890, 252)]),
         ("Apollon", "Peribolos", [(402, 322), (790, 38), (932, 255), (1003, 367), (1085, 510), (1165, 625), (1285, 858), (1325, 935), (1268, 975), (1045, 1055), (888, 1078), (780, 1122), (687, 1177), (545, 975), (480, 878), (345, 682)]),
         ("Apollon", "Polygonmauer (Suedkante der Tempelterrasse)", [(627, 880), (975, 622)])]

def px(b, p):
    f, ox, oy = AUS[b]; return np.array([ox + p[0] / f, -(oy + p[1] / f)])
def fit(b):
    A = []; B = []
    for i, p in PASS[b]:
        u, v = px(b, p); A += [[u, -v, 1, 0], [v, u, 0, 1]]; B += list(osm[i])
    s = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)[0]
    f = lambda q: np.array([s[0]*q[0]-s[1]*q[1]+s[2], s[1]*q[0]+s[0]*q[1]+s[3]])
    d = [float(np.hypot(*(f(px(b, p)) - osm[i]))) for i, p in PASS[b]]
    return s, f, d
F = {}
for b in ("Apollon", "Pronaia"):
    s, f, d = fit(b); F[b] = f
    print(b, "m/px %.3f, Drehung %.1f Grad, Restabstand Mittel %.1f, max %.1f m" % (math.hypot(s[0], s[1]), math.degrees(math.atan2(s[1], s[0])), np.mean(d), max(d)))
# Gymnasion: Massstab und Drehung aus der Laenge des Xystos (185,98 m, Q08) und dem Umriss des Beckens in Q01
a, b_ = np.array(px("Gymnasion", (95, 87))), np.array(px("Gymnasion", (769, 1077)))
k = 185.98 / float(np.hypot(*(b_ - a)))
WINKEL = math.radians(1.6)  # aus der Richtung der Stuetzmauer way/565373485 (siehe stadtplan_gelaende.md), Unsicherheit rund 2 Grad
c, s_ = k * math.cos(WINKEL), k * math.sin(WINKEL)
p0 = px("Gymnasion", (305, 815)); q0 = osm_becken = np.array([382.7, -101.3])  # Rundbecken, way/565373483
F["Gymnasion"] = lambda q: np.array([c*(q[0]-p0[0]) - s_*(q[1]-p0[1]) + q0[0], s_*(q[0]-p0[0]) + c*(q[1]-p0[1]) + q0[1]])
print("Gymnasion m/px %.3f; Beckendurchmesser im Plan %.1f m (belegt 9,70 innen)" % (k, 76/4*k))
with open(os.path.join(H, "lage_plan.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow("bezirk,name,lat,lon,x_m,y_m,laenge_m,breite_m,achse_azimut_grad,ecken_xy_m,quelle,konfidenz".split(","))
    for b, n, e in FORM:
        P = [F[b](px(b, p)) for p in e]; m = sum(P) / len(P)
        d1, d2 = (P[1]-P[0] + P[2]-P[3]) / 2, (P[2]-P[1] + P[3]-P[0]) / 2
        l, br = (d1, d2) if np.hypot(*d1) >= np.hypot(*d2) else (d2, d1)
        lo, la = T.transform(m[0], m[1], direction="INVERSE")
        w.writerow([b, n, round(la, 6), round(lo, 6), round(m[0], 1), round(m[1], 1), round(float(np.hypot(*l)), 1), round(float(np.hypot(*br)), 1),
                    round(math.degrees(math.atan2(l[0], l[1])) % 180, 1), " ".join(f"{x:.1f}/{y:.1f}" for x, y in P), "Q02 an Q01 eingepasst", "C"])
    for b, n, e in LINIE:
        P = [F[b](px(b, p)) for p in e]; m = sum(P) / len(P); lo, la = T.transform(m[0], m[1], direction="INVERSE")
        L = sum(float(np.hypot(*(P[i+1]-P[i]))) for i in range(len(P)-1))
        w.writerow([b, n + " (Linie)", round(la, 6), round(lo, 6), round(m[0], 1), round(m[1], 1), round(L, 1), "", "", " ".join(f"{x:.1f}/{y:.1f}" for x, y in P), "Q02 an Q01 eingepasst", "C"])

# --- Restituierter Plan des Apollonheiligtums (Q03) ---
P3 = [("way/145690079", (712, 459)), ("way/145690075", (928, 55)), ("way/145690086", (1147, 318)), ("way/145690064", (605, 718)), ("way/145690070", (625, 875)),
      ("way/145690082", (697, 898)), ("way/145690066", (481, 857)), ("way/145690068", (964, 666)), ("way/145690076", (950, 432)), ("way/145690061", (529, 802))]
A = []; B = []
for i, p in P3:
    u, v = p[0], -p[1]; A += [[u, -v, 1, 0], [v, u, 0, 1]]; B += list(osm[i])
s = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)[0]
f3 = lambda p: np.array([s[0]*p[0] + s[1]*p[1] + s[2], s[1]*p[0] - s[0]*p[1] + s[3]])
d = [float(np.hypot(*(f3(p) - osm[i]))) for i, p in P3]
print("Q03: m/px %.4f (Massstabsleiste 0,1916), Drehung %.1f Grad, Restabstand Mittel %.1f, max %.1f m" % (math.hypot(s[0], s[1]), math.degrees(math.atan2(s[1], s[0])), np.mean(d), max(d)))
for (i, p), z in zip(P3, d): print("   ", i, round(z, 1))
OBJ = {  # Nummer im Plan: vier Ecken (Bildpunkte) 
 "115": [(878, 28), (972, 24), (977, 76), (884, 84)], "655": [(18, 360), (405, 404), (401, 482), (12, 434)], "388 (Stoa)": [(1072, 276), (1237, 315), (1226, 362), (1060, 326)],
 "350": [(516, 330), (603, 324), (607, 372), (518, 378)], "680": [(428, 384), (468, 383), (471, 418), (431, 420)], "671": [(492, 502), (533, 500), (535, 532), (494, 535)], "672": [(496, 535), (535, 533), (536, 565), (498, 566)],
 "670": [(690, 222), (717, 220), (722, 264), (695, 268)], "669": [(722, 220), (749, 218), (754, 260), (728, 264)], "618": [(875, 253), (918, 249), (921, 308), (879, 312)], "391": [(921, 252), (985, 246), (989, 281), (925, 288)],
 "585": [(993, 260), (1056, 260), (1056, 300), (993, 300)], "668": [(1020, 332), (1047, 331), (1048, 369), (1021, 370)], "418": [(1040, 428), (1064, 428), (1064, 454), (1040, 454)], "505": [(1068, 371), (1092, 371), (1092, 397), (1068, 397)], "499": [(1050, 374), (1066, 374), (1066, 391), (1050, 391)],
 "424": [(890, 469), (902, 467), (905, 485), (893, 487)], "674": [(906, 527), (957, 527), (957, 560), (906, 560)], "82": [(800, 598), (943, 582), (948, 598), (804, 615)],
 "666": [(997, 566), (1026, 566), (1026, 607), (997, 607)], "667": [(1036, 550), (1070, 550), (1070, 603), (1036, 603)], "132": [(1045, 658), (1094, 661), (1092, 695), (1043, 692)], "665": [(1030, 724), (1061, 724), (1059, 768), (1028, 766)],
 "663": [(515, 665), (546, 662), (547, 685), (517, 688)], "662": [(515, 702), (546, 699), (548, 723), (517, 726)], "661": [(516, 726), (556, 722), (559, 752), (519, 756)], "86": [(583, 695), (633, 704), (627, 740), (577, 731)], "676": [(643, 658), (695, 697), (674, 722), (624, 683)],
 "675": [(692, 745), (727, 738), (733, 766), (698, 773)], "660": [(507, 791), (548, 787), (552, 814), (511, 818)], "659": [(622, 798), (664, 808), (658, 836), (616, 827)], "664": [(727, 797), (766, 802), (760, 845), (721, 838)], "461": [(449, 838), (516, 843), (513, 880), (446, 874)],
 "117": [(604, 854), (650, 864), (644, 896), (600, 884)], "436": [(680, 876), (722, 890), (711, 921), (673, 907)], "456": [(735, 907), (797, 935), (791, 945), (729, 918)], "69 (Halbrund)": [(823, 890), (893, 890), (893, 928), (823, 928)], "70 (Halbrund)": [(817, 944), (881, 944), (881, 985), (817, 985)],
 "654": [(905, 899), (1017, 899), (1017, 936), (905, 936)], "322": [(950, 993), (1043, 1003), (1041, 1013), (948, 1005)], "122": [(1028, 926), (1059, 927), (1058, 940), (1027, 938)], "Buehnengebaeude": [(509, 276), (611, 266), (615, 308), (514, 319)],
 "124": [(944, 625), (995, 634), (985, 707), (934, 694)], "455 (Altarplattform)": [(938, 412), (965, 412), (965, 452), (938, 452)],
}
naht = {k: v for k, v in ((r["osm_id"], (r["name_osm_en_el"] or r["name"], float(r["x_m"]), float(r["y_m"]))) for r in csv.DictReader(open(os.path.join(H, "bauwerke_plan.csv"), encoding="utf-8"))) if v[0] and v[0] != "Τείχος"}
with open(os.path.join(H, "lage_restitution.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow("nummer_im_plan,lat,lon,x_m,y_m,laenge_m,breite_m,achse_azimut_grad,ecken_xy_m,naechster_name_osm,abstand_osm_m,quelle,konfidenz".split(","))
    for n, e in OBJ.items():
        P = [f3(p) for p in e]; m = sum(P) / 4
        d1, d2 = (P[1]-P[0] + P[2]-P[3]) / 2, (P[2]-P[1] + P[3]-P[0]) / 2
        l, br = (d1, d2) if np.hypot(*d1) >= np.hypot(*d2) else (d2, d1)
        lo, la = T.transform(m[0], m[1], direction="INVERSE")
        q = min(naht.values(), key=lambda t: math.dist(t[1:], m))
        w.writerow([n, round(la, 6), round(lo, 6), round(m[0], 1), round(m[1], 1), round(float(np.hypot(*l)), 1), round(float(np.hypot(*br)), 1), round(math.degrees(math.atan2(l[0], l[1])) % 180, 1),
                    " ".join(f"{x:.1f}/{y:.1f}" for x, y in P), q[0], round(math.dist(q[1:], m), 1), "Q03 an Q01 eingepasst", "B"])
