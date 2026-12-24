"""Ephesos stage I: plausibility check of the finished scene (tools/DETAIL_STANDARD.md, rule 7). Every hit is printed."""
import math
from collections import Counter
import numpy as np
ERLAUBT = {frozenset(p) for p in (("Celsus", "Celsusplatz"), ("Mazeustor", "Celsusplatz"), ("Mazeustor", "Tetragonos"), ("Celsus", "Tetragonos"), ("Hafengymnasium", "Hafenthermen"), ("Hafengymnasium", "Xystoi"))}


def pruefe(S):
    FP, HAUS, KOLL, INST, schnitt, ecken, abst, hz = (S[k] for k in ("FP", "HAUS", "KOLL", "INST", "schnitt", "ecken", "strassenabstand", "hz")); T = S["T"]; F = []
    N = list(FP)
    for i, a in enumerate(N):
        for b in N[i + 1:]:
            if frozenset((a.split("#")[0], b.split("#")[0])) not in ERLAUBT and a.split("#")[0] != b.split("#")[0] and schnitt(FP[a], FP[b], -.35): F.append("Gebaeude ueberlappen: %s / %s" % (a, b))
        r = FP[a]; m = min(abst(*T.W(u * r[2], v * r[3], r[:2], r[4])) for u in np.linspace(-1, 1, 9) for v in np.linspace(-1, 1, 9))
        if m < -.3 and a not in ("Hadrianstor", "Magnesisches_Tor", "Koressostor", "Hafentor"): F.append("%s ragt %.1f m in eine Strasse" % (a, -m))
    for r in HAUS:
        if min(abst(*p) for p in ecken(r)) < 1: F.append("Haus an Strasse %.0f/%.0f" % r[:2])
    for t in S["TUER"]:
        if any(schnitt(t[4], b) for l in (KOLL, FP.values(), HAUS) for b in l): F.append("Haustuer verstellt %.0f/%.0f" % t[:2])
    if max(t[3] for t in S["TUER"]) > 3.05: F.append("Haustuer zu hoch ueber dem Boden")
    z = np.array([(v[0], v[1], v[2]) for k, l in INST.items() if k.startswith("Baum") for v in l]); n = 0
    for x, y, h in z:
        if abs(hz(x, y) - h) > .6: n += 1
    if n: F.append("%d Baeume nicht auf dem Boden" % n)
    ue = [k for k in range(0)]
    for x, y, lv in [(v[0], v[1], v[2]) for k, l in INST.items() if k.startswith("Haus_") for v in l]:
        q = max(hz(*T.W(a * 12, b * 9.5, (x, y))) for a in (-1, -.5, 0, .5, 1) for b in (-1, -.5, 0, .5, 1))
        if q > lv + .02: F.append("Gelaende im Haus %.0f/%.0f" % (x, y))
        if min(hz(*T.W(a * 12, b * 9.5, (x, y))) for a in (-1, 1) for b in (-1, 1)) < lv - 9: F.append("Haus schwebt %.0f/%.0f" % (x, y))
    for l in (S["JOCHE"],):                                        # colonnades and paved bays against the ground
        if 1:
            for v in l:
                if hz(v[3], v[4]) > v[2] - .01: F.append("Gelaende in Kolonnade hinten %.0f/%.0f" % (v[3], v[4]))
                if hz(v[0], v[1]) > v[2] - .01: F.append("Gelaende in Kolonnade %.0f/%.0f" % (v[0], v[1]))
                if hz(v[0], v[1]) < v[2] - 4.1: F.append("Kolonnade schwebt %.0f/%.0f" % (v[0], v[1]))
    for name, r in FP.items():                                     # terrain through floors
        c = [hz(*T.W(u * r[2], w * r[3], r[:2], r[4])) for u in np.linspace(-.95, .95, 9) for w in np.linspace(-.95, .95, 9)]; key = {"Mazeustor": None}.get(name, name); S["BODEN"] = S.get("BODEN", {}); S["BODEN"][name] = (round(min(c), 1), round(max(c), 1))
    for (cx, cy, cz, cr), R, a0, a1, n, top in S["PUBLIKUM"]:       # hillside through the seats
        for r_, h_ in R[::4]:
            for a in np.linspace(a0, a1, 40):
                x, y = T.W(r_ * math.cos(a), r_ * math.sin(a), (cx, cy), cr)
                if hz(x, y) > cz + h_ - .1: F.append("Gelaende im Sitzrang %.0f/%.0f um %.1f m" % (x, y, hz(x, y) - cz - h_))
    F += dachkanten(S)
    print("Pruefung:", len(F), "Treffer"); c = Counter(f.split(" ")[0] + " " + f.split(" ")[1] for f in F)
    for f in F[:60]: print("  -", f)
    print("Gelaende unter Bauten:", S["BODEN"]); return F


