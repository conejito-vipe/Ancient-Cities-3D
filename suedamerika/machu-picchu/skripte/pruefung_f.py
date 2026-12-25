"""Machu Picchu, stage F: plausibility check (tools/DETAIL_STANDARD.md, rule 7). Lists what a visitor would find odd."""
import collections
import math

import numpy as np
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree


def fenster_ok(H, q, name, blocks, keys, tree, ground):
    """a window needs air in front of it: no neighbour's wall, sill above the ground outside"""
    w, s, z, b, h, k = q
    if k != "fenster": return True
    a, o = H.abb(w)(s, z, 0), H.abb(w)(s, z, .8); p = Point(o[0], o[1]).buffer(.35)
    if any(keys[j] != name and blocks[j].intersects(p) for j in tree.query(p)): return False
    return ground(o[0], o[1]) < H.z + z - .3


def laufprobe(ways, leute, dauer=3600, dt=.5):
    """one hour of traffic, moved as in tools/figures/figures.js: does anybody walk into somebody else?"""
    t = np.arange(0, dauer, dt); B = []                            # (name, discs of radius .25 as arrays (steps, 2))
    for n, l in ways.items():
        for e in l:
            w = np.array(e["w"])[:, :2]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(w, axis=0).T))]; L = s[-1]; q = (e["t"] * 2 * L + t * e["v"]) % (2 * L); back = q > L; u = np.where(back, 2 * L - q, q)
            j = np.clip(np.searchsorted(s, u), 1, len(s) - 1); d = (w[j] - w[j - 1]) / (s[j] - s[j - 1])[:, None]; p = w[j - 1] + d * (u - s[j - 1])[:, None]; d = d * np.where(back, -1, 1)[:, None]; o = e["o"] * np.minimum(1, np.minimum(u / 2, (L - u) / 2)); p = p + np.stack([-d[:, 1], d[:, 0]], 1) * o[:, None]
            B.append((n, [p + d * k for k in ((-.5, 0, .5) if "lama" in n else (0,))]))
    X = {}
    for i, (n, P) in enumerate(B):
        for m, Q in B[i + 1:]:
            h = np.zeros(len(t), bool)
            for p in P:
                for q in Q: h |= np.hypot(*(p - q).T) < .5
            if h.any(): k = int(h.argmax()); X[f"{n}/{m} {i}"] = (round(float(h.mean() * 100), 2), [round(float(v)) for v in P[0][k]])
        for m, x, y, z in leute:
            g = min(np.hypot(*(p - [x, y]).T).min() for p in P)
            if g < (.8 if m.startswith("lama") else .5): X[f"{n}/{m} steht"] = round(float(g), 2)
    print("Laufprobe:", len(B), "Gehende, Zusammenstöße:", len(X), dict(list(X.items())[:12])); return X


