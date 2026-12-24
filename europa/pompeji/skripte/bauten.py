"""Public buildings, city wall, gates, tombs, plants. Dimensions: daten/recherche (bauwerke.csv, hoehen_saeulen.md, mauer_tuerme_tore.md).
Values without a source are assumptions; object names ending in _RW mark buildings whose upper parts are mostly assumed."""
import math, random
import numpy as np
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
import grundriss as G
from grundriss import fr, dims, g1, ground
from kit import Frame, polys
WHITE, STUCK, TUFF, KALK, ROT, TILE, LAVA, MARM = "#e2dac9", "#ddd3bf", "#a39d92", "#d2c3a0", "#8d2f22", "#c58862", "#8b8984", "#ebe6dc"
P15 = math.tan(math.radians(15))

def arch(x0, x1, z0, h, n=12):
    """opening polygon in (s, z) with a round arch; h = height of the crown"""
    r = (x1 - x0) / 2; m = (x0 + x1) / 2; zs = z0 + h - r
    return Polygon([(x0, z0), (x1, z0)] + [(m + r * math.cos(math.pi * i / n), zs + r * math.sin(math.pi * i / n)) for i in range(n + 1)])
def wall(K, name, mat, F, a0, b0, a1, b1, z0, z1, th, col, holes=(), off=0.):
    p0, p1 = F.xy(a0, b0), F.xy(a1, b1); l = math.dist(p0, p1); s = box(0, z0, l, z1)
    if holes: s = s.difference(unary_union(list(holes)))
    K.panel(name, mat, p0, p1, s, th, col, off)
def bx(K, name, mat, F, a0, a1, b0, b1, z0, z1, col, bottom=False, top=None): K.prism(name, mat, F.rect(a0, a1, b0, b1), z0, z1, col, top=top, bottom=bottom)
def stairs(K, name, mat, F, a0, a1, b0, b1, z0, z1, col, n=None):
    """steps rising from a1 (low) to a0 (high)"""
    n = n or max(1, round((z1 - z0) / .22))
    for i in range(n): x = a0 + (a1 - a0) * (n - i) / n; bx(K, name, mat, F, min(a0, x), max(a0, x), b0, b1, z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n, col)
def gable(K, name, F, a0, a1, b0, b1, z, col, over=.5, pitch=P15, tymp="putz", tcol=STUCK, mat="dach", th=.16):
    """gable roof, ridge along a; b0 < b1"""
    m = (b0 + b1) / 2; w = (b1 - b0) / 2; zr = z + pitch * w
    for sg in (-1, 1):
        K.plane_roof(name + "_Dach", F.rect(a0 - over, a1 + over, *sorted((m, m + sg * (w + over)))), lambda x, y, sg=sg: zr - pitch * sg * (F.inv(x, y)[1] - m), col, th, mat)
    for a, s in ((a0 + .25, 1), (a1 - .25, -1)):
        q = [F.p(a, b0, z), F.p(a, b1, z), F.p(a, m, zr - .1)]; K.face(name + "_Dachgiebel", tymp, q, tcol); K.face(name + "_Dachgiebel", tymp, q[::-1], tcol)
    for a in np.arange(a0 - over, a1 + over, .9):    # ridge tiles
        K.face(name + "_Dach", mat, [F.p(a, m - .18, zr - .02), F.p(a, m, zr + .14), F.p(a + .86, m, zr + .14), F.p(a + .86, m - .18, zr - .02)], col); K.face(name + "_Dach", mat, [F.p(a, m, zr + .14), F.p(a, m + .18, zr - .02), F.p(a + .86, m + .18, zr - .02), F.p(a + .86, m, zr + .14)], col)
def entab(K, name, F, a0, a1, b0, b1, z, h, w, col=WHITE, mat="marmor", triglyph=0.):
    """ring beam (architrave, frieze, cornice) around a rectangle of column axes"""
    R = lambda e: F.rect(a0 - e, a1 + e, b0 - e, b1 + e)
    I = R(-w / 2); K.prism(name, mat, R(w / 2).difference(I), z, z + h * .42, col, bottom=True); K.prism(name, mat, R(w / 2 - .05).difference(I), z + h * .42, z + h * .8, col); K.prism(name, mat, R(w / 2 + .28).difference(I), z + h * .8, z + h, col, bottom=True)
    if triglyph:
        e = w / 2 - .02
        for (p, q) in (((a0, b0 - e), (a1, b0 - e)), ((a1 + e, b0), (a1 + e, b1)), ((a1, b1 + e), (a0, b1 + e)), ((a0 - e, b1), (a0 - e, b0))):
            l = math.dist(p, q); n = max(1, round(l / triglyph)); u = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
            for i in range(n + 1): a, b = p[0] + u[0] * l * i / n, p[1] + u[1] * l * i / n; bx(K, name, mat, F, a - .16 * abs(u[0]) - .05 * abs(u[1]), a + .16 * abs(u[0]) + .05 * abs(u[1]), b - .16 * abs(u[1]) - .05 * abs(u[0]), b + .16 * abs(u[1]) + .05 * abs(u[0]), z + h * .42, z + h * .8, "#b8c0c6")
def ringpts(a0, a1, b0, b1, na, nb):
    """column axes on a rectangle: na on the long sides (corners included), nb on the short sides"""
    P = [(a0 + (a1 - a0) * i / (na - 1), b) for i in range(na) for b in (b0, b1)] + [(a, b0 + (b1 - b0) * j / (nb - 1)) for j in range(1, nb - 1) for a in (a0, a1)]
    return P
def cols(K, name, order, h, d, F, pts, z, col=WHITE, foot=None, mat="marmor", **k):
    for a, b in pts: x, y = F.xy(a, b); K.column(order, h, d, x, y, z(x, y) if callable(z) else z, F.rot, col, foot, name, mat, **k)
gz = lambda dz: (lambda x, y: ground(x, y) + dz)

