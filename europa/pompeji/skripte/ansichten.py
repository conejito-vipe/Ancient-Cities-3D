#!/usr/bin/env python3
"""Writes viewer/views.json and the groups/texts in viewer/config.json (camera points in local coordinates, heights above ground)."""
import json, math, os
import grundriss as G, bauten as B
from kit import Frame
B.ebenen(); V = {}
def cam(k, de, en, F, p, t):
    """p, t = (a, b, height above ground) in the frame F"""
    q = lambda c: [round(v, 1) for v in (*F.xy(c[0], c[1]), G.g1(*F.xy(c[0], c[1])) + c[2])]
    P_, T_ = q(p), q(t); T_[2] = round(min(T_[2], P_[2] - .025 * math.dist(P_, T_)), 1)   # orbit camera cannot look upwards
    V[k] = dict(p=P_, t=T_, de=de, en=en)
W = Frame(0, 0, 0); X = lambda x, y: (y, x)          # world frame: a = north, b = east
def w(k, de, en, p, t): cam(k, de, en, W, (p[1], p[0], p[2]), (t[1], t[0], t[2]))
w("Gesamt", "Gesamte Stadt", "Whole city", (-330, -640, 420), (170, 90, 0)); w("Norden", "Von Norden, Nordmauer", "From the north, northern wall", (-420, 520, 90), (-120, 200, 0)); w("Osten", "Von Osten, Amphitheater", "From the east, amphitheatre", (980, 60, 120), (680, 110, 0)); w("Strassen", "Regio VI und Forum", "Regio VI and forum", (-330, 330, 110), (-130, 60, 0))
F = G.fr("F01"); cam("Forum", "Forum mit Jupitertempel", "Forum with the Temple of Jupiter", F, (66, 14, 9), (-45, 2, 5)); cam("ForumAugenhoehe", "Forum auf Augenhöhe", "Forum at eye level", F, (52, 8, 1.7), (-45, 4, 6)); cam("ForumSued", "Forum nach Süden", "Forum, looking south", F, (-28, 12, 12), (70, -2, 2)); cam("ForumHalle", "Säulenhalle am Forum", "Forum colonnade", F, (68, 22.6, 2.2), (0, 22.4, 2.4)); cam("ForumLuft", "Forum von oben", "Forum from above", F, (150, 60, 75), (-10, 0, 0))
F = G.fr("F03"); cam("Apollo", "Apollotempel", "Temple of Apollo", F, (21.6, -10.5, 2.6), (-6, 2.5, 2))
F = G.fr("F04"); cam("Basilika", "Basilika innen", "Basilica, interior", F, (26, 0, 2.6), (-30, 0, 4.5)); cam("Tribunal", "Basilika, Tribunal", "Basilica, tribunal", F, (-14.5, 4.2, 3), (-31, 0, 4.5))
F = G.fr("F06", 254); cam("Macellum", "Macellum", "Macellum", F, (46, 26, 26), (-2, 0, 1)); F = G.fr("F05"); cam("Eumachia", "Gebäude der Eumachia", "Building of Eumachia", F, (-52, 34, 30), (0, 0, 1)); F = G.fr("F18"); cam("Venus", "Venustempel (Hof im Bau)", "Temple of Venus (court under construction)", F, (38, 20, 14), (-6, 0, 3))
F = G.fr("T01"); cam("Theater", "Großes Theater", "Large Theatre", F, (-24, 5, 7), (14, -1, -5)); cam("Theaterviertel", "Theaterviertel", "Theatre district", F, (90, 50, 60), (0, -5, 0)); cam("Buehne", "Großes Theater, von der Bühne", "Large Theatre from the stage", F, (12, 4, 3.2), (-20, -1, 4)); F = G.fr("T02"); cam("Odeon", "Kleines Theater innen", "Small Theatre, interior", F, (-11, 5, 6.5), (11, -1, 2))
F = Frame(234.9, -182.5, 145); cam("Quadriportikus", "Quadriportikus", "Quadriporticus", F, (25.5, 19.5, 2), (-20, -8, 2)); F = G.fr("T05"); cam("DorischerTempel", "Dorischer Tempel (unsicher)", "Doric temple (uncertain)", F, (31, -13, 9.5), (0, 0, 5)); F = G.fr("T07"); cam("Isis", "Isistempel", "Temple of Isis", F, (11.9, -6.6, 2.4), (0, -4, 2))
F = G.fr("A01"); cam("Amphitheater", "Amphitheater", "Amphitheatre", F, (-30, 95, 38), (0, 5, 0)); cam("Arena", "Amphitheater, Arena", "Amphitheatre, arena", F, (-30, 0, 2), (25, -4, 6)); F = G.fr("A02"); cam("Palaestra", "Große Palästra", "Large Palaestra", F, (-95, 60, 40), (-5, 0, 0))
F = Frame(-418, 203, 291); cam("PortaErcolano", "Porta Ercolano", "Porta Ercolano", F, (38, -1.5, 3), (0, 0, 2.5)); F = Frame(float(G.B["M01"]["x_m"]), float(G.B["M01"]["y_m"]), 251); cam("PortaMarina", "Porta Marina und Vorstadtthermen", "Porta Marina and Suburban Baths", F, (75, 12, 22), (5, 4, 3)); F = Frame(-156, 366, 329); cam("PortaVesuvio", "Porta Vesuvio und Castellum", "Porta Vesuvio and castellum", F, (-40, -12, 9), (0, 0, 3)); F = G.fr("MTXI"); cam("Turm", "Stadtmauer mit Türmen XI und XII", "City wall with towers XI and XII", W, (355, -290, 7), (285, -300, 7))
F = Frame(float(G.B["M07"]["x_m"]), float(G.B["M07"]["y_m"]), 146); cam("Graeber", "Gräberstraße vor der Porta Nocera", "Street of tombs outside Porta Nocera", F, (28, 44, 9), (40, -20, 1))
from shapely.geometry import Point
from shapely.ops import unary_union
u = unary_union([b["g"] for b in G.BLOCKS]); A_ = Frame(339, 100, 62)
def mid(a):                                          # middle of the street gap across Via dell'Abbondanza
    f = [t / 4 for t in range(-90, 91) if not u.contains(Point(A_.xy(a, t / 4)))]; runs = [[f[0]]]
    for x, y in zip(f, f[1:]): runs[-1].append(y) if y - x < .3 else runs.append([y])
    r = max((r for r in runs if 4 < r[-1] - r[0] < 13), key=lambda r: r[-1] - r[0]); return (r[0] + r[-1]) / 2