def pruefe(built, doors, innen, leute, baeume, wege, ground, strips, start, stufen, B0=(-160, 250, -300, 190)):
    F = collections.OrderedDict((k, []) for k in ("Tür zugestellt", "Tür mit Höhensprung über 0,25 m ohne Stufen", "Tür mit mehr als 2,5 m Treppe", "Gebäude überlappen", "Gelände über Fußboden", "Fenster im Boden oder vor Mauer", "Möbel in Wand oder Tür", "Möbel ineinander", "Person in Wand", "Person in Möbel", "Personen ineinander", "Person ohne Boden", "Pflanze im Haus", "Weg durch Haus", "Raum ohne Zugang"))
    P = [H.fussabdruck() for _, H in built]; T = STRtree(P); wand = []
    for (n, H), p in zip(built, P):
        i = Polygon([tuple(H.welt(u, v, 0)[:2]) for u, v in ((-H.L / 2 + H.th, -H.B / 2 + H.th), (H.L / 2 - H.th, -H.B / 2 + H.th), (H.L / 2 - H.th, H.B / 2 - (-.1 if H.offen else H.th)), (-H.L / 2 + H.th, H.B / 2 - (-.1 if H.offen else H.th)))]); w = p.difference(i)
        for d in doors:
            if d[4] == n: a = math.radians(d[2]); e = np.array([math.sin(a), math.cos(a)]); q = np.array([e[1], -e[0]]); c = np.array(d[:2]); w = w.difference(Polygon([c + e * .3 + q * .45, c + e * .3 - q * .45, c - e * 1.1 - q * .45, c - e * 1.1 + q * .45]))
        wand.append(w)
        for u in np.linspace(-H.L / 2 + .3, H.L / 2 - .3, 6):
            for v in np.linspace(-H.B / 2 + .3, H.B / 2 - .3, 5):
                x, y, z = H.welt(u, v, 0)
                if ground(x, y) > z + .005: F["Gelände über Fußboden"].append((n, round(ground(x, y) - z, 2))); break
            else: continue
            break
    tw = STRtree(wand); inwand = lambda g: any(wand[j].intersects(g) for j in tw.query(g))
    for i, p in enumerate(P):
        for j in T.query(p):
            if j > i and P[j].intersection(p).area > .05: F["Gebäude überlappen"].append((built[i][0], built[j][0], round(P[j].intersection(p).area, 1)))
    st = collections.Counter(s[4] for s in stufen)
    for x, y, az, z, n, w in doors:
        a = math.radians(az); o = (x + math.sin(a) * .85, y + math.cos(a) * .85)
        if inwand(Point(o).buffer(.27)): F["Tür zugestellt"].append((n, round(x), round(y)))
        g = [ground(x + math.sin(a) * t, y + math.cos(a) * t) - z for t in (.6, 1.2)]
        if n != "Sonnentempel" and max(g) > .25 or n != "Sonnentempel" and (min(g) < -.25 and not any(math.dist((x, y), q[:2]) < 1.5 for q in stufen)): F["Tür mit Höhensprung über 0,25 m ohne Stufen"].append((n, [round(float(v), 2) for v in g]))
        if min(g) < -2.5: F["Tür mit mehr als 2,5 m Treppe"].append((n, round(min(g), 1)))
    for n, H in built:
        for q in H.o:
            if not fenster_ok(H, q, n, P, [b[0] for b in built], T, ground) and q[2] < H.h: F["Fenster im Boden oder vor Mauer"].append((n, q[:3]))
    M = [q for q in innen if q[5].area > .05]; tm = STRtree([q[5] for q in M])
    for i, q in enumerate(M):
        if any(wand[j].intersection(q[5]).area > .02 for j in tw.query(q[5])): F["Möbel in Wand oder Tür"].append((q[0], round(q[1]), round(q[2])))
        for d in doors:
            if abs(d[3] - q[3]) < 1 and math.dist(d[:2], q[1:3]) < 3:
                a = math.radians(d[2]); e = np.array([math.sin(a), math.cos(a)]); s = np.array([e[1], -e[0]]); c = np.array(d[:2])
                if Polygon([c + s * .45, c - s * .45, c - s * .45 - e * 1.6, c + s * .45 - e * 1.6]).intersection(q[5]).area > .02: F["Möbel in Wand oder Tür"].append((q[0], "Tür", d[4]))
        for j in tm.query(q[5]):
            if j > i and M[j][5].intersection(q[5]).area > .01 and abs(M[j][3] - q[3]) < .5: F["Möbel ineinander"].append((q[0], M[j][0]))
    for i, (n, x, y, z) in enumerate(leute):
        r = .55 if n.startswith("lama") else .25; p = Point(x, y).buffer(r)
        if inwand(p): F["Person in Wand"].append((n, round(x), round(y)))
        if any(M[j][0] != "teppich" and M[j][5].intersects(p) and abs(M[j][3] - z) < 1 for j in tm.query(p)): F["Person in Möbel"].append((n, round(x), round(y)))
        if any(math.dist((x, y), b[1:3]) < r + (.55 if b[0].startswith("lama") else .25) for b in leute[i + 1:]): F["Personen ineinander"].append((n, round(x), round(y)))
        h = [H.z for (_, H), q in zip(built, P) if q.contains(Point(x, y))]; g = h[0] if h else ground(x, y)
        if abs(z - g) > .16: F["Person ohne Boden"].append((n, round(x), round(y), round(z - g, 2)))
    for x, y, r in baeume:
        p = Point(x, y).buffer(r)
        if any(P[j].intersects(p) for j in T.query(p)): F["Pflanze im Haus"].append((round(x), round(y)))
    for l in wege:
        for j in T.query(l):
            if P[j].buffer(-.4).intersection(l).length > .6: F["Weg durch Haus"].append((built[j][0], round(P[j].intersection(l).length, 1)))
    # reachability on a 0.5 m grid: flood fill, a step of more than 0.6 m stops the walker (as in the viewer)
    D = .5; xs, ys = np.arange(B0[0], B0[1], D) + D / 2, np.arange(B0[2], B0[3], D) + D / 2; Z = np.array([[ground(x, y) for x in xs] for y in ys]); zu = np.zeros(Z.shape, bool); import shapely
    X, Y = np.meshgrid(xs, ys); Q = shapely.points(X, Y)
    for (n, H), p, w in zip(built, P, wand):
        x0, y0, x1, y1 = p.bounds; s = np.s_[max(int((y0 - B0[2]) / D) - 1, 0):int((y1 - B0[2]) / D) + 2, max(int((x0 - B0[0]) / D) - 1, 0):int((x1 - B0[0]) / D) + 2]; Z[s] = np.where(shapely.intersects(p, Q[s]), H.z, Z[s]); zu[s] |= shapely.intersects(w.buffer(-.12), Q[s])
    for x, y, z, r, _ in stufen: i, j = int((y - B0[2]) / D), int((x - B0[0]) / D); Z[i, j] = z; zu[i, j] = False
    i, j = int((start[1] - B0[2]) / D), int((start[0] - B0[0]) / D); seen = np.zeros(Z.shape, bool); seen[i, j] = True; q = collections.deque([(i, j)])
    while q:
        i, j = q.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < Z.shape[0] and 0 <= b < Z.shape[1] and not seen[a, b] and not zu[a, b] and Z[a, b] - Z[i, j] < .62: seen[a, b] = True; q.append((a, b))
    for n, H in built:
        c = H.welt(0, 0, 0); i, j = int((c[1] - B0[2]) / D), int((c[0] - B0[0]) / D)
        if not seen[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2].any(): F["Raum ohne Zugang"].append((n, round(c[0]), round(c[1])))
    print("Plausibilität:", len(built), "Gebäude,", len(doors), "Türen,", len(innen), "Gegenstände,", len(leute), "Figuren,", len(baeume), "Pflanzen")
    for k, v in F.items(): print(f"  {k:46s}{len(v):4d}", v[:8])
    return F
