"""Priene, c. 100 BC, stage E: the whole town with interiors, inhabited western quarter, vegetation and people.

Run: python3 build_stufe_e.py [--ohne-blend]
Out: modell/priene_stufe_e.glb (+ .blend through bpy). Data: daten/recherche/*, daten/plan/hausmauern_1904.json, daten/*.asc.
Assumptions: daten/annahmen_modell.md
"""
import os, sys, time
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union
from kern import *
from gelaende import *
import haeuser as H
import ausstattung as A
import bauten as BA

t0 = time.time()
S, B = Szene(), Boden()
rng = np.random.default_rng(100)
ERDE = tuple(lin((.74, .68, .56))); N_ = strassenhoehen()
nat = lambda x, y: float(natur(np.array([x]), np.array([y]), False)[0])

# ------------------------------------------------------------------ 1. terraces of the public buildings (first come, first served)
f = B.flach
f(sbox(-144.2, -60.6, -66.6, -20.5), 95.7, "Platten", wand="Quader", gruppe="Boden_Athena")
f(sbox(-104.3, -20.5, -66.6, -2.2), 95.7, "Erde", ERDE, "Quader", "Boden_Athena")
f(sbox(-144.2, -72.9, -66.0, -60.6), 95.35, "Platten", wand="Quader", gruppe="Boden_Athena")
f(sbox(-143.4, -72.9, -66.0, -76.85), 82.4, "Erde", ERDE, "Quader", "Boden_Athena")
f(sbox(-61.2, -71.9, 55.6, -89.9), 82.38, "Platten", wand="Quader", gruppe="Boden_Agora")
f(sbox(-61.2, -98.4, 55.6, -89.9), 80.0, "Platten", wand="Quader", gruppe="Boden_Agora")
f(sbox(-73.2, -107.8, 57.2, -98.4), 80.04, "Platten", (1.04, 1.0, .97), "Quader", "Boden_Agora")
f(sbox(-73.2, -167.3, 26.1, -107.8), 79.96, "Platten", wand="Quader", gruppe="Boden_Agora")
f(sbox(26.1, -152.7, 56.7, -107.0), 79.48, "Erde", ERDE, "Quader", "Boden_Agora")
f(sbox(18.6, -74.2, 39.4, -52.6), 82.38, "Lehm", wand="Quader", gruppe="Boden_Mitte")
f(sbox(40.0, -73.8, 56.2, -53.8), 83.18, "Lehm", wand="Quader", gruppe="Boden_Mitte")
f(sbox(18.6, -49.2, 56.2, -2.0), 88.18, "Lehm", wand="Quader", gruppe="Boden_Mitte")
f(sbox(103.8, -49.2, 135.0, -1.8), 86.98, "Lehm", wand="Quader", gruppe="Boden_Mitte")
f(Polygon([(-19.8, 3), (35.5, 3), (35.5, 14), (17, 17), (-6, 17), (-19.8, 13)]), 91.38, "Platten", wand="Quader", gruppe="Boden_Mitte")
import math                                                             # theatre: hollow under the seat rows
for i in range(41, -1, -1):
    r = 11.2 + .7 * i + (1.7 if i > 21 else 0) + .7; z = 91.4 + .4 * i; a = np.linspace(math.radians(-12), math.radians(192), 60)
    B.mulde(Polygon([(5.6, 16.0)] + [(5.6 + r * math.cos(t), 16.0 + r * math.sin(t)) for t in a]).intersection(sbox(-23.4, -5, 34.6, 70)), z)
