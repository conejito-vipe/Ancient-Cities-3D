"""Babylon, stage D: the city in the detail standard (tools/DETAIL_STANDARD.md).

Positions from OpenStreetMap (daten/osm/babylon_osm.geojson, ODbL): Ishtar Gate, South Palace, Temple of Ninmah,
Etemenanki core, Esagila, Eniggidrukalamasuma, remains of Imgur-Enlil (south wall). The city grid is turned by 16 degrees
against north (edges of the South Palace and the Etemenanki core in OSM). Figures of buildings: daten/stufe_d.md.
World frame: x east, y north, metres, origin at the Ishtar Gate (OSM centroid 32.54371 N, 44.42254 E); glTF (x, z, -y).
City frame (x', y'): world turned by -16 degrees; walls and buildings are laid out there.
Run: python3 -I build_stufe_d.py  ->  modell/babylon_stufe_d.glb, daten/stufe_d_bericht.json
"""
import os, sys, math, json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kern_d import Netz, Szene, W1, lin
import teile_d as T

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.join(HERE, "..")
OUT = os.path.join(CITY, "modell", "babylon_stufe_d.glb")
TH = 16.0                                     # city grid against north (OSM)
_c, _s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
rng = np.random.default_rng(575)


def welt(x, y):
    """city frame -> world"""
    return x * _c - y * _s, x * _s + y * _c


def stadt(x, y):
    """world -> city frame"""
    return x * _c + y * _s, -x * _s + y * _c


def wpoly(p):
    """shapely polygon city frame -> world"""
    return affinity.rotate(p, TH, origin=(0, 0))


# ------------------------------------------------------------------ layout (city frame; see daten/stufe_d.md)
GATE = (0.0, 0.0)                              # Ishtar Gate, OSM
WALL_N, WALL_S = 0.0, -1625.0                  # main wall centre lines: through the gate; south wall at the OSM remains of Imgur-Enlil
RIVER = [(-380, 900), (-380, -260), (-660, -820), (-720, -1900)]    # ancient Euphrates (assumption): along the South Palace and the Etemenanki precinct
RIVER_W = 120.0                                # bridge about 120 m (Pedersén 2021, p. 203)
WALL_E = -380 + 1500.0                         # eastern part 1,500 m wide (Pedersén 2021, p. 41)
WALL_W = -380 - 1200.0                         # whole city 2,700 m
SUEDBURG = (-324.0, -236.0, -20.0, -46.0)      # OSM, city frame
NINMAH = (30.0, -94.0, 72.0, -37.0)
NABU = (-67.0, -469.0, -27.0, -427.0)          # Eniggidrukalamasuma (Nabu sa hare)
ETEMEN = (-353.0, -747.0)                      # OSM core centre
TEMENOS = (420.0, 430.0)                       # more than 400 x 400 m, about 18 ha (Pedersén 2021, p. 153)
ESAGILA = (-398.0, -1039.0)                    # OSM point
PROZ = [(0, 16), (0, -20), (-15, -240), (-95, -440), (-125, -985), (-600, -985)]   # processional way south of the gate (course: assumption)
LOEWEN = [(0, 16), (0, 196)]                   # 180 m north of the gate (Koldewey 1914, ch. V)
BRUECKE_Y = -985.0
Z0 = 25.0                                      # plain level (synthetic)
WATER_Z = 22.0


def river_x(y):
    P = np.array(RIVER, float)
    return float(np.interp(-y, -P[:, 1], P[:, 0]))


RIVER_LINE = LineString(RIVER)
RIVER_POLY = RIVER_LINE.buffer(RIVER_W / 2, cap_style=2)


# ------------------------------------------------------------------ terrain
def hoehe_stadt(xp, yp):
    """plain with gentle waves, river channel (city frame)"""
    d = RIVER_LINE.distance(Point(xp, yp))
    z = Z0 + .35 * math.sin(xp / 310.0) * math.cos(yp / 270.0) + .2 * math.sin((xp + yp) / 130.0)
    if d < RIVER_W / 2 + 40:
        t = max(0.0, min(1.0, (d - RIVER_W / 2 + 6) / 46.0))
        z = (WATER_Z - 2.5) * (1 - t) + z * t
    return z


def hz(x, y):
    return hoehe_stadt(*stadt(x, y))


def gelaende(S):
    X0, X1, Y0, Y1, ST = -2600.0, 2000.0, -2800.0, 1000.0, 20.0
    xs, ys = np.arange(X0, X1 + 1, ST), np.arange(Y0, Y1 + 1, ST)
    nx, ny = len(xs), len(ys)
    n = Netz()
    V, C = [], []
    inner = wpoly(sbox(WALL_W, WALL_S, WALL_E, WALL_N))
    rp = wpoly(RIVER_POLY)
    for y in ys:
        for x in xs:
            z = hz(x, y); V.append((x, y, z))
            pt = Point(x, y); xp, yp = stadt(x, y)
            d = rp.exterior.distance(pt) if not rp.contains(pt) else 0
            if rp.contains(pt) or d < 8:
                c = (.74, .70, .58)                                         # sand at the water
            elif d < 45:
                c = (.48, .56, .34)                                         # grass on the banks
            elif inner.contains(pt):
                c = (.80, .72, .60) if (int(xp // 37) + int(yp // 29)) % 5 else (.76, .70, .58)   # dusty earth in the city
            else:
                f = (int(xp // 90) + int(yp // 140)) % 3                    # fields outside the walls (assumption)
                c = ((.58, .62, .38), (.70, .66, .46), (.52, .58, .36))[f]
            C.append(lin(c))
    V = np.array(V); C = np.array(C)
    I = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i; b = a + 1; c = a + nx + 1; d = a + nx
            I += [(a, b, c), (a, c, d)]
    I = np.array(I)
    N = np.zeros_like(V)
    fn = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]])
    for k in range(3): np.add.at(N, I[:, k], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    UV = V[:, :2] / 4.0
    n.roh("Erde", V, N, UV, C, I, lokal=False)
    S.teil("Gelaende", n)
    # far plain to the horizon (flat Mesopotamian plain, fields)
    u = Netz(); R = 22000.0
    for (a0, b0), (a1, b1) in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))):
        cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
        A, B = np.array((a0, b0)), np.array((a1, b1))
        Ao, Bo = np.array((cx, cy)) + (A - (cx, cy)) / np.linalg.norm(A - (cx, cy)) * R, np.array((cx, cy)) + (B - (cx, cy)) / np.linalg.norm(B - (cx, cy)) * R
        P = [(*A, hz(*A) - .05), (*Ao, Z0 - 2), (*Bo, Z0 - 2), (*B, hz(*B) - .05)]   # counter-clockwise from above
        u.roh("Erde", P, [(0, 0, 1)] * 4, np.array(P)[:, :2] / 4.0, [lin((.60, .62, .44))] * 4, [(0, 1, 2), (0, 2, 3)], lokal=False)
    S.teil("Umland", u)
    # water
    w = Netz()
    rpw = wpoly(RIVER_LINE.buffer(RIVER_W / 2 + 4, cap_style=2))
    w.polygon(rpw, WATER_Z, "Wasser")
    S.teil("Wasser_Euphrat", w)
    return xs, ys


