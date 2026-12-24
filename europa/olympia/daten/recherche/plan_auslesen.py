#!/usr/bin/env python3
"""Misst den gemeinfreien Lageplan "Plan Olympia sanctuary-en.svg" aus und ergaenzt bauwerke_plan.csv zu lage_plan.csv.

Quelle Q02: Bibi Saint-Pol, Wikimedia Commons, gemeinfrei (nach Kaltsas, Olympia, Athen 2004, Abb. 14), PNG 1920 px breit.
Einpassung: Aehnlichkeitsabbildung (Drehung, Massstab, Verschiebung) auf OSM-Bauten (Q01), robuste Ausgleichung.
Aufruf: pip install numpy opencv-python-headless; python3 plan_auslesen.py plan.png   (nach osm_auslesen.py)
"""
import csv, math, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(sys.argv[1], cv2.IMREAD_UNCHANGED)
b, g, r, a = [im[..., i].astype(int) for i in range(4)]
FARBE = {"archaisch": (173, 127, 168), "klassisch": (252, 175, 62), "hellenistisch": (252, 233, 79), "roemisch": (138, 226, 52)}
karte = np.zeros(a.shape, np.uint8)
for i, (n, c) in enumerate(FARBE.items(), 1):
    karte[(a > 200) & (abs(r-c[0]) < 14) & (abs(g-c[1]) < 14) & (abs(b-c[2]) < 14)] = i
karte[920:, 1470:] = 0
# Punkt im Plan (px) -> (Name, OSM-ID oder leer); Fuellpunkt liegt im Bau, Suchfenster x0,y0,x1,y1
B = {
 "Zeustempel": (640, 655, 855, 770, "way/146770889"), "Heraion": (590, 372, 742, 434, "way/146770886"),
 "Philippeion": (496, 414, 552, 470, "way/146770946"), "Metroon": (872, 402, 950, 456, "way/146770885"),
 "Pelopion": (620, 470, 756, 575, "way/146770918"), "Palaestra": (215, 382, 434, 592, "way/146770913"),
 "Leonidaion": (276, 840, 598, 1150, "relation/10587717"), "Echohalle": (1088, 436, 1160, 734, "way/146770943"),
 "Suedostbau": (1100, 747, 1152, 862, "way/146770859"), "Suedhalle": (728, 985, 970, 1076, "way/146770899"),
 "Roemisches Tor": (985, 824, 1040, 846, "way/146770932"), "Kronios-Thermen": (462, 144, 532, 226, "way/146770929"),
 "Prytaneion": (494, 240, 612, 364, "way/146770927"), "Theokoleon": (328, 616, 494, 742, "way/146770811"),
 "Heroon": (278, 666, 328, 722, "way/146770799"), "Phidiaswerkstatt": (298, 724, 404, 770, "way/931929953"),
 "Langbau suedlich der Werkstatt": (324, 788, 496, 820, "way/146770909"), "Kladeos-Thermen mit griechischem Bad": (80, 618, 162, 732, ""),
 "Roemische Gaestehaeuser": (92, 714, 250, 834, "way/146770906"), "Suedthermen": (580, 900, 698, 1000, "way/146770808"),
 "Bouleuterion mit Vorhalle": (812, 842, 942, 988, "way/146770766"), "Oktogon (Bau oestlich)": (1246, 720, 1384, 850, "relation/14479244"),
 "Haus oestlich, hellenistisch und roemisch": (1166, 640, 1254, 744, ""), "Hellenistischer Bau": (1164, 748, 1292, 862, ""),
 "Nymphaeum": (745, 334, 838, 390, "way/146770897"), "Bau mit Sitzstufen am Suedtor": (1048, 848, 1098, 910, ""),
 "Tor am Gymnasion (Propylon)": (374, 332, 422, 364, "way/561483293"), "Gymnasion, Suedhalle": (152, 364, 378, 400, ""),
 "Gymnasion, Osthalle (Ausschnitt)": (326, 0, 416, 332, ""), "Stadiontunnel": (1140, 388, 1262, 434, "way/931954855"),
 "Festtor im Suedwesten": (550, 824, 574, 848, ""),
 "Schatzhaus I": (842, 334, 866, 376, "way/146770826"), "Schatzhaus II": (868, 340, 889, 378, "way/146770842"),
 "Schatzhaus III": (890, 340, 913, 382, "way/146770817"), "Schatzhaus IV": (916, 348, 938, 384, "way/146770830"),
 "Schatzhaus V": (939, 340, 970, 386, "way/146770850"), "Schatzhaus VI": (977, 356, 996, 388, "way/146770818"),
 "Schatzhaus VII": (1001, 350, 1024, 386, "way/146770841"), "Bau VIII (Altar)": (1030, 364, 1050, 384, "way/146770838"),
 "Schatzhaus IX": (1052, 344, 1072, 384, "way/146770854"), "Schatzhaus X": (1073, 338, 1102, 384, "way/146770829"),
 "Schatzhaus XI": (1106, 338, 1128, 382, "way/146770848"), "Schatzhaus XII": (1138, 342, 1190, 402, "way/562044031"),
}
# aus mehreren getrennten Teilen gezeichnete Bauten
MEHRTEILIG = ("Palaestra", "Prytaneion", "Kladeos-Thermen mit griechischem Bad", "Roemische Gaestehaeuser", "Suedthermen",
              "Bouleuterion mit Vorhalle", "Roemisches Tor", "Heroon", "Nymphaeum", "Kronios-Thermen", "Tor am Gymnasion (Propylon)",
              "Schatzhaus XII", "Suedostbau")
