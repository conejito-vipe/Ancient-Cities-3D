"""Priene: plausibility check of the finished scene. Lists what a visitor would find odd: furniture in doorways or walls, bricked-up doors,
steps at thresholds, windows against a wall or underground, rooms without access, people and trees inside walls."""
import math
from collections import defaultdict
import numpy as np
from shapely.geometry import Point, box as sbox, Polygon
from shapely.affinity import rotate, translate, scale
from shapely.strtree import STRtree


def fuss(netz):
    """footprint of a furniture mesh below 1.9 m"""
    v = np.concatenate([p[0] for L in netz.p.values() for p in L]); v = v[v[:, 2] < 1.9]
    return sbox(v[:, 0].min(), v[:, 1].min(), v[:, 0].max(), v[:, 1].max())


def lage(p, x, y, r, s): return translate(rotate(scale(p, s, s, origin=(0, 0)), r, origin=(0, 0)), x, y)


def tuerfeld(d, tief=.9):
    """space that has to stay free on both sides of a door"""
    x0, x1, y0, y1 = d[:4]
    return sbox(x0, y0 - tief, x1, y1 + tief) if x1 - x0 >= y1 - y0 else sbox(x0 - tief, y0, x1 + tief, y1)


def seiten(d, a=.65):
    x0, x1, y0, y1 = d[:4]; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return ((mx, y0 - a), (mx, y1 + a)) if x1 - x0 >= y1 - y0 else ((x0 - a, my), (x1 + a, my))


def fenster_setzen(S, B, L, netze):
    """windows only where they make sense: sill at least 1.1 m above the ground outside, no wall of a neighbour in front"""
    W = [w for w, z in L["wand"]]; t = STRtree(W); T = [tuerfeld(d, .3) for d in L["tuer"]]; tt = STRtree(T); gut = []
    for k, n in zip(("Haus_Fenster", "Haus_Fenster_oben"), netze): S.vorlage(k, n)
    for x, y, z, nr, oben in L["fenster"]:
        p = Point(x + nr[0] * .65, y + nr[1] * .65).buffer(.35)
        if max(B.hoehe(x + nr[0] * a, y + nr[1] * a) for a in (.5, 1.0)) > z - 1.1: continue
        if any(W[j].intersects(p) and L["wand"][j][1] + 4.5 > z for j in t.query(p)): continue
        if any(T[j].distance(Point(x, y)) < .5 for j in tt.query(Point(x, y).buffer(.6))): continue
        gut.append((x, y, z, nr, oben)); S.setze("Haus_Fenster", "Haus_Fenster_oben" if oben else "Haus_Fenster", x, y, z, math.degrees(math.atan2(nr[1], nr[0])) + 90)
    n = len(L["fenster"]); L["fenster"] = gut; print("Fenster:", len(gut), "gesetzt,", n - len(gut), "verworfen")


def schlechte_tueren(B, L):
    """doors of the western quarter that open against a wall or a drop"""
    W = [w for w, z in L["wand"]]; t = STRtree(W); out = set()
    for d in L["tuer"]:
        q = seiten(d); g = [Point(p).buffer(.12) for p in q]
        if any(W[j].intersects(p) for p in g for j in t.query(p)) or max([abs(B.hoehe(*p) - d[4]) for p in q if B.belegt(*p)] or [0]) > 1.05: out.add((float(d[0] + d[1]) / 2, float(d[2] + d[3]) / 2))
    return {p for p in out if p[0] < -72}