# ------------------------------------------------------------------ helpers in the city frame
def teil_stadt(S, name, n):
    """n built in city frame coordinates -> placed by rotating about the origin"""
    m = Netz(); m.netz(n, 0, 0, 0, TH); S.teil(name, m)


def quader_stadt(n, x0, x1, y0, y1, z0, z1, mat, col=W1, unten=False):
    n.prisma(sbox(x0, y0, x1, y1), z0, z1, mat, col=col, unten=unten)


# ------------------------------------------------------------------ city wall after Koldewey ch. XXV (see QUELLEN_UND_ANNAHMEN.md)
def mauern(S, info):
    """main wall 6.5 m, second wall 3.72 m, 7.2 m apart; towers 9.5 m every 18.1 m (alternately 11.4/8.06 m deep), 5.1 m every 20.5 m"""
    H1, H2 = 16.0, 10.0                          # heights: assumption (data set 16 m)
    t1, t2, gap = 6.5, 3.72, 7.2
    rect = [(WALL_W, WALL_N), (WALL_W, WALL_S), (WALL_E, WALL_S), (WALL_E, WALL_N)]   # corners, walls run counter-clockwise? (W->S->E->N)
    # outward offsets: north wall outward is +y', south -y', east +x', west -x'
    seiten = [((WALL_W, WALL_N), (WALL_E, WALL_N), (0, 1)), ((WALL_E, WALL_N), (WALL_E, WALL_S), (1, 0)),
              ((WALL_E, WALL_S), (WALL_W, WALL_S), (0, -1)), ((WALL_W, WALL_S), (WALL_W, WALL_N), (-1, 0))]
    frei = [Point(GATE).buffer(23.0)]            # Ishtar Gate
    for yy in (WALL_N, WALL_S):
        rx = river_x(yy); frei.append(sbox(rx - RIVER_W / 2 - 6, yy - 40, rx + RIVER_W / 2 + 6, yy + 40))   # river passes (water gates: assumption)
    frei = unary_union(frei)
    m1, m2 = Netz(), Netz()
    tuerme = []; zinnen = []
    for (a, b, o) in seiten:
        A, B, O = np.array(a, float), np.array(b, float), np.array(o, float)
        L = float(np.linalg.norm(B - A)); d = (B - A) / L
        for wi, (off, t, H, step, tw, deep) in enumerate(((0.0, t1, H1, 18.1, 9.5, (11.4 - t1, 8.06 - t1)), (t1 / 2 + gap + t2 / 2, t2, H2, 20.5, 5.1, (5.8 - t2,)))):
            seg = 30.0; k = 0
            for s0 in np.arange(0, L, seg):
                s1 = min(L, s0 + seg)
                c0, c1 = A + d * s0 + O * off, A + d * s1 + O * off
                strip = LineString([c0, c1]).buffer(t / 2, cap_style=2)
                strip = strip.difference(frei)
                if strip.is_empty: continue
                mx = (c0 + c1) / 2; zb = hoehe_stadt(*mx) - 1.0
                net = m1 if wi == 0 else m2
                for g in getattr(strip, "geoms", [strip]):
                    if g.area < 2: continue
                    net.prisma(g, zb, Z0 + H, "Lehmziegel")
                    # stepped merlons on the outer edge, as instances (assumption: Neo-Babylonian stepped crenellation, 3 m apart)
                    xy = np.array(g.exterior.coords)
                    lo = xy[np.argsort(xy @ O)][-2:]
                    lo = lo[np.argsort(lo @ d)]
                    Lg = float(np.linalg.norm(lo[1] - lo[0]))
                    for q in np.arange(1.5, Lg - .5, 3.0):
                        zinnen.append((lo[0] + d * q - O * .5, Z0 + H, d, wi))
            # towers
            s = step / 2
            while s < L:
                p = A + d * s + O * off
                if not frei.contains(Point(p)) and frei.distance(Point(p)) > tw:
                    dp = deep[k % len(deep)]; k += 1
                    tuerme.append((wi, p, O, d, dp, tw, t, H))
                s += step
    teil_stadt(S, "Stadtmauer_Haupt", m1); teil_stadt(S, "Stadtmauer_Vor", m2)
    for wi in (0, 1):
        z = Netz(); T.stufenzinnen(z, [(-.7, 0), (.7, 0)], 0.0, .8, "Lehmziegel", breite=1.2, abstand=1.3, h=1.2); S.vorlage(f"Zinne{wi}", z)
    for i, (p, zz, d, wi) in enumerate(zinnen):
        wx, wy = welt(*p); S.setze(f"Stadtmauer_Zinne_{i}", f"Zinne{wi}", wx, wy, zz, math.degrees(math.atan2(d[1], d[0])) + TH)
    info["zinnen"] = len(zinnen)
    # tower templates (instances): main wall large / small, second wall
    keys = {}
    for (wi, p, O, d, dp, tw, t, H) in tuerme:
        key = f"Turm{wi}_{dp:.1f}"
        if key not in keys:
            n = Netz(); Ht = H + 4.0
            prof = sbox(-tw / 2, -t / 2, tw / 2, t / 2 + dp)              # local: x along the wall, y outward
            n.prisma(prof, -1.2, Ht, "Lehmziegel")
            T.stufenzinnen(n, [(-tw / 2 + .4, t / 2 + dp - .4), (tw / 2 - .4, t / 2 + dp - .4)], Ht, .8, "Lehmziegel", breite=1.2, abstand=2.2, h=1.2)
            T.stufenzinnen(n, [(tw / 2 - .4, t / 2 + dp - .4), (tw / 2 - .4, -t / 2 + .4)], Ht, .8, "Lehmziegel", breite=1.2, abstand=2.2, h=1.2)
            T.stufenzinnen(n, [(-tw / 2 + .4, -t / 2 + .4), (-tw / 2 + .4, t / 2 + dp - .4)], Ht, .8, "Lehmziegel", breite=1.2, abstand=2.2, h=1.2)
            S.vorlage(key, n); keys[key] = Ht
        rot = math.degrees(math.atan2(d[1], d[0]))                       # local x along d, local y = left of d ... outward must be O
        if d[0] * O[1] - d[1] * O[0] < 0: rot += 180.0                    # flip so that local +y points outward
        wx, wy = welt(*p)
        S.setze(f"Stadtmauer_Turm_{len(info['tuerme'])}", key, wx, wy, hoehe_stadt(*p) - .2, rot + TH)
        info["tuerme"].append((float(wx), float(wy)))
    info["mauer"] = dict(haupt=(WALL_W, WALL_S, WALL_E, WALL_N), tuerme=len(tuerme))


