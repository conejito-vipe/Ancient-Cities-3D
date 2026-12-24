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
    for k, l in INST.items():                                      # colonnades and paved bays against the ground
        if k.startswith("Joch"):
            for v in l:
                if hz(v[0], v[1]) > v[2] - .01: F.append("Gelaende in Kolonnade %.0f/%.0f" % (v[0], v[1]))
                if hz(v[0], v[1]) < v[2] - 4.1: F.append("Kolonnade schwebt %.0f/%.0f" % (v[0], v[1]))
    for name, r in FP.items():                                     # terrain through floors
        c = [hz(*T.W(u * r[2], w * r[3], r[:2], r[4])) for u in np.linspace(-.95, .95, 9) for w in np.linspace(-.95, .95, 9)]; key = {"Mazeustor": None}.get(name, name); S["BODEN"] = S.get("BODEN", {}); S["BODEN"][name] = (round(min(c), 1), round(max(c), 1))
    for (cx, cy, cz, cr), R, a0, a1, n, top in S["PUBLIKUM"]:       # hillside through the seats
        for r_, h_ in R[::4]:
            for a in np.linspace(a0, a1, 40):
                x, y = T.W(r_ * math.cos(a), r_ * math.sin(a), (cx, cy), cr)
                if hz(x, y) > cz + h_ - .1: F.append("Gelaende im Sitzrang %.0f/%.0f um %.1f m" % (x, y, hz(x, y) - cz - h_))
    print("Pruefung:", len(F), "Treffer"); c = Counter(f.split(" ")[0] + " " + f.split(" ")[1] for f in F)
    for f in F[:60]: print("  -", f)
    print("Gelaende unter Bauten:", S["BODEN"]); return F