f(sbox(-168.8, 103.2, -122.2, 121.2), 129.78, "Erde", ERDE, "Quader", "Boden_Nord"); f(sbox(-122.2, 107, -112, 118), 129.7, "Erde", ERDE, "Bruchstein", "Boden_Nord")
f(sbox(-62.6, -322.2, -9.4, -262.3), 36.3, "Lehm", wand="Quader", gruppe="Boden_Sued"); f(sbox(-68, -296, -62.6, -286), 35.5, "Platten", wand="Quader", gruppe="Boden_Sued")
sx, sy, srot = 82.4, -243.8, 90 - 76.3
c_, s_ = np.cos(np.radians(srot)), np.sin(np.radians(srot))
def st_(u, v): return (sx - c_ * 95.5 + s_ * 3.9 + c_ * u - s_ * v, sy - s_ * 95.5 - c_ * 3.9 + s_ * u + c_ * v)
f(Polygon([st_(-.5, -.6), st_(191.5, -.6), st_(191.5, 8), st_(-.5, 8)]), 36.3, "Lehm", wand="Quader", gruppe="Boden_Sued")
f(Polygon([st_(-.5, -7.4), st_(191.5, -7.4), st_(191.5, -.6), st_(-.5, -.6)]), 35.8, "Platten", wand="Quader", gruppe="Boden_Sued")
f(Polygon([st_(-8.5, -37.6), st_(192.5, -37.6), st_(192.5, -7.4), st_(-8.5, -7.4)]), 31.1, "Erde", ERDE, "Quader", "Boden_Sued")
f(Polygon([(-320.8, -107.3), (-320.8, -116.7), (-315.2, -120.8), (-302.7, -122.6), (-302.7, -107.3)]), nat(-311, -112), "Erde", ERDE, "Quader", "Boden_West")
f(sbox(-114.8, -123, -73.4, -108.0), 78.7, "Platten", (1, .97, .92), "Quader", "Boden_Agora")

# ------------------------------------------------------------------ 2. excavated houses, 3. streets
saeulen_haus, raeume = H.westviertel(S, B, natur, None)
def ow(k, x0, x1, knoten=(), stufen=False, mat="Platten", col=W1, z0=None, z1=None):
    y, w = SY[k], SW[k]; P_ = [(x0, z0 or nat(x0, y))]
    for g, x in sorted(GX.items(), key=lambda t: t[1]):
        a, b = x - GW[g] / 2, x + GW[g] / 2
        if x0 < a and b < x1: P_ += [(a, N_[k, g]), (b, N_[k, g])]
    P_ += [(x, z) for x, z in knoten] + [(x1, z1 or nat(x1, y))]; P_.sort()
    B.schraeg(x0, x1, y - w / 2, y + w / 2, "x", P_, mat, col, "Quader", "Strasse_" + k, stufen)
