"""Plants (assumption, no botanical evidence from Timgad): olive, fig, Aleppo pine, holm oak, cypress near the city; shrubs and dry grass."""
import math, random
import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from gelaende import g1, P, ground
from kit import L
def formen(K):
    r = random.Random(5)
    def krone(cx, cy, cz, rx, rz, cols, n, s):
        """crown of small leaf tufts, so that light falls through"""
        V, N, C, T = [], [], [], []
        for i in range(n):
            t, u = math.acos(r.uniform(-.75, 1)), r.uniform(0, 6.283); k = r.uniform(.72, 1.02); d = np.array([math.sin(t) * math.cos(u), math.sin(t) * math.sin(u), math.cos(t)]); c = np.array([cx, cy, cz]) + d * [rx * k, rx * k, rz * k]; w = np.array([r.gauss(0, 1) for _ in range(3)]); a = np.cross(d, w); a /= np.linalg.norm(a); b = np.cross(d, a) + d * r.uniform(-.7, .7); b /= np.linalg.norm(b); q = s * r.uniform(.75, 1.25); col = np.array(L(r.choice(cols)), float) * (.62 + .4 * k * (d[2] * .5 + .6)); j = len(V)
            V += [c + a * q, c + b * q * .8, c - a * q, c - b * q * .8]; N += [d * .8 + [0, 0, .45]] * 4; C += [col] * 4; T += [(j, j + 1, j + 2), (j, j + 2, j + 3)]
        N = np.array(N); return np.array(V), N / np.linalg.norm(N, axis=1)[:, None], np.clip(C, 0, 255), T
    st = lambda h, d, c="#6f5a44": K.lathe([(d / 2, -.3), (d * .42, h * .5), (d * .33, h)], 7, c)
    K.define("olive", "Baum_Olive", "laub", [st(1.9, .45, "#7f7464"), krone(0, 0, 3.0, 1.9, 1.5, ["#75855a", "#8a9770", "#66774e"], 260, .36)]); K.define("feige", "Baum_Feige", "laub", [st(1.6, .35, "#8d8370"), krone(0, 0, 2.7, 1.9, 1.4, ["#58763a", "#6a8a45"], 220, .38)])
    K.define("kiefer", "Baum_Aleppokiefer", "laub", [st(5.2, .5, "#7d6048"), krone(0, 0, 6.8, 2.5, 2.3, ["#4d6b38", "#5a7a42", "#43602f"], 380, .42)]); K.define("eiche", "Baum_Steineiche", "laub", [st(2.4, .55, "#5f5546"), krone(0, 0, 4.4, 2.6, 2.3, ["#3f5a2c", "#4b6833"], 380, .42)])
    K.define("zypresse", "Baum_Zypresse", "laub", [st(1.2, .3), krone(0, 0, 5.0, .85, 4.3, ["#33502a", "#3d5c31"], 260, .34)]); K.define("strauch", "Busch_Strauch", "laub", [krone(0, 0, .4, .6, .5, ["#6b7a45", "#7d8650", "#5c6f3a"], 46, .24)]); K.define("gras", "Busch_Gras", "laub", [krone(0, 0, .12, .5, .22, ["#a99a5e", "#b5a468", "#93904f"], 26, .2)])
def setzen(K, S, blocks, quell):
    r = random.Random(11); bl = unary_union(blocks); fest = unary_union([bl.buffer(3.4), S["all"].buffer(2.6), S["ex"].buffer(4), S["core"].buffer(6), quell.buffer(5)] + [Polygon([P(*q) for q in l]).buffer(5) for l in (((214, 500), (239, 494), (239, 537), (217, 537)), ((-90, 290), (-30, 130), (75, 185), (25, 290), (-40, 330)), ((226, 762), (272, 762), (272, 682), (232, 682)), ((-92, 604), (-79, 578), (-15, 633), (-55, 655)), ((400, 722), (468, 724), (470, 660), (410, 660)), ((130, 692), (182, 692), (182, 625), (130, 625)), ((240, -95), (375, -90), (378, -185), (240, -185)), ((5, 430), (75, 430), (85, 360), (30, 355)), ((60, 330), (95, 330), (95, 262), (60, 262)), ((375, 205), (418, 205), (418, 163), (375, 163)))] + [Point(*q).buffer(18) for q in ((-262, -157), (-564, 449), (-331, -744), (-214, -878), (-193, 683), (-333.6, 219.4), (363, 89), (-419, 244))]); shapely.prepare(fest); n = 0
    def frei(x, y, d=0): return not fest.intersects(Point(x, y))
    for (cx, cy, w, h, az, st, k) in ((-560, 60, 150, 110, 12, 8.5, "olive"), (330, 330, 170, 120, 40, 8.5, "olive"), (420, -120, 150, 130, 10, 8.5, "olive"), (-300, 520, 170, 110, -15, 8.5, "olive"), (240, 560, 120, 90, 5, 7, "feige"), (-640, -260, 130, 130, 30, 8.5, "olive")):
        c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
        for i in range(int(w / st)):
            for j in range(int(h / st)):
                u, v = -w / 2 + i * st + r.uniform(-.5, .5), -h / 2 + j * st + r.uniform(-.5, .5); x, y = cx + u * c - v * s, cy + u * s + v * c
                if r.random() < .9 and frei(x, y): K.put(k, x, y, g1(x, y) - .05, r.random() * 6.3, r.uniform(.8, 1.15)); n += 1
    for _ in range(5200):
        x, y = r.uniform(-950, 950), r.uniform(-1100, 900); z = g1(x, y); p = .02 + .20 * max(0, min(1, (z - 1072) / 40))
        if r.random() < p and frei(x, y): K.put(r.choice(["kiefer", "eiche", "kiefer"]), x, y, z - .1, r.random() * 6.3, r.uniform(.75, 1.35)); n += 1
    for _ in range(5200):
        x, y = r.gauss(0, 330), r.gauss(-20, 360)
        if frei(x, y): K.put("gras" if r.random() < .72 else "strauch", x, y, g1(x, y) - .04, r.random() * 6.3, r.uniform(.7, 1.6)); n += 1
    print("plants", n)