def pruefe(S, B, L, raeume, liste=False):
    F = defaultdict(list)
    W = [w for w, z in L["wand"]]; tw = STRtree(W); wand = lambda g: [k for k in tw.query(g) if W[k].intersects(g)]
    T = [tuerfeld(d) for d in L["tuer"]]; tt = STRtree(T)
    M, key = [], []
    for n, k, t in S.nodes:
        if t and k.startswith("Moebel_") and not k.endswith(("laube", "brunnen", "karren")): M.append(lage(fuss(S.meshes[k]), t[0], t[1], t[3], t[4])); key.append((k[7:], round(t[0], 1), round(t[1], 1), t[2]))
    M += [g for g, z, a in L["moebel"]]; key += [(a, round(g.centroid.x, 1), round(g.centroid.y, 1), z) for g, z, a in L["moebel"]]
    tm = STRtree(M)
    for i, g in enumerate(M):
        for j in tt.query(g):
            if T[j].intersection(g).area > .02 and abs(L["tuer"][j][4] - key[i][3]) < 1: F["Möbel vor Tür"].append(key[i][:3]); break
        if any(W[j].intersection(g).area > .015 for j in wand(g)): F["Möbel in Wand"].append(key[i][:3])
        for j in tm.query(g):
            if j > i and M[j].intersection(g).area > .02 and key[i][0] not in ("mosaik",): F["Möbel ineinander"].append((key[i][:3], key[j][0]))
    ts = STRtree([Point(c[0], c[1]).buffer(.22) for c in L["saeule"]]) if L["saeule"] else None
    for i, g in enumerate(M):
        for j in ts.query(g):
            if ts.geometries[j].intersection(g).area > .005: F["Möbel in Säule"].append(key[i][:3])
    for d in L["tuer"]:
        m = (round((d[0] + d[1]) / 2, 1), round((d[2] + d[3]) / 2, 1)); p = seiten(d); h = [B.hoehe(*q) for q in p]
        if any(wand(Point(q).buffer(.12)) for q in p): F["Tür zugemauert"].append(m)
        elif max(abs(v - d[4]) for v in h) > 1.05: F["Tür mit Höhensprung"].append((*m, round(h[0] - d[4], 1), round(h[1] - d[4], 1)))
        if any(ts.geometries[j].intersects(tuerfeld(d, .5)) for j in ts.query(tuerfeld(d, .5))): F["Säule vor Tür"].append(m)
    for x, y, z, nr, o in L["fenster"]:
        q = (x + nr[0] * .7, y + nr[1] * .7)
        if B.hoehe(*q) > z - .1: F["Fenster unter Boden"].append((round(x, 1), round(y, 1)))
        else:
            for j in wand(Point(x + nr[0] * .45, y + nr[1] * .45).buffer(.1)):
                if L["wand"][j][1] + 3 > z: F["Fenster vor Nachbarwand"].append((round(x, 1), round(y, 1))); break
    for n, k, t in S.nodes:
        if not t: continue
        if k.startswith("Person_") and wand(Point(t[0], t[1]).buffer(.18)) and "sitzend" not in k: F["Person in Wand"].append((round(t[0], 1), round(t[1], 1)))
        if k.startswith("Person_") and any(M[j].intersects(Point(t[0], t[1]).buffer(.2)) for j in tm.query(Point(t[0], t[1]).buffer(.2))): F["Person in Möbel"].append((round(t[0], 1), round(t[1], 1)))
        if k.startswith(("Baum_", "Busch_")) and wand(Point(t[0], t[1]).buffer(.5 if k.startswith("Baum") else .2)): F["Pflanze in Wand"].append((k, round(t[0], 1), round(t[1], 1)))
    kr = dict(platane=4.6, olive=2.3, feige=2.3, pappel=1.6, mandel=2.1, zypresse=1.0, weide=3.0)
    st, ps = [], []
    for n, k, t in S.nodes:
        if not t: continue
        if k.startswith("Baum_") and wand(Point(t[0], t[1]).buffer(kr[k.split("_")[1]] * t[4] * .7)): F["Baumkrone in Haus"].append((k, round(t[0]), round(t[1])))
        if k.startswith("Statue_") and n == "Statue": st.append((t[0], t[1], k))
        if k.startswith("Person_"): ps.append((t[0], t[1], t[2]))
        if k.startswith(("Moebel_brunnen", "Moebel_karren")):
            g = lage(fuss(S.meshes[k]), t[0], t[1], t[3], t[4])
            if any(T[j].intersects(g) for j in tt.query(g)) or wand(g): F["Brunnen/Karren blockiert"].append((k, round(t[0]), round(t[1])))
    for i, a in enumerate(st):
        for b in st[i + 1:]:
            if math.dist(a[:2], b[:2]) < .55: F["Statuen ineinander"].append((round(a[0], 1), round(a[1], 1)))
    for i, a in enumerate(ps):
        if any(math.dist(a[:2], b[:2]) < .4 for b in ps[i + 1:]) or any(math.dist(a[:2], b[:2]) < .5 and a[2] < B.hoehe(*a[:2]) + 1 for b in st): F["Personen ineinander"].append((round(a[0], 1), round(a[1], 1)))
    for x, y, z in ps:                                                       # feet on something: floor, steps or seats (theatre and stadium have their own rows)
        if z < B.hoehe(x, y) - .1: F["Person unter Boden"].append((round(x, 1), round(y, 1), round(z - B.hoehe(x, y), 2)))
    D = [d for d in L["dach"]]; td = STRtree(D)
    for i, g in enumerate(M):                                                # beds, chests, looms and shelves belong under a roof
        c = g.centroid
        if key[i][0] in ("kline", "kline2", "truhe", "webstuhl", "regal", "leuchter") and not any(D[j].contains(c) for j in td.query(c)): F["Möbel im Freien"].append(key[i][:3])
    for x, y, nr, z in L["bemalt"]:                                          # painted inner wall facing a street
        q = (x + nr[0] * .5, y + nr[1] * .5)
        if B.belegt(*q) and abs(B.hoehe(*q) - z) > .02 and not any(D[j].contains(Point(q)) for j in td.query(Point(q))): F["Innenwand zur Straße"].append((round(x, 1), round(y, 1)))
    unz, ges = zugang(B, L, raeume); F["Raum ohne Zugang"] = unz
    print("Plausibilität:", len(M), "Möbel,", len(L["tuer"]), "Türen,", len(L["fenster"]), "Fenster,", ges, "Räume")
    for k in ("Möbel vor Tür", "Möbel in Wand", "Möbel ineinander", "Möbel in Säule", "Tür zugemauert", "Tür mit Höhensprung", "Säule vor Tür", "Fenster unter Boden", "Fenster vor Nachbarwand", "Person in Wand", "Person in Möbel", "Pflanze in Wand", "Baumkrone in Haus", "Brunnen/Karren blockiert", "Statuen ineinander", "Personen ineinander", "Person unter Boden", "Möbel im Freien", "Innenwand zur Straße", "Raum ohne Zugang"):
        print(f"  {k:26s} {len(F[k]):4d}", (F[k][:400] if liste else ""))
    return F