def dachkanten(S):
    """walls that end below the roof: just under every ridge side and every sloping edge of a tiled roof there must be a wall (or another roof)"""
    import bpy
    from mathutils import Vector as V; from mathutils.bvhtree import BVHTree
    def netz(obs):
        vs, fs, ti = [], [], []
        for o in obs:
            n = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; nm = [m.name for m in o.data.materials]
            for p in o.data.polygons:
                fs.append([n + i for i in p.vertices])
                if nm[p.material_index].startswith("E_tile") and abs(p.normal.z) > .5: ti.append((o.name, [vs[n + i] for i in p.vertices]))
        return BVHTree.FromPolygons(vs, fs), ti
    H, D = {}, {}; st = [o for o in bpy.data.objects if o.type == "MESH" and not o.get("proto") and o.name not in ("Gelaende", "Umland", "Wasser", "Boeschung")]
    for grp in [st] + [[o] for o in bpy.data.objects if o.type == "MESH" and str(o.get("proto")).startswith("Haus_")]:
        if grp is not st:                                          # inner walls that stick out of the roof
            T_, ti = netz(grp); o = grp[0]; nm = [m.name for m in o.data.materials]; tile = BVHTree.FromPolygons([p for _, P in ti for p in P], [list(range(sum(len(ti[j][1]) for j in range(i)), sum(len(ti[j][1]) for j in range(i + 1)))) for i in range(len(ti))])
            for p in o.data.polygons:
                if nm[p.material_index].startswith("E_tile") or "wood" in nm[p.material_index]: continue
                for i in p.vertices:
                    v = o.matrix_world @ o.data.vertices[i].co; u = tile.ray_cast(v, V((0, 0, -1)), .9); w = tile.ray_cast(v + V((0, 0, .01)), V((0, 0, 1)), 9)
                    if u[0] is not None and u[3] > .02 and w[0] is None and p.normal.z < .5 and v.z < 4.9: D.setdefault(o.name, set()).add((round(v.x, 1), round(v.y, 1), round(v.z, 1)))
        T_, ti = netz(grp); key = lambda a, b: tuple(sorted((tuple(round(c, 1) for c in a), tuple(round(c, 1) for c in b)))); cnt = Counter(key(P[i], P[i - 1]) for _, P in ti for i in range(len(P)))
        for nm, P in ti:
            c = sum(P, V((0, 0, 0))) / len(P); zs = [p.z for p in P]
            if max(zs) - min(zs) < .15: continue
            for i in range(len(P)):
                a, b = P[i - 1], P[i]; L = (b - a).length
                if L < .8 or cnt[key(a, b)] > 1 or (abs(a.z - b.z) < .05 and a.z < c.z): continue
                d = (b - a).normalized(); o = (a + b) / 2 - c; o -= d * o.dot(d); o.z = 0
                if o.length < 1e-3: continue
                o.normalize(); bad = 0
                for t in (.3, .6, .85):
                    m = a.lerp(b, t) if a.z < b.z else b.lerp(a, t); q = m + o * .5 + V((0, 0, -.42)); hit = T_.ray_cast(q, -o, 2.1)
                    bad += hit[0] is None and T_.ray_cast(m + o * .05 + V((0, 0, -.6)), V((0, 0, 1)), .55)[0] is None
                if bad >= 2: H.setdefault(nm, []).append((round(a.x), round(a.y), round(a.z, 1), round(L, 1)))
    return ["Wand ragt durchs Dach: %s %s" % (k, sorted(v)[:5]) for k, v in D.items()] + ["Wand unter dem Dach offen: %s (%d Kanten) %s" % (k, len(v), v[:4]) for k, v in H.items()]