# ------------------------------------------------------------------ Ishtar Gate and the lion street
def ischtar(S, info):
    """main gate in the line of the main wall: two towers and the arched passage, glazed blue brick with rows of aurochs
    and mushhushshu (photo panels), rosette friezes. Size 45 x 26 m, height 25 m (data set; assumption), passage 8 m (assumption)."""
    n = Netz(); L, Dg, H, tw, pw = 45.0, 26.0, 25.0, 10.0, 8.0
    z0 = Z0 - 1.0
    for sx in (-1, 1):                                       # towers
        x0, x1 = (sx * (L / 2 - tw), sx * L / 2) if sx > 0 else (-L / 2, -L / 2 + tw)
        n.prisma(sbox(min(x0, x1), -Dg / 2, max(x0, x1), Dg / 2), z0, Z0 + H, "Glasur")
        T.stufenzinnen(n, [(min(x0, x1) + .4, Dg / 2 - .4), (max(x0, x1) - .4, Dg / 2 - .4)], Z0 + H, .9, "Glasur", breite=1.4, abstand=2.4, h=1.5)
        T.stufenzinnen(n, [(min(x0, x1) + .4, -Dg / 2 + .4), (max(x0, x1) - .4, -Dg / 2 + .4)], Z0 + H, .9, "Glasur", breite=1.4, abstand=2.4, h=1.5)
    # middle part with the passage and a pointed-free round arch (brick vault)
    mid = sbox(-L / 2 + tw, -Dg / 2 + 3, L / 2 - tw, Dg / 2 - 3)
    gap = sbox(-pw / 2, -Dg, pw / 2, Dg)
    n.prisma(mid.difference(gap), z0, Z0 + H - 4, "Glasur")
    ab = Z0 + 9.0                                            # springing of the vault
    prof = [(-pw / 2 + pw / 2 * (1 - math.cos(a)), ab + pw / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
    for i in range(len(prof) - 1):                           # vault: soffit facing down, filled above
        (xa, za), (xb, zb) = prof[i], prof[i + 1]
        n.prisma(sbox(min(xa, xb) - .001, -Dg / 2 + 3, max(xa, xb) + .001, Dg / 2 - 3), min(za, zb), Z0 + H - 4, "Glasur", unten=True)
    # decoration on both faces: friezes and photo panels (bulls lower rows, mushhushshu upper rows; Pergamon reconstruction)
    for fy, nv in ((Dg / 2, (0, 1)), (-Dg / 2, (0, -1))):
        for row, (motiv, zz) in enumerate((("Relief_Stier", 3.0), ("Relief_Drache", 8.0), ("Relief_Stier", 13.0), ("Relief_Drache", 18.0))):
            for sx in (-1, 1):
                for k in range(2):
                    cx = sx * (L / 2 - tw / 2) + (k - .5) * 4.4
                    walk = -sx                                    # animals walk towards the passage (assumption)
                    spieg = (walk > 0) != (motiv == "Relief_Stier") if nv[1] > 0 else (walk < 0) != (motiv == "Relief_Stier")
                    T.relieftafel(n, (cx, fy), nv, 3.6, 2.7, Z0 + zz, motiv, spiegel=spieg)
        for zz in (2.0, 7.0, 12.0, 17.0, 22.0):                  # rosette friezes (Fries texture), all across
            for sx in (-1, 1):
                x0, x1 = (L / 2 - tw, L / 2) if sx > 0 else (-L / 2, -L / 2 + tw)
                a, b = (x0, fy + nv[1] * .04), (x1, fy + nv[1] * .04)
                P = [(a[0], a[1], Z0 + zz), (b[0], b[1], Z0 + zz), (b[0], b[1], Z0 + zz + .8), (a[0], a[1], Z0 + zz + .8)]
                if nv[1] > 0: P = [P[1], P[0], P[3], P[2]]            # counter-clockwise seen from outside
                n.flaeche(P, "Fries", W1, [(0, 0), ((x1 - x0) / 2.0, 0), ((x1 - x0) / 2.0, 1), (0, 1)], (0, nv[1], 0))
    # open gate leaves (cedar with bronze bands, Nebuchadnezzar inscription; size assumption), pavement through the passage
    for sx in (-1, 1):
        n.quader(sx * pw / 2 - (.3 if sx > 0 else -.0), sx * pw / 2 + (.0 if sx > 0 else .3), Dg / 2 - 3 - 4.0, Dg / 2 - 3, Z0, Z0 + 8.0, "Holz", (.7, .55, .4))
    n.quader(-pw / 2, pw / 2, -Dg / 2, Dg / 2, Z0 - .6, Z0 + .05, "Pflaster")
    teil_stadt(S, "Ischtartor", n)
    info["tor"] = dict(L=L, D=Dg, H=H, durchgang=pw)


def strasse(n, pts, breite, mat, rand=None, randb=2.0, dz=.06):
    """street surface following the terrain in 5 m pieces (city frame); rand: material of the side strips"""
    for (a, b) in zip(pts[:-1], pts[1:]):
        A, B = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(B - A))
        if L < .1: continue
        d = (B - A) / L; o = np.array([-d[1], d[0]])
        k = max(1, int(L // 5))
        for i in range(k):
            p0, p1 = A + d * (L * i / k), A + d * (L * (i + 1) / k + .05)
            z = hoehe_stadt(*((p0 + p1) / 2)) + dz
            if rand:
                w0 = breite / 2 - randb
                n.prisma(Polygon([p0 - o * w0, p1 - o * w0, p1 + o * w0, p0 + o * w0]), z - .5, z, mat)
                for sg in (-1, 1):
                    q = [p0 + o * sg * w0, p1 + o * sg * w0, p1 + o * sg * breite / 2, p0 + o * sg * breite / 2]
                    n.prisma(Polygon(q).buffer(0), z - .5, z, rand)
            else:
                n.prisma(Polygon([p0 - o * breite / 2, p1 - o * breite / 2, p1 + o * breite / 2, p0 + o * breite / 2]), z - .5, z, mat)


def loewenstrasse(S, info):
    """Koldewey ch. V: two lion friezes of 180 m north of the gate, lions about 2 m long (60 per side), walls 7 m thick;
    paving of limestone 1.05 m (middle) and red breccia 0.66 m (sides). Wall height 9 m and rosette bands: assumption."""
    n = Netz(); t, H, Wst = 7.0, 9.0, 18.0
    (x0, y0), (x1, y1) = LOEWEN
    for sx in (-1, 1):
        cx = sx * (Wst / 2 + t / 2)
        n.prisma(sbox(cx - t / 2, y0, cx + t / 2, y1), Z0 - 1.0, Z0 + H, "Glasur")
        T.stufenzinnen(n, [(cx, y0 + .5), (cx, y1 - .5)], Z0 + H, 1.0, "Glasur", breite=1.4, abstand=2.4, h=1.4)
        face = cx - sx * t / 2; nv = (-sx, 0)
        for i in range(60):
            yc = y0 + (i + .5) * (y1 - y0) / 60
            spieg = (sx > 0)                                    # lions walk towards the gate (south), assumption
            T.relieftafel(n, (face, yc), nv, 2.95, 2.0, Z0 + 1.6, "Relief_Loewe", spiegel=spieg)
        for zz in (.9, 3.75):                                    # rosette bands below and above the lions (assumption after the Pergamon reconstruction)
            a, b = np.array((face - sx * .05, y0)), np.array((face - sx * .05, y1))
            P = [(a[0], a[1], Z0 + zz), (b[0], b[1], Z0 + zz), (b[0], b[1], Z0 + zz + .6), (a[0], a[1], Z0 + zz + .6)]
            if sx > 0: P = [P[1], P[0], P[3], P[2]]                # counter-clockwise seen from the street
            n.flaeche(P, "Fries", W1, [(0, 0), ((y1 - y0) / 2.4, 0), ((y1 - y0) / 2.4, 1), (0, 1)], (-sx, 0, 0))
    strasse(n, [(0, y0), (0, y1)], Wst, "Pflaster", rand="Brekzie")
    teil_stadt(S, "Loewenstrasse", n)


# ------------------------------------------------------------------ temples and palace
def tempel(n, x0, y0, x1, y1, H, hof, cella, eingang, mat="Putz", wand=6.0, vor=2.0):
    """temple of the Neo-Babylonian type: thick outer walls with projections and recesses, one court, cella opposite the entrance.
    hof, cella: boxes (city frame); eingang: (x, y, 'n'|'s'|'e'|'w') gate with towers. Room layout: assumption."""
    outer = sbox(x0, y0, x1, y1)
    gatebox = None
    ex, ey, side = eingang
    if side in "ns":
        gatebox = sbox(ex - 2.0, y1 - wand - 1 if side == "n" else y0 - 1, ex + 2.0, y1 + 1 if side == "n" else y0 + wand + 1)
    else:
        gatebox = sbox(x1 - wand - 1 if side == "e" else x0 - 1, ey - 2.0, x1 + 1 if side == "e" else x0 + wand + 1, ey + 2.0)
    masse = outer.difference(hof).difference(cella.buffer(-1.5))
    n.prisma(masse.difference(gatebox), Z0 - 1.0, Z0 + H, mat)
    n.prisma(masse.intersection(gatebox), Z0 + 6.0, Z0 + H, mat, unten=True)
    T.vorlagen(n, list(outer.exterior.coords)[:-1][::-1] if outer.exterior.is_ccw is False else list(outer.exterior.coords)[:-1], Z0 - 1.0, Z0 + H, mat, breite=1.6, tief=.8, abstand=4.0)
    # cella: hall, roofed, enterable through a door from the court
    cz = cella.buffer(-1.5)
    n.polygon(cz, Z0 + .05, "Brannt")
    n.prisma(cz, Z0 + H - 1.5, Z0 + H, "Lehm", unten=True)
    n.polygon(hof, Z0 + .05, "Brannt")
    # gate towers at the entrance
    for k in (-1, 1):
        if side in "ns":
            yy = y1 if side == "n" else y0
            n.prisma(sbox(ex + k * 2.0 + (0 if k > 0 else -6), yy - (4 if side == "n" else 0) - (0 if side == "n" else 2), ex + k * 2.0 + (6 if k > 0 else 0), yy + (2 if side == "n" else 4)), Z0 - 1.0, Z0 + H + 3, mat)
        else:
            xx = x1 if side == "e" else x0
            n.prisma(sbox(xx - (4 if side == "e" else 2), ey + k * 2.0 + (0 if k > 0 else -6), xx + (2 if side == "e" else 4), ey + k * 2.0 + (6 if k > 0 else 0)), Z0 - 1.0, Z0 + H + 3, mat)
    T.stufenzinnen(n, list(outer.exterior.coords), Z0 + H, .8, mat, breite=1.2, abstand=2.2, h=1.1)


def bauten(S, info):
    # --- South Palace: five courts in an east-west row (Pedersén 2021, pp. 99-107); outer wall, room blocks and heights: assumption
    x0, y0, x1, y1 = SUEDBURG
    n = Netz(); H = 14.0
    courts = []                                              # east -> west
    x = x1 - 8.0
    for name, w, d in (("Ost", 36.0, 61.0), ("Mitte", 36.0, 37.0), ("Haupt", 55.0, 61.0), ("West", 31.0, 33.0), ("Anbau", 31.0, 35.0)):
        cx1 = x; cx0 = x - w; cy1 = y1 - 12.0; cy0 = cy1 - d
        courts.append((name, sbox(cx0, cy0, cx1, cy1))); x = cx0 - 14.0
    thron = sbox(courts[2][1].bounds[0] + 1.5, courts[2][1].bounds[1] - 1.5 - 17.5, courts[2][1].bounds[0] + 1.5 + 51.9, courts[2][1].bounds[1] - 1.5)
    outer = sbox(x0, y0, x1, y1)
    open_ = unary_union([c for _, c in courts])
    masse = outer.difference(open_).difference(thron)
    # doors between the courts (gateways 4 m, passage 6 m high)
    doors = []
    for (na, a), (nb, b) in zip(courts[:-1], courts[1:]):
        yy = (max(a.bounds[1], b.bounds[1]) + min(a.bounds[3], b.bounds[3])) / 2
        doors.append(sbox(b.bounds[2] - .5, yy - 2, a.bounds[0] + .5, yy + 2))
    ec = courts[0][1]; doors.append(sbox(ec.bounds[2] - .5, (ec.bounds[1] + ec.bounds[3]) / 2 - 2.5, x1 + .5, (ec.bounds[1] + ec.bounds[3]) / 2 + 2.5))   # main gate to the processional way (east)
    doors.append(sbox((thron.bounds[0] + thron.bounds[2]) / 2 - 3, thron.bounds[3] - .5, (thron.bounds[0] + thron.bounds[2]) / 2 + 3, thron.bounds[3] + 1.6))  # throne room door
    dd = unary_union(doors)
    n.prisma(masse.difference(dd), Z0 - 1.0, Z0 + H, "Putz")
    n.prisma(masse.intersection(dd), Z0 + 6.0, Z0 + H, "Putz", unten=True)
    T.vorlagen(n, [(x1, y1), (x0, y1), (x0, y0), (x1, y0)], Z0 - 1.0, Z0 + H, "Lehmziegel", breite=2.0, tief=1.0, abstand=6.0)
    T.stufenzinnen(n, [(x0, y1 - .5), (x1, y1 - .5)], Z0 + H, 1.0, "Lehmziegel", breite=1.2, abstand=2.2, h=1.2)
    for c in [c for _, c in courts]:
        n.polygon(c, Z0 + .05, "Brannt")
    # throne room 51.9 x 17.5 m (Pedersén p. 104): hall 18 m high, roofed, glazed facade to the main court (frieze band; assumption)
    tz = thron.buffer(0)
    n.polygon(tz, Z0 + .05, "Brannt")
    wall = tz.buffer(2.5, join_style=2).difference(tz).difference(dd)
    n.prisma(wall, Z0 - 1.0, Z0 + 18.0, "Putz")
    n.prisma(tz.buffer(2.5, join_style=2).difference(tz).intersection(dd), Z0 + 7.0, Z0 + 18.0, "Putz", unten=True)
    n.prisma(tz.buffer(2.5, join_style=2), Z0 + 18.0, Z0 + 18.6, "Lehm", unten=True)
    fx0, fx1, fy = thron.bounds[0], thron.bounds[2], thron.bounds[3] + 2.55
    n.flaeche([(fx1, fy, Z0), (fx0, fy, Z0), (fx0, fy, Z0 + 18.0), (fx1, fy, Z0 + 18.0)], "Glasur", W1, [(0, 0), ((fx1 - fx0) / 1.98, 0), ((fx1 - fx0) / 1.98, 18 / 1.98), (0, 18 / 1.98)], (0, 1, 0))
    for zz in (4.0, 12.0):
        n.flaeche([(fx1, fy + .02, Z0 + zz), (fx0, fy + .02, Z0 + zz), (fx0, fy + .02, Z0 + zz + .9), (fx1, fy + .02, Z0 + zz + .9)], "Fries", W1, [(0, 0), ((fx1 - fx0) / 2.0, 0), ((fx1 - fx0) / 2.0, 1), (0, 1)], (0, 1, 0))
    n.prisma(masse.buffer(-.01), Z0 + H, Z0 + H + .4, "Lehm") if False else None
    teil_stadt(S, "Suedburg", n)
    info["suedburg"] = dict(hoefe=[(a, [round(v, 1) for v in c.bounds]) for a, c in courts], thronsaal=[round(v, 1) for v in thron.bounds])
    # --- Temple of Ninmah (E-mah), OSM footprint; plan: court and cella, white plaster (assumption)
    n = Netz(); a0, b0, a1, b1 = NINMAH
    tempel(n, a0, b0, a1, b1, 10.0, sbox(a0 + 9, b0 + 20, a1 - 9, b1 - 9), sbox(a0 + 6, b0 + 5, a1 - 6, b0 + 18), ((a0 + a1) / 2, b1, "n"))
    teil_stadt(S, "Tempel_Ninmah", n)
    # --- Eniggidrukalamasuma (Nabu sa hare), OSM footprint
    n = Netz(); a0, b0, a1, b1 = NABU
    tempel(n, a0, b0, a1, b1, 9.0, sbox(a0 + 8, b0 + 8, a1 - 8, b1 - 18), sbox(a0 + 6, b1 - 16, a1 - 6, b1 - 5), (a1, (b0 + b1) / 2, "e"))
    teil_stadt(S, "Tempel_Nabu", n)
    # --- Esagila: main temple 86 x 79 m, walls 6-8.3 m, up to 16.5 m high, kisû 2 m (Pedersén 2021, pp. 141-142); east annex 9,170 m² (116 x 79 m)
    ex, ey = ESAGILA
    n = Netz(); H = 16.5
    m0, m1 = ex - 43.0, ex + 43.0; n0, n1 = ey - 39.5, ey + 39.5
    tempel(n, m0, n0, m1, n1, H, sbox(m0 + 26, n0 + 24, m1 - 18, n1 - 24), sbox(m0 + 8, n0 + 22, m0 + 24, n1 - 22), (m1, ey, "e"), mat="Lehmziegel", wand=7.0)
    n.prisma(sbox(m0, n0, m1, n1).buffer(2.0, join_style=2).difference(sbox(m0, n0, m1, n1)).difference(sbox(m1 - 1, ey - 2.5, m1 + 3, ey + 2.5)), Z0 - 1.0, Z0 + 3.0, "Brannt")   # kisû
    tempel(n, m1 + 4, n0, m1 + 120, n1, 12.0, sbox(m1 + 18, n0 + 14, m1 + 106, n1 - 14), sbox(m1 + 6, n0 + 30, m1 + 14, n1 - 30), (m1 + 120, ey, "e"), mat="Lehmziegel", wand=6.0)
    teil_stadt(S, "Esagila", n)
    info["esagila"] = dict(haupt=[m0, n0, m1, n1], anbau=[m1 + 4, n0, m1 + 120, n1])
    # --- Etemenanki: terraces after Pedersén 2024, buttressed faces (assumption), triple stair on the south side (assumption), temple on top
    cx, cy = ETEMEN
    n = Netz()
    breiten = [91.5, 80.5, 71.0, 61.5, 51.2, 40.3]; hoehen = [28.2, 9.5, 8.8, 8.8, 8.8, 8.1]
    zb = Z0 - .5
    for i, (bw, hh) in enumerate(zip(breiten, hoehen)):
        q = sbox(cx - bw / 2, cy - bw / 2, cx + bw / 2, cy + bw / 2)
        n.prisma(q, zb, zb + hh, "Lehmziegel" if i else "Brannt", matoben="Lehm")
        T.vorlagen(n, list(q.exterior.coords)[:-1], zb, zb + hh - .3, "Lehmziegel" if i else "Brannt", breite=1.8, tief=.7, abstand=4.2)
        zb += hh
    tb, th = 28.5, 20.4
    tq = sbox(cx - tb / 2, cy - tb / 2, cx + tb / 2, cy + tb / 2)
    door = sbox(cx - 2, cy - tb / 2 - 1, cx + 2, cy - tb / 2 + 3)
    n.prisma(tq.difference(tq.buffer(-3.0)).difference(door), zb, zb + th, "Glasur")
    n.prisma(tq.difference(tq.buffer(-3.0)).intersection(door), zb + 6, zb + th, "Glasur", unten=True)
    n.prisma(tq, zb + th, zb + th + .8, "Gold", unten=True)
    n.polygon(tq.buffer(-3.0), zb + .05, "Brannt")
    T.stufenzinnen(n, list(tq.exterior.coords), zb + th + .8, .8, "Glasur", breite=1.3, abstand=2.4, h=1.4)
    # stairs: central stair perpendicular to the south face up to the first terrace, two side stairs along the face
    s0 = cy - breiten[0] / 2; top = Z0 - .5 + hoehen[0]
    for k in range(60):
        f = (k + 1) / 60
        n.quader(cx - 4.5, cx + 4.5, s0 - 58 + k * 58 / 60, s0 - 58 + (k + 1) * 58 / 60 + .01, Z0 - .5, Z0 - .5 + f * hoehen[0], "Brannt")
    for sg in (-1, 1):
        for k in range(46):
            f = (k + 1) / 46
            xa = cx + sg * (45.0 - k * 38.0 / 46); xb = cx + sg * (45.0 - (k + 1) * 38.0 / 46)
            n.quader(min(xa, xb), max(xa, xb) + .01, s0 - 8.0, s0, Z0 - .5, Z0 - .5 + f * hoehen[0], "Brannt")
    teil_stadt(S, "Etemenanki", n)
    # precinct: walls with projections and recesses, rooms in most places (Pedersén p. 153); gates and room depth: assumption
    n = Netz(); tw_, rw = 9.0, 14.0
    P = sbox(cx - TEMENOS[0] / 2, cy - TEMENOS[1] / 2, cx + TEMENOS[0] / 2, cy + TEMENOS[1] / 2)
    ringw = P.difference(P.buffer(-tw_, join_style=2)); rooms = P.buffer(-tw_, join_style=2).difference(P.buffer(-tw_ - rw, join_style=2))
    gates = unary_union([sbox(P.bounds[2] - tw_ - rw - 1, cy - 5, P.bounds[2] + 1, cy + 5), sbox(cx - 5, P.bounds[3] - tw_ - rw - 1, cx + 5, P.bounds[3] + 1), sbox(cx - 5, P.bounds[1] - 1, cx + 5, P.bounds[1] + tw_ + rw + 1)])
    n.prisma(ringw.difference(gates), Z0 - 1.0, Z0 + 12.0, "Lehmziegel")
    n.prisma(ringw.intersection(gates), Z0 + 7.0, Z0 + 12.0, "Lehmziegel", unten=True)
    n.prisma(rooms.difference(gates), Z0 - 1.0, Z0 + 7.5, "Putz")
    T.vorlagen(n, list(P.exterior.coords)[:-1], Z0 - 1.0, Z0 + 12.0, "Lehmziegel", breite=2.0, tief=1.0, abstand=5.0)
    T.stufenzinnen(n, list(P.exterior.coords), Z0 + 12.0, .9, "Lehmziegel", breite=1.2, abstand=2.2, h=1.2)
    teil_stadt(S, "Etemenanki_Bezirk", n)
    info["temenos"] = [round(v, 1) for v in P.bounds]
    # --- bridge: six piers 21 x 9 m, 9 m apart, baked brick with asphalt (Pedersén 2021, pp. 203-204); deck of timber (assumption)
    rx = river_x(BRUECKE_Y); n = Netz()
    xs = [rx - 58.5 + 9 * (2 * i + 1) for i in range(6)]
    for px in xs:
        q = Polygon([(px - 4.5, BRUECKE_Y - 8), (px, BRUECKE_Y - 10.5), (px + 4.5, BRUECKE_Y - 8), (px + 4.5, BRUECKE_Y + 8), (px, BRUECKE_Y + 10.5), (px - 4.5, BRUECKE_Y + 8)])
        n.prisma(q, WATER_Z - 3.0, Z0 + .3, "Brannt")
    for ax in (rx - 63.0, rx + 63.0):
        n.prisma(sbox(ax - 6, BRUECKE_Y - 12, ax + 6, BRUECKE_Y + 12), WATER_Z - 3.0, Z0 + .3, "Brannt")
    n.quader(rx - 60, rx + 60, BRUECKE_Y - 4.5, BRUECKE_Y + 4.5, Z0 + .3, Z0 + .7, "Holz", (.75, .62, .5), unten=True)
    for sg in (-1, 1):
        n.quader(rx - 60, rx + 60, BRUECKE_Y + sg * 4.5 - .15, BRUECKE_Y + sg * 4.5 + .15, Z0 + .7, Z0 + 1.7, "Holz", (.7, .58, .46))
    teil_stadt(S, "Euphratbruecke", n)
    info["bruecke"] = dict(x=rx, y=BRUECKE_Y, pfeiler=len(xs))
    # --- streets: processional way paved (brick 10.2 m with stone slabs; Pedersén p. 222), rest unpaved
    n = Netz()
    strasse(n, PROZ, 12.0, "Pflaster", rand="Brekzie", randb=1.0)
    strasse(n, [(river_x(BRUECKE_Y - 0) + 66, BRUECKE_Y), (-600, BRUECKE_Y)], 12.0, "Pflaster")
    teil_stadt(S, "Strasse_Prozession", n)
    # quay walls of baked brick along the east bank by the palace and the precinct (assumption)
    n = Netz()
    for y_a, y_b in ((60, -300), (-560, -980), (-990, -1500)):
        pts = [(river_x(y) + RIVER_W / 2 + 1.5, y) for y in np.linspace(y_a, y_b, 30)]
        for a, b in zip(pts[:-1], pts[1:]):
            q = LineString([a, b]).buffer(1.5, cap_style=2)
            n.prisma(q, WATER_Z - 3, Z0 + .6, "Brannt")
    teil_stadt(S, "Kaimauer", n)


# ------------------------------------------------------------------ houses
def sperrflaechen():
    """areas without houses (city frame)"""
    x0, y0, x1, y1 = SUEDBURG
    cx, cy = ETEMEN
    ex, ey = ESAGILA
    s = [sbox(x0, y0, x1, y1).buffer(12),
         sbox(cx - TEMENOS[0] / 2, cy - TEMENOS[1] / 2, cx + TEMENOS[0] / 2, cy + TEMENOS[1] / 2).buffer(14),
         sbox(ex - 45, ey - 42, ex + 125, ey + 42).buffer(16),
         sbox(*NINMAH).buffer(10), sbox(*NABU).buffer(10),
         RIVER_LINE.buffer(RIVER_W / 2 + 35),
         LineString(PROZ).buffer(14), LineString([(river_x(BRUECKE_Y), BRUECKE_Y), (-125, BRUECKE_Y)]).buffer(14),
         Point(GATE).buffer(60)]
    inner = sbox(WALL_W + 20, WALL_S + 20, WALL_E - 20, WALL_N - 20)
    return inner, unary_union(s)


def boden_haus(x, y, W):
    """floor level of a house: 0.05 m above the highest terrain point of the lot (walls reach 0.6 m below the floor)"""
    return max(hoehe_stadt(x + a, y + b) for a in (0, W / 2, W) for b in (0, T.HAUS_D / 2, T.HAUS_D)) + .05


def haeuser(S, info, plants):
    """blocks of two rows of lots (depth 28 m), streets 8 m, main streets 12 m every 4th block (assumption on the grid);
    east part: three of four blocks built, the fourth a garden; west part: one of four blocks built (assumption; the western city is little excavated)"""
    inner, sperr = sperrflaechen()
    bx, by, st, stH = 112.0, 2 * T.HAUS_D, 8.0, 12.0
    typen = {}
    for i, W in enumerate(T.HAUS_W):
        for side in "sn":
            h, d, inf = T.hofhaus(W, strasse=side, seed=i * 2 + (side == "n"))
            S.vorlage(f"H{i}{side}", h); S.vorlage(f"D{i}{side}", d); typen[(i, side)] = inf
    nh = 0; gard = 0
    gx0, gy0 = WALL_W + 20, WALL_N - 20
    j = 0; y = gy0
    weights = np.array([.05, .10, .18, .25, .22, .20])     # small to large houses (assumption; Merkes 330-1,900 m²)
    lots = []
    while y - by > WALL_S + 20:
        pitch_y = by + (stH if j % 4 == 3 else st)
        x = gx0; i = 0
        while x + bx < WALL_E - 20:
            pitch_x = bx + (stH if i % 4 == 3 else st)
            blk = sbox(x, y - by, x + bx, y)
            west = x + bx / 2 < river_x(y - by / 2)
            if inner.contains(blk) and not blk.intersects(sperr):
                if (west and (i + j) % 4 != 0) or (not west and (i * 3 + j) % 4 == 0):
                    plants.append(("garten", blk)); gard += 1
                else:
                    for row, side, yy in ((0, "n", y - T.HAUS_D), (1, "s", y - by)):
                        xx = x
                        while True:
                            k = int(rng.choice(6, p=weights)); W = T.HAUS_W[k]
                            if xx + W > x + bx + .01:
                                rest = x + bx - xx
                                cand = [kk for kk, w in enumerate(T.HAUS_W) if w <= rest + .01]
                                if not cand: break
                                k = max(cand); W = T.HAUS_W[k]
                            lots.append((xx, yy, k, side)); xx += W
            elif inner.contains(blk) and blk.intersects(sperr):
                # partly blocked block: lots one by one
                for side, yy in (("n", y - T.HAUS_D), ("s", y - by)):
                    xx = x
                    while xx < x + bx - 11.9:
                        k = int(rng.choice(6, p=weights)); W = T.HAUS_W[k]
                        if xx + W > x + bx: k = 0; W = T.HAUS_W[0]
                        lot = sbox(xx, yy, xx + W, yy + T.HAUS_D)
                        if inner.contains(lot) and not lot.intersects(sperr): lots.append((xx, yy, k, side))
                        xx += W
            x += pitch_x; i += 1
        y -= pitch_y; j += 1
    for (xx, yy, k, side) in lots:
        zb = boden_haus(xx, yy, T.HAUS_W[k])
        wx, wy = welt(xx, yy)
        S.setze(f"Haus_{nh}", f"H{k}{side}", wx, wy, zb, TH)
        S.setze(f"Dach_{nh}", f"D{k}{side}", wx, wy, zb, TH)
        nh += 1
    info["haeuser"] = dict(anzahl=nh, gaerten=gard, lots=[(round(a, 1), round(b, 1), int(c), s) for a, b, c, s in lots])
    return lots


# ------------------------------------------------------------------ plants
def pflanzen(S, info, plants, lots):
    keys = []
    for k in range(6): S.vorlage(f"Palme{k}", T.palme(100 + k)); keys.append(f"Palme{k}")
    for k in range(3): S.vorlage(f"Pappel{k}", T.pappel(200 + k))
    for k in range(3): S.vorlage(f"Tamariske{k}", T.tamariske(300 + k))
    for k in range(3): S.vorlage(f"Schilf{k}", T.halme(400 + k, zelle=(1, 1), g=1.6, k=5, breit=.6))
    inner, sperr = sperrflaechen()
    hausfl = unary_union([sbox(x, y, x + T.HAUS_W[k], y + T.HAUS_D) for x, y, k, s in lots]).buffer(1.5) if lots else Polygon()
    bauflaechen = unary_union([hausfl, sperr.difference(RIVER_LINE.buffer(RIVER_W / 2 + 35)).buffer(-8), sbox(WALL_W - 40, WALL_N - 30, WALL_E + 40, WALL_N + 30), sbox(WALL_W - 40, WALL_S - 30, WALL_E + 40, WALL_S + 30),
                               sbox(WALL_W - 30, WALL_S - 30, WALL_W + 30, WALL_N + 30), sbox(WALL_E - 30, WALL_S - 30, WALL_E + 30, WALL_N + 30)])
    cnt = dict(palme=0, pappel=0, tamariske=0, schilf=0)
    def setz(kind, key, xp, yp, rot=None):
        if bauflaechen.contains(Point(xp, yp)) or RIVER_POLY.buffer(-1).contains(Point(xp, yp)): return False
        wx, wy = welt(xp, yp)
        S.setze(f"Baum_{kind}_{sum(cnt.values())}", key, wx, wy, hoehe_stadt(xp, yp), float(rng.uniform(0, 360)) if rot is None else rot)
        cnt[kind] += 1; return True
    # gardens in the west part: rows of palms (assumption)
    for kind, blk in plants:
        x0, y0, x1, y1 = blk.bounds
        for xx in np.arange(x0 + 8, x1 - 6, 19.0):
            for yy in np.arange(y0 + 8, y1 - 6, 19.0):
                setz("palme", keys[int(rng.integers(6))], xx + rng.normal(0, 1.2), yy + rng.normal(0, 1.2))
    # palm groves outside the walls and along the river (assumption: date palms dominate the landscape)
    for _ in range(2200):
        xp, yp = rng.uniform(WALL_W - 900, WALL_E + 700), rng.uniform(WALL_S - 900, WALL_N + 700)
        if sbox(WALL_W - 40, WALL_S - 40, WALL_E + 40, WALL_N + 40).contains(Point(xp, yp)): continue
        if abs(xp) < 40 and 0 < yp < 260: continue                     # lion street and approach
        if (int((xp + 5000) // 260) + int((yp + 5000) // 200)) % 3 == 0: continue   # open fields between the groves
        setz("palme", keys[int(rng.integers(6))], xp, yp)
    # banks: poplars, tamarisks, reeds
    for yp in np.arange(WALL_N + 600, WALL_S - 600, -6.0):
        for sg in (-1, 1):
            xb = river_x(yp) + sg * (RIVER_W / 2 + rng.uniform(1, 14))
            r = rng.random()
            if r < .10: setz("pappel", f"Pappel{rng.integers(3)}", xb + sg * rng.uniform(4, 16), yp)
            elif r < .22: setz("tamariske", f"Tamariske{rng.integers(3)}", xb + sg * rng.uniform(2, 10), yp)
            if rng.random() < .7: setz("schilf", f"Schilf{rng.integers(3)}", river_x(yp) + sg * (RIVER_W / 2 - rng.uniform(-1, 3)), yp, 0.0)
    # palms in the courts of the palace and in the precinct (assumption)
    info["pflanzen"] = cnt


# ------------------------------------------------------------------ main
def main():
    S = Szene(); info = dict(tuerme=[])
    gelaende(S)
    mauern(S, info)
    ischtar(S, info)
    loewenstrasse(S, info)
    bauten(S, info)
    plants = []
    lots = haeuser(S, info, plants)
    pflanzen(S, info, plants, lots)
    tri_all, tri_u, nodes = S.zaehle()                 # instanced total, unique, nodes
    size = S.schreibe(OUT)
    info.update(dreiecke_einzigartig=tri_u, dreiecke_gesamt=tri_all, knoten=nodes, glb_bytes=size)
    rep = {k: v for k, v in info.items() if k not in ("tuerme",)}
    rep["haeuser"] = {k: v for k, v in info["haeuser"].items() if k != "lots"}
    json.dump(info, open(os.path.join(CITY, "daten", "stufe_d_bericht.json"), "w"), ensure_ascii=False, default=float)
    print(json.dumps(rep, ensure_ascii=False, default=float, indent=1)[:2500])


if __name__ == "__main__":
    main()