def zugang(B, L, raeume, D=.25):
    """flood fill from the streets through all doors; a step of more than 0.65 m stops it"""
    import cv2
    from scipy.ndimage import label
    nx, ny = int((B.X1 - B.X0) / D), int((B.Y1 - B.Y0) / D); zu = np.zeros((ny, nx), np.uint8)
    q = lambda c: [np.round(((np.array(c)[:, :2] - [B.X0, B.Y0]) / D - .5) * 16).astype(np.int32)]
    for w, z in L["wand"]:
        for g in (w.geoms if hasattr(w, "geoms") else [w]):
            if g.geom_type != "Polygon": continue
            m = np.zeros_like(zu); cv2.fillPoly(m, q(g.exterior.coords), 1, shift=4)
            for r in g.interiors: cv2.fillPoly(m, q(r.coords), 0, shift=4)
            zu |= m
    for d in L["tuer"]: cv2.fillPoly(zu, q([(d[0], d[2]), (d[1], d[2]), (d[1], d[3]), (d[0], d[3])]), 0, shift=4)
    tf = np.zeros_like(zu)
    for d in L["tuer"]: cv2.fillPoly(tf, q(tuerfeld(d, .5).exterior.coords), 1, shift=4)
    z = np.kron(np.where(np.isnan(B.F), B.T, B.F), np.ones((2, 2)))[:ny, :nx]
    start = np.zeros_like(zu, bool); start[int((-104.3 - B.Y0) / D), int((0 - B.X0) / D)] = True
    import collections
    seen = start.copy(); Q = collections.deque(zip(*np.nonzero(start))); frei = zu == 0
    while Q:
        i, j = Q.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < ny and 0 <= b < nx and not seen[a, b] and frei[a, b] and abs(z[a, b] - z[i, j]) < (1.05 if tf[a, b] else .45): seen[a, b] = True; Q.append((a, b))
    R = [(x, y, art) for x, y, lx, ly, art in raeume] + [(x, y, art) for x, y, _, art in L["raum"]]; un = []
    for x, y, art in R:
        i, j = int((y - B.Y0) / D), int((x - B.X0) / D)
        if not seen[max(i - 3, 0):i + 4, max(j - 3, 0):j + 4].any(): un.append((round(x, 1), round(y, 1), art))
    return un, len(R)