osm = {z["osm_id"]: z for z in csv.DictReader(open(os.path.join(HERE, "bauwerke_plan.csv"), encoding="utf-8"))}
M = {}
for n, (x0, y0, x1, y1, oid) in B.items():
    t = (karte[y0:y1, x0:x1] > 0).astype(np.uint8)
    t = cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    nl, lab, st, _ = cv2.connectedComponentsWithStats(t)
    if n in MEHRTEILIG:
        t = np.isin(lab, [i for i in range(1, nl) if st[i, 4] > 25]).astype(np.uint8)
    else:  # nur das groesste Stueck, damit Nachbarbauten im Suchfenster nicht mitzaehlen
        t = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    ys, xs = np.nonzero(t)
    p = np.stack([xs + x0 + .5, ys + y0 + .5], 1).astype(np.float32)
    (cx, cy), (w, h), w0 = cv2.minAreaRect(p)
    e = cv2.boxPoints(((cx, cy), (w, h), w0))
    M[n] = (cx, cy, e, np.bincount(karte[y0:y1, x0:x1].ravel(), minlength=5)[1:])
paar = [(M[n][0], -M[n][1], float(osm[v[4]]["x_m"]), float(osm[v[4]]["y_m"])) for n, v in B.items() if v[4]
        and n not in ("Pelopion", "Prytaneion", "Bouleuterion mit Vorhalle", "Nymphaeum", "Oktogon (Bau oestlich)")]
P = np.array(paar); z = P[:, 0] + 1j*P[:, 1]; w = P[:, 2] + 1j*P[:, 3]; g_ = np.ones(len(z))
for _ in range(60):
    zm, wm = (g_*z).sum()/g_.sum(), (g_*w).sum()/g_.sum()
    s = (g_*np.conj(z-zm)*(w-wm)).sum()/(g_*abs(z-zm)**2).sum(); t0 = wm-s*zm
    res = abs(s*z+t0-w); g_ = 1/np.maximum(res, .5)
print("Massstab m/px %.4f, Drehung %.2f Grad, Restabstand Median %.1f m, 80%% unter %.1f m" % (
    abs(s), math.degrees(np.angle(s)), np.median(res), np.quantile(res, .8)))
import pyproj
T = pyproj.Transformer.from_crs(4326, pyproj.CRS.from_proj4("+proj=aeqd +lat_0=37.6383 +lon_0=21.6300 +ellps=WGS84"), always_xy=True)
aus = []
for n, (cx, cy, e, f) in M.items():
    c = s*(cx-1j*cy)+t0
    q = [s*(p[0]-1j*p[1])+t0 for p in e]
    k = sorted([(abs(q[1]-q[0]), q[1]-q[0]), (abs(q[2]-q[1]), q[2]-q[1])], key=lambda v: -v[0])
    az = math.degrees(math.atan2(k[0][1].real, k[0][1].imag)) % 180
    lon, lat = T.transform(c.real, c.imag, direction="INVERSE")
    o = B[n][4]; d = abs(c-complex(float(osm[o]["x_m"]), float(osm[o]["y_m"]))) if o else ""
    aus.append([n, round(lat, 6), round(lon, 6), round(c.real, 1), round(c.imag, 1), round(k[0][0], 1), round(k[1][0], 1), round(az, 1),
                list(FARBE)[int(np.argmax(f))], o, round(d, 1) if o else ""])
with open(os.path.join(HERE, "lage_plan.csv"), "w", newline="", encoding="utf-8") as fh:
    wr = csv.writer(fh); wr.writerow("name,lat,lon,x_m,y_m,laenge_m,breite_m,achse_azimut_grad,epoche_im_plan,osm_id,abstand_zu_osm_m".split(",")); wr.writerows(aus)
for z_ in aus: print(*z_)
def px(x, y):
    c = s*(x-1j*y)+t0; return round(c.real, 1), round(c.imag, 1)
for n, L in {"Laufbahn Stadion (Mauerecken)": [(1262, 388), (1870, 167), (1906, 260), (1293, 477)], "Startschwelle West": [(1297, 384), (1325, 459)],
          "Startschwelle Ost": [(1839, 188), (1867, 266)], "Kampfrichtertribuene": [(1507, 424)], "Demeteraltar": [(1466, 282)], "Gymnasion Osthalle, Suedende": [(383, 329), (412, 326)],
          "Kladeos, Ostufer heute im Plan": [(136, 0), (158, 100), (175, 200), (168, 330), (150, 450), (112, 605), (78, 680), (0, 780)],
          "Pelopion Ecken": [(640, 490), (721, 477), (751, 527), (728, 570), (640, 525)], "Pelopion Propylon": [(645, 550)]}.items():
    print(n, [tuple(float(v) for v in px(*p)) for p in L])