print("Abbondanza", mid(-20), mid(60)); cam("Abbondanza", "Via dell'Abbondanza", "Via dell'Abbondanza", A_, (-20, mid(-20), 2.1), (60, mid(60), 1.5)); F = G.fr("B01"); cam("Thermen", "Stabianer Thermen", "Stabian Baths", F, (-42, 22, 24), (4, -2, 0)); F = G.fr("H28"); 
F = G.fr("H01"); cam("Faun", "Haus des Fauns", "House of the Faun", F, (75, 34, 40), (0, 0, 0)); cam("FaunAtrium", "Haus des Fauns, Atrium", "House of the Faun, atrium", F, (39.6, 7.1, 1.9), (24, 7.1, 1.7)); cam("FaunPeristyl", "Haus des Fauns, Peristyl", "House of the Faun, peristyle", F, (-8.2, 14.6, 1.9), (-38, -8, 1.4))
F = G.fr("H03"); cam("Menander", "Haus des Menander", "House of the Menander", F, (62, 20, 34), (0, 0, 0)); F = G.fr("II5") if "II5" in G.B else None
w("Weinberg", "Weinberg am Amphitheater (II.5)", "Vineyard near the amphitheatre (II.5)", (640, 300, 16), (705, 245, 0)); F = G.fr("V01"); cam("Mysterien", "Mysterienvilla", "Villa of the Mysteries", F, (-70, 45, 38), (0, 0, 0))
GR = [["Übersicht", "Overview", ["Gesamt", "Strassen", "Norden", "Osten"]], ["Forum", "Forum", ["Forum", "ForumAugenhoehe", "ForumSued", "ForumHalle", "ForumLuft", "Apollo", "Basilika", "Tribunal", "Macellum", "Eumachia", "Venus"]],
      ["Theaterviertel", "Theatre district", ["Theaterviertel", "Theater", "Buehne", "Odeon", "Quadriportikus", "DorischerTempel", "Isis"]], ["Amphitheater und Sport", "Amphitheatre and sports", ["Amphitheater", "Arena", "Palaestra"]],
      ["Mauern, Tore, Gräber", "Walls, gates, tombs", ["PortaMarina", "PortaErcolano", "PortaVesuvio", "Turm", "Graeber"]], ["Straßen und Häuser", "Streets and houses", ["Abbondanza", "Faun", "FaunAtrium", "FaunPeristyl", "Menander", "Thermen", "Weinberg", "Mysterien"]]]
assert sorted(k for g in GR for k in g[2]) == sorted(V), set(V) ^ {k for g in GR for k in g[2]}
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "viewer"); json.dump(V, open(P + "/views.json", "w"), ensure_ascii=False, indent=1)
SRC = '© <a href=\\"https://www.openstreetmap.org/copyright\\">OpenStreetMap</a>'
cfg = dict(views="views.json", start="Gesamt", walk="ForumAugenhoehe", terrain="Gelaende", terrain_tex=True, extra="extra.js", water=-50, groups=GR,
    toggles=dict(tHouses=["Wohnhäuser", "Houses"], tMauer=["Stadtmauer und Türme", "City wall and towers"], tTrees=["Bäume und Reben", "Trees and vines"]),
    info=dict(de=["<b>Pompeji um 60 n. Chr., unbeschädigt</b>, vor dem Erdbeben von 62. Die Mauern der ausgegrabenen Häuser folgen dem echten Grundriss, die Höhen der öffentlichen Bauten den Fachbüchern.",
        "<b>Annahmen:</b> Häuser in den nicht ausgegrabenen Teilen (vor allem Regio III, IV, V und IX), Dächer, Obergeschosse, Wandfarben, Möblierung und Bepflanzung. Der Dorische Tempel ist intakt gezeigt, das ist unsicher.",
        'Mauerlinien: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap-Mitwirkende</a>, ODbL. Gelände: Copernicus DEM GLO-30, © DLR e.V. 2010–2014 und © Airbus Defence and Space GmbH 2014–2018, bereitgestellt durch die EU und die ESA; in der Stadt antike Bodenhöhen. Texturen: Poly Haven, ambientCG (CC0). <a href="../#sources">Quellenübersicht</a>.'],
        en=["<b>Pompeii about AD 60, undamaged</b>, before the earthquake of 62. The walls of the excavated houses follow the real ground plan, the heights of the public buildings follow the archaeological literature.",
        "<b>Assumptions:</b> houses in the unexcavated parts (mainly Regiones III, IV, V and IX), roofs, upper floors, wall colours, furnishing and planting. The Doric temple is shown intact, which is uncertain.",
        'Wall lines: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, ODbL. Terrain: Copernicus DEM GLO-30, © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided by the EU and ESA; ancient ground heights inside the city. Textures: Poly Haven, ambientCG (CC0). <a href="../#sources">Source overview</a>.']))
json.dump(cfg, open(P + "/config.json", "w"), ensure_ascii=False, indent=1); print(len(V), "views")