ow("W", -331.6, -73.2, mat="Breccia", z1=80.04); ow("W", 57.2, 258, mat="Breccia", z0=80.04); ow("T", -337, 219.5, stufen=True); ow("A", -62.6, 299, stufen=True); ow("Q", -186, 290.5); ow("O", -300, -21); ow("O", 40, 219, stufen=True); ow("U", -147, 224, stufen=True)
def ns(g, *abschnitte):
    x, w = GX[g], GW[g]
    for y0, y1 in abschnitte:
        P_ = [(y0, nat(x, y0) if not any(abs(y0 - (SY[k] + SW[k] / 2)) < .6 for k in SY) else N_[min(SY, key=lambda k: abs(SY[k] + SW[k] / 2 - y0)), g])]
        P_.append((y1, nat(x, y1) if not any(abs(y1 - (SY[k] - SW[k] / 2)) < .6 for k in SY) else N_[min(SY, key=lambda k: abs(SY[k] - SW[k] / 2 - y1)), g]))
        m = int((y1 - y0) // 12)
        for i in range(1, m): t = i / m; ya = y0 + (y1 - y0) * t; P_.append((ya, .5 * nat(x, ya) + .5 * (P_[0][1] * (1 - t) + P_[1][1] * t)))
        P_.sort(); B.schraeg(x - w / 2, x + w / 2, y0, y1, "y", P_, "Platten", (.97, .97, .97), "Bruchstein", f"Gasse_{g:02d}", True)
Wo, Wu, Ao, Au, To, Tu, Oo, Ou, Qo, Qu, Uo, Uu = SY["W"] + 3.5, SY["W"] - 3.5, SY["A"] + 2.2, SY["A"] - 2.2, SY["T"] + 2.15, SY["T"] - 2.15, SY["O"] + 1.8, SY["O"] - 1.8, SY["Q"] + 2.95, SY["Q"] - 2.95, SY["U"] + 2.1, SY["U"] - 2.1
ns(16, (Wo, -77), (-125, Wu), (To, 30)); ns(15, (Wo, -55), (-147, Wu), (To, 30)); ns(14, (Wo, -55), (-147, Wu), (To, 30)); ns(13, (Wo, -55), (Qo, Wu), (To, Ou), (Oo, 85))
ns(12, (Wo, -54), (Qo, Wu), (Uo, Qu), (-250, Uu), (To, Ou), (Oo, 76)); ns(11, (Wo, -75), (Uo, Qu), (-240, Uu), (To, Ou), (Oo, 78)); ns(10, (-98.4, Au), (Ao, Tu), (To, Ou), (Oo, 76), (Uo, Qu), (-299, Uu))
ns(9, (Ao, Tu), (-71.6, Au), (To, Ou), (Oo, 68), (Uo, -167.3)); ns(8, (-71.8, Au), (Uo, Qu), (-257, Uu)); ns(7, (Ao, Tu), (Wo, Au), (Qo, Wu), (Uo, Qu), (To, Ou), (Oo, 60))
for g in (6, 5, 4, 3): ns(g, (Ao, Tu), (Wo, Au), (Qo, Wu), (Uo, Qu), *(((To, Ou), (Oo, {6: 60, 5: 88, 4: 100}[g])) if g > 3 else ((-222, Uu),)))
ns(2, (Ao, -1.5), (-100, Au), (Qo, -108), (-184, Qu))
B.schraeg(219.5, 235.5, 0, 0, "x", [(219.5, 55), (235.5, 53)], "Platten", W1, "Quader", "Strasse_T") if False else None
f(Polygon([(214, 3), (220, 0), (239, 23.5), (234.6, 30.5)]), 54.0, "Platten", wand="Quader", gruppe="Strasse_T")

# ------------------------------------------------------------------ 4. unexcavated insulae: prostas houses (additions)
AUSST = dict(saeule=lambda h: A.dorisch(h, .42, .35, seg=9), altar=A.altar(), pithos=A.pithos(), bank=A.bank())
stile = [H.Pz, H.Q, H.Pz, H.B, H.Q, H.Pz]
for i, h in enumerate(H.typen()):
    for m, hh in (("w", h), ("o", H.spiegel(h))):
        w, d = H.typnetz(hh, stile[i], i, AUSST); S.vorlage(f"Haus_Typ{i + 1}{m}", w); S.vorlage(f"Dach_Typ{i + 1}{m}", d)
bloecke = []                                                             # x0, x1, y0, y1 of half insulae (two houses each)
col = lambda a, b: (GX[a] + GW[a] / 2, GX[b] - GW[b] / 2)
def halb(xx, y0, y1, dy=None): bloecke.append((*xx, y0, y1))
def ganz(a, b, u, o): 
    x = col(a, b); m = (u + o) / 2; halb(x, u, m); halb(x, m, o)
for a, b in ((12, 11), (11, 10), (7, 6), (6, 5), (5, 4)): ganz(a, b, To, Ou)
ganz(10, 9, To, Ou)
for a, b in ((12, 11), (11, 10), (10, 9), (6, 5), (5, 4)): halb(col(a, b), Oo, Oo + 23.6)
ganz(10, 9, Ao, Tu); ganz(9, 8, Ao, Tu)
halb((60.7, 96.2), Ao, -25.4); halb((60.7, 96.2), -25.4, Tu)
for a, b in ((5, 4), (4, 3), (3, 2)): ganz(a, b, Ao, Tu)
halb(col(12, 11), Wo, -76.9); halb(col(11, 10), Wo, -76.9)
halb(col(10, 9), -71.8, Au); halb(col(9, 8), -71.8, Au)
for a, b in ((7, 6), (6, 5), (5, 4), (4, 3), (3, 2)): ganz(a, b, Wo, Au); ganz(a, b, Qo, Wu)
for a, b in ((12, 11), (11, 10), (10, 9), (9, 8), (8, 7), (7, 6), (6, 5), (5, 4), (4, 3)): ganz(a, b, Uo, Qu)
halb(col(3, 2), Qu - 23.6, Qu); halb(col(13, 12), Qu - 23.6, Qu)
for a, b in ((12, 11), (11, 10), (10, 9), (9, 8)): halb(col(a, b), Uu - 23.6, Uu)
halb((36.6, 56.2), 24.8, 48.4)
mauer = LineString([(float(r["x_m"]), float(r["y_m"])) for r in csv.DictReader(open(os.path.join(REC, "stadtmauer.csv"), encoding="utf-8")) if r["art"] == "Stadtmauer"])
nh, gaerten = 0, []
for x0, x1, y0, y1 in bloecke:
    ly = min(1.0, (y1 - y0) / H.LY)
    for seite in ("w", "o"):
        breit = (x1 - x0) >= 2 * H.LX - .4
        if not breit and seite == "o": continue
        x = x0 if seite == "w" else x1 - H.LX
        if ly < .8: x = x0 if seite == "w" else x1 - H.LX
        lot = sbox(x, y0, x + H.LX, y1)
        if lot.distance(mauer) < 4: continue
        yl = y0 + (y1 - y0) * .33                                         # level of the lane at the entrance
        gx = x - 1.2 if seite == "w" else x + H.LX + 1.2
        zz = B.hoehe(gx, yl) if B.belegt(gx, yl) else nat(x + H.LX / 2, yl)
        rand = min(lot.distance(mauer), 99)
        if rng.random() < (.12 if rand > 45 else .4): gaerten.append((x, y0, x + H.LX, y1, zz)); f(lot, zz, "Erde", tuple(lin((.6, .58, .42))), "Bruchstein", "Boden_Gaerten"); continue
        if (y1 - y0) < 20: t = 1 if rng.random() < .5 else 3              # short plots: scaled down
        else: t = int(rng.integers(0, 6))
        if t == 2 and abs(y0 - Wo) > 1 and rng.random() < .6: t = 0
        s = min(1.0, (y1 - y0) / H.LY); nh += 1
        ox = x if seite == "w" else x + H.LX * (1 - s)
        f(sbox(ox, y0, ox + H.LX * s, y0 + H.LY * s), zz, "Lehm", W1, "Quader" if t in (1, 4) else "Bruchstein", "Boden_Haeuser")
        S.setze("Haus", f"Haus_Typ{t + 1}{seite}", ox, y0, zz, 0, s); S.setze("Dach", f"Dach_Typ{t + 1}{seite}", ox, y0, zz, 0, s)
    f(sbox(x0, y0, x1, y1), float(np.mean([nat(x0, (y0 + y1) / 2), nat(x1, (y0 + y1) / 2)])) - .4, "Erde", ERDE, "Bruchstein", "Boden_Haeuser")
B.abschluss(); print("Böden", round(time.time() - t0), "s;", nh, "Häuser ergänzt,", len(gaerten), "Gärten")
B.netze(S)

def weg(name, pts, w, mat="Platten", col=(.95, .93, .9)):
    """road outside the walls, laid on the ground"""
    n = Netz(); L = LineString(pts); k = int(L.length / 2.5); q = []
    for i in range(k + 1):
        p, p2 = L.interpolate(L.length * i / k), L.interpolate(min(L.length, L.length * i / k + .5)); p1 = L.interpolate(max(0, L.length * i / k - .5)); d = np.array([p2.x - p1.x, p2.y - p1.y]); d /= np.linalg.norm(d); m = np.array([-d[1], d[0]]) * w / 2
        a, b = (p.x + m[0], p.y + m[1]), (p.x - m[0], p.y - m[1]); h = max(float(B.gel(np.array([x]), np.array([y]))[0]) for x, y in (a, b, (p.x, p.y))) + .12; q.append((a, b, h))
    for (a, b, h), (c, d, g) in zip(q, q[1:]):
        n.flaeche([(*b, h), (*d, g), (*c, g), (*a, h)], mat, col, uv=np.array([b, d, c, a]) / MAT[mat][1])
        n.flaeche([(*b, h - 1.5), (*d, g - 1.5), (*d, g), (*b, h)], "Bruchstein"); n.flaeche([(*c, g - 1.5), (*a, h - 1.5), (*a, h), (*c, g)], "Bruchstein")
    S.teil(name, n)
weg("Weg_Osttor", [(239, 29.5), (252, 40), (268, 58), (284, 76), (300, 88), (322, 97), (380, 112)], 5.5)
weg("Weg_Westtor", [(-335.5, -103.9), (-346, -101), (-356, -90), (-372, -82), (-400, -92), (-440, -120)], 3.6, "Erde", ERDE)
weg("Weg_Quellentor", [(294, -157.5), (300, -160), (306, -172), (298, -186), (306, -200), (322, -212)], 2.6, "Erde", ERDE)
weg("Felstreppe", [(30, 210), (5, 250), (-40, 262), (-70, 270), (-62, 290), (-84, 282), (-60, 312), (-50, 345), (-75, 380)], 1.6, "Fels", (1.05, 1.05, 1.05))

# ------------------------------------------------------------------ 5. public buildings
BA.athenatempel(S); BA.athena_altar(S); BA.athenahalle(S); BA.agora(S); BA.denkmaeler(S); BA.asklepieion(S); BA.buleuterion(S); BA.prytaneion(S)
TH = BA.theater(S); BA.gymnasion_oben(S); BA.aegyptisch(S); BA.demeter(S); BA.gymnasion_unten(S); ST = BA.stadion(S); BA.sonstige(S, B); BA.stadtmauer(S, B, os.path.join(REC, "stadtmauer.csv"))
print("Bauten", round(time.time() - t0), "s", S.zaehle())
from umgebung import umgebung
umgebung(S, B, natur, rng, saeulen_haus, raeume, gaerten, TH, ST, H, A, mauer)
print("Umgebung", round(time.time() - t0), "s", S.zaehle())
out = os.path.join(HERE, "..", "modell", "priene_stufe_e.glb")
print("GLB", round(S.schreibe(out) / 1e6, 1), "MB; Dreiecke im Bild / einmalig / Knoten:", S.zaehle())
if "--liste" in sys.argv:
    n = {}
    for _, k, _ in S.nodes: n[k] = n.get(k, 0) + 1
    for k, m in sorted(S.meshes.items(), key=lambda t: -t[1].dreiecke() * n.get(t[0], 0))[:45]: print(f"{k:32s} {m.dreiecke():7d} x {n.get(k, 0)}")
# check: natural ground (5 m triangles as drawn) must not come up through the floors
xs, ys = np.arange(-495, 346, 5.), np.arange(-345, 601, 5.); XX, YY = np.meshgrid(xs, ys); ZZ = B.gel(XX.ravel(), YY.ravel()).reshape(XX.shape)
ii, jj = np.nonzero(~np.isnan(B.F)); px, py = B.X0 + (jj + .5) * B.D, B.Y0 + (ii + .5) * B.D
u, v = (px + 495) / 5, (py + 345) / 5; a, b = u.astype(int), v.astype(int); u -= a; v -= b
q00, q10, q11, q01 = ZZ[b, a], ZZ[b, a + 1], ZZ[b + 1, a + 1], ZZ[b + 1, a]
kac = np.abs(q00 - q11) <= np.abs(q10 - q01)
zg = np.where(kac, np.where(u > v, q00 + (q10 - q00) * u + (q11 - q10) * v, q00 + (q11 - q01) * u + (q01 - q00) * v), np.where(u + v < 1, q00 + (q10 - q00) * u + (q01 - q00) * v, q11 + (q01 - q11) * (1 - u) + (q10 - q11) * (1 - v)))
hoch = zg - B.F[ii, jj]; m = hoch > .03; print("Gelände über Böden:", m.sum(), "von", len(m), "Zellen; max", round(float(hoch.max()), 2), "m;", [(round(float(px[k])), round(float(py[k])), round(float(hoch[k]), 1)) for k in np.argsort(-hoch)[:400:40]])
for k in ("Haus", "Person", "Moebel_kline", "Baum_olive_0"):
    d = [n[2][2] - B.hoehe(n[2][0] + (3 if k == "Haus" else 0), n[2][1] + (3 if k == "Haus" else 0)) for n in S.nodes if n[0] == k and n[2]]; print(k, "Abstand zum Boden min/max", round(min(d), 2), round(max(d), 2))
if "--ohne-blend" not in sys.argv:
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=out)
    bpy.ops.wm.save_as_mainfile(filepath=out.replace(".glb", ".blend"), compress=True)