def portico(K, name, p0, p1, depth, h, d, order="dorisch", step=2.6, floor=.3, col=STUCK, foot=None, upper=None, back=True, mat="putz_s", wmat="putz", paint=("#8d2f22", "#d9b25c", "#eee6d3"), ends=True, eh=.55, tile=TILE, floorcol="#cfc6b4", backh=None):
    """colonnade along p0 -> p1 with the hall on the right; follows the ground slope"""
    p0, p1 = p1, p0
    l = math.dist(p0, p1); az = math.degrees(math.atan2(p1[0] - p0[0], p1[1] - p0[1])); F = Frame(p0[0], p0[1], az); A = lambda dz: gz(floor + dz)
    K.drape(name, "travertin", F.rect(-.5, l + .5, -depth, .5), gz(floor), floorcol, 10); K.sides(name, "tuff", F.rect(-.5, l + .5, -depth, .5), gz(-.3), gz(floor), "#b9b3a6")
    n = max(1, round(l / step)); pts = [(l * i / n, 0) for i in range(n + 1)]; f0 = lambda x, y: float(ground(np.array(x), np.array(y))) + floor
    cols(K, name, order, h, d, F, pts, f0, col, foot, mat)
    def beam(z, hh):
        for i in range(n):
            q = F.rect(l * i / n - (.25 if i == 0 else 0), l * (i + 1) / n + (.25 if i == n - 1 else 0), -d * .5, d * .5); K.prism(name, mat.replace("_s", ""), q, A(z), A(z + hh * .55), col, bottom=True); K.prism(name, mat.replace("_s", ""), q.buffer(.07, join_style="mitre"), A(z + hh * .55), A(z + hh), col, bottom=True)
    beam(h, eh); zt = h + eh; bh = zt + .27 * depth
    if upper:
        K.drape(name, "holz", F.rect(0, l, -depth, 0), A(zt - .05), "#7a5f45", 10); cols(K, name, upper[0], upper[1], upper[2], F, pts, lambda x, y: f0(x, y) + zt, col, None, mat); beam(zt + upper[1], eh * .8)
        for i in range(n): bx(K, name, "holz", F, l * i / n, l * (i + 1) / n, -.05, .05, A(zt + .85), A(zt + .95), "#8a6a48", bottom=True)
        zt += upper[1] + eh * .8; bh = zt + .27 * depth
    if back:
        for i in range(int(math.ceil(l / 8))):
            q = LineString([F.xy(min(l, i * 8), -depth), F.xy(min(l, i * 8 + 8), -depth)]).buffer(.25, cap_style="flat")
            for lo, hi, c in ((-.8 - floor, 1.0, paint[0]), (1.0, 2.6, paint[1]), (2.6, bh, paint[2])): K.prism(name, wmat, q, A(lo), A(hi), c)
    m = max(1, int(l // 12))
    for i in range(m):                               # roof in sections that follow the slope
        a0, a1 = l * i / m - (.4 if i == 0 else 0), l * (i + 1) / m + (.4 if i == m - 1 else 0); c = F.xy((a0 + a1) / 2, 0); z = f0(*c) + zt; c1 = F.xy(a1, 0); s = (f0(*c1) + zt - z) / max(a1 - (a0 + a1) / 2, .1)
        K.plane_roof(name + "_Dach", F.rect(a0, a1, -depth - .3, .55), lambda x, y: z + s * (F.inv(x, y)[0] - (a0 + a1) / 2) - .27 * F.inv(x, y)[1], tile)
    return F, l

def temple(K, name, F, L, W, zg, ph, nf, sides, order, h, d, cella, stair, col=WHITE, base="#d8cfbd", roof=TILE, ccol="#e9e2d2", door=2.2, inner=None, peri=False, stairw=None, ov=.35, mat="marmor", tri=0.):
    """podium temple: front at a = +L/2, stairs beyond it; cella = (a0, a1, half width); sides = a positions of further columns along the sides"""
    f = L / 2; w = W / 2; sw = stairw or w - .6; e = d * .75
    bx(K, name, "tuff", F, -f - .25, f + .1, -w - .25, w + .25, zg - 1.5, zg + .35, base); bx(K, name, mat, F, -f, f, -w, w, zg + .35, zg + ph - .22, base); bx(K, name, mat, F, -f - .2, f + .1, -w - .2, w + .2, zg + ph - .22, zg + ph, base, bottom=True)
    if stair:
        stairs(K, name, mat, F, f, f + stair, -sw, sw, zg - .1, zg + ph, "#ddd5c4")
        for s in (-1, 1): bx(K, name, mat, F, f, f + stair * .8, s * sw, s * (sw + .55), zg - .3, zg + ph, base) if s > 0 else bx(K, name, mat, F, f, f + stair * .8, -sw - .55, -sw, zg - .3, zg + ph, base)
    z = zg + ph; bf = w - e; pts = [(f - e, -bf + 2 * bf * i / (nf - 1)) for i in range(nf)] + [(a, s * bf) for a in sides for s in (-1, 1)]
    if peri: pts += [(-f + e, -bf + 2 * bf * i / (nf - 1)) for i in range(nf)]
    cols(K, name, order, h, d, F, pts, z, col, None, mat)
    c0, c1, cw = cella; H = h + .02; zc = z + H
    for s in (-1, 1):
        q = (c0, s * cw, c1, s * cw) if s < 0 else (c1, s * cw, c0, s * cw); wall(K, name, "putz", F, *q, z, zc, .6, ccol, off=-.6 if False else 0)
    wall(K, name, "putz", F, c0, cw, c0, -cw, z, zc, .6, ccol); dh = min(h * .72, door * 2.1); wall(K, name, "putz", F, c1, -cw, c1, cw, z, zc, .6, ccol, [box(cw - door / 2, z - .1, cw + door / 2, z + dh)])
    for s in (-1, 1): K.panel(name, "holz", F.xy(c1 - .3, s * door / 2), F.xy(c1 - .3 - door / 2 * .9, s * (door / 2 + .1)), box(0, z, door / 2, z + dh - .05), .08, "#6e4b2e")
    K.flat(name, "mosaik", F.rect(c0, c1, -cw, cw), z + .02, "#cfc9bd")
    for s in (-1, 1): K.face(name, "putz", [F.p(c0 + .7, s * (cw - .62), z), F.p(c1 - .7, s * (cw - .62), z), F.p(c1 - .7, s * (cw - .62), z + 1.1), F.p(c0 + .7, s * (cw - .62), z + 1.1)][::-s], ROT)
    if inner: inner(z)
    entab(K, name, F, -f + e, f - e, -bf, bf, zc, h * .2, d * .95, col, mat, tri); K.flat(name + "_Decke", "holz", F.rect(-f + e, f - e, -bf, bf), zc + h * .18, "#8b6f50", up=False)
    gable(K, name, F, -f + e - .3, f - e + .3, -bf - .3, bf + .3, zc + h * .2, roof, ov, tcol=col, tymp=mat)
    return z

def statue(K, x, y, z, rot=0, sc=1., base=1.2, mat="marmor"):
    K.prism("Statue", mat, box(x - .4 * sc, y - .4 * sc, x + .4 * sc, y + .4 * sc), z - .2, z + base, "#ddd6c8"); K.put("statue", x, y, z + base, rot, sc)
def rider(K, F, a, b, z, base=1.6):
    bx(K, "Reiterstatue", "marmor", F, a - 1.1, a + 1.1, b - .55, b + .55, z - .2, z + base, "#ddd6c8"); K.put("pferd", *F.xy(a, b), z + base, F.rot)

def forum(K):
    F = fr("F01"); n = "Forum"; zf = gz(.05)
    K.drape(n + "_Pflaster", "travertin", F.rect(-80, 77.5, -17.7, 25), zf, "#b9b09c", 10)
    # halls: east (older tuff columns, stuccoed), south, west (new travertine); two storeys Doric below, Ionic above
    up = ("ionisch", 2.9, .5); P = lambda a, b: F.xy(a, b); st = dict(depth=4.0, h=3.6, d=.72, step=2.35, floor=.42, upper=up, eh=.65)
    portico(K, n + "_Halle_Ost", P(71, -13.6), P(-37, -13.6), back=False, col="#e4ddcd", mat="putz_s", **st)
    portico(K, n + "_Halle_Sued", P(71.4, 20.6), P(71.4, -13.4), back=False, col="#e4ddcd", mat="putz_s", **{**st, "depth": 5.6})
    portico(K, n + "_Halle_West", P(-40, 20.6), P(71, 20.6), back=True, col="#e8e0cf", mat="travertin_s", paint=("#a89a80", "#dcd3c0", "#e6dfce"), **st)
    # statue bases (positions along the halls: assumption)
    for i, a in enumerate(np.linspace(-30, 60, 10)):
        x, y = F.xy(a, 17.6); (rider(K, Frame(x, y, F.az - 90), 0, 0, g1(x, y), 1.5) if i % 2 == 0 else statue(K, x, y, g1(x, y), F.rot + math.pi / 2, 1.1))
    for a in np.linspace(-20, 55, 6): x, y = F.xy(a, -10.8); statue(K, x, y, g1(x, y), F.rot - math.pi / 2, 1.1)
    for b, w in ((-6, 3), (4, 4.6), (14, 3)): bx(K, n + "_Basis", "marmor", F, 60, 64, b - w / 2, b + w / 2, gz(0), gz(2.2), "#d9d1c0")
    rider(K, F, 62, 4, g1(*F.xy(62, 4)) + 2.2, .3)
    bx(K, n + "_Rednertribuene", "travertin", F, 14, 20, 17, 20, gz(0), gz(1.4), "#d8cfbb")
    # Temple of Jupiter
    J = Frame(*F.xy(-61.2, 4.3), 157.5); z0 = g1(J.x, J.y) - .2; nm = "Jupitertempel"
    def inn(z):
        for i in range(8):
            for s in (-1, 1): x, y = J.xy(-9.6 + i * 1.75, s * 3.5); K.column("ionisch", 4.5, .55, x, y, z, J.rot, WHITE, None, nm); K.column("korinthisch", 3.5, .42, x, y, z + 4.75, J.rot, WHITE, None, nm)
        for s in (-1, 1): bx(K, nm, "marmor", J, -9.9, 3.0, s * 3.5 - .28, s * 3.5 + .28, z + 4.5, z + 4.75, WHITE, True)
        bx(K, nm, "marmor", J, -14.2, -10.8, -4.6, 4.6, z, z + 3.45, "#cfc6b5")
        for b in (-3, 0, 3): K.put("sitzend", *J.xy(-12.6, b), z + 3.45, J.rot, 1.7 if b == 0 else 1.35)
    temple(K, nm, J, 30., 16.6, z0, 3.0, 6, [10.6, 7.3, 4.6], "korinthisch", 8.53, .98, (-14.6, 3.4, 7.2), 5.9, inner=inn, door=4.46, col="#efe9dd", roof="#cf9670", stairw=5.2)
    for s in (-1, 1): bx(K, nm, "marmor", J, 15, 20.5, s * 7 - 1.4, s * 7 + 1.4, z0 - .3, z0 + 2.6, "#ddd5c4"); K.put("pferd", *J.xy(18, s * 7), z0 + 2.6, J.rot)
    bx(K, nm + "_Altar", "marmor", F, -34, -31, 2, 6.5, gz(0), gz(1.2), "#ddd5c4")
    honor(K, "Bogen_Nordwest", Frame(*F.xy(-47.9, 15.8), F.az), 7.5, 2.2, 8.2, 3.4, 5.4)
    honor(K, "Ehrenbogen_Nordost", Frame(float(G.B["F16"]["x_m"]), float(G.B["F16"]["y_m"]), 161), 10.1, 2.6, 9.4, 4.4, 6.8, True)
    honor(K, "Caligulabogen", Frame(float(G.B["F17"]["x_m"]), float(G.B["F17"]["y_m"]), 154), 6.2, 2.4, 7.6, 3.6, 5.2, True)
    # Mensa ponderaria
    M = Frame(*F.xy(-11.2, 25.2), 153); z = g1(M.x, M.y) + .4; bx(K, "Mensa_ponderaria", "travertin", M, -1.2, 1.2, -.3, .3, z + .6, z + .85, "#d8d0c0", True); bx(K, "Mensa_ponderaria", "travertin", M, -1.1, -.7, -.25, .25, z, z + .6, "#d8d0c0"); bx(K, "Mensa_ponderaria", "travertin", M, .7, 1.1, -.25, .25, z, z + .6, "#d8d0c0")
    # wall behind the west hall where the granary stood later (assumption)
    H = fr("F13"); l, b = dims("F13"); z = g1(H.x, H.y); wall(K, "Forum_Rueckbau_RW", "putz", H, -l / 2, -b / 2, l / 2, -b / 2, z - .5, z + 5, .5, STUCK); wall(K, "Forum_Rueckbau_RW", "putz", H, l / 2, b / 2, -l / 2, b / 2, z - .5, z + 5, .5, STUCK); gable(K, "Forum_Rueckbau_RW", H, -l / 2, l / 2, -b / 2, b / 2, z + 5, TILE)
    # civic halls (older halls on the same plots: simple, assumption) and Comitium
    for i, nm in (("F10", "Kurie_RW"), ("F11", "Tabularium_RW"), ("F12", "Duumviri_RW")):
        H = fr(i, float(G.B[i]["ausrichtung_azimut_grad"]) + 180); l, b = dims(i); z = g1(H.x, H.y) + .4; a, c = l / 2 - .3, b / 2 - .2; hh = 8.4
        apse = i != "F10"; bx(K, nm, "tuff", H, -a, a, -c, c, z - 2.5, z, "#c9c1b0"); K.flat(nm, "mosaik", H.rect(-a, a, -c, c), z + .02, "#d3cbbb")
        for s in (-1, 1): wall(K, nm, "putz", H, *((-a, -c, a, -c) if s < 0 else (a, c, -a, c)), z, z + hh, .7, "#e2d9c6", [arch(p, p + 1.3, z + 4.6, 2.2) for p in np.arange(2.2, 2 * a - 2, 3.4)])
        wall(K, nm, "putz", H, a, -c, a, c, z, z + hh, .7, "#e2d9c6", [box(c - 1.7, z - .1, c + 1.7, z + 4.6)]); wall(K, nm, "putz", H, -a, c, -a, -c, z, z + hh, .7, "#e2d9c6")
        bx(K, nm, "marmor", H, -a + .7, -a + 3.2, -c + 2, c - 2, z, z + .9, "#d9d1c1"); [statue(K, *H.xy(-a + 1.7, q), z + .9, H.rot, 1.1, .8) for q in (-2.4, 0, 2.4)]
        cols(K, nm, "ionisch", 5.2, .55, H, [(p, s * (c - 1.6)) for p in np.linspace(-a + 4, a - 2, 5) for s in (-1, 1)], z, WHITE); gable(K, nm, H, -a, a, -c, c, z + hh, TILE, .5)
    H = fr("F09"); l, b = dims("F09"); z = g1(H.x, H.y); a, c = l / 2 - .3, b / 2 - .3; dr = [box(p, z - 1, p + 1.9, z + 3.6) for p in np.arange(2, 2 * a - 2, 4.4)]
    wall(K, "Comitium", "tuff", H, -a, c, -a, -c, z - .6, z + 5, .7, "#c4bcab", [box(p, z - 1, p + 1.9, z + 3.6) for p in np.arange(2, 2 * c - 2, 4.2)]); wall(K, "Comitium", "tuff", H, a, c, -a, c, z - .6, z + 5, .7, "#c4bcab", dr); wall(K, "Comitium", "tuff", H, -a, -c, a, -c, z - .6, z + 5, .7, "#c4bcab"); wall(K, "Comitium", "tuff", H, a, -c, a, c, z - .6, z + 5, .7, "#c4bcab"); K.drape("Comitium", "travertin", H.rect(-a, a, -c, c), gz(.12), "#cfc7b5"); bx(K, "Comitium", "tuff", H, a - 4, a - .7, -4, 4, z, z + 1.4, "#c0b8a7")

def honor(K, n, F, w, t, h, ow, oh, rid=False):
    """honorary arch; passage along a"""
    z = g1(F.x, F.y) - .1; s = w / 2; o = arch(s - ow / 2, s + ow / 2, z - .2, oh); K.panel(n, "marmor", F.xy(t / 2, -s), F.xy(t / 2, s), box(0, z - .5, w, z + h).difference(o), t, "#e2dacb")
    K.panel(n, "marmor", F.xy(t / 2 + .2, -s - .2), F.xy(t / 2 + .2, s + .2), box(0, z + h - 1.7, w + .4, z + h - 1.35), t + .4, "#ece5d8"); K.panel(n, "marmor", F.xy(t / 2 + .25, -s - .25), F.xy(t / 2 + .25, s + .25), box(0, z + h, w + .5, z + h + .25), t + .5, "#ece5d8")
    cols(K, n, "korinthisch", h - 2.4, .5, F, [(sa * (t / 2 + .3), sb * (s - .45)) for sa in (-1, 1) for sb in (-1, 1)], z + .6); [bx(K, n, "marmor", F, sa * (t / 2 + .3) - .4, sa * (t / 2 + .3) + .4, sb * (s - .45) - .45, sb * (s - .45) + .45, z - .2, z + .6, "#ddd5c5") for sa in (-1, 1) for sb in (-1, 1)]
    if rid: K.put("pferd", F.x, F.y, z + h + .25, F.rot)

def basilika(K):
    F = fr("F04"); z = g1(F.x, F.y) + .5; n = "Basilika"; c = 12.6; a0, a1 = -32.6, 27.6; hw = 11.2
    K.flat(n, "travertin", F.rect(a0, 33.6, -c, c), z, "#d3cab8"); K.sides(n, "tuff", F.rect(a0, 33.6, -c - .1, c + .1), z - 2, z, "#bdb5a5")
    win = lambda l: [box(p, z + 7.2, p + 1.4, z + 9.4) for p in np.arange(3, l - 3, 4.9)]; W = "#e5dccb"
    wall(K, n, "putz", F, a0, -c, a1, -c, z - .5, z + hw, .7, W, win(a1 - a0) + [box(31, z - .6, 33, z + 3.2)]); wall(K, n, "putz", F, a1, c, a0, c, z - .5, z + hw, .7, W, win(a1 - a0) + [box(31, z - .6, 33, z + 3.2)]); wall(K, n, "putz", F, a0, c, a0, -c, z - .5, z + hw, .7, W)
    for s in (-1, 1):                                # painted wall blocks (First Style), dado
        for k in range(3):
            zz = z + [0, 1.3, 2.7][k]; h2 = [1.3, 1.4, 1.4][k]; col = [["#7a5a2c"], ["#8d2f22", "#c9a24a", "#4f6b56", "#d9cfb9"], ["#d9cfb9", "#a03a26", "#c9a24a"]][k]
            for i, a in enumerate(np.arange(a0 + .7, a1 - .8, 2.2)): K.face(n + "_innen", "putz", [F.p(a, s * (c - .73), zz), F.p(min(a + 2.15, a1), s * (c - .73), zz), F.p(min(a + 2.15, a1), s * (c - .73), zz + h2 - .05), F.p(a, s * (c - .73), zz + h2 - .05)][::s], col[i % len(col)])
    # five entrances in the east, vestibule
    wall(K, n, "putz", F, a1, -c, a1, c, z, z + hw, .7, W, [box(p, z - .1, p + 2.9, z + 6.2) for p in (1.7, 6.2, 11.15, 16.1, 20.6)]); stairs(K, n, "tuff", F, a1 + .4, a1 + 2.0, -c + 1, c - 1, z, z + .01, "#c9c1b0", 1)
    for p in np.linspace(-c + .5, c - .5, 6): bx(K, n, "tuff", F, 32.6, 33.6, p - .5, p + .5, z, z + 5.6, "#c4bcab")
    bx(K, n, "tuff", F, 32.6, 33.6, -c, c, z + 5.6, z + 6.4, "#cfc7b6", True)
    pts = ringpts(-22, 22, -7, 7, 12, 4); cols(K, n, "ionisch", 10.06, 1.10, F, pts, z, "#e9e2d2", seg=20, mat="putz_s"); B2 = F.rect(-22.5, 22.5, -7.5, 7.5).difference(F.rect(-21.5, 21.5, -6.5, 6.5)); K.prism(n, "putz", B2, z + 10.06, z + hw, "#e9e2d2", bottom=True)
    cols(K, n, "ionisch", 5.9, .84, F, [(a, s * (c - .75)) for a in np.linspace(-22, 22, 12) for s in (-1, 1)], z, "#e9e2d2", mat="putz_s")
    for s in (-1, 1): bx(K, n, "putz", F, -24, 24, s * (c - .75) - .4, s * (c - .75) + .4, z + 5.9, z + 6.5, "#e9e2d2", True)
    # tribunal, two storeys
    T = n + "_Tribunal"; bx(K, T, "travertin", F, -32, -27.2, -5.5, 5.5, z, z + 1.65, "#d6cdbb"); q = [(-27.8, b) for b in (-5, -3, -1, 1, 3, 5)] + [(-31.6, b) for b in (-5, 5)]
    cols(K, T, "korinthisch", 3.6, .42, F, q, z + 1.65); bx(K, T, "marmor", F, -32, -27.4, -5.4, 5.4, z + 5.25, z + 5.75, WHITE, True); cols(K, T, "korinthisch", 2.9, .36, F, q, z + 5.75); bx(K, T, "marmor", F, -32, -27.4, -5.4, 5.4, z + 8.65, z + 9.05, WHITE, True); gable(K, T, Frame(*F.xy(-29.7, 0), F.az), -2.3, 2.3, -5.4, 5.4, z + 9.05, TILE, .15)
    for s in (-1, 1): bx(K, T, "travertin", F, -32, -27.8, s * 9 - 2.8, s * 9 + 2.8, z, z + .3, "#d6cdbb")
    rider(K, Frame(*F.xy(-18, 0), F.az), 0, 0, z, 1.7)
    gable(K, n, F, a0, a1 + .7, -c, c, z + hw, "#c98a63", .6, math.tan(math.radians(17))); K.plane_roof(n + "_Dach", F.rect(a1 + .7, 34.2, -c - .4, c + .4), lambda x, y: z + 6.45 + .27 * (34.2 - F.inv(x, y)[0]) - 0, TILE)

def apollo(K):
    F = fr("F03"); z = g1(F.x, F.y) + .1; n = "Apollotempel"; a0, a1, b0, b1 = -27.4, 27.0, -16.8, 17.2; hw = 5.6
    holes = [box(p, z - .5, p + 2.2, z + 3.4) for p in np.arange(8, 50, 7.5)]
    wall(K, n + "_Hof", "putz", F, a0, b0, a1, b0, z - 1, z + hw, .6, STUCK, holes); wall(K, n + "_Hof", "putz", F, a1, b0, a1, b1, z - 1, z + hw, .6, STUCK, [box(15, z - .5, 18.4, z + 4)]); wall(K, n + "_Hof", "putz", F, a1, b1, a0, b1, z - 1, z + hw, .6, STUCK); wall(K, n + "_Hof", "putz", F, a0, b1, a0, b0, z - 1, z + hw, .6, STUCK)
    K.flat(n + "_Hof", "travertin", F.rect(a0, a1, b0, b1), z + .15, "#d5ccb9"); K.flat(n + "_Hof", "tuff", F.rect(a0 + 4.6, a1 - 4.6, b0 + 4.6, b1 - 4.6), z + .17, "#c4bcaa")
    A0, A1, B0, B1 = a0 + 4.6, a1 - 4.6, b0 + 4.6, b1 - 4.6; cols(K, n + "_Hof", "ionisch", 3.7, .5, F, ringpts(A0, A1, B0, B1, 17, 9), z + .3, WHITE, mat="putz_s"); K.prism(n + "_Hof", "tuff", F.rect(A0 - .4, A1 + .4, B0 - .4, B1 + .4).difference(F.rect(A0 + .4, A1 - .4, B0 + .4, B1 - .4)), z, z + .3, "#bdb5a5")
    entab(K, n + "_Hof", F, A0, A1, B0, B1, z + 4.0, .85, .5, WHITE, "putz", 1.3)
    ring = F.rect(a0 - .1, a1 + .1, b0 - .1, b1 + .1).difference(F.rect(A0 + .5, A1 - .5, B0 + .5, B1 - .5)); import haeuser as H
    F2 = Frame(*F.xy((a0 + a1) / 2, (b0 + b1) / 2), F.az); H.ringroof(K, n + "_Dach", ring, ((A1 - A0) / 2 - .5, (B1 - B0) / 2 - .5), z + 4.86, TILE, F2, 0, 0, .2)
    for i, a in enumerate(np.arange(a0 + 1.5, a1 - 2, 2.6)): K.face(n + "_Hof", "putz", [F.p(a, b1 - .63, z + 1), F.p(a + 2.3, b1 - .63, z + 1), F.p(a + 2.3, b1 - .63, z + 2.9), F.p(a, b1 - .63, z + 2.9)], ["#8d2f22", "#c9a24a"][i % 2])
    T = Frame(*F.xy(-8.0, 1.35), F.az); f = 10.4
    def inn(zz): bx(K, n, "marmor", T, -6.2, -4.8, -1, 1, zz, zz + 1.4, "#dcd4c4"); K.put("statue", *T.xy(-5.5, 0), zz + 1.4, T.rot, 1.25); K.put("omphalos", *T.xy(-2.5, 1.6), zz, 0)
    temple(K, n, T, 2 * f, 12.0, z + .1, 2.6, 6, [f - .6 - 2.1 * i for i in range(1, 9)], "korinthisch", 6.4, .72, (-6.6, 3.0, 3.35), 4.2, peri=True, inner=inn, stairw=3.6, roof="#cf9670")
    bx(K, n + "_Altar", "travertin", F, 9.8, 12.2, .1, 3.0, z + .15, z + 1.35, "#dcd4c4"); x, y = F.xy(8.4, -3.2); K.column("ionisch", 3.6, .42, x, y, z + .15, F.rot, WHITE); K.put("sonnenuhr", x, y, z + 3.75, F.rot)
    for i, (a, b) in enumerate([(A1 - 1.2, B0 + 1.2), (A1 - 1.2, B1 - 1.2), (-2, B0 + 1.2), (-2, B1 - 1.2)]): statue(K, *F.xy(a, b), z + .1, F.rot, 1., 1.2)

def venus(K):
    F = fr("F18"); z = g1(F.x, F.y) + .3; n = "Venustempel"
    K.drape(n + "_Terrasse", "travertin", F.rect(-35.5, 30, -34.4, 34.4).intersection(G.RING.buffer(-1)), gz(.25), "#b9b09c", 10)
    T = Frame(*F.xy(-4, 2), F.az); temple(K, n, T, 24, 13.5, z, 2.4, 6, [8.6, 5.6], "korinthisch", 7.6, .81, (-11.3, 3, 5.9), 4.6, roof="#d9cbb5", col="#f1ece2"); bx(K, n + "_Altar", "marmor", F, 17.5, 19.5, .5, 3.5, z, z + 1.2, MARM)
    # new court, under construction: some columns stand, others only as bases; blocks lie around (arrangement: assumption)
    r = random.Random(5)
    for a, b in ringpts(-27, 27, -27, 27, 14, 14):
        x, y = F.xy(a, b)
        if not G.RING.buffer(-3).contains(Point(x, y)): continue
        zz = g1(x, y) + .25; q = r.random()
        if q < .45: K.column("korinthisch", 6.0, .81, x, y, zz, F.rot, "#f1ece2", None, n + "_Hof_RW")
        else: K.prism(n + "_Hof_RW", "marmor", Frame(x, y, F.az).rect(-.55, .55, -.55, .55), zz - .3, zz + r.choice([.25, .25, 1.2, 2.0]), "#ece6da")
    for _ in range(46):
        a, b = r.uniform(-24, 24), r.choice([-1, 1]) * r.uniform(17, 25); x, y = F.xy(a, b); Q = Frame(x, y, r.uniform(0, 180)); K.prism(n + "_Baustelle_RW", "marmor", Q.rect(-r.uniform(.3, .8), .6, -.35, .35), g1(x, y), g1(x, y) + r.uniform(.5, .9), "#eee9de")
    for a, b in ((-18, 20), (12, -19)):              # wooden cranes
        x, y = F.xy(a, b); zz = g1(x, y); 
        for s in (-1, 1): stick(K, n + "_Baustelle_RW", (x + s * 1.3, y, zz), (x, y + 1.6, zz + 8.5), .11)
        stick(K, n + "_Baustelle_RW", (x, y + 1.6, zz + 8.5), (x, y + 1.6, zz + 1), .02, "#c8b48a"); stick(K, n + "_Baustelle_RW", (x - 1.5, y, zz + 1.2), (x + 1.5, y, zz + 1.2), .16)
def stick(K, n, p, q, r, col="#7a5a3c", mat="holz", seg=5):
    p, q = np.array(p, float), np.array(q, float); d = q - p; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
    R = [u * math.cos(2 * math.pi * i / seg) * r + v * math.sin(2 * math.pi * i / seg) * r for i in range(seg)]
    for i in range(seg): a, b = R[i], R[(i + 1) % seg]; K.face(n, mat, [p + a, p + b, q + b, q + a], col)

def macellum(K):
    """court colonnade and tholos with twelve columns (Q02); column sizes and colonnade depth are assumptions"""
    F = Frame(-88.7, 6.2, 74); z = g1(F.x, F.y) + .25; n = "Macellum_Hof"; A, B_ = 12.8, 7.75; import haeuser as H
    cols(K, n, "korinthisch", 4.0, .5, F, ringpts(-A, A, -B_, B_, 10, 6), z, WHITE); entab(K, n, F, -A, A, -B_, B_, z + 4, .6, .48, WHITE); H.ringroof(K, n + "_Dach", F.rect(-A - 3.6, A + 3.6, -B_ - 3.6, B_ + 3.6).difference(F.rect(-A + .4, A - .4, -B_ + .4, B_ - .4)), (A - .4, B_ - .4), z + 4.62, TILE, F, 0, 0, .16)
    P = lambda r, m=24: Polygon(F.ell(0, 0, r, r, m)); K.prism(n + "_Tholos", "travertin", P(6.2), z - .2, z + .35, "#d9d1c1"); K.flat("Wasser_Macellum", "wasser", P(2.2), z + .37, "#2f6a70")
    cols(K, n + "_Tholos", "korinthisch", 4.2, .5, F, [(5.5 * math.cos(math.pi * i / 6), 5.5 * math.sin(math.pi * i / 6)) for i in range(12)], z + .35, WHITE); K.prism(n + "_Tholos", "marmor", P(5.8).difference(P(5.2)), z + 4.55, z + 5.15, WHITE, bottom=True); E_ = F.ell(0, 0, 6.3, 6.3, 24)
    for p, q in zip(E_, E_[1:]): f3 = [(*q, z + 5.1), (*p, z + 5.1), (F.x, F.y, z + 7.3)]; f3 = f3 if np.cross(np.subtract(f3[1], f3[0]), np.subtract(f3[2], f3[0]))[2] > 0 else f3[::-1]; K.face(n + "_Tholos_Dach", "dach", f3, TILE); K.face(n + "_Tholos_Dach", "holz", [(x, y, h - .1) for x, y, h in f3[::-1]], "#8b6f50")

def stabianer(K):
    """Stabian Baths: court 33 x 21 m, columns 2.78 m high and 0.40 m thick, pool 12.7 x 8 x 1.5 m (Q44, Q45); the vaulted halls are simplified (assumption)"""
    import haeuser as H
    F = Frame(118.6, -5.6, 148); n = "Stabianer_Thermen_Hof"; z = g1(F.x, F.y) + .25; A, B_ = 16.0, 9.6; o = 3.4
    cols(K, n, "dorisch", 2.78, .40, F, ringpts(-A, A, -B_, B_, 15, 9), z, STUCK, ROT, "putz_s"); entab(K, n, F, -A, A, -B_, B_, z + 2.78, .6, .4, STUCK, "putz")
    H.ringroof(K, n + "_Dach", F.rect(-A - o, A + o, -B_ - o, B_ + o).difference(F.rect(-A + .35, A - .35, -B_ + .35, B_ - .35)), (A - .35, B_ - .35), z + 3.4, TILE, F, 0, 0, .2); K.prism(n, "tuff", F.rect(-A - .3, A + .3, -B_ - .3, B_ + .3).difference(F.rect(-A + .3, A - .3, -B_ + .3, B_ - .3)), z - .3, z + .02, TUFF)
    P = Frame(107.6, -23, 157); q = P.rect(-6.35, 6.35, -4, 4); K.prism(n, "marmor", q.buffer(.6, join_style="mitre").difference(q), z - .5, z + .2, "#d9d1c1"); K.flat("Wasser_Natatio", "wasser", q, z + .1, "#2f7a80")
    m = "Stabianer_Thermen_Saele_RW"; b1, b0 = -B_ - o - .1, -B_ - o - 13
    for i, (a0, a1, h) in enumerate(((-17, -10, 5.2), (-10, -2.5, 6.2), (-2.5, 5.5, 6.6), (5.5, 12.5, 6.2), (12.5, 17.5, 5.0))):
        for k, w_ in enumerate(((a0, b0, a1, b0), (a1, b0, a1, b1), (a1, b1, a0, b1), (a0, b1, a0, b0))):
            L_ = math.dist(w_[:2], w_[2:]); hl = [box(L_ / 2 - .7, z - .1, L_ / 2 + .7, z + 2.4)] if k == 2 or k == 1 and i < 4 or k == 3 and i > 0 else [arch(L_ / 2 - .7, L_ / 2 + .7, z + h - 1.7, 1.5)] if k == 0 else []; wall(K, m, "putz", F, *w_, z - 1, z + h, .5, STUCK, hl)
        K.flat(m, "mosaik", F.rect(a0, a1, b0, b1), z + .02, "#d8d0c1"); V = Frame(*F.xy((a0 + a1) / 2, (b0 + b1) / 2), F.az + 90); K.vault(m + "_Dach", "putz", V, -(b1 - b0) / 2, (b1 - b0) / 2, -(a1 - a0) / 2, (a1 - a0) / 2, z + h, "#cbbda3", 2.2); K.vault(m + "_Decke", "putz", V, -(b1 - b0) / 2, (b1 - b0) / 2, -(a1 - a0) / 2 + .4, (a1 - a0) / 2 - .4, z + h - .1, "#e3dac6", 2.0, outer=False)

def fortuna(K):
    F = fr("F19", float(G.B["F19"]["ausrichtung_azimut_grad"]) + 180); z = g1(F.x, F.y); n = "Fortunatempel"
    temple(K, n, F, 17.5, 9.2, z, 2.2, 4, [5.4], "korinthisch", 6.2, .72, (-8.4, 2.4, 4.3), 5.0, roof="#cf9670", door=2.4, inner=lambda zz: (bx(K, n, "marmor", F, -7.4, -5.6, -1.6, 1.6, zz, zz + 1.3, MARM), K.put("statue", *F.xy(-6.4, 0), zz + 1.3, F.rot, 1.1)))

def cavea(K, n, F, r0, bands, z, amin=90, amax=270, clip=None, col="#cfc7b5", nseg=36, wedges=6, mat="travertin", squash=1.0):
    """seat rows as concentric steps; bands = [(rows, depth, height, landing)]"""
    r = r0; zz = z; cl = clip
    ang = [math.radians(amin + (amax - amin) * i / nseg) for i in range(nseg + 1)]
    pt = lambda r, w: F.xy(r * math.cos(w), r * math.sin(w) * squash)
    for rows, dp, dh, land in bands:
        for i in range(rows + 1):
            hh = dh; d = dp
            if i == rows: d, hh = land, 0
            if d <= 0: continue
            zz += hh
            for a, b in zip(ang, ang[1:]):
                q = Polygon([pt(r, a), pt(r + d, a), pt(r + d, b), pt(r, b)])
                if cl is not None: q = q.intersection(cl)
                for q in polys(q): K.flat(n, mat, q, zz, col)
                if hh:
                    p0, p1 = pt(r, a), pt(r, b); 
                    if cl is None or cl.contains(Point((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)): K.face(n, mat, [(*p0, zz - hh), (*p1, zz - hh), (*p1, zz), (*p0, zz)], "#bdb5a3")
            if hh and rows > 3:                      # stairways between the wedges
                for k in range(1, wedges):
                    w = math.radians(amin + (amax - amin) * k / wedges); u = .38 / max(r, 1); q = Polygon([pt(r - d * .5, w - u), pt(r, w - u), pt(r, w + u), pt(r - d * .5, w + u)])
                    if cl is None or cl.contains(q): K.prism(n, mat, q, zz - hh, zz - hh / 2, "#aaa291")
            r += d
    return r, zz

def theater(K):
    F = fr("T01"); n = "Grosses_Theater"; z = 15.6
    K.flat(n + "_Orchestra", "marmor", Polygon(F.ell(0, 0, 10.5, 10.5)).union(F.rect(0, 9, -10.5, 10.5)), z + .02, "#d9d1c1")
    r, zt = cavea(K, n + "_Cavea", F, 7.2, [(4, .85, .28, .9)], z, 92, 268, nseg=30, col="#ddd6c7", mat="marmor"); 
    r, zt = cavea(K, n + "_Cavea", F, r, [(20, .72, .39, 1.3), (4, .8, .42, 1.6)], zt + .9, 88, 272, nseg=48, col="#d6cebd")
    w0, w1 = math.radians(87), math.radians(273); R1 = Polygon(F.ell(0, 0, r, r, 64, w0, w1) + F.ell(0, 0, r + 1.1, r + 1.1, 64, w0, w1)[::-1])
    K.prism(n + "_Aussenmauer", "bruch", R1, lambda x, y: ground(x, y) - 6, zt + 3.2, "#c9bda6"); K.prism(n + "_Aussenmauer", "tuff", R1.buffer(.12), zt + 3.2, zt + 3.6, "#cfc7b6", bottom=True)
    for i in range(33):                              # mast stones for the awning
        w = math.radians(88 + 184 * i / 32); x, y = F.xy((r + 1.4) * math.cos(w), (r + 1.4) * math.sin(w)); stick(K, n + "_Masten_RW", (x, y, zt + 1.2), (x, y, zt + 8.5), .13)
    # analemma walls and vaulted side entrances with boxes
    for s in (-1, 1):
        bx(K, n + "_Parodos", "tuff", F, .6, 5.6, *sorted((s * 8.3, s * r)), z - 1, z + 3.6, "#c9c1b0"); bx(K, n + "_Parodos", "marmor", F, .6, 5.6, *sorted((s * 8.3, s * 14)), z + 3.6, z + 4.4, "#d9d1c1")
        p, q = F.xy(1.2, s * 8.3), F.xy(1.2, s * (r + .9)); l = math.dist(p, q); K.panel(n + "_Parodos", "bruch", p, q, Polygon([(0, z), (l, z), (l, zt + 1), (l - 1.6, zt + 1), (1.5, z + 2.2), (0, z + 2.2)]), .8, "#c9bda6")
    S = n + "_Buehne"; bx(K, S, "holz", F, 9.2, 15.8, -16.7, 16.7, z, z + 1.25, "#9a7a55"); wall(K, S, "marmor", F, 9.2, -16.7, 9.2, 16.7, z, z + 1.3, .35, "#ddd5c4", [arch(p, p + 1.6, z + .15, 1.) for p in np.arange(2, 31, 3.1)])
    stage(K, S, F, 15.8, 16.7, z + 1.25, 8.5); b = 16.9; zb = z + 9.75
    for q in ((21.4, -b, 21.4, b), (15.8, -b, 21.4, -b), (21.4, b, 15.8, b)): wall(K, S, "bruch", F, *q, z - 2, zb + .4, .7, "#c9bda6", [box(p, z - 2.1, p + 1.6, z + 2.6) for p in (6, 15.6, 25)] if q[0] == q[2] else [])
    K.plane_roof(S + "_Dach", F.rect(15.6, 22, -b - .3, b + .3), lambda x, y: zb + .3 + .22 * (22 - F.inv(x, y)[0]), TILE)
    # Small Theatre (roofed)
    F = fr("T02"); n = "Kleines_Theater"; l, w = dims("T02"); a0, a1, c = -17.5, 17.5, 14.2; z = 13.6; hw = 12.5; g = "#cdbfa5"
    clip = F.rect(a0 + .8, 6, -c + .8, c - .8); K.flat(n, "marmor", F.rect(-4, 8, -c, c), z + .02, "#d3cbbd"); C = Frame(*F.xy(2.5, 0), F.az)
    r, zt = cavea(K, n + "_Cavea", C, 4.2, [(4, .8, .25, .9), (17, .7, .39, 1.2)], z, 90, 270, clip, nseg=36, wedges=5)
    for q in ((a0, -c, a1, -c), (a1, -c, a1, c), (a1, c, a0, c), (a0, c, a0, -c)):
        L_ = math.dist(q[:2], q[2:]); wall(K, n, "bruch", F, *q, z - 3, z + hw, .8, g, [box(p, z + 8.6, p + 1.5, z + 11) for p in np.arange(3, L_ - 3, 4.2)] + ([box(p, z - .2, p + 2, z + 3) for p in (6, 13.2, 20.5)] if q[0] == q[2] == a1 else []))
    K.prism(n, "tuff", F.rect(a0 - .2, a1 + .2, -c - .2, c + .2).difference(F.rect(a0 + .8, a1 - .8, -c + .8, c - .8)), z + hw, z + hw + .4, "#cfc7b6", bottom=True)
    bx(K, n + "_Buehne", "holz", F, 7.2, 12.4, -c + .8, c - .8, z, z + 1.1, "#9a7a55"); stage(K, n + "_Buehne", F, 12.4, c - .8, z + 1.1, 7.2)
    for s in (-1, 1): bx(K, n + "_Parodos", "tuff", F, 2.6, 6.8, *sorted((s * 6.2, s * (c - .8))), z, z + 3, "#c9c1b0"); K.put("atlant", *F.xy(3, s * 5.7), z + 1.2, F.rot, .7)
    zr = z + hw + .4; ap = F.p(0, 0, zr + 5.6)
    for p, q in (((a0 - .7, -c - .7), (a1 + .7, -c - .7)), ((a1 + .7, -c - .7), (a1 + .7, c + .7)), ((a1 + .7, c + .7), (a0 - .7, c + .7)), ((a0 - .7, c + .7), (a0 - .7, -c - .7))):
        A, B_ = F.p(*p, zr), F.p(*q, zr); f3 = [A, B_, ap]; nn = np.cross(np.subtract(B_, A), np.subtract(ap, A)); f3 = f3 if nn[2] > 0 else f3[::-1]; K.face(n + "_Dach", "dach", f3, TILE); K.face(n + "_Dach", "holz", [(x, y, h - .2) for x, y, h in f3[::-1]], "#8b6f50")

def stage(K, n, F, a, c, z, h):
    """scaenae frons: three doors, two storeys of columns"""
    l = 2 * c; m = c; wall(K, n, "putz", F, a, -c, a, c, z, z + h, .8, "#c9b48c", [box(m - 1.2, z - .1, m + 1.2, z + 3.4)] + [box(m + s * c * .55 - .8, z - .1, m + s * c * .55 + .8, z + 2.8) for s in (-1, 1)])
    for k, (zz, hh) in enumerate(((z, h * .48), (z + h * .54, h * .36))):
        P = [s * c * q for q in (.1, .22, .43, .67, .82, .97) for s in (-1, 1)]; cols(K, n, "korinthisch", hh - .5, .5 - .1 * k, F, [(a - .75, p) for p in P], zz + .5 * (k == 0) - (.0 if k == 0 else 0), WHITE)
        for p in P: bx(K, n, "marmor", F, a - 1.1, a - .4, p - .35, p + .35, zz, zz + .5, "#cdb9a0") if k == 0 else None
        for q0, q1 in ((-.97, -.67), (-.43, -.1), (.1, .43), (.67, .97)): bx(K, n, "marmor", F, a - 1.1, a, q0 * c - .3, q1 * c + .3, zz + hh, zz + hh + .4, WHITE, True); wall(K, n, "putz", F, a - .03, q0 * c, a - .03, q1 * c, zz + .8, zz + hh - .3, .02, ["#8d2f22", "#c08a2c"][k])

def quadriporticus(K):
    F = Frame(234.9, -182.5, 145); n = "Quadriportikus"; A, B_ = 23., 17.; z = 13.9; o = 4.6; cd = 4.6
    K.flat(n + "_Hof", "erde", F.rect(-A, A, -B_, B_), z + .02, "#b9a784"); K.flat(n + "_Hof", "putz", F.rect(-A - o, A + o, -B_ - o, B_ + o).difference(F.rect(-A, A, -B_, B_)), z + .2, "#b99a82"); K.prism(n, "tuff", F.rect(-A - .4, A + .4, -B_ - .4, B_ + .4).difference(F.rect(-A + .4, A - .4, -B_ + .4, B_ - .4)), z - .1, z + .22, TUFF)
    cols(K, n, "dorisch", 3.6, .48, F, ringpts(-A, A, -B_, B_, 22, 17), z + .2, STUCK, ROT, "putz_s"); entab(K, n, F, -A, A, -B_, B_, z + 3.8, .6, .45, STUCK, "putz", .0)
    a, b = A + o, B_ + o; hw = 7.4; import haeuser as H
    for q in ((-a, -b, a, -b), (a, -b, a, b), (a, b, -a, b), (-a, b, -a, -b)):
        L_ = math.dist(q[:2], q[2:]); d = [box(p - .55, z, p + .55, z + 2.2) for p in np.arange(2.3, L_ - 1, 4.1)] + [box(p - .45, z + 5.3, p + .45, z + 6.9) for p in np.arange(2.3, L_ - 1, 4.1)]; wall(K, n, "putz", F, *q, z, z + hw, .4, "#d9cdb2", d, -.4)
    out = ((-a - cd, -b - cd, a + cd, -b - cd), (a + cd, -b - cd, a + cd, b + cd), (a + cd, b + cd, -a - cd, b + cd), (-a - cd, b + cd, -a - cd, -b - cd))
    for q in out: wall(K, n, "bruch", F, *q, z - 4, z + hw, .5, "#cfc0a3")
    for p in np.arange(-a + .3, a, 4.1):
        for s in (-1, 1): bx(K, n, "putz", F, p - .15, p + .15, *sorted((s * b, s * (b + cd))), z, z + hw - .1, "#d9cdb2")
    for p in np.arange(-b + .3, b, 4.1):
        for s in (-1, 1): bx(K, n, "putz", F, *sorted((s * a, s * (a + cd))), p - .15, p + .15, z, z + hw - .1, "#d9cdb2")
    R_ = F.rect(-a - cd, a + cd, -b - cd, b + cd).difference(F.rect(-a, a, -b, b)); K.flat(n, "putz", R_, z + .2, "#b58a74"); K.prism(n, "holz", R_, z + 3.6, z + 3.8, "#8b6f50", bottom=True)
    H.ringroof(K, n + "_Dach", F.rect(-a, a, -b, b).difference(F.rect(-A + .5, A - .5, -B_ + .5, B_ - .5)), (A - .5, B_ - .5), z + 4.42, TILE, F, 0, 0, .14); H.ringroof(K, n + "_Dach", R_.buffer(.35, join_style="mitre").difference(F.rect(-a + .1, a - .1, -b + .1, b - .1)), (a - .3, b - .3), z + hw, "#c07f5a", F, 0, 0, .25)

def triangular(K):
    F = fr("T04"); n = "Forum_Triangulare"; g = G.HAND["T04"].difference(G.HAND["T01"]); K.drape(n, "erde", G.HAND["T04"].difference(G.HAND["T01"].union(G.HAND["T03"])), gz(.06), "#a99a72", 10)
    s = dict(h=4.0, d=.55, step=2.5, col=STUCK, floor=.25, depth=5.0, foot="#c9a24a"); P = F.xy
    portico(K, n + "_Halle_Theater", P(50, -10.6), P(-60, -49.4), **s); portico(K, n + "_Halle_Nord", P(-61, -49.6), P(-64.5, -41.5), **{**s, "back": False}); portico(K, n + "_Halle_West", P(-64, -38), P(-29, 13.5), **s)
    q = P(-65.5, -47.5); Q = Frame(*q, F.az + 180 + 23); z = g1(*q) + .3; nm = "Propylon"; bx(K, nm, "tuff", Q, -2.6, 2.6, -5.6, 5.6, z - .8, z, TUFF); cols(K, nm, "ionisch", 4.9, .6, Q, [(2.1, b) for b in np.linspace(-4.9, 4.9, 6)], z, STUCK, mat="putz_s"); wall(K, nm, "putz", Q, -1.6, -5.4, -1.6, 5.4, z, z + 5, .5, STUCK, [box(2, z - .1, 4.2, z + 3.4), box(6.4, z - .1, 9.4, z + 4)]); entab(K, nm, Q, -1.8, 2.1, -4.9, 4.9, z + 4.9, .9, .6, STUCK, "putz", 1.); K.plane_roof(nm + "_Dach", Q.rect(-2.4, 2.9, -5.6, 5.6), lambda x, y: z + 5.85 + .25 * (2.9 - Q.inv(x, y)[0]), TILE)
    # Doric temple: shown intact, UNCERTAIN (decision of the user, see hoehen_saeulen.md)
    D = fr("T05"); n = "Dorischer_Tempel_unsicher_RW"; z = g1(D.x, D.y) + .1; A, B_ = 13.1, 7.9
    for i in range(5): e = (4 - i) * .38; bx(K, n, "tuff", D, -A - .9 - e, A + .9 + e, -B_ - .9 - e, B_ + .9 + e, z - (1.2 if i == 0 else 0) + i * .33, z + (i + 1) * .33, "#bfb59f")
    stairs(K, n, "tuff", D, A + 2, A + 4.6, -4.2, 1.2, z, z + 1.65, "#c9bfa9"); z += 1.65; cols(K, n, "dorisch", 5.3, 1.185, D, ringpts(-A, A, -B_, B_, 11, 7), z, "#e3d9c2", mat="putz_s", seg=20, d2=.95); entab(K, n, D, -A, A, -B_, B_, z + 5.3, 1.9, 1.05, "#e6dcc6", "putz", 1.32)
    for q in ((-7.6, -4, 6.4, -4), (6.4, 4, -7.6, 4), (-7.6, 4, -7.6, -4)): wall(K, n, "putz", D, *q, z, z + 5.4, .7, "#ddd2ba")
    wall(K, n, "putz", D, 6.4, -4, 6.4, 4, z, z + 5.4, .7, "#ddd2ba", [box(2.9, z - .1, 5.1, z + 3.9)]); K.flat(n, "tuff", D.rect(-A, A, -B_, B_), z + .01, "#c9bfa9"); gable(K, n, D, -A - .6, A + .6, -B_ - .6, B_ + .6, z + 7.2, "#c9744c", .45, tcol="#b5452f"); K.flat(n + "_Decke", "holz", D.rect(-A, A, -B_, B_), z + 5.4, "#8b6f50", up=False)
    W = Frame(*D.xy(22, 3), 0); zz = g1(W.x, W.y); cols(K, "Brunnenmonopteros", "dorisch", 3.0, .5, W, [(1.7 * math.cos(math.pi * i / 4), 1.7 * math.sin(math.pi * i / 4)) for i in range(8)], zz + .3, STUCK, mat="putz_s"); K.prism("Brunnenmonopteros", "tuff", Polygon(W.ell(0, 0, 2.1, 2.1, 24)), zz - .4, zz + .3, TUFF)
    K.prism("Brunnenmonopteros", "tuff", Polygon(W.ell(0, 0, 2, 2, 24)).difference(Polygon(W.ell(0, 0, 1.4, 1.4, 24))), zz + 3.3, zz + 3.7, STUCK, bottom=True); E_ = W.ell(0, 0, 2.25, 2.25, 24)
    for p, q in zip(E_, E_[1:]): f3 = [(*q, zz + 3.7), (*p, zz + 3.7), (W.x, W.y, zz + 4.7)]; K.face("Brunnenmonopteros_Dach", "dach", f3 if np.cross(np.subtract(f3[1], f3[0]), np.subtract(f3[2], f3[0]))[2] > 0 else f3[::-1], TILE)

def court(K, n, F, a0, a1, b0, b1, na, nb, h, d, order, z, hw, depth, foot=None, wallcol=STUCK, doors=(), mat="putz_s", floor="#c9b8a0", inner="#b9a784"):
    """walled court with colonnade; doors = [(side, position, width, height)], side 0 = b0, 1 = a1, 2 = b1, 3 = a0"""
    import haeuser as H
    S = ((a0, b0, a1, b0), (a1, b0, a1, b1), (a1, b1, a0, b1), (a0, b1, a0, b0))
    for i, q in enumerate(S):
        L_ = math.dist(q[:2], q[2:]); hl = [box(p - w / 2, z - 1, p + w / 2, z + hh) for s, p, w, hh in doors if s == i]
        wall(K, n, "putz", F, *q, z - 1.2, z + hw, .5, wallcol, hl)
        for lo, hi, c in ((.0, .9, "#6d2a20"), (.9, 2.4, "#b8402c"), ):
            s_ = box(.5, z + .2 + lo, L_ - .5, z + .2 + hi)
            for h_ in hl: s_ = s_.difference(h_.buffer(.05))
            K.panel(n, "putz", F.xy(*q[:2]), F.xy(*q[2:]), s_, .02, c, .5)
    A0, A1, B0, B1 = a0 + depth, a1 - depth, b0 + depth, b1 - depth; K.flat(n, "putz", F.rect(a0, a1, b0, b1).difference(F.rect(A0, A1, B0, B1)), z + .2, floor); K.flat(n, "travertin", F.rect(A0, A1, B0, B1), z + .04, inner); K.sides(n, "tuff", Polygon(F.rect(A0, A1, B0, B1).exterior.coords), z, z + .2, TUFF)
    cols(K, n, order, h, d, F, ringpts(A0, A1, B0, B1, na, nb), z + .2, STUCK, foot, mat); entab(K, n, F, A0, A1, B0, B1, z + .2 + h, .5, d * .95, STUCK, "putz")
    F2 = Frame(*F.xy((a0 + a1) / 2, (b0 + b1) / 2), F.az); H.ringroof(K, n + "_Dach", F.rect(a0 - .1, a1 + .1, b0 - .1, b1 + .1).difference(F.rect(A0 + .4, A1 - .4, B0 + .4, B1 - .4)), ((A1 - A0) / 2 - .4, (B1 - B0) / 2 - .4), z + .72 + h, TILE, F2, 0, 0, min(.25, (hw - h - .8) / depth + .02))

def tempelviertel(K):
    F = fr("T06"); z = g1(F.x, F.y); court(K, "Samnitische_Palaestra", F, -14.2, 14.2, -9, 9, 10, 5, 3.15, .39, "dorisch", z, 4.8, 3.4, doors=[(1, 9, 2, 3), (3, 9, 1.6, 2.6)]); statue(K, *F.xy(0, -4.6), z, F.rot, 1.05, 1.0)
    F = fr("T07"); z = g1(F.x, F.y); n = "Isistempel"; court(K, n + "_Hof", F, -7.2, 15, -13.6, 6, 8, 8, 3.4, .45, "korinthisch", z, 4.9, 2.8, ROT, doors=[(2, 6, 1.6, 2.6), (3, 12, 3.4, 3.6)])
    T = Frame(*F.xy(.2, -4), F.az); temple(K, n, T, 8.4, 7.2, z, 1.6, 4, [1.7], "korinthisch", 4.4, .535, (-4.1, .4, 3.1), 2.2, mat="putz", col="#efe7d6", ccol="#e8dcc2", door=1.7, stairw=1.6, roof=TILE, inner=lambda zz: bx(K, n, "putz", T, -3.4, -2.5, -2.3, 2.3, zz, zz + 1.6, "#d8cbb0"))
    Q = Frame(*F.xy(8.6, 1.0), F.az); wall(K, "Purgatorium", "putz", Q, -1.8, -1.5, 1.8, -1.5, z, z + 3.1, .3, "#e6d9bd"); wall(K, "Purgatorium", "putz", Q, 1.8, -1.5, 1.8, 1.5, z, z + 3.1, .3, "#e6d9bd", [box(1, z, 2, z + 2)]); wall(K, "Purgatorium", "putz", Q, 1.8, 1.5, -1.8, 1.5, z, z + 3.1, .3, "#e6d9bd"); wall(K, "Purgatorium", "putz", Q, -1.8, 1.5, -1.8, -1.5, z, z + 3.1, .3, "#e6d9bd"); gable(K, "Purgatorium", Q, -1.8, 1.8, -1.5, 1.5, z + 3.1, TILE, .2); bx(K, n + "_Altar", "tuff", F, 8.6, 10, -6, -4.6, z, z + 1.3, KALK)
    for (a0, a1, b0, b1) in ((-14.7, -7.2, -13.6, -.4), (-14.7, -7.2, -.4, 6), (4.7, 15.3, 6, 10.8)):   # adjoining rooms
        for q in ((a0, b0, a1, b0), (a1, b0, a1, b1), (a1, b1, a0, b1), (a0, b1, a0, b0)):
            if q[0] == q[2] == -7.2 or q[1] == q[3] == 6: continue
            wall(K, n + "_Raeume", "putz", F, *q, z - 1, z + 4.6, .4, STUCK)
        K.flat(n + "_Raeume", "mosaik", F.rect(a0, a1, b0, b1), z + .2, "#cfc6b6"); m = (b0 + b1) / 2; gable(K, n + "_Raeume", F, a0, a1, b0, b1, z + 4.6, "#c07f5a", .2)
    F = fr("T08"); z = g1(F.x, F.y); n = "Zeus_Meilichios"; a, c = 10.8, 5.9
    for i, q in enumerate(((-a, -c, a, -c), (a, -c, a, c), (a, c, -a, c), (-a, c, -a, -c))): wall(K, n + "_Hof", "putz", F, *q, z - 1, z + 3.8, .4, STUCK, [box(c - 1.1, z - 1.1, c + 1.1, z + 2.8)] if i == 1 else [])
    K.flat(n + "_Hof", "tuff", F.rect(-a, a, -c, c), z + .06, "#c4bcaa"); T = Frame(*F.xy(-5.4, 0), F.az); temple(K, n, T, 9.6, 7.6, z, 1.9, 4, [2.3], "korinthisch", 4.2, .5, (-4.6, .8, 3.3), 2.6, mat="tuff", col="#cfc7b6", door=1.6, stairw=3.1); bx(K, n + "_Altar", "tuff", F, 4.2, 6.2, -1.7, 1.7, z, z + 1.4, "#c9c1b0")

def amphitheater(K):
    f = fr("A01"); F = Frame(*f.xy(-.5, -2), f.az + 2.7); n = "Amphitheater"; z = 12.7; N = 72; E = lambda a, b, w: F.xy(a * math.cos(w), b * math.sin(w)); W_ = [2 * math.pi * i / N for i in range(N + 1)]
    K.flat(n + "_Arena", "erde", Polygon(F.ell(0, 0, 34.8, 18.8, 72)), z, "#d8c39a")
    gate = lambda w: abs(math.sin(w)) < .13          # passages on the long axis
    a, b, zz = 34.5, 18.5, z + 2.0
    for w0, w1 in zip(W_, W_[1:]):
        m = (w0 + w1) / 2; g = gate(m); p, q = E(a, b, w0), E(a, b, w1)
        if not g: K.face(n, "putz", [(*p, z - .1), (*q, z - .1), (*q, zz), (*p, zz)], ["#8d2f22", "#8a5a30", "#7d2a1e"][int(w0 * 3.82) % 3]); K.prism(n, "tuff", Polygon([p, q, E(a + .5, b + .5, w1), E(a + .5, b + .5, w0)]), zz, zz + .35, "#cfc7b6")
    a += .5; b += .5
    for rows, dp, dh, land, col in ((5, .85, .36, 1.0, "#d9d1c0"), (12, .84, .40, 1.2, "#cdc4b1"), (18, .82, .41, .8, "#c6bca8")):
        for i in range(rows + 1):
            d, h = (dp, dh) if i < rows else (land, 0)
            if i == 0 and rows != 5:                 # parapet between the ranks
                for w0, w1 in zip(W_, W_[1:]): K.prism(n, "tuff", Polygon([E(a - .15, b - .15, w0), E(a + .05, b + .05, w0), E(a + .05, b + .05, w1), E(a - .15, b - .15, w1)]), zz - .05, zz + .75, "#cfc7b6")
            zz += h
            for k, (w0, w1) in enumerate(zip(W_, W_[1:])):
                if gate((w0 + w1) / 2) and rows == 5: continue
                p, q, r, s = E(a, b, w0), E(a + d, b + d, w0), E(a + d, b + d, w1), E(a, b, w1); K.face(n, "travertin", [(*p, zz), (*q, zz), (*r, zz), (*s, zz)][::-1], col); K.face(n, "travertin", [(*p, zz - h), (*s, zz - h), (*s, zz), (*p, zz)], "#b3a994") if h else None
                if h and k % 4 == 0 and rows > 5: o = .012; K.prism(n, "travertin", Polygon([E(a - d * .5, b - d * .5, w0 - o), E(a, b, w0 - o), E(a, b, w0 + o), E(a - d * .5, b - d * .5, w0 + o)]), zz - h, zz - h / 2, "#a59b86")
            a += d; b += d
    zs = zz                                          # boxes on the top gallery, terrace, outer arcade
    for k in range(N):
        w0, w1 = W_[k], W_[k + 1]; R_ = lambda d0, d1: Polygon([E(a + d0, b + d0, w0), E(a + d1, b + d1, w0), E(a + d1, b + d1, w1), E(a + d0, b + d0, w1)])
        K.prism(n, "putz", R_(0, 1.5), zs - 1, zs + 2.1, "#d9cdb2"); K.prism(n, "tuff", R_(1.5, 3.0), zs - 3.2, zs, "#c4bcaa"); K.prism(n, "tuff", R_(2.8, 3.1), zs, zs + 1.1, "#cfc7b6")
    zt = 25.2; o0, o1 = 3.0, 7.4; w = lambda d: Polygon(F.ell(0, 0, a + d, b + d, N))
    K.prism(n + "_Terrasse", "tuff", w(o1).difference(w(o0)), zt - .5, zt, "#c4bcaa"); K.prism(n + "_Terrasse", "tuff", w(o1).difference(w(o1 - .4)), zt, zt + 1.05, "#cfc7b6")
    for k in range(N):                               # blind arcade
        p, q = E(a + o1, b + o1, W_[k]), E(a + o1, b + o1, W_[k + 1]); l = math.dist(p, q); zg = min(g1(*p), g1(*q)) - .6; h = zt - .5 - zg; ow = l * .72
        if h < 1.5: continue
        K.panel(n + "_Aussenmauer", "bruch", q, p, box(0, zg, l, zt - .5).difference(arch((l - ow) / 2, (l + ow) / 2, zg - .1, min(h - .7, 5.2), 8)), .9, "#c4b69c"); pi, qi = E(a + o1 - .9, b + o1 - .9, W_[k]), E(a + o1 - .9, b + o1 - .9, W_[k + 1]); K.face(n + "_Aussenmauer", "bruch", [(*pi, zg), (*qi, zg), (*qi, zt), (*pi, zt)], "#a3967d")
    for s, w0 in ((1, math.radians(128)), (1, math.radians(52))):   # double outer stairs, city side
        P = np.array(E(a + o1, b + o1, w0)); Q = np.array(E(a + o1, b + o1, w0 + .02)); t = (Q - P) / np.linalg.norm(Q - P); S = Frame(P[0], P[1], math.degrees(math.atan2(t[0], t[1]))); out = 1 if S.inv(F.x, F.y)[1] < 0 else -1; zg = g1(*S.xy(0, out * 3)); L_ = 15.5
        for d in (-1, 1):
            nst = 26
            for i in range(nst): x0 = 1.6 + (L_ - 1.6) * (nst - 1 - i) / nst; bx(K, n + "_Treppe", "travertin", S, *sorted((d * x0, d * (x0 + (L_ - 1.6) / nst))), *sorted((out * -.4, out * 3.2)), zg - .8, zg + (zt - zg) * (i + 1) / nst, "#cfc7b5")
        bx(K, n + "_Treppe", "bruch", S, -1.6, 1.6, *sorted((out * -.6, out * 3.2)), zg - .8, zt, "#c4b69c")
        for i in range(-3, 4): c = i * 4.2; hh = max(.6, (zt - zg) * (1 - max(0, abs(c) - 1.6) / (L_ - 1.6)) - 1.2); wall(K, n + "_Treppe", "bruch", S, c - 1.1, out * 3.25, c + 1.1, out * 3.25, zg - .5, zg + .02 + hh * .8, .04, "#8a7d66") if hh > 1.2 else None
    for e in (0, math.pi):                           # tunnels along the long axis
        for s in (-1, 1): p, q = F.xy(math.cos(e) * 34.5, s * 2.5), F.xy(math.cos(e) * 41, s * 2.5); K.prism(n, "bruch", LineString([p, q]).buffer(.35, cap_style="flat"), z - .1, z + 4.4, "#b3a68d")
        c = math.cos(e); K.panel(n, "tuff", F.xy(c * 41, -2.9), F.xy(c * 41, 2.9), box(0, z - .1, 5.8, z + 7).difference(arch(.6, 5.2, z - .2, 4.3)), .5, "#b9b09f"); K.panel(n, "holz", F.xy(c * 41.7, -2.5), F.xy(c * 41.7, 2.5), box(0, z - .1, 5, z + 4.4), .1, "#30261d")

def palaestra(K):
    F = fr("A02"); n = "Grosse_Palaestra"; z = 18.6; a0, a1, b0, b1 = -78.3, 62.6, -55.4, 50.2; A0, A1, B1 = -71.2, 56, 43; K.drape(n, "erde", F.rect(A0, A1, b0, B1), gz(.05), "#a8a06a", 12)
    s = dict(h=3.5, d=.46, step=2.75, floor=.22, foot=ROT, back=False, depth=6.9)
    portico(K, n + "_Halle_S", F.xy(A0, b0 + .8), F.xy(A0, B1), **s); portico(K, n + "_Halle_W", F.xy(A0, B1), F.xy(A1, B1), **s); portico(K, n + "_Halle_N", F.xy(A1, B1), F.xy(A1, b0 + .8), **s)
    for q, nd in (((a0, b0, a1, b0), 5), ((a1, b0, a1, b1), 1), ((a1, b1, a0, b1), 3), ((a0, b1, a0, b0), 1)):
        L_ = math.dist(q[:2], q[2:]); ds = [L_ * (i + .5) / nd for i in range(nd)]; k = int(L_ // 14)
        for i in range(k):                           # battlemented wall in sections that follow the ground
            u0, u1 = L_ * i / k, L_ * (i + 1) / k; f = lambda u: (q[0] + (q[2] - q[0]) * u / L_, q[1] + (q[3] - q[1]) * u / L_); p, r = f(u0), f(u1); zz = float(np.mean(ground(*np.array([F.xy(*p), F.xy(*r)]).T))); hl = [arch(d - u0 - 1.2, d - u0 + 1.2, zz - 1.4, 5) for d in ds if u0 + 1.3 < d < u1 - 1.3]
            wall(K, n + "_Mauer", "putz", F, *p, *r, zz - 1.2, zz + 5, .5, STUCK, hl); [bx_m(K, n + "_Mauer", F, p, r, m, zz + 5) for m in np.arange(.9, u1 - u0 - .5, 2.1)]
            for lo, hi, c in ((.2, 1.2, ROT), (1.2, 3., "#c9a24a")):
                s_ = box(.02, zz + lo, u1 - u0 - .02, zz + hi)
                for h_ in hl: s_ = s_.difference(h_.buffer(.1))
                K.panel(n + "_Mauer", "putz", F.xy(*p), F.xy(*r), s_, .02, c, .5)
    P = F.rect(-18.9, 2.95, -21.4, 11.3); z = max(g1(x, y) for x, y in P.exterior.coords) + .1; K.prism(n + "_Natatio", "marmor", P.buffer(.8, join_style="mitre").difference(P), z - 1.5, z + .22, "#d9d1c1"); K.flat("Wasser_Natatio", "wasser", P, z + .1, "#2f7a80")
    r = random.Random(2)
    for a in np.arange(A0 + 7, A1 - 5, 8.2):         # rows of planes along the halls (documented as cavities; positions here regular)
        for b in (B1 - 6, B1 - 12, b0 + 8, b0 + 14): x, y = F.xy(a, b); K.put("platane", x, y, g1(x, y), r.random() * 6, r.uniform(.8, 1.1))
    for b in np.arange(b0 + 20, B1 - 16, 8):
        for a in (A0 + 6, A1 - 6): x, y = F.xy(a, b); K.put("platane", x, y, g1(x, y), r.random() * 6, r.uniform(.8, 1.1))
def bx_m(K, n, F, p, r, u, z):
    d = math.dist(p, r); f = lambda t: (p[0] + (r[0] - p[0]) * t / d, p[1] + (r[1] - p[1]) * t / d); q = LineString([F.xy(*f(u - .5)), F.xy(*f(u + .5))]).buffer(.25, cap_style="flat"); K.prism(n, "putz", q, z, z + .8, STUCK)

# ---------- city wall
def stadtmauer(K):
    R = G.OSM["ring"][0]["p"][:-1]; RG = G.RING; n = "Stadtmauer"
    def line(i0, i1, skip=()): return [R[i % len(R)] for i in range(i0, i1 + 1) if i % len(R) not in skip]
    tow = {i: fr(i) for i in ("MTII", "MTIII", "MTV", "MTVI", "MTVII", "MTVIII", "MTIX", "MTX", "MTXI", "MTXII")}; tp = unary_union([f.rect(-4.8, 4.8, -3.8, 3.8) for f in tow.values()])
    # sections between the gates; small notches of the towers are dropped
    secs = [line(134, 143, (137, 138, 139, 140)), line(149, 171, (151, 152, 153, 156, 157, 158, 159, 161, 162, 163, 167, 168)), line(177, 184, (179, 180, 181)), line(188, 202, (190, 191, 192, 193, 195, 196, 197, 198)), line(204, 216, (205, 206, 207, 210, 211, 214))]
    secs = [line(134, 143, (137, 138, 139)), line(148, 172, (151, 152, 153, 156, 157, 158, 160, 161, 162, 167, 168, 169)), line(176, 184, (179, 180, 181, 182)), line(188, 202, (190, 191, 192, 193, 195, 196, 197, 198, 199)), line(203, 216, (205, 206, 207, 208, 209, 210, 211, 212, 214))]
    for s in secs:
        L_ = LineString(s).simplify(1.2); l = L_.length; k = max(2, int(l // 6)); pts = [np.array(L_.interpolate(l * i / k).coords[0]) for i in range(k + 1)]
        c = np.array([RG.centroid.x, RG.centroid.y]); nr = []
        for i in range(k + 1):
            d = pts[min(i + 1, k)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d); m = np.array([d[1], -d[0]]); nr.append(m if np.dot(pts[i] - c, m) > 0 else -m)   # outward
        zo = np.array([g1(*(p + m * 5)) for p, m in zip(pts, nr)]); zi = np.array([g1(*(p - m * 14)) for p, m in zip(pts, nr)]); w = np.ones(7) / 7; sm = lambda v: np.convolve(np.pad(v, 3, mode="edge"), w, "valid")
        zo2 = sm(zo); top = sm(np.maximum(zo2 + 8.0, zi + 3.4))
        for i in range(k):
            p, q, m, o = pts[i], pts[i + 1], nr[i], nr[i + 1]; a = lambda d: Polygon([p + m * d[0], q + o * d[0], q + o * d[1], p + m * d[1]]); z0 = min(zo[i], zo[i + 1]) - 1.5; zt = (top[i] + top[i + 1]) / 2; mid = Point(*(p + q) / 2)
            K.prism(n, "tuff", a((.12, -.9)), z0, min(zo[i], zo[i + 1]) + 2.5, "#dcc99c"); K.prism(n, "tuff", a((0, -.9)), min(zo[i], zo[i + 1]) + 2.5, zt, "#aaa69e"); K.prism(n, "tuff", a((.18, -.95)), zt - .45, zt - .15, "#b9b4aa", bottom=True)
            K.prism(n, "erde", a((-.9, -5.2)), min(zi[i], zi[i + 1]) - 1, zt - .35, "#a3946f"); K.prism(n, "tuff", a((-5.2, -5.9)), min(zi[i], zi[i + 1]) - 1.5, zt - .1, "#b3aea4")
            for s0 in (.0, .5):                      # merlons 1.9 m wide, 3.0 m apart
                e = q - p; u0, u1 = p + e * (s0 + .09), p + e * (s0 + .41); mm = m; K.prism(n, "tuff", Polygon([u0, u1, u1 - mm * .7, u0 - mm * .7]), zt, zt + 1.7, "#a8a49c"); K.prism(n, "tuff", Polygon([u0, u0 + (u1 - u0) * .22, u0 + (u1 - u0) * .22 - mm * 1.5, u0 - mm * 1.5]), zt, zt + 1.7, "#a8a49c")
            K.prism(n, "tuff", a((0, -.6)), zt, zt + .6, "#a8a49c")
            if i % 3 == 1:                           # inner bank and stairs are simplified to a slope
                pass
        for i in range(k):
            p, q, m, o = pts[i], pts[i + 1], nr[i], nr[i + 1]; P0, P1, Q0, Q1 = p - m * 5.9, p - m * 12, q - o * 5.9, q - o * 12; zt = top[i:i + 2].mean() - 1.2; F4 = [(*P0, zt), (*Q0, zt), (*Q1, g1(*Q1) - .1), (*P1, g1(*P1) - .1)]
            nn = np.cross(np.subtract(F4[1], F4[0]), np.subtract(F4[2], F4[0])); K.face(n + "_Wall", "erde", F4 if nn[2] > 0 else F4[::-1], "#98a062")
    for i, f in tow.items(): turm(K, i, f)
    # west and south: terrace walls under the houses built over the old wall
    s = line(3, 128); L_ = LineString(s).simplify(.8); l = L_.length; k = int(l // 5); pts = [L_.interpolate(l * i / k) for i in range(k + 1)]; IN, OUT = RG.buffer(-2.5), RG.buffer(4)
    gm = Point(-250, -166).buffer(8)
    for p, q in zip(pts, pts[1:]):
        m = Point((p.x + q.x) / 2, (p.y + q.y) / 2)
        if m.distance(gm) == 0: continue
        zi = city_edge(p, q); d = np.array([q.x - p.x, q.y - p.y]); d /= np.linalg.norm(d); o = np.array([d[1], -d[0]]); o = o if not RG.contains(Point(m.x + o[0] * 3, m.y + o[1] * 3)) else -o; zo = min(g1(m.x + o[0] * v, m.y + o[1] * v) for v in (8, 14))
        g = LineString([p, q]).buffer(.6, cap_style="square"); K.prism(n + "_Terrasse", "bruch", g, min(zo, zi) - 2, zi + .9, "#c3b698"); K.prism(n + "_Terrasse", "tuff", g.buffer(.08, join_style="mitre"), zi + .9, zi + 1.05, "#cfc7b6", bottom=True)
def city_edge(p, q): return float(np.max(G.city(np.array([p.x, q.x]), np.array([p.y, q.y]))))

def turm(K, i, f):
    """tower: 18.10 m to the ridge above the old outer ground, 7.75 x 9.6 m, three storeys (Maiuri after van der Graaff)"""
    n = f"Stadtmauer_Turm_{i[2:]}"; F = f; out = min((1, -1), key=lambda s: G.RING.buffer(-1).contains(Point(F.xy(s * 9, 0)))); F = f if out == 1 else Frame(f.x, f.y, f.az + 180)
    a, b = 4.8, 3.87; zo = g1(*F.xy(9, 0)); north = i in ("MTX", "MTXI", "MTXII"); z0 = zo - (2 if north else 0); H = 16.1 if i != "MTIX" else 7.4; W = "#e9e4d8"; zt = z0 + H
    fr_ = [box(b + s - .06, z0 + 4.3, b + s + .06, z0 + 5.2) for s in (-1.9, 0, 1.9)] + ([box(b + s - .09, z0 + 8.4, b + s + .09, z0 + 9.6) for s in (-2.4, -.8, .8, 2.4)] + [arch(b + s - .45, b + s + .45, z0 + 12.9, 1.7) for s in (-2.6, -.87, .87, 2.6)] if H > 10 else [])
    si = [box(a + s - .09, z0 + 8.4, a + s + .09, z0 + 9.6) for s in (-2.6, 0, 2.6)] + [arch(a + s - .45, a + s + .45, z0 + 12.9, 1.7) for s in (-3, -1, 1, 3)] if H > 10 else []
    wall(K, n, "putz", F, a, -b, a, b, z0 + 3, zt, .8, W, fr_); wall(K, n, "putz", F, -a, -b, a, -b, z0 + 3, zt, .8, W, si); wall(K, n, "putz", F, a, b, -a, b, z0 + 3, zt, .8, W, si); zb = g1(*F.xy(-9, 0)); wall(K, n, "putz", F, -a, b, -a, -b, z0 + 3, zt, .8, W, [arch(b - .8, b + .8, zb - .1, 2.6)] + ([arch(b + s - .45, b + s + .45, z0 + 12.9, 1.7) for s in (-2, 0, 2)] if H > 10 else []))
    e = .12; K.prism(n, "tuff", F.rect(-a - e, a + e, -b - e, b + e), z0 - 1.5, z0 + 3, "#d6cfbf")
    for zz in ((z0 + 6.7, z0 + 11.5) if H > 10 else ()): K.prism(n, "putz", F.rect(-a - .1, a + .1, -b - .1, b + .1).difference(F.rect(-a + .7, a - .7, -b + .7, b - .7)), zz, zz + .25, "#dcd5c6", bottom=True); K.flat(n, "holz", F.rect(-a + .7, a - .7, -b + .7, b - .7), zz + .1, "#7a5f45")
    for zz in np.arange(z0 + 3.6, zt - 1.4, .62):    # imitation ashlar joints
        for q in ((a + .012, -b, a + .012, b), (-a, -b - .012, a, -b - .012), (a, b + .012, -a, b + .012)): p, r = F.xy(*q[:2]), F.xy(*q[2:]); K.panel(n, "putz", p, r, box(.05, zz, math.dist(p, r) - .05, zz + .05), .011, "#bfb7a6") if not (4.2 < zz - z0 < 5.3 or 8.3 < zz - z0 < 9.7 or 12.7 < zz - z0 < 14.7) else None
    entab(K, n, F, -a + .4, a - .4, -b + .4, b - .4, zt, .9, .8, W, "putz", .9)
    if H > 10: gable(K, n, F, -a, a, -b, b, zt + .9, TILE, .5, (18.1 - 17.0) / b * 1.0 if False else .29, tcol=W)
    else: K.flat(n, "tuff", F.rect(-a, a, -b, b), zt + .7, TUFF)

def tor(K, n, F, w, h, depth, bw, H, side=None, col=KALK, ramp=0):
    """gate: vaulted passage along a (outside at +a), flanking bastions, open court in front"""
    z = g1(F.x, F.y); s = bw / 2; hol = [arch(s - w / 2, s + w / 2, z - 1, h + 1)] + ([arch(s + q * (w / 2 + 1.9) - side[0] / 2, s + q * (w / 2 + 1.9) + side[0] / 2, z - 1, side[1] + 1) for q in (-1, 1)] if side else [])
    K.panel(n, "putz", F.xy(depth / 2, -s), F.xy(depth / 2, s), box(0, z - 1.5, bw, z + H).difference(unary_union(hol)), depth, "#e6dfd0"); K.prism(n, "tuff", F.rect(-depth / 2 - .15, depth / 2 + .15, -s - .15, s + .15), z + H, z + H + .4, "#d3cab8", bottom=True)
    for q in (-1, 1): bx(K, n, "tuff", F, depth / 2, depth / 2 + 8, *sorted((q * (w / 2 + .3), q * s)), z - 2, z + H - 1.2, col); [bx(K, n, "tuff", F, depth / 2 + p, depth / 2 + p + 1.6, *sorted((q * (w / 2 + .3), q * (w / 2 + 1.0))), z + H - 1.2, z + H + .1, "#b5b0a6") for p in (.3, 3.2, 6.1)]
    if ramp:                                         # Porta Marina: the passage lies on a terrace, a ramp leads down to the coast road
        K.prism(n, "bruch", F.rect(-depth / 2, depth / 2 + 8.2, -s, s), z - 11, z + .05, "#c9bda6"); K.flat(n, "lava", F.rect(-depth / 2 - 6, depth / 2 + 8.2, -w / 2, w / 2), z + .08, LAVA)
        a0 = depth / 2 + 8.2; ze = g1(*F.xy(a0 + ramp, 0)); f = lambda x, y: z + .08 + (ze - z) * np.clip((F.inv(x, y)[0] - a0) / ramp, 0, 1); K.prism(n, "bruch", F.rect(a0, a0 + ramp, -w / 2 - .5, w / 2 + .5), ze - 9, f, "#c9bda6"); K.flat(n, "lava", F.rect(a0, a0 + ramp, -w / 2, w / 2), lambda x, y: f(x, y) + .04, LAVA)
    else: K.drape(n, "lava", F.rect(-depth / 2 - 6, depth / 2 + 14, -w / 2, w / 2), gz(.07), LAVA, 5)
def tore(K):
    E = lambda i, az: Frame(float(G.B[i]["x_m"]), float(G.B[i]["y_m"]), az)
    tor(K, "Porta_Nola", E("M05", 57), 3.3, 7, 5.5, 11, 9.2); tor(K, "Porta_Sarno", E("M06", 58), 3.3, 7, 5.5, 11, 9.2); tor(K, "Porta_Nocera", E("M07", 146), 3.6, 7, 6.5, 11, 9.2); tor(K, "Porta_Stabia", E("M08", 154), 3.6, 6.4, 5.5, 13, 8.8)
    F = Frame(-156, 366, 329); tor(K, "Porta_Vesuvio_RW", F, 4.2, 6.5, 5, 15, 8.8)
    F = Frame(-418, 203, 291); z = g1(F.x, F.y); tor(K, "Porta_Ercolano", F, 4.4, 6.66, 17, 14, 9.0, (1.35, 4.0), "#e2dac9")
    F = E("M01", 251); z = g1(F.x, F.y); n = "Porta_Marina"; tor(K, n, Frame(*F.xy(4, 0), 251), 5.35, 8, 23, 14, 9.6, (1.72, 4.0), "#e2dac9", ramp=30)
    F = fr("W01"); z = g1(F.x, F.y); n = "Castellum_aquae"; a, b = 7.0, 5.6
    for i, q in enumerate(((-a, -b, a, -b), (a, -b, a, b), (a, b, -a, b), (-a, b, -a, -b))): L_ = math.dist(q[:2], q[2:]); wall(K, n, "ziegel", F, *q, z - 1, z + 5.8, .9, "#b87a5c", [arch(L_ * u - 1.1, L_ * u + 1.1, z + .5, 4) for u in (.2, .5, .8)]); wall(K, n, "ziegel", F, *q, z - 1, z + 5.6, .5, "#a86e52", (), .4)
    K.prism(n, "tuff", F.rect(-a - .2, a + .2, -b - .2, b + .2), z + 5.8, z + 6.1, "#cfc7b6", bottom=True); V, N, C, T = K.lathe([(4.6 * math.cos(math.pi / 2 * i / 6), 2.2 * math.sin(math.pi / 2 * i / 6)) for i in range(7)][0:], 20, "#c9bda6"); K.add(n + "_Dach", "putz", np.array(V) + [F.x, F.y, z + 6.1], N, np.array(C), T)

def vorstadtthermen(K):
    """Suburban Baths: terraced vaulted halls below Porta Marina (heights assumed)"""
    F = fr("B04"); n = "Vorstadtthermen_RW"; zg = 13.0; W = "#e2d6bd"
    for a0, a1, b0, b1, h, v in ((-28, -14, -8, 4, 6, 1), (-14, -2, -10, 4, 7, 1), (-2, 10, -10, 4, 7, 1), (10, 24, -8, 4, 6, 1), (-28, 24, 4, 10, 8.5, 0)):
        for i, q in enumerate(((a0, b0, a1, b0), (a1, b0, a1, b1), (a1, b1, a0, b1), (a0, b1, a0, b0))):
            L_ = math.dist(q[:2], q[2:]); ww = [arch(L_ * u - 1.1, L_ * u + 1.1, zg + 1.2, 3.2) for u in (.28, .72)] if i == 0 and v else [box(L_ / 2 - .6, zg - .1, L_ / 2 + .6, zg + 2.4)] if i in (1, 3) else []; wall(K, n, "putz", F, *q, zg - 2, zg + h, .5, W, ww)
        K.flat(n, "mosaik", F.rect(a0, a1, b0, b1), zg + .1, "#cfc6b6")
        if v: Q = Frame(*F.xy((a0 + a1) / 2, (b0 + b1) / 2), F.az + 90); K.vault(n + "_Dach", "putz", Q, -(b1 - b0) / 2, (b1 - b0) / 2, -(a1 - a0) / 2, (a1 - a0) / 2, zg + h, "#cdbfa5", 2.6)
        else: K.plane_roof(n + "_Dach", F.rect(a0 - .3, a1 + .3, b0 - .3, b1 + .3), lambda x, y: zg + h + .25 * (F.inv(x, y)[1] - b0), TILE)

def graeber(K):
    """tombs on their OSM outlines; shape chosen from the documented types (altar, aedicula, tower, chamber): assumption"""
    ex = {"N05", "N06"}; bad = [Point(float(G.B[i]["x_m"]), float(G.B[i]["y_m"])) for i in ex]
    for t in G.OSM["grab"]:
        if len(t["p"]) < 4: continue
        p = Polygon(t["p"]).buffer(0)
        if p.geom_type != "Polygon" or p.area < 1.5 or p.area > 420 or any(p.distance(q) < 3 for q in bad) or G.RING.contains(p.centroid): continue
        import haeuser as H
        F, l, w, fi = H.mbr(p); r = H.rnd("grab", t["id"]); z = g1(F.x, F.y); n = "Grab"; c = r.choice(["#ddd5c5", "#cfc4ae", "#d9ccb0", "#c4bcab"]); m = r.choice(["tuff", "marmor", "bruch", "putz"]); k = r.random()
        if fi < .7 or p.area < 5: K.prism(n, m, p, z - 1, z + 1.1, c); continue
        a, b = l / 2, w / 2; h0 = 1.6 + .25 * w; K.prism(n, m, p, z - 1, z + h0, c); K.prism(n, "tuff", F.rect(-a - .12, a + .12, -b - .12, b + .12), z + h0, z + h0 + .22, "#d9d1c1", bottom=True); zz = z + h0 + .22
        if k < .4 and w < 9: bx(K, n, "marmor", F, -a * .55, a * .55, -b * .6, b * .6, zz, zz + 1.7, "#e6dfd1"); bx(K, n, "marmor", F, -a * .62, a * .62, -b * .68, b * .68, zz + 1.7, zz + 1.95, "#e6dfd1", True)
        elif k < .75 and w > 3:
            Q = Frame(F.x, F.y, F.az + 90); q = min(b, 2.4) * .8; u = min(a, 2.6) * .8; h = 2.6
            cols(K, n, "korinthisch", h, .34, Q, [(q, s * u) for s in (-1, -.35, .35, 1)], zz, STUCK, mat="putz_s"); bx(K, n, "putz", Q, -q, q * .1, -u - .1, u + .1, zz, zz + h, "#dccfb4"); bx(K, n, "putz", Q, -q - .1, q + .25, -u - .25, u + .25, zz + h, zz + h + .35, STUCK, True); gable(K, n, Q, -q, q + .1, -u - .1, u + .1, zz + h + .35, TILE, .15, .35); [K.put("statue", *Q.xy(q * .5, s * u * .6), zz, Q.rot, .85) for s in (-1, 1)]
        elif w > 3: q = min(a, b) * .62; bx(K, n, m, F, -q, q, -q, q, zz, zz + 3, c); bx(K, n, "tuff", F, -q - .15, q + .15, -q - .15, q + .15, zz + 3, zz + 3.25, "#d9d1c1", True); V, N, C, T = K.lathe([(q * .95, 0), (q * .95, 1.6), (0, 2.6)], 14, c); K.add(n, "putz", np.array(V) + [F.x, F.y, zz + 3.25], N, np.array(C), T)

# ---------- shared small meshes
def formen(K):
    r = random.Random(1); np.random.seed(4)
    def blob(cx, cy, cz, rx, rz, col, n=7, m=5, jit=.16):
        V, T, C = [], [], []
        for i in range(m + 1):
            t = math.pi * i / m
            for j in range(n):
                w = 2 * math.pi * (j + .5 * (i % 2)) / n; k = 1 + r.uniform(-jit, jit); V.append((cx + rx * k * math.sin(t) * math.cos(w), cy + rx * k * math.sin(t) * math.sin(w), cz + rz * k * math.cos(t)))
        for i in range(m):
            for j in range(n):
                a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n; T += [(a, c, b), (b, c, d)]
        V = np.array(V); N = V - [cx, cy, cz]; N = N / [rx, rx, rz] ; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; base = np.array(__import__("kit").L(col), float); sh = .72 + .45 * (V[:, 2] - (cz - rz)) / (2 * rz) + np.random.uniform(-.09, .09, len(V)); return V, N, np.clip(base * sh[:, None], 0, 255), T
    trunk = lambda h, d, col="#6f5a44": K.lathe([(d / 2, 0), (d * .36, h)], 6, col)
    K.define("obst", "Baum_Obst", "laub", [trunk(1.5, .2), blob(0, 0, 2.3, 1.25, 1.0, "#5c7a36", 7, 4), blob(.6, .3, 1.95, .8, .65, "#66843c", 6, 4)])
    K.define("platane", "Baum_Platane", "laub", [trunk(4.5, .7, "#8d8370"), blob(0, 0, 7.2, 3.6, 2.8, "#5f7f35", 9, 6), blob(1.9, 1, 5.7, 2.2, 1.7, "#6a8a3b"), blob(-1.7, -1.3, 6.1, 2.1, 1.6, "#577530")])
    K.define("pinie", "Baum_Pinie", "laub", [trunk(8.5, .55, "#7d6048"), blob(0, 0, 10, 4.3, 1.5, "#3f5f2c", 10, 5), blob(1.7, .8, 9.2, 2.6, 1., "#466830", 7, 4)])
    K.define("zypresse", "Baum_Zypresse", "laub", [trunk(1, .25), blob(0, 0, 4.6, .85, 4.2, "#33502a", 7, 7, .08)])
    K.define("olive", "Baum_Olive", "laub", [trunk(1.6, .4, "#7f7464"), blob(0, 0, 3.1, 1.9, 1.5, "#75855a", 8, 5), blob(-.9, .7, 2.6, 1.1, .9, "#7f8e63", 6, 4)])
    K.define("eiche", "Baum_Eiche", "laub", [trunk(2.6, .5), blob(0, 0, 5, 2.9, 2.6, "#4d6a30", 8, 6, .2), blob(1.6, -.8, 4, 1.8, 1.5, "#587636", 6, 4)])
    K.define("strauch", "Busch_Strauch", "laub", [blob(0, 0, .5, .65, .6, "#55732f", 6, 3)]); K.define("lorbeer", "Busch_Lorbeer", "laub", [trunk(.6, .1), blob(0, 0, 1.4, .6, 1.0, "#3f5d2b", 6, 5)])
    K.define("rebe", "Baum_Rebe", "laub", [trunk(1.5, .06), blob(0, 0, 1.55, .85, .5, "#6f8f3a", 5, 3, .25)])
    skin, tog = "#e9e2d4", "#ece6da"
    K.define("statue", "Statue_Figur", "marmor_s", [K.lathe([(.30, 0), (.27, .5), (.25, .95), (.29, 1.3), (.24, 1.5), (.09, 1.56), (.075, 1.62), (.115, 1.7), (.12, 1.8), (.07, 1.9), (0, 1.93)], 10, tog, 5, .06), K.cube(.2, .34, -.02, .3, 1.0, 1.12, tog), K.cube(-.42, .42, -.35, .35, -.1, 0, tog)])
    K.define("sitzend", "Statue_Sitzend", "marmor_s", [K.cube(-.45, .45, -.5, .35, 0, .6, tog), K.cube(-.45, .45, -.5, -.35, .6, 1.4, "#cbb277"), K.lathe([(.32, .55), (.3, 1.1), (.24, 1.35), (.08, 1.42), (.13, 1.55), (.12, 1.72), (0, 1.8)], 10, tog, 5, .05), K.cube(-.28, .28, .0, .62, .5, .72, tog), K.cube(-.26, .26, .42, .66, 0, .6, tog)])
    H = [K.cube(-.22, .22, -.75, .7, 1.05, 1.6, "#8a7a4c"), K.cube(-.15, .15, .55, .95, 1.5, 2.15, "#8a7a4c"), K.cube(-.11, .11, .85, 1.35, 1.95, 2.2, "#8a7a4c"), K.cube(-.05, .05, -.95, -.72, .8, 1.5, "#8a7a4c")] + [K.cube(x - .07, x + .07, y - .08, y + .08, 0, 1.1, "#8a7a4c") for x in (-.14, .14) for y in (-.62, .56)] + [K.lathe([(.2, 1.55), (.22, 2.0), (.16, 2.3), (.06, 2.36), (.11, 2.46), (.1, 2.62), (0, 2.68)], 8, "#97865a"), K.cube(-.34, -.2, -.05, .2, 1.2, 1.75, "#97865a"), K.cube(.2, .34, -.05, .2, 1.2, 1.75, "#97865a")]
    K.define("pferd", "Statue_Reiter", "metall", H); K.define("omphalos", "Statue_Omphalos", "tuff_s", [K.lathe([(.35, 0), (.33, .3), (.2, .6), (0, .7)], 12, "#cfc7b6")]); K.define("sonnenuhr", "Statue_Sonnenuhr", "marmor", [K.cube(-.25, .25, -.2, .2, 0, .4, "#e6dfd1")])
    K.define("atlant", "Statue_Atlant", "tuff_s", [K.lathe([(.25, 0), (.35, .4), (.42, 1.0), (.3, 1.25), (.16, 1.3), (.2, 1.5), (0, 1.7)], 8, "#cfc4ae")]); K.define("antefix", "Dach_Antefix", "dach", [K.cube(-.16, .16, -.06, .06, 0, .42, "#d08050")])
    K.define("amphore", "Amphore", "ton_s", [K.lathe([(.03, 0), (.12, .2), (.17, .55), (.15, .75), (.06, .88), (.05, 1.05), (.075, 1.08)], 9, "#b5764e")]); K.define("dolium", "Dolium", "ton_s", [K.lathe([(.2, 0), (.5, .5), (.5, .8), (.3, 1.1), (.34, 1.15)], 12, "#b5764e")])
    K.define("trittstein", "Trittstein", "lava", [K.cube(-.55, .55, -.36, .36, -.1, .27, "#99968f")])

# levelled areas, known before anything is placed on the ground
def ebenen():
    f = fr("A01"); F = Frame(*f.xy(-.5, -2), f.az + 2.7); G.FLAT += [(fr("T01").rect(-15, 32, -20, 20), 15.2), (fr("T02").rect(-19, 19, -15, 15), 13.45), (Frame(234.9, -182.5, 145).rect(-33, 33, -27, 27), 13.9), (Polygon(F.ell(0, 0, 68.5, 52.5)), 12.4), (fr("B04").rect(-30, 26, -22, 10), 13.0)]
