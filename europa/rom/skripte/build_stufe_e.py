"""Rome, stage E: the whole city in the detail standard (tools/DETAIL_STANDARD.md). Colosseum: kolosseum_detail.py.
Usage: python3 build_stufe_e.py      Output: modell/rom_stufe_e.blend and .glb, viewer/model.b64.txt, viewer/tex/boden.png
Sources and assumptions: daten/stufe_e.md
"""
import base64, gzip, json, math, os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..")); sys.path[:0] = [HERE, os.path.normpath(os.path.join(ROOT, "..", "..", "tools"))]
from detail_kit import *
import planum_e as PL
J = json.load(open(os.path.join(ROOT, "daten", "rom_daten_v6.json"), encoding="utf-8"))["ephesus_3d_master"]
DEM = PL.planiere(np.loadtxt(os.path.join(ROOT, "daten", "rom_dem_antik_stuetzpunkte_10m.asc"), skiprows=6)); NY, NX = DEM.shape; X0, Y1, ST = -1200.0, 1100.0, 10.0; X1, Y0 = X0 + ST * (NX - 1), Y1 - ST * (NY - 1)
LV = PL.LEVEL; rng = np.random.default_rng(12); pi = math.pi
def hz(x, y):
    fj = min(max((x - X0) / ST, 0), NX - 1.001); fi = min(max((Y1 - y) / ST, 0), NY - 1.001); j, i = int(fj), int(fi); a, b = fj - j, fi - i
    return float((DEM[i, j] * (1 - a) + DEM[i, j + 1] * a) * (1 - b) + (DEM[i + 1, j] * (1 - a) + DEM[i + 1, j + 1] * a) * b)

COLOR = {  # linear base colours; the neutral texture multiplies them
    "E_ashlar_0": (.80, .66, .48), "E_ashlar_1": (.55, .47, .36), "E_slab_0": (.78, .68, .54), "E_slab_1": (.50, .43, .34), "E_stone_1": (.72, .62, .48), "E_marble_0": (.72, .67, .59), "E_marble_1": (.80, .66, .36), "E_marble_2": (.46, .24, .26), "E_marble_3": (.42, .50, .42),
    "E_brick_0": (.60, .30, .19), "E_brick_1": (.70, .43, .28), "E_basalt_0": (.24, .235, .23), "E_plaster_0": (.86, .74, .55), "E_plaster_1": (.80, .73, .60), "E_plaster_2": (.80, .58, .36), "E_plaster_3": (.74, .46, .33), "E_plaster_4": (.88, .78, .62), "E_plaster_5": (.70, .60, .46), "E_plaster_red": (.46, .13, .09),
    "E_tile_0": (.66, .30, .17), "E_tile_1": (.58, .25, .15), "E_tile_2": (.72, .38, .23), "E_wood_0": (.20, .12, .07), "E_wood_1": (.30, .19, .11), "E_wood_2": (.12, .20, .17), "E_dark_0": (.018, .015, .012), "E_cloth_0": (.62, .50, .32), "E_cloth_1": (.40, .10, .07), "E_cloth_2": (.66, .62, .52),
    "E_granite_0": (.42, .40, .39), "E_granite_1": (.50, .33, .29), "E_bronze_0": (.42, .26, .11), "E_gold_0": (.80, .52, .16), "E_water_0": (.05, .13, .14), "E_sand_0": (.70, .54, .34), "E_bark_0": (.13, .085, .055),
    "E_leaf_pine": (.050, .085, .028), "E_leaf_cypress": (.030, .058, .026), "E_leaf_oak": (.060, .085, .030), "E_leaf_olive": (.17, .19, .11)}
for k in list(COLOR):
    if k.startswith("E_tile_"): COLOR[k.replace("tile", "tilez")] = COLOR[k]
    if k.startswith("E_leaf_"): COLOR[k.replace("leaf", "foliage")] = tuple(1.35 * c for c in COLOR[k])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; COLL = sc.collection; MC = {}
def mat(n):
    if n not in MC: m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*COLOR[n], 1); b.inputs["Roughness"].default_value = .12 if "water" in n else .85; m.use_backface_culling = False; MC[n] = m
    return MC[n]
INST = {}                                         # prototype -> [x, y, z, rot, sx, sy, sz]
CK = {"cm": ("corinth", "E_marble_0", "E_marble_0"), "cg": ("corinth", "E_marble_0", "E_granite_0"), "cr": ("corinth", "E_marble_0", "E_granite_1"), "cy": ("corinth", "E_marble_0", "E_marble_1"), "cp": ("corinth", "E_marble_0", "E_marble_2"), "im": ("ionic", "E_marble_0", "E_marble_0"), "ig": ("ionic", "E_marble_0", "E_granite_0"), "tt": ("tuscan", "E_stone_1", "E_ashlar_0")}
WAYS, WALKS = {"geht_mann": [], "geht_frau": [], "geht_mann2": []}, []
def FIG(k, j, s_):                                # statues come from tools/figures/ (statues.bin); riders and teams are gilded
    if k == "Reiter": return "Fig_gold_st_reiter"
    if k == "Quadriga": return "Fig_gold_st_quadriga"
    return "Fig_" + ("st_toga", "st_panzer", "st_goettin")[(j * 7 + len(WAYS)) % 3] if k == "Statue" else k
class Bld:
    def __init__(s, name): s.name, s.m, s.r, s.c, s.i = name, Mesh(), Mesh(), [], []
    def col(s, k, x, y, z, H, r): s.c.append((k, x, y, z, H, r))
    def row(s, k, p, q, n, z, H, r, skip=()):
        for i in range(n):
            if i not in skip: t = i / max(1, n - 1); s.col(k, p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z, H, r)
    def put(s, x, y, z, rot=0.0):
        c, sn = math.cos(rot), math.sin(rot)
        for k, a, b, h, H, r in s.c: INST.setdefault("S_" + k, []).append([x + a * c - b * sn, y + a * sn + b * c, z + h, rot, r / .5, r / .5, H / 10])
        for j_, (k, a, b, h, ro, sx, sy, sz) in enumerate(s.i): INST.setdefault(FIG(k, j_, sx), []).append([x + a * c - b * sn, y + a * sn + b * c, z + h, rot + ro, sx, sy, sz])
        for nm, m in ((s.name, s.m), (s.name + "_Dach", s.r)):
            if m.q: w = Mesh(); w.place(m, x, y, z, rot); to_blender(nm, w, mat, COLL)
        print("%-22s %7d Flaechen, %d Saeulen" % (s.name, s.m.faces() + s.r.faces(), len(s.c)), flush=True)
A0, A1, M0, SL = "E_ashlar_0", "E_ashlar_1", "E_marble_0", "E_slab_0"

def hall(b, x0, x1, y0, y1, z, h, m="E_brick_0", op=None, roof="x", rise=None, t=1.0, tile="0", trim="E_stone_1", floor="E_marble_0", frame=None, base=4.0, over=.8):
    """rectangular hall; op: dict side -> openings along the counter-clockwise side"""
    op = op or {}; S = {"s": ((x0, y0), (x1, y0)), "e": ((x1, y0), (x1, y1)), "n": ((x1, y1), (x0, y1)), "w": ((x0, y1), (x0, y0))}
    for k, (p, q) in S.items(): wall(b.m, p, q, z, z + h, t, op.get(k, []), m, frame=frame or trim)
    R = rect(x0, x1, y0, y1); mould(b.m, R, [(.25, z - base), (.25, z + .9), (.12, z + 1.05), (0, z + 1.1)], trim); e = max(.7, h * .09); mould(b.m, R, entab_profile(z + h - e, e, e * .75), trim)
    b.m.quad((x0 + t, y0 + t, z + .02), (x1 - t, y0 + t, z + .02), (x1 - t, y1 - t, z + .02), (x0 + t, y1 - t, z + .02), floor)
    if roof in ("x", "y"): gable(b.r, x0, x1, y0, y1, z + h, rise or .22 * ((y1 - y0) if roof == "x" else (x1 - x0)), roof, over, "E_tile_" + tile, m)
    elif roof == "h": hip(b.r, x0, x1, y0, y1, z + h, rise or .2 * min(x1 - x0, y1 - y0), over, tile)
    elif roof == "f": b.r.quad((x0, y0, z + h - .1), (x1, y0, z + h - .1), (x1, y1, z + h - .1), (x0, y1, z + h - .1), "E_slab_1"); mould(b.r, R, [(0, z + h - .2), (0, z + h + .9), (-.4, z + h + .9), (-.4, z + h - .2)], trim)
def court(b, x0, x1, y0, y1, z, dep, H, r, k="cm", sp=3.6, two=False, wallm=None, tile="0", centre=None, sides="snwe"):
    """peristyle: colonnades along the inner edge of a ring of depth dep, lean-to roofs falling inwards"""
    a, c, d, e = x0 + dep, x1 - dep, y0 + dep, y1 - dep; nx, ny = max(2, round((c - a) / sp)) + 1, max(2, round((e - d) / sp)) + 1; eh = H * .19
    b.m.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), "E_marble_0"); b.m.quad((a - .5, d - .5, z + .03), (c + .5, d - .5, z + .03), (c + .5, e + .5, z + .03), (a - .5, e + .5, z + .03), centre or "E_slab_0")
    for lv in range(2 if two else 1):
        zz = z + lv * (H + eh)
        if "s" in sides: b.row(k, (a, d), (c, d), nx, zz, H, r)
        if "n" in sides: b.row(k, (a, e), (c, e), nx, zz, H, r)
        if "w" in sides: b.row(k, (a, d), (a, e), ny, zz, H, r, (0, ny - 1))
        if "e" in sides: b.row(k, (c, d), (c, e), ny, zz, H, r, (0, ny - 1))
        pr = [(-o, zc) for o, zc in entab_profile(zz + H, eh, eh * .5, r * .85, -r * .85)]; mould(b.m, rect(a, c, d, e), pr, "E_marble_0")
        if lv or not two: zt = zz + H + eh
        else: b.m.quad((x0, y0, zz + H + eh * .9), (x1, y0, zz + H + eh * .9), (x1, d, zz + H + eh * .9), (x0, d, zz + H + eh * .9), "E_slab_0"); b.m.quad((x0, e, zz + H + eh * .9), (x1, e, zz + H + eh * .9), (x1, y1, zz + H + eh * .9), (x0, y1, zz + H + eh * .9), "E_slab_0"); b.m.quad((x0, d, zz + H + eh * .9), (a, d, zz + H + eh * .9), (a, e, zz + H + eh * .9), (x0, e, zz + H + eh * .9), "E_slab_0"); b.m.quad((c, d, zz + H + eh * .9), (x1, d, zz + H + eh * .9), (x1, e, zz + H + eh * .9), (c, e, zz + H + eh * .9), "E_slab_0")
    o = .9; hi = zt + (dep + o) * .33
    A, B, C, D = (x0, y0, hi), (x1, y0, hi), (x1, y1, hi), (x0, y1, hi); a, c, d, e = a + o, c - o, d + o, e - o; E, F, G, I = (a, d, zt + .15), (c, d, zt + .15), (c, e, zt + .15), (a, e, zt + .15)
    b.r.quad(A, B, F, E, "E_tile_" + tile); b.r.quad(C, D, I, G, "E_tile_" + tile); b.r.quad(B, C, G, F, "E_tilez_" + tile); b.r.quad(D, A, E, I, "E_tilez_" + tile); mould(b.r, rect(a, c, d, e), [(0, zt - .1), (0, zt + .2)], "E_tile_" + tile)
    if wallm: mould(b.m, rect(x0, x1, y0, y1), [(0, z), (0, hi + .3), (.5, hi + .3), (.5, z - 3)], wallm); mould(b.m, rect(x0 - .5, x1 + .5, y0 - .5, y1 + .5), [(0, hi - .3), (.25, hi), (.25, hi + .35), (-.6, hi + .35)], "E_stone_1")
    return hi
def temple(b, w, l, ph, nf, ns, H, r, k="cm", cw=None, porch=None, cella="E_marble_0", per=True, pseudo=False, front_steps=True, tile="E_tile_0"):
    """front towards -y, centre of the podium at the origin"""
    x, y0, y1 = w / 2, -l / 2, l / 2; ys = y0 + (ph * 1.0 if front_steps else 0)
    b.m.quad((-x, ys, ph), (x, ys, ph), (x, y1, ph), (-x, y1, ph), "E_marble_0"); mould(b.m, [(-x, y0 - .4), (x, y0 - .4), (x, y1), (-x, y1)] if False else rect(-x, x, ys, y1), podium_profile(0, ph), "E_ashlar_0" if cella != "E_marble_0" else "E_marble_0")
    n = max(3, round(ph / .2)); tr = (ys - y0 + 2.0) / n
    for i in range(n): b.m.box(-x + 1.6, x - 1.6, ys - (n - i) * tr, ys + .1, -1 if i == 0 else ph * i / n - .1, ph * (i + 1) / n, "E_marble_0")
    for sg in (-1, 1): b.m.box(*sorted((sg * x, sg * (x - 1.6))), y0 - 1.6, ys + .1, -1, ph, "E_marble_0")
    ix, a, e = x - r * 1.9, ys + r * 1.9, y1 - r * 1.9; sx = 2 * ix / (nf - 1); eh = H * .22
    b.row(k, (-ix, a), (ix, a), nf, ph, H, r); sy = (e - a) / (ns - 1)
    if per:
        b.row(k, (-ix, e), (ix, e), nf, ph, H, r)
        for sg in (-1, 1): b.row(k, (sg * ix, a), (sg * ix, e), ns, ph, H, r, (0, ns - 1))
    else:
        for i in range(1, porch or 2): b.col(k, -ix, a + i * sx, ph, H, r); b.col(k, ix, a + i * sx, ph, H, r)
    c = cw or (ix - sx if per else ix); f = a + (2 * sy if per else (porch or 2) * sx); g = e - (sy if per else 0) + (r if not per else 0)
    wall(b.m, (-c, f), (c, f), ph, ph + H, 1.0, [(c - min(2.4, c * .4), c + min(2.4, c * .4), ph + .02, ph + H * .72, "r")], cella, frame="E_marble_0")
    for p, q in (((c, f), (c, g)), ((c, g), (-c, g)), ((-c, g), (-c, f))): wall(b.m, p, q, ph, ph + H, 1.0, [], cella)
    if not per:
        for sg in (-1, 1):
            for i in range(int((g - f) / sx) + 1): b.m.box(*sorted((sg * c, sg * (c + .18))), f + i * sx - r, f + i * sx + r, ph, ph + H, "E_marble_0")
    b.m.quad((-c + 1, f + 1, ph + .03), (c - 1, f + 1, ph + .03), (c - 1, g - 1, ph + .03), (-c + 1, g - 1, ph + .03), "E_marble_2")
    b.m.box(-1.6, 1.6, g - 5, g - 2, ph, ph + 2.2, "E_marble_0"); b.m.lathe((0, g - 3.5, ph + 2.2), [(1.1, 0), (.95, 1.6), (.75, 2.6), (.95, 3.4), (.5, 4.0), (.28, 4.2), (.42, 4.6), (.38, 5.1), (.02, 5.35)], "E_gold_0", 10)
    R = rect(-ix - r * .85, ix + r * .85, a - r * .85, (e if per else g) + r * .85); mould(b.m, R, entab_profile(ph + H, eh, eh * .5), "E_marble_0"); mould(b.m, R, [(-2 * r, ph + H + eh), (-2 * r, ph + H), (0, ph + H)], "E_marble_0")
    dn = int((R[1][0] - R[0][0]) / .8); de = ph + H + eh * .70
    for i in range(dn): u = R[0][0] + (i + .5) * .8; b.m.box(u - .2, u + .2, R[0][1] - eh * .33, R[0][1], de - .02, de + eh * .10, "E_marble_0", True)
    b.m.quad((R[0][0], R[0][1], ph + H + .02), (R[1][0], R[1][1], ph + H + .02), (R[2][0], R[2][1], ph + H + .02), (R[3][0], R[3][1], ph + H + .02), "E_wood_0")
    hh = (R[1][0] - R[0][0]) * .5 * .42; gable(b.r, R[0][0], R[1][0], R[0][1], R[2][1], ph + H + eh, hh, "y", eh * .5, tile, "E_marble_0")
    for x_, z_ in ((0, hh + .5), (-ix, .3), (ix, .3)): b.r.lathe((x_, R[0][1] + .2, ph + H + eh + z_), [(.5, 0), (.5, .3), (.3, .4), (.42, .9), (.25, 1.5), (.02, 1.9)], "E_gold_0", 8)
def statue(b, x, y, z, s=1.0, m="E_marble_0", ped=1.8):
    b.m.box(x - .7 * s, x + .7 * s, y - .7 * s, y + .7 * s, z, z + .2, m); b.m.box(x - .55 * s, x + .55 * s, y - .55 * s, y + .55 * s, z + .2, z + ped - .2, m); b.m.box(x - .7 * s, x + .7 * s, y - .7 * s, y + .7 * s, z + ped - .2, z + ped, m)
    b.i.append(("Statue", x, y, z + ped, rng.uniform(0, 6.28) if m != "E_marble_0" else 0, s, s, s))
def arcs(cx, cy, r, a0, a1, n): return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def paving(b, x0, x1, y0, y1, z, m=SL, kerb=True):
    b.m.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), m)
    if kerb: mould(b.m, rect(x0, x1, y0, y1), [(.7, z - 2.5), (.7, z - .2), (.35, z - .2), (.35, z), (0, z)], "E_stone_1")

# ================================================================= Forum Romanum (z = 0 at the paving)
b = Bld("Forum"); paving(b, -120, 120, -45, 45, 0); z0 = 0
# Basilica Julia: central hall 82 x 18 m, five aisles, two arcaded storeys with engaged columns
def basilica_iulia():
    o = Bld("Basilica_Julia"); L, D = 101.0, 49.0; h1, h2 = 9.2, 8.2; ph = 1.2; paving(o, 0, L, 0, D, ph, "E_marble_0", False); mould(o.m, rect(0, L, 0, D), steps_profile(-.4, ph, .36), "E_marble_0")
    x0, x1, y0, y1 = 1.5, L - 1.5, 1.5, D - 1.5
    for lv, (zz, h, k) in enumerate(((ph, h1, "tt"), (ph + h1, h2, "im"))):
        for p, q, n in (((x0, y0), (x1, y0), 18), ((x1, y0), (x1, y1), 8), ((x1, y1), (x0, y1), 18), ((x0, y1), (x0, y0), 8)):
            Ls = math.hypot(q[0] - p[0], q[1] - p[1]); wall(o.m, p, q, zz, zz + h, 1.3, bays(Ls, n, 3.7, zz + (.02 if lv == 0 else 1.0), zz + 6.6, "a"), "E_marble_0", frame="E_marble_0"); dv = ((q[0] - p[0]) / Ls, (q[1] - p[1]) / Ls)
            for i in range(n + 1): u = Ls * i / n; o.col("tt" if lv == 0 else "im", p[0] + dv[0] * u, p[1] + dv[1] * u, zz, h - 1.7, .48)
        mould(o.m, rect(x0, x1, y0, y1), entab_profile(zz + h - 1.7, 1.7, .75, .42), "E_marble_0")
        for i in range(1, 17):
            for y in (8.5, 15.5, D - 15.5, D - 8.5): xx = x0 + (x1 - x0) * (i + .0) / 17; o.m.box(xx - .6, xx + .6, y - .6, y + .6, zz, zz + h, "E_marble_0")
        o.m.quad((x0, y0, zz + h - .15), (x1, y0, zz + h - .15), (x1, 15.5, zz + h - .15), (x0, 15.5, zz + h - .15), "E_wood_0"); o.m.quad((x0, D - 15.5, zz + h - .15), (x1, D - 15.5, zz + h - .15), (x1, y1, zz + h - .15), (x0, y1, zz + h - .15), "E_wood_0")
    zt = ph + h1 + h2; o.r.quad((x0 - .8, y0 - .8, zt + .05), (x1 + .8, y0 - .8, zt + .05), (x1 + .8, 15.5, zt + 3.8), (x0 - .8, 15.5, zt + 3.8), "E_tile_0"); o.r.quad((x1 + .8, y1 + .8, zt + .05), (x0 - .8, y1 + .8, zt + .05), (x0 - .8, D - 15.5, zt + 3.8), (x1 + .8, D - 15.5, zt + 3.8), "E_tile_0")
    cx0, cx1 = L / 2 - 41, L / 2 + 41; hall(o, cx0, cx1, 15.5, D - 15.5, zt, 8.0, "E_plaster_1", {"s": bays(82, 16, 2.6, zt + 4.2, zt + 6.9, "a"), "n": bays(82, 16, 2.6, zt + 4.2, zt + 6.9, "a")}, "x", 4.2, 1.0, "0", base=0, floor="E_wood_0"); return o
basilica_iulia().put(-78, -98, 14, 0)
# Temple of Castor and Pollux: podium 32 x 49.5 x 7 m, 8 x 11 Corinthian columns, front to the square (north)
o = Bld("Castortempel"); temple(o, 32, 49.5, 7.0, 8, 11, 14.8, .74, "cm"); o.put(49, -73, 14, pi)
# Curia: interior 25.2 x 17.6 m, brick-faced, corner buttresses, marble below, stucco above
o = Bld("Curia"); hall(o, -10.3, 10.3, -14.1, 14.1, 1.2, 21, "E_plaster_1", {"s": [(8.3, 12.3, 1.22, 8.0, "r")] + bays(20.6, 3, 2.6, 13.0, 17.0, "w")}, "y", 4.6, 1.5, "1"); wall(o.m, (-10.35, -14.2), (10.35, -14.2), 1.2, 7.5, .1, [(8.3, 12.4, 1.22, 7.49, "r")], "E_marble_0", back=False)
for sx in (-1, 1):
    for sy in (-1, 1): o.m.box(*sorted((sx * 9.2, sx * 11.6)), *sorted((sy * 12.9, sy * 15.3)), -.5, 20.5, "E_brick_0")
for i in range(6): o.m.box(-7, 7, -14.1 - (6 - i) * .4, -14, -.5 if i == 0 else .2 * i - .1, .2 * (i + 1), "E_marble_0")
o.put(-82, 62, 14, 0)
# Basilica Aemilia: interior nearly 100 x 30 m, portico with shops in front, nave and surrounding aisle
o = Bld("Basilica_Aemilia"); paving(o, -50, 50, -4, 38, .8, "E_marble_0", False); mould(o.m, rect(-50, 50, -4, 38), steps_profile(-.4, .8, .36), "E_marble_0")
wall(o.m, (-49, -3), (49, -3), .8, 9.0, 1.2, bays(98, 16, 3.9, .82, 7.0, "a"), "E_marble_0", frame="E_marble_0"); wall(o.m, (-49, 2.5), (49, 2.5), .8, 9.0, .8, bays(98, 16, 3.0, .82, 4.4, "r"), "E_ashlar_1", frame="E_stone_1")
for i in range(17): o.col("tt", -49 + i * 98 / 16, -3.05, .8, 6.6, .46); o.col("im", -49 + i * 98 / 16, -3.05, 9.0, 5.6, .40)
mould(o.m, [(-49, -3), (49, -3)], entab_profile(7.4, 1.6, .75, .42), "E_marble_0", False); wall(o.m, (-49, -2.4), (49, -2.4), 9.0, 14.8, .8, bays(98, 16, 3.0, 9.8, 13.6, "a"), "E_marble_0", frame="E_marble_0"); mould(o.m, [(-49, -2.6), (49, -2.6)], entab_profile(14.6, 1.4, .7, .42), "E_marble_0", False)
o.m.quad((-49, -3, 8.95), (49, -3, 8.95), (49, 8, 8.95), (-49, 8, 8.95), "E_slab_0"); shed(o.r, -50, 50, -3.6, 13, 16.0, 19.2, "y0", "0")
hall(o, -49, 49, 8, 37.5, .8, 15.2, "E_ashlar_0", {"n": bays(98, 14, 2.2, 6.5, 10.5, "w"), "s": bays(98, 8, 2.6, .82, 5.0, "r")}, None, t=1.0, floor="E_marble_2"); o.r.quad((49.8, 38.2, 16), (-49.8, 38.2, 16), (-49.8, 32.5, 18.2), (49.8, 32.5, 18.2), "E_tile_0")
hall(o, -44, 44, 13, 32.5, 16.0, 8.2, "E_plaster_1", {"s": bays(88, 16, 2.4, 20.0, 22.8, "a"), "n": bays(88, 16, 2.4, 20.0, 22.8, "a")}, "x", 4.4, .9, "0", base=0, floor="E_wood_0")
for y in (13, 32.5): o.row("cp", (-44, y), (44, y), 17, .82, 9.4, .5)
o.put(-8, 49, 14, 0)
# Temple of Divus Iulius, Temple of Saturn, Temple of Vespasian, Rostra (sizes: assumptions)
o = Bld("Tempel_Divus_Iulius"); temple(o, 26, 30, 5.5, 6, 6, 11.8, .60, "cm", per=False, porch=2); o.put(103, 0, 14, -pi / 2)
o = Bld("Saturntempel"); temple(o, 22.5, 38, 8.0, 6, 9, 11.0, .68, "ig", per=False, porch=3, cella="E_ashlar_0"); o.put(-103, -30, 14, pi / 2)
o = Bld("Vespasiantempel"); temple(o, 21, 32, 5.0, 6, 7, 13.2, .70, "cm", per=False, porch=2); o.put(-107, 8, 14, pi / 2)
mould(b.m, rect(-86, -76, -12, 12), podium_profile(0, 3.6), "E_marble_0"); b.m.quad((-86, -12, 3.6), (-76, -12, 3.6), (-76, 12, 3.6), (-86, 12, 3.6), SL)
for y in np.linspace(-10.5, 10.5, 9): b.m.beam((-75.3, y, 2.2), (-73.2, y, 2.0), .35, .3, "E_bronze_0")
for i, x in enumerate(np.linspace(-66, 24, 7)): b.m.box(x - 1.6, x + 1.6, -43.2, -40, 0, 3.8, "E_brick_1"); mould(b.m, rect(x - 1.6, x + 1.6, -43.2, -40), [(0, 3.3), (.25, 3.5), (.25, 3.8), (0, 3.8)], M0); b.col("cg" if i % 2 else "cr", x, -41.6, 3.8, 12.5, .65); b.i.append(("Statue", x, -41.6, 16.3, pi, 1.5, 1.5, 1.5))
b.i.append(("Reiter", 8, 6, 0, 0, 1.7, 1.7, 1.7))
for x, y in ((-60, 22), (-48, 24), (30, 24), (44, 26), (60, 22), (70, -22), (78, 20), (-58, -24), (34, -20)): statue(b, x, y, 0, 1.25)
b.put(0, 0, 14, 0)

# ================================================================= Trajan's Forum: open square 91 x 120 m, basilica 117 x 55 m, column
b = Bld("Trajansforum"); TX, TY, TZ = PL.CX["tr"], 0.0, LV["Trajansforum"]; paving(b, -45.5, 45.5, 222, 342, 0, "E_marble_0", False); H, r = 8.2, .46
for sg in (-1, 1):
    n = 29; b.row("cp", (sg * 45.5, 226), (sg * 45.5, 340), n, .55, H, r); b.row("cy", (sg * 52.5, 226), (sg * 52.5, 340), n, .55, H, r); xa, xb = sorted((sg * 45.0, sg * 60.0))
    b.m.box(*sorted((sg * 44.6, sg * 45.0)), 222, 342, -.4, .28, M0); b.m.box(xa, xb, 222, 342, -2, .55, M0); xf = sg * 45.5
    P = [(xf - .4, 222), (xf + .4, 222), (xf + .4, 342), (xf - .4, 342)]; mould(b.m, P, entab_profile(.55 + H, 1.7, .6), M0); b.m.box(*sorted((xf - .3, xf + .3)), 222, 342, 2.25 + H, 5.4 + H, M0); mould(b.m, [(xf - .3, 222), (xf + .3, 222), (xf + .3, 342), (xf - .3, 342)], [(0, H + 5.0), (.25, H + 5.2), (.25, H + 5.5), (0, H + 5.5)], M0)
    for i in range(n - 1):
        y = 226 + (i + .5) * 114 / (n - 1); xo = xf - sg * .42
        b.i.append(("Statue", xo, y + 2.03, 2.3 + H, pi / 2 * sg, 1.45, 1.45, 1.45))
        if i % 2 == 0: b.m.lathe((xf - sg * .02, y, 3.9 + H), [(0, 0)] * 2, "E_gold_0", 4) if False else b.m.grid([[(xf - sg * (.32 + e), y + q * math.cos(a), 3.85 + H + q * math.sin(a)) for q, e in ((.95, 0), (.95, .1), (.8, .16), (.3, .2), (.01, .3))] for a in np.linspace(0, 2 * pi, 16, endpoint=False)], "E_gold_0", True, cu=True)
    shed(b.r, *sorted((sg * 44.6, sg * 60.5)), 222, 342, 2.4 + H + .2 if False else H + 2.6, H + 6.2, "x1" if sg < 0 else "x0", "1"); xw = sg * 60.0
    # back wall with a semicircular exedra (radius 20 m) in the middle
    for y0, y1 in ((222, 264), (304, 342)): p, q = ((xw, y0), (xw, y1)) if sg > 0 else ((xw, y1), (xw, y0)); wall(b.m, p, q, -2, H + 6.6, 1.0, bays(y1 - y0, 8, 1.8, 3.2, 6.4, "b"), "E_ashlar_1", frame=M0)
    A = arcs(xw, 284, 20, -pi / 2, pi / 2, 14) if sg > 0 else arcs(xw, 284, 20, pi / 2, 3 * pi / 2, 14)
    for p, q in zip(A[:-1], A[1:]): wall(b.m, p, q, -2, H + 6.6, 1.0, [(1.2, math.hypot(q[0] - p[0], q[1] - p[1]) - 1.2, 1.6, 5.4, "b")], "E_ashlar_1", frame=M0)
    ins = [(xw + (x - xw) * .93, 284 + (y - 284) * .93) for x, y in A]; [b.col("cg", x, y, .55, 7.2, .38) for x, y in ins[1:-1]]; b.m.grid([[(xw, 284, .56), (x, y, .56)] for x, y in A], "E_marble_1"); b.r.grid([[(xw + (x - xw) * .55, 284 + (y - 284) * .55, H + 7.4), (xw + (x - xw) * 1.03, 284 + (y - 284) * 1.03, H + 5.6)] for x, y in A], "E_tile_1"); b.r.grid([[(xw, 284, H + 9.0), (xw + (x - xw) * .55, 284 + (y - 284) * .55, H + 7.4)] for x, y in A], "E_tile_1")
# south wall with the triumphal entrance arch
for x0, x1 in ((-60, -13), (13, 60)): wall(b.m, (x0, 221), (x1, 221), -2, H + 6.6, 1.2, bays(x1 - x0, 8, 2.0, 3.0, 6.5, "b"), "E_ashlar_1", frame=M0); mould(b.m, [(x0, 221), (x1, 221)], entab_profile(H + 5.2, 1.5, .7), M0, False)
wall(b.m, (-13, 218), (13, 218), -2, 16.5, 5.0, [(10.3, 15.7, .02, 9.4, "a"), (3.0, 6.0, .02, 5.6, "a"), (20.0, 23.0, .02, 5.6, "a")], M0, frame=M0); [b.m.quad((x, 218, -2), (x, 223, -2), (x, 223, 16.5), (x, 218, 16.5), M0) for x in (-13, 13)]
for x in (-12, -8.5, -4.2, 4.2, 8.5, 12): b.m.box(x - .8, x + .8, 216.2, 218, -.4, 1.8, M0); b.col("cy", x, 217.1, 1.8, 8.4, .48); b.i.append(("Statue", x, 217.0, 11.9, pi, 1.4, 1.4, 1.4))
mould(b.m, rect(-13, 13, 218, 223), entab_profile(10.2, 1.6, .8, .5), M0); mould(b.m, rect(-13, 13, 218, 223), entab_profile(15.6, 1.2, .6), M0); b.m.quad((-13, 218, 16.7), (13, 218, 16.7), (13, 223, 16.7), (-13, 223, 16.7), M0); b.i.append(("Quadriga", 0, 220.5, 16.7, pi, 1.6, 1.6, 1.6))
b.m.box(-3, 3, 270, 280, 0, 3.4, M0); mould(b.m, rect(-3, 3, 270, 280), [(0, 2.9), (.35, 3.15), (.35, 3.4), (0, 3.4)], M0); b.i.append(("Reiter", 0, 275, 3.4, 0, 3.0, 3.0, 3.0))
# Basilica Ulpia: 117 x 55 m, floor 1 m above the square, double aisles, galleries, clerestory, bronze tiles
o = Bld("Basilica_Ulpia"); y0, y1, x0, x1 = 345.0, 400.0, -58.5, 58.5; paving(o, x0, x1, y0, y1, 1.0, "E_marble_0", False); mould(o.m, rect(x0, x1, y0, y1), steps_profile(-.4, 1.0, .4), M0)
ds = [(16.0, 19.6), (56.0, 61.0), (97.4, 101.0)]; wall(o.m, (x0 + 1, y0 + 2.5), (x1 - 1, y0 + 2.5), 1, 11.2, 1.0, [(a, c, 1.02, 7.2, "r") for a, c in ds], M0, frame="E_marble_1"); wall(o.m, (x1 - 1, y1 - 1), (x0 + 1, y1 - 1), 1, 11.2, 1.0, [(18, 22, 1.02, 6.5, "r"), (93, 97, 1.02, 6.5, "r")], M0, frame="E_marble_1")
for xx, p in ((x1 - 1, 1), (x0 + 1, -1)): wall(o.m, *(((xx, y0 + 2.5), (xx, y1 - 1)) if p > 0 else ((xx, y1 - 1), (xx, y0 + 2.5))), 1, 11.2, 1.0, bays(51.5, 6, 2.2, 4.5, 8.6, "w"), M0, frame=M0)
o.row("cy", (x0 + 1, y0 + .9), (x1 - 1, y0 + .9), 24, 1, 8.8, .5); mould(o.m, rect(x0 + .6, x1 - .6, y0 + .5, y1 - .6), entab_profile(9.8, 1.6, .7), M0)
for xc, w, n in ((-39.7, 9, 4), (0, 22, 10), (39.7, 9, 4)): o.row("cy", (xc - w / 2, y0 - 3.2), (xc + w / 2, y0 - 3.2), n if n < 10 else 6, 1, 8.8, .5); o.m.box(xc - w / 2 - 1, xc + w / 2 + 1, y0 - 4.2, y0 + .5, -.4, 1.0, M0); R = rect(xc - w / 2 - .5, xc + w / 2 + .5, y0 - 3.7, y0 + .6); mould(o.m, R, entab_profile(9.8, 1.6, .7), M0); o.m.box(xc - w / 2 - .3, xc + w / 2 + .3, y0 - 3.4, y0 + .6, 11.4, 14.0, M0); o.i.append(("Quadriga", xc, y0 - 1.5, 14.0, pi, 1.3, 1.3, 1.3))
xs = np.linspace(-50.6, 50.6, 21)
for y, k in ((353.6, "cg"), (360.0, "cg"), (385.0, "cg"), (391.4, "cg")): o.row(k, (xs[0], y), (xs[-1], y), 21, 1.02, 8.8, .53)
for x in (xs[0], xs[-1]): o.row("cg", (x, 360), (x, 385), 6, 1.02, 8.8, .53, (0, 5))
for y in (360.0, 385.0): o.row("cp", (xs[0], y), (xs[-1], y), 21, 12.0, 6.6, .42); o.m.box(xs[0] - .6, xs[-1] + .6, y - .6, y + .6, 9.8, 12.0, M0, True); o.m.box(xs[0] - .5, xs[-1] + .5, y - .5, y + .5, 18.6, 20.2, M0, True)
for x in (xs[0], xs[-1]): o.m.box(x - .6, x + .6, 360, 385, 9.8, 12.0, M0, True)
o.m.quad((x0 + 1, 347, 11.9), (x1 - 1, 347, 11.9), (x1 - 1, 360, 11.9), (x0 + 1, 360, 11.9), "E_slab_0"); o.m.quad((x0 + 1, 385, 11.9), (x1 - 1, 385, 11.9), (x1 - 1, 399, 11.9), (x0 + 1, 399, 11.9), "E_slab_0")
wall(o.m, (x0 + 1, 347.5), (x1 - 1, 347.5), 11.4, 17.0, .9, bays(115, 22, 2.4, 12.8, 15.8, "a"), M0, frame=M0); wall(o.m, (x1 - 1, 399), (x0 + 1, 399), 11.4, 17.0, .9, bays(115, 22, 2.4, 12.8, 15.8, "a"), M0, frame=M0)
for xx, p in ((x1 - 1, 1), (x0 + 1, -1)): wall(o.m, *(((xx, 347.5), (xx, 399)) if p > 0 else ((xx, 399), (xx, 347.5))), 11.4, 17.0, .9, bays(51.5, 9, 2.4, 12.8, 15.8, "a"), M0, frame=M0)
mould(o.m, rect(x0 + 1, x1 - 1, 347.5, 399), entab_profile(16.6, 1.3, .7), M0)
A, B, C, D = (x0, 346.6, 17.9), (x1, 346.6, 17.9), (x1, 400, 17.9), (x0, 400, 17.9); e = 21.6; E, F, G, I = (-52.5, 359.2, e), (52.5, 359.2, e), (52.5, 385.8, e), (-52.5, 385.8, e); o.r.quad(A, B, F, E, "E_tile_g"); o.r.quad(C, D, I, G, "E_tile_g"); o.r.quad(B, C, G, F, "E_tilez_g"); o.r.quad(D, A, E, I, "E_tilez_g")
COLOR["E_tile_g"] = COLOR["E_tilez_g"] = (.62, .42, .16)
for p, q in (((-52, 359.4), (52, 359.4)), ((52, 385.6), (-52, 385.6))): wall(o.m, p, q, 20.2, 28.0, .9, bays(104, 20, 2.8, 23.0, 26.6, "a"), M0, frame=M0)
for p, q in (((52, 359.4), (52, 385.6)), ((-52, 385.6), (-52, 359.4))): wall(o.m, p, q, 20.2, 28.0, .9, bays(26.2, 5, 2.8, 23.0, 26.6, "a"), M0, frame=M0)
mould(o.m, rect(-52, 52, 359.4, 385.6), entab_profile(27.4, 1.5, .8), M0); gable(o.r, -52, 52, 359.4, 385.6, 28.9, 5.8, "x", 1.2, "E_tile_g", M0); o.m.quad((-52, 359.4, 28.6), (52, 359.4, 28.6), (52, 385.6, 28.6), (-52, 385.6, 28.6), "E_wood_1"); o.m.quad((xs[0], 360, 1.05), (xs[-1], 360, 1.05), (xs[-1], 385, 1.05), (xs[0], 385, 1.05), "E_marble_1")
o.put(TX, TY, TZ, 0)
# column court with the two libraries; Trajan's Column: pedestal 6.16 m incl. plinth, shaft 26.92 m, diameter 3.695 m, 35.07 m to the top
yc = 414.0; paving(b, -45, 45, 400, 428, 0, "E_marble_0", False)
for sg in (-1, 1): xa, xb = sorted((sg * 16, sg * 43)); hall(b, xa, xb, 402, 427, .3, 15, "E_brick_1", {"w" if sg > 0 else "e": bays(25, 5, 2.4, .32, 5.6, "r")}, "y", 5, 1.2, "1"); [b.row("cg", (sg * 13.2, 403.5), (sg * 13.2, 425.5), 7, .02, 7.4, .4)]; b.m.box(*sorted((sg * 12.6, sg * 16)), 402, 427, 7.4, 8.8, M0, True)
b.m.box(-3.1, 3.1, yc - 3.1, yc + 3.1, 0, .8, M0); b.m.box(-2.75, 2.75, yc - 2.75, yc + 2.75, .8, 5.0, M0); mould(b.m, rect(-2.75, 2.75, yc - 2.75, yc + 2.75), [(0, .8), (.25, .8), (.2, 1.1), (0, 1.25)], M0); mould(b.m, rect(-2.75, 2.75, yc - 2.75, yc + 2.75), [(0, 4.5), (.3, 4.8), (.35, 5.2), (0, 5.2)], M0); b.m.box(-.55, .55, yc - 2.78, yc - 2.7, .82, 2.8, "E_bronze_0"); b.m.box(-2.6, 2.6, yc - 2.6, yc + 2.6, 5.2, 5.5, M0)
b.m.lathe((0, yc, 0), [(2.35, 5.5), (2.5, 5.8), (2.45, 6.2), (2.0, 6.5)], M0, 28); T, U = 23 * 26 + 1, 5
for k in range(1): a = np.linspace(0, 23 * 2 * pi, T); rows = []
for t in a:                                       # frieze: spiral band, figures as fine relief
    f = t / a[-1]; rr = 1.8475 * (1 - .10 * f); z = 6.5 + f * (26.92 - 1.17); s_ = math.sin(t * 9.3) * .035 + math.sin(t * 23.7) * .03
    rows.append([(q * math.cos(t), yc + q * math.sin(t), z + h) for q, h in ((rr + .07, 0), (rr + .02, .07), (rr + .03 + s_, .42), (rr + .03 - s_, .78), (rr + .05, 1.17))])
b.m.grid(rows, M0, True); zt = 6.5 + 26.92 - 1.0; b.m.lathe((0, yc, 0), [(1.66, zt), (1.68, zt + .9), (2.15, zt + 1.5)], M0, 24); b.m.box(-2.25, 2.25, yc - 2.25, yc + 2.25, zt + 1.5, zt + 2.2, M0, True); b.m.lathe((0, yc, zt + 2.2), [(1.3, 0), (1.3, 1.6), (1.0, 2.2)], M0, 20); b.i.append(("Statue", 0, yc, zt + 4.4, pi, 2.6, 2.6, 2.6))
# Trajan's Markets: three brick storeys, concentric around the eastern exedra
for lv, (rr, zz, h, kind) in enumerate(((29, -1, 5.6, "r"), (29.6, 4.6, 5.2, "a"), (33.5, 9.8, 5.0, "r"))):
    A = arcs(60, 284, rr, -pi / 2, pi / 2, 15 if lv != 1 else 26)
    for p, q in zip(A[:-1], A[1:]): L = math.hypot(q[0] - p[0], q[1] - p[1]); wall(b.m, q, p, zz, zz + h, .8, [(L / 2 - (1.35 if lv != 1 else .75), L / 2 + (1.35 if lv != 1 else .75), zz + (.05 if lv != 1 else 1.4), zz + 3.7, kind if kind == "a" else "b")], "E_brick_0", frame="E_stone_1")
    mould(b.m, A[::-1], entab_profile(zz + h - .7, .7, .45), "E_stone_1", False); O = arcs(60, 284, 44, -pi / 2, pi / 2, len(A) - 1); (b.r if lv == 2 else b.m).grid([[(*p, zz + h), (*q, zz + h + (2.2 if lv == 2 else 0))] for p, q in zip(A, O)], "E_tile_0" if lv == 2 else "E_slab_1")
A = arcs(60, 284, 44, -pi / 2, pi / 2, 15); [wall(b.m, p, q, -8, 17, .8, [(3.2, 5.2, 9.5, 12, "b"), (3.2, 5.2, 3.5, 6, "b")], "E_brick_0", frame="E_stone_1") for p, q in zip(A[:-1], A[1:])]
for y, s_ in ((240, 0), (328, 0)): b.m.quad((60, y, -1), (60, y, 14.8), (104, y, 14.8), (104, y, -1), "E_brick_0")
b.put(TX, TY, TZ, 0)

# ================================================================= Pantheon (front to the north): interior 43.3 m, wall 6.4 m, oculus 9.1 m, coffers 5 x 28
b = Bld("Pantheon"); R, RO = 21.65, 28.05; paving(b, -31, 31, -125, 31, 0, SL)
for sg in (-1, 1): b.row("cg", (sg * 25, -122), (sg * 25, -56), 18, .02, 6.6, .40); b.m.box(*sorted((sg * 24.5, sg * 25.5)), -122.5, -55.5, 6.6, 7.9, "E_marble_0", True); b.m.box(*sorted((sg * 30, sg * 31)), -123, -55, -1, 8.8, "E_plaster_red"); shed(b.r, *sorted((sg * 24, sg * 31.4)), -123, -55, 8.0, 10.2, "x0" if sg > 0 else "x1", "0")
n = 56; B0 = "E_brick_1"
b.m.lathe((0, 0, 0), [(RO + .3, -1), (RO + .3, 1.2), (RO, 1.4), (RO, 12.6), (RO + .7, 13.0), (RO + .8, 13.6), (RO, 13.7), (RO, 21.6), (RO + .7, 22.0), (RO + .8, 22.6), (RO, 22.7), (RO, 29.8), (RO + .9, 30.3), (RO + 1.0, 31.0), (RO - 1.4, 31.0)], B0, n, smooth=False)
st = [(RO - 1.4, 31.0)]
for i in range(7): st += [(RO - 1.4 - i * 1.25, 31.0 + (i + 1) * .95), (RO - 1.4 - (i + 1) * 1.25, 31.0 + (i + 1) * .95)]
r1, z1 = st[-1]; st += [(r1 + (4.55 - r1) * math.sin(t) ** 1.0, z1 + (44.6 - z1) * (1 - math.cos(t))) for t in []]; c_ = [(4.55 + (r1 - 4.55) * math.cos(t), z1 + (44.6 - z1) * math.sin(t)) for t in np.linspace(0, pi / 2, 10)]; b.r.lathe((0, 0, 0), st + c_, "E_bronze_1", n, smooth=False); COLOR["E_bronze_1"] = (.62, .47, .25); b.m.lathe((0, 0, 0), [(4.55, 44.6), (4.55, 43.2)], "E_bronze_0", n)
nic = [(k * pi / 4 - pi / 2) for k in range(1, 8)]                                      # seven niches; the door is at -90 degrees
b.m.hint = (0, 0, 14.0); th = np.linspace(-pi / 2, 1.5 * pi, 113)[:-1]; RI = lambda t: R + 3.6 if any(abs((t - a + pi) % (2 * pi) - pi) < .17 for a in nic) else R
for z_a, z_b, m_, nich in ((1.32, 11.0, "E_marble_1", True), (12.6, 21.65, "E_marble_3", False)):
    b.m.grid([[((RI(t) if nich else R) * math.cos(t), (RI(t) if nich else R) * math.sin(t), h) for h in (z_a, z_b)] for t in th if not (nich and abs((t + pi / 2 + pi) % (2 * pi) - pi) < .11)], m_)
b.m.lathe((0, 0, 0), [(R, 11.0), (R - .6, 11.2), (R - .6, 12.2), (R - 1.0, 12.4), (R - 1.0, 12.7), (R, 12.7)], M0, n); b.m.lathe((0, 0, 0), [(R, 20.6), (R - .7, 21.2), (R - .7, 21.65), (R, 21.65)], M0, n)
b.m.hint = (0, 0, 5.0); b.m.lathe((0, 0, 0), [(R - .3, 11.02), (R + 4.2, 11.02)], M0, n); b.m.hint = None; b.m.lathe((0, 0, 0), [(R - .1, 21.62), (R + 1.2, 21.8)], M0, n)
for a in nic:
    for s_ in (-.075, .075): b.col("cy", (R + .25) * math.cos(a + s_), (R + .25) * math.sin(a + s_), 1.32, 9.7, .55)
for k in range(16):
    t = -pi / 2 + (k + .5) * pi / 8; q = R - .1
    for s_ in (-.05, .05): b.col("cp", q * math.cos(t + s_), q * math.sin(t + s_), 2.6, 4.0, .22)
    c, s_ = math.cos(t), math.sin(t); f = Mesh(); f.box(-1.6, 1.6, 0, 1.0, 0, 1.25, M0); f.box(-1.5, 1.5, .1, .9, 5.25, 5.8, M0, True); f.quad((-1.5, .1, 5.8), (1.5, .1, 5.8), (0, .1, 6.7), (0, .1, 6.7), M0); b.m.place(f, (q + .35) * c, (q + .35) * s_, 1.32, t + pi / 2)
dome = lambda t, ph, q=0: ((R + q) * math.cos(ph) * math.cos(t), (R + q) * math.cos(ph) * math.sin(t), 21.65 + (R + q) * math.sin(ph)); phs = np.linspace(.10, 1.02, 6)
b.m.hint = (0, 0, 14.0)
for i in range(5):                                # coffers: stepped recesses
    for k in range(28):
        t0, t1, p0, p1 = k * 2 * pi / 28, (k + 1) * 2 * pi / 28, phs[i], phs[i + 1]; F = []
        for ins, q in ((0, 0), (.15, 0), (.15, .28), (.27, .28), (.27, .55)): dt, dp = (t1 - t0) * ins, (p1 - p0) * ins; F.append([dome(t0 + dt, p0 + dp, q), dome(t1 - dt, p0 + dp, q), dome(t1 - dt, p1 - dp, q), dome(t0 + dt, p1 - dp, q)])
        b.m.grid(F, "E_plaster_1", cv=True); b.m.quad(*F[-1], "E_plaster_5")
po = math.acos(4.55 / R); b.m.grid([[dome(t, p) for p in np.linspace(phs[-1], po, 4)] for t in np.linspace(0, 2 * pi, 57)], "E_plaster_1", True); b.m.grid([[dome(t, p) for p in (0, phs[0])] for t in np.linspace(0, 2 * pi, 57)], "E_plaster_1")
b.m.hint = None; b.m.grid([[(q * math.cos(t), q * math.sin(t), 1.3 + .15 * (1 - q / 25)) for q in (0.01, 25.4)] for t in np.linspace(0, 2 * pi, 57)], "E_marble_1")
for i in range(-7, 7):
    for j in range(-7, 7):
        x, y = i * 3.0 + 1.5, j * 3.0 + 1.5
        if (i + j) % 2 and math.hypot(abs(x) + 1.5, abs(y) + 1.5) < 21.4: b.m.quad(*[(x + a, y + c, 1.5) for a, c in ((-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5))], ["E_marble_2", "E_granite_0", "E_marble_3"][(i * 3 + j) % 3])
# transitional block and portico 34 x 13.6 m: 8 + 2 x 4 granite columns
hx = 17.0; ya, yb = -47.5, -33.0; Hc = 14.15
for sg in (-1, 1): b.m.box(*sorted((sg * 3.2, sg * hx)), -34, -20.5, -1, 22.0, B0); b.m.lathe((sg * 9.4, -34.0, 1.3), [(2.4, 0), (2.4, 8.5)], "E_marble_1", 10, pi, 2 * pi) if False else b.m.box(*sorted((sg * 7.4, sg * 11.4)), -34.08, -34, 1.4, 9.8, "E_marble_1"); statue(b, sg * 9.4, -34.9, 1.3, 1.9, ped=1.6)
b.m.box(-3.3, 3.3, -34, -20.5, 11.8, 22.0, B0, True); mould(b.m, rect(-hx, hx, -34, -22), entab_profile(20.4, 1.6, .8), M0); b.m.box(-2.9, -2.22, -29.6, -27.4, 1.3, 11.8, M0); b.m.box(2.22, 2.9, -29.6, -27.4, 1.3, 11.8, M0); b.m.box(-2.9, 2.9, -29.6, -27.4, 8.85, 11.8, M0, True)
f = Mesh(); f.box(0, 2.2, -.12, .12, 0, 7.5, "E_bronze_0")
for i in range(4): f.box(.25, 1.95, -.17, .17, .4 + i * 1.8, 1.8 + i * 1.8, "E_bronze_0")
b.m.place(f, -2.2, -28.6, 1.32, 1.35); b.m.place(f, 2.2, -28.6, 1.32, pi - 1.35)
b.m.box(-hx - .5, hx + .5, ya - 1, -20.5, -1, 1.3, M0)
for i in range(7): b.m.box(-hx, hx, ya - 1 - (7 - i) * .38, ya - .9, -1 if i == 0 else .186 * i - .1, .186 * (i + 1), M0)
b.row("cg", (-15.6, ya + .7), (15.6, ya + .7), 8, 1.3, Hc, .75)
for x in (-15.6, -6.69, 6.69, 15.6): b.col("cr", x, ya + 5.6, 1.3, Hc, .75); b.col("cr", x, ya + 10.4, 1.3, Hc, .75)
R4 = rect(-16.3, 16.3, ya, -33.9); mould(b.m, R4, entab_profile(1.3 + Hc, 3.1, 1.4), M0); mould(b.m, R4, [(-1.4, 4.4 + Hc), (-1.4, 1.3 + Hc), (0, 1.3 + Hc)], M0); [b.m.box(x - .55, x + .55, ya, -33.9, 1.3 + Hc, 3.4 + Hc, M0, True) for x in (-6.69, 6.69)]
gable(b.r, -16.3, 16.3, ya, -22, 4.4 + Hc, 7.6, "y", 1.4, "E_tile_g", M0)
b.m.grid([[(q * math.cos(a), ya - .02 + .5, 7.2 + Hc + q * math.sin(a)) for q in (1.5, 1.9)] for a in np.linspace(0, 2 * pi, 20)], "E_gold_0")
b.put(PL.CX["pan"], PL.CY["pan"], LV["Pantheon"], pi)

# ================================================================= Circus Maximus 621 x 118 m, 28 m high; twelve starting gates, barrier with obelisk and turning posts
b = Bld("Circus"); LX, WY = 310.5, 59.0; xc = LX - WY; cav = 25.0; PA = [(-LX + 12, -WY), (xc, -WY)] + arcs(xc, 0, WY, -pi / 2, pi / 2, 28)[1:-1] + [(xc, WY), (-LX + 12, WY)]
pr = [(-cav, -.4), (-cav, 2.2), (-cav + .3, 2.3), (-cav + .3, 1.6)]; z, o_ = 1.6, -cav + 1.6
for i in range(26):
    if i in (10, 19): pr += [(o_, z), (o_ + 1.3, z), (o_ + 1.3, z + 1.7)]; o_ += 1.3; z += 1.7
    else: pr += [(o_, z), (o_, z + .62)]; o_ += .78; z += .62
mould(b.m, PA, pr + [(-.8, z)], "E_ashlar_0", False); zg = z; mould(b.m, PA, [(-3.6, zg), (-3.6, zg + .02), (-.3, zg + .02)], SL, False)
for (p, q) in zip(PA[:-1], PA[1:]):               # outer arcade in three storeys, one prototype bay
    L = math.hypot(q[0] - p[0], q[1] - p[1]); k = max(1, round(L / 7.0)); a = math.atan2(q[1] - p[1], q[0] - p[0])
    for i in range(k): t = (i + .5) / k; b.i.append(("Circusjoch", p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, 0, a, L / k / 7.0 * 1.004, 1, 1)); (b.col("tt", p[0] + (q[0] - p[0]) * t - 3.3 * math.sin(-a) * -1 * 0 - math.sin(a) * 3.3, p[1] + (q[1] - p[1]) * t + math.cos(a) * 3.3, zg, 5.2, .32))
mould(b.r, PA, [(-4.2, zg + 5.2), (-4.2, zg + 6.0), (.6, zg + 7.0), (.6, zg + 6.7), (-3.9, zg + 5.2)], "E_tile_1", False)
b.m.add([(-LX + 12, -WY + cav, .25), (xc, -WY + cav, .25), (xc, WY - cav, .25), (-LX + 12, WY - cav, .25)], [[0, 1, 2, 3]], "E_sand_0"); b.m.grid([[(xc, 0, .25), (x, y, .25)] for x, y in arcs(xc, 0, WY - cav + .4, -pi / 2, pi / 2, 28)], "E_sand_0")
X = -LX + 12
wall(b.m, (X, WY), (X, -WY), -.4, 10.5, 4.0, bays(118, 12, 3.6, .2, 6.2, "a", 20), M0, frame=M0); mould(b.m, rect(X, X + 4, -WY, WY), entab_profile(9.6, 1.4, .7), M0); b.m.quad((X, -WY, 10.9), (X + 4, -WY, 10.9), (X + 4, WY, 10.9), (X, WY, 10.9), SL)
for i in range(13): y = -39 + i * 6.5; b.m.box(X + 4, X + 4.8, y - .4, y + .4, 0, 6.6, M0); b.i.append(("Statue", X + 4.5, y, 6.6, pi / 2, 1.1, 1.1, 1.1))
for sg in (-1, 1): hall(b, X - 1, X + 11, *sorted((sg * 44, sg * 60)), 0, 21, A0, {"w": bays(16, 2, 2.4, 4, 9, "a"), "e": bays(16, 2, 2.4, 11, 16, "a")}, "h", 3, 1.2, "1")
xa, xb = -170.0, 175.0; mould(b.m, rect(xa, xb, -5.5, 5.5), [(.2, 0), (.2, 1.4), (.35, 1.5), (.35, 1.8), (-.8, 1.8), (-.8, 1.1)], M0); b.m.quad((xa + .7, -4.8, 1.4), (xb - .7, -4.8, 1.4), (xb - .7, 4.8, 1.4), (xa + .7, 4.8, 1.4), "E_water_0")
for x in np.linspace(xa + 28, xb - 28, 9): b.m.box(x - 2.4, x + 2.4, -4.9, 4.9, .5, 1.9, M0)
def obelisk(b, x, y, z, h, w, m="E_granite_1"): b.m.box(x - w, x + w, y - w, y + w, z, z + w * 1.7, M0); mould(b.m, rect(x - w, x + w, y - w, y + w), [(0, z + w * 1.45), (.25, z + w * 1.6), (.25, z + w * 1.8), (0, z + w * 1.8)], M0); k = w * .62; b.m.grid([[(x + sx * k * f, y + sy * k * f, zz) for zz, f in ((z + w * 1.8, 1), (z + w * 1.8 + h * .92, .66), (z + w * 1.8 + h, .01))] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], m, cu=True); b.m.lathe((x, y, z + w * 1.8 + h), [(.05, 0), (.4, .3), (.4, .6), (.02, 1.0)], "E_gold_0", 8)
obelisk(b, 0, 0, 1.8, 23.7, 2.0)
for x, s_ in ((xa - 5, -1), (xb + 5, 1)):
    b.m.lathe((x, 0, 0), [(4.6, 0), (4.6, 1.6), (4.8, 1.7), (4.8, 2.0), (0.01, 2.0)], M0, 20)
    for dx, dy in ((s_ * 1.7, 0), (-s_ * 1.0, 1.9), (-s_ * 1.0, -1.9)): b.m.lathe((x + dx, dy, 2.0), [(1.15, 0), (1.1, .5), (.85, 3.0), (.5, 5.6), (.22, 7.0), (.42, 7.3), (.32, 7.8), (.02, 8.1)], "E_gold_0", 12)
for x, m_ in ((-95, "E_marble_0"), (92, "E_bronze_0")):
    for dx in (-3, 3):
        for dy in (-1, 1): b.col("im", x + dx, dy, 1.9, 5.2, .28)
    b.m.box(x - 3.6, x + 3.6, -1.4, 1.4, 7.1, 7.7, M0, True)
    for i in range(7): b.m.lathe((x - 3 + i, 0, 7.7), [(.02, 0), (.26, .16), (.34, .42), (.24, .72), (.02, .95)], m_, 8)
for x in (-130, -60, -32, 34, 60, 128): b.col("cr", x, 0, 1.9, 7.5, .42); b.i.append(("Statue", x, 0, 9.4, 0, 1.4, 1.4, 1.4))
o = Bld("Pulvinar"); temple(o, 15, 17, 1.0, 6, 4, 7.0, .38, "cy", per=False, porch=2, front_steps=False); o.put(PL.CX["ci"] + 12, PL.CY["ci"] + 48.5, LV["Circus"] + 15.5, 0)
xe = LX + 1.5; wall(b.m, (xe, -8.5), (xe, 8.5), -.4, 15, 6.0, [(1.6, 4.4, 0, 6, "a"), (6.0, 11.0, 0, 9.5, "a"), (12.6, 15.4, 0, 6, "a")], M0, frame=M0); mould(b.m, rect(xe - 6, xe, -8.5, 8.5), entab_profile(10.6, 1.4, .8, .4), M0); mould(b.m, rect(xe - 6, xe, -8.5, 8.5), [(0, -.4), (0, 15), (.4, 15.1), (.4, 15.6), (-3, 15.6)], M0) if False else b.m.box(xe - 6, xe, -8.5, 8.5, 15, 15.5, M0); [b.col("cm", xe + .5, y, .2, 10.2, .5) for y in (-7.8, -4.2, 4.2, 7.8)]; b.i.append(("Quadriga", xe - 3, 0, 15.5, -pi / 2, 1.7, 1.7, 1.7))
b.put(PL.CX["ci"], PL.CY["ci"], LV["Circus"], 0)

# ================================================================= Imperial palace on the Palatine 210 x 160 m; stadium garden 160 x 48 m (sourced), other rooms: plausible layout
b = Bld("Palatin"); paving(b, -105, 105, -80, 80, 0, SL); BR = "E_brick_1"
hall(b, -72, -34, 40, 74, .3, 24, BR, {"n": [(16.5, 21.5, .32, 9, "r")] + [(u, u + 3.4, 13.5, 19.5, "a") for u in (4, 11, 23.6, 30.6)], "s": [(16.5, 21.5, .32, 8, "r")] + [(u, u + 3.4, 13.5, 19.5, "a") for u in (4, 11, 23.6, 30.6)]}, "y", 7.5, 2.0, "0", "E_marble_0", "E_marble_1")
for sg in (-1, 1): b.row("cp", (-53 + sg * 14.6, 45), (-53 + sg * 14.6, 69), 6, .35, 11, .55); b.m.box(*sorted((-53 + sg * 14.0, -53 + sg * 17)), 43, 71, 11.35, 12.8, M0, True)
b.m.box(-56, -50, 42.2, 46.5, .3, 1.2, "E_marble_2"); b.m.box(-54, -52, 42.6, 44, 1.2, 4.2, "E_gold_0")
hall(b, -101, -77, 38, 74, .3, 17, BR, {"n": [(10, 14, .32, 6, "r")], "w": bays(36, 6, 2.2, 8, 12.5, "a")}, "y", 5.0, 1.5, "1", "E_marble_0", "E_marble_3"); b.row("cy", (-96, 42), (-96, 70), 8, .35, 8, .4); b.row("cy", (-82, 42), (-82, 70), 8, .35, 8, .4)
hall(b, -29, -11, 44, 74, .3, 15, BR, {"n": [(7, 11, .32, 6, "r")], "e": bays(30, 4, 2.2, 7, 11, "a")}, "y", 4.2, 1.4, "1")
b.row("cm", (-102, 77.6), (-10, 77.6), 27, .02, 8.6, .48); b.m.box(-102.8, -9.2, 77.0, 78.2, 8.6, 10.2, M0, True); shed(b.r, -103, -9, 74, 79, 10.2, 11.9, "y1", "0")
court(b, -101, -14, -22, 38, .3, 9, 8.4, .46, "cm", 4.0, wallm=BR, tile="0", centre="E_marble_0"); b.m.lathe((-57.5, 8, .35), [(11, 0), (11, .9), (10.4, .9), (10.4, .5), (.01, .5)], M0, 8, smooth=False); b.m.lathe((-57.5, 8, .35), [(10.3, .62), (.01, .62)], "E_water_0", 8); b.m.lathe((-57.5, 8, .35), [(3, .5), (3, 1.4), (.5, 1.5), (.4, 3), (1.6, 3.4), (.01, 3.3)], M0, 12)
hall(b, -74, -41, -62, -22, .3, 20, BR, {"n": [(4, 8.6, .32, 9, "r"), (14, 19, .32, 9, "r"), (24.4, 29, .32, 9, "r")], "w": bays(40, 5, 4, 1.5, 9, "a"), "e": bays(40, 5, 4, 1.5, 9, "a")}, "y", 6.5, 1.8, "0", "E_marble_0", "E_marble_2")
for sg in (-1, 1): x_ = -57.5 + sg * 27; b.m.lathe((x_, -42, .3), [(7.5, 0), (7.5, 1.0), (6.9, 1.0), (6.9, .5), (.01, .5)], M0, 20, sy=1.5); b.m.lathe((x_, -42, .3), [(6.8, .7), (.01, .7)], "E_water_0", 20, sy=1.5); court(b, x_ - 13 if sg > 0 else x_ - 13, x_ + 13 if sg < 0 else x_ + 13, -62, -22, .25, 3, 5.2, .3, "im", 3.4, wallm=None, tile="1", centre=SL)
hall(b, -101, -14, -79, -64, .3, 13, BR, {"s": bays(87, 14, 2.6, 6.2, 10.2, "a")}, "x", 3.4, 1.2, "1")
court(b, -8, 50, 12, 74, .3, 8, 7.6, .42, "cg", 3.8, two=True, wallm=BR, tile="2", centre="E_water_0"); b.m.box(14, 28, 36, 50, -.5, 1.6, M0); o = Bld("Palatin_Minervatempel"); temple(o, 9, 11, .6, 4, 3, 5.2, .28, "cy", per=False, porch=1, front_steps=False); o.put(PL.CX["pal"] + 21, PL.CY["pal"] + 43, LV["Palatin"] + 1.6, 0)
court(b, -2, 44, -58, -12, .3, 7, 6.2, .36, "cp", 3.6, two=True, wallm=BR, tile="2", centre="E_marble_0"); hall(b, -8, 50, -79, -60, .3, 17, BR, {"s": bays(58, 9, 3.0, 2, 7, "a") + bays(58, 9, 2.2, 10, 13.4, "a")}, "x", 4.2, 1.4, "0"); hall(b, -8, 50, -10, 10, .3, 18, BR, {"s": bays(58, 8, 2.4, 10, 14, "a"), "n": bays(58, 8, 2.4, 10, 14, "a")}, "x", 4.4, 1.4, "0")
court(b, 56, 104, -79, 79, .3, 7, 6.0, .36, "tt", 4.4, two=True, wallm=BR, tile="1", centre="E_lawn_0"); COLOR["E_lawn_0"] = (.11, .17, .05)
for y in (-52, 52): b.m.lathe((80, y, .3), [(4, 0), (4, .8), (3.4, .8), (3.4, .4), (.01, .4)], M0, 20); b.m.lathe((80, y, .3), [(3.4, .6), (.01, .6)], "E_water_0", 20)
b.m.box(75, 85, -40, 40, .3, .42, "E_sand_0")
b.put(PL.CX["pal"], PL.CY["pal"], LV["Palatin"], 0)

# ================================================================= Arch of Titus: 13.50 x 4.75 x 15.40 m, opening 5.36 x 8.30 m, attic 4.40 m
b = Bld("Titusbogen"); wx, wy = 6.75, 2.375
wall(b.m, (-wx, -wy), (wx, -wy), 0, 11.0, 4.75, [(wx - 2.68, wx + 2.68, .02, 8.3, "a")], M0, frame=M0); [b.m.quad((x, -wy, 0), (x, wy, 0), (x, wy, 11), (x, -wy, 11), M0) for x in (-wx, wx)]
for sy in (-1, 1):
    for x in (-6.2, -3.35, 3.35, 6.2): b.col("cm", x, sy * wy, 1.9, 6.9, .34); b.m.box(x - .5, x + .5, *sorted((sy * wy, sy * (wy + .5))), 0, 1.9, M0)
    b.m.box(-3.4, 3.4, *sorted((sy * wy, sy * (wy + .06))), 11.9, 14.6, "E_marble_0"); [b.m.box(-3.0, 3.0, *sorted((sy * (wy + .06), sy * (wy + .09))), z_, z_ + .28, "E_bronze_0") for z_ in (12.3, 13.0, 13.7)]
mould(b.m, rect(-wx, wx, -wy, wy), entab_profile(8.8, 2.0, .55, .32), M0); mould(b.m, rect(-wx, wx, -wy, wy), [(0, 10.8), (0, 14.7), (.4, 15.0), (.4, 15.4), (-2, 15.4)], M0); mould(b.m, rect(-wx, wx, -wy, wy), [(.12, 0), (.12, 1.7), (0, 1.9)], M0) if False else None; b.m.quad((-wx, -wy, 15.4), (wx, -wy, 15.4), (wx, wy, 15.4), (-wx, wy, 15.4), M0); b.i.append(("Quadriga", 0, 0, 15.4, -pi / 2 * 0, 1.5, 1.5, 1.5))
b.put(265.17, -199.8, LV["Titusbogen"], math.radians(-62) + pi / 2 + 0)

# ================================================================= Baths of Trajan 330 x 340 m (axis simplified north-south): enclosure on three sides, block at the entrance side
b = Bld("Trajansthermen"); paving(b, -165, 165, -170, 170, 0, SL); BR = "E_brick_0"; W2, HB = 165.0, 10.5
def ring_wall(p, q, n): L = math.hypot(q[0] - p[0], q[1] - p[1]); wall(b.m, p, q, -3, HB, 1.4, bays(L, n, 3.0, 5.2, 8.6, "b"), BR, frame="E_stone_1"); mould(b.m, [p, q], entab_profile(HB - 1, 1.2, .7), "E_stone_1", False)
ring_wall((-W2, -170), (-48, -170), 14); ring_wall((48, -170), (W2, -170), 14); ring_wall((W2, -170), (W2, 170), 40); ring_wall((-W2, 170), (-W2, -170), 40); ring_wall((W2, 170), (95, 170), 8); ring_wall((-95, 170), (-W2, 170), 8)
A = arcs(0, -170, 48, pi, 2 * pi, 22); [wall(b.m, p, q, -3, HB + 3, 1.2, [(1.6, 5.2, 3.5, 8.5, "b")], BR, frame="E_stone_1") for p, q in zip(A[:-1], A[1:])]
for i in range(9): rr = 45 - i * 2.2; b.m.grid([[(rr * math.cos(t), -170 + rr * math.sin(t), h) for h in (0, 5.4 - i * .6)] + [((rr - 2.2) * math.cos(t), -170 + (rr - 2.2) * math.sin(t), 5.4 - i * .6)] for t in np.linspace(pi, 2 * pi, 23)], "E_ashlar_0")
b.m.grid([[((45) * math.cos(t), -170 + 45 * math.sin(t), 5.4), (47 * math.cos(t), -170 + 47 * math.sin(t), 5.4)] for t in np.linspace(pi, 2 * pi, 23)], "E_ashlar_0")
for p, q, n, lo, bx in (((-156, -161), (-156, 160), 74, "x1", (-164, -155.2, -162, 161)), ((156, -161), (156, 160), 74, "x0", (155.2, 164, -162, 161))): b.row("tt", p, q, n, .02, 6.2, .38); b.m.box(p[0] - .5, p[0] + .5, -161.5, 160.5, 6.2, 7.4, M0, True); shed(b.r, *bx, 7.4, 10.2, lo, "1")
for sg in (-1, 1): b.row("tt", (sg * 50, -161), (sg * 156, -161), 25, .02, 6.2, .38); b.m.box(*sorted((sg * 49.5, sg * 156.5)), -161.5, -160.5, 6.2, 7.4, M0, True); shed(b.r, *sorted((sg * 49, sg * 163)), -169, -160.2, 7.4, 10.2, "y1", "1")
for sg in (-1, 1):                                # library exedrae at the south corners
    hall(b, *sorted((sg * 122, sg * 152)), -156, -130, .1, 13, BR, {"n": bays(30, 3, 3.6, .3, 7, "a")}, "x", 4.4, 1.6, "0")
hall(b, -32, 32, 86, 116, .4, 30, BR, {"s": bays(64, 3, 12, 16, 26, "a") + [(29, 35, .42, 9, "a")], "n": bays(64, 3, 12, 16, 26, "a") + bays(64, 3, 5, .42, 10, "a")}, "x", 7.5, 2.2, "0", "E_stone_1", "E_marble_1")
for x in (-30, -10.3, 10.3, 30):
    for y in (88.8, 113.2): b.col("cg", x, y, .45, 14.0, .8); b.m.box(x - 1.3, x + 1.3, y - 1.3, y + 1.3, 14.45, 16.6, M0, True)
for i in range(3):                                # cross vaults
    x0 = -30 + i * 20; k = 8; g_ = [[(x0 + 20 * a / k, 88 + 26 * c / k, 16.6 + 10.5 * max(math.sqrt(max(0, 1 - (2 * a / k - 1) ** 2)), math.sqrt(max(0, 1 - (2 * c / k - 1) ** 2)))) for c in range(k + 1)] for a in range(k + 1)]; b.m.grid(g_, "E_plaster_1")
b.m.box(-25, 25, 124, 162, -.4, .5, M0) if False else mould(b.m, rect(-24, 24, 128, 158), [(-.9, .1), (-.9, .9), (0, .9), (0, .4)], M0); b.m.quad((-23, 129, .65), (23, 129, .65), (23, 157, .65), (-23, 157, .65), "E_water_0"); court(b, -34, 34, 118, 168, .4, 7, 9.0, .5, "cy", 4.6, wallm=BR, tile="0", centre="E_marble_0"); b.m.quad((-22, 130, .7), (22, 130, .7), (22, 156, .7), (-22, 156, .7), "E_water_0")
hall(b, -14, 14, 64, 84, .4, 20, BR, {"s": [(11, 17, .42, 8, "a")], "e": bays(20, 2, 3, 9, 15, "a"), "w": bays(20, 2, 3, 9, 15, "a")}, "x", 4.5, 1.8, "1"); hall(b, -24, 24, 26, 62, .4, 26, BR, {"s": bays(48, 3, 9, 3, 19, "a"), "e": bays(36, 2, 9, 3, 19, "a"), "w": bays(36, 2, 9, 3, 19, "a")}, "x", 7, 2.2, "0", "E_stone_1", "E_marble_3")
for sg in (-1, 1):
    X = lambda a, c: tuple(sorted((sg * a, sg * c))); court(b, *X(44, 92), 78, 132, .4, 7, 8.0, .45, "cp", 4.2, two=False, wallm=BR, tile="2", centre="E_sand_0"); hall(b, *X(28, 60), 34, 74, .4, 15, BR, {"s": bays(32, 4, 4, 2, 10, "a")}, "y", 5.4, 1.5, "1"); hall(b, *X(62, 92), 40, 74, .4, 13, BR, {"s": bays(30, 4, 3.6, 2, 9, "a")}, "x", 5, 1.4, "2")
    hall(b, *X(36, 62), 136, 168, .4, 16, BR, {"n": bays(26, 3, 3, 7, 12, "a")}, "y", 5, 1.5, "0"); b.m.lathe((sg * 78, 152, .4), [(13.5, 0), (13.5, 13), (14.3, 13.4), (14.3, 14.2), (13, 14.2)], BR, 28); b.r.lathe((sg * 78, 152, .4), [(13.2, 14.2)] + [(2.5 + 10.7 * math.cos(t), 14.2 + 9.5 * math.sin(t)) for t in np.linspace(0, pi / 2, 9)], "E_tile_1", 28)
wall(b.m, (6, 170.5), (-6, 170.5), 0, 13, 2.2, [(3, 9, .1, 9, "a")], M0, frame=M0); mould(b.m, rect(-6, 6, 168.3, 170.5), entab_profile(11.4, 1.8, .9), M0)
for x in (-5.2, -3.9, 3.9, 5.2): b.col("cg", x, 171.1, .02, 11.2, .5)
for sg in (-1, 1):
    for x in (30, 62, 94, 126):
        for y in range(-140, 11, 30): b.m.quad(*[(sg * x + a, y + c, .06) for a, c in ((-11, -11), (11, -11), (11, 11), (-11, 11))], "E_lawn_0"); mould(b.m, rect(sg * x - 11, sg * x + 11, y - 11, y + 11), [(0, 0), (0, .3), (-.3, .3), (-.3, .05)], "E_stone_1")
b.put(PL.CX["th"], PL.CY["th"], LV["Trajansthermen"], 0)

# ================================================================= streets, river, houses, plants, ground map
ZONES0 = [(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2) for n_, (cx, cy, w, d, *_) in PL.PADS.items() if n_ != "Titusbogen"]
def lane(pts):
    P = [np.array(pts[0], float)]
    for a, c in zip(pts[:-1], pts[1:]): a, c = np.array(a, float), np.array(c, float); n_ = max(1, int(np.linalg.norm(c - a) / 3.5)); P += [a + (c - a) * (i + 1) / n_ for i in range(n_)]
    for _ in range(40): P = [P[0]] + [(P[i - 1] + 2 * P[i] + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
    return np.array(P)
wp = lambda i: [(w_["x"], w_["y"]) for w_ in J["road_axes"][i]["waypoints_local"]]
LANES = [(lane(p), w) for p, w in ((wp(0), 7.0), (wp(2) + [(150, -1000)], 7.0), ([(-560, 1100), (-540, 760), (-420, 470), (-230, 120), (-140, 60)], 7.0), ([(-60, 470), (60, 700), (240, 1100)], 6.0), ([(60, 180), (330, 260), (700, 330), (1400, 470)], 6.5), ([(690, -240), (740, -420), (1000, -620), (1400, -760)], 6.5), ([(330, -200), (420, -420), (430, -600), (560, -1000)], 6.0), ([(-600, 380), (-440, 330), (-250, 300)], 6.0), ([(-500, -200), (-300, -230), (-60, -230), (60, -200)], 6.0), ([(-380, -1000), (-330, -700), (-420, -300)], 5.5))]
GX, GY = np.meshgrid(X0 + ST * np.arange(NX), Y1 - ST * np.arange(NY)); fixed = np.zeros_like(DEM, bool)
for a, b_, c, d_ in ZONES0: fixed |= (GX > a - 14) & (GX < b_ + 14) & (GY > c - 14) & (GY < d_ + 14)
for rnd_ in range(3):                             # cut and fill along every road; repeated so that crossings settle
    for P, w in LANES:
        h = np.array([hz(*p) for p in P])
        for _ in range(60): h[1:-1] = (h[:-2] + 2 * h[1:-1] + h[2:]) / 4
        D2 = (GX[..., None] - P[:, 0]) ** 2 + (GY[..., None] - P[:, 1]) ** 2; k = D2.argmin(-1); dist = np.sqrt(np.take_along_axis(D2, k[..., None], -1)[..., 0]); t = np.clip((dist - w / 2 - 12) / 22, 0, 1); t = t * t * (3 - 2 * t)
        DEM = np.where(fixed, DEM, h[k] * (1 - t) + DEM * t)
ROADS = []; ZONES = [(cx - w / 2 - m, cx + w / 2 + m, cy - d / 2 - m, cy + d / 2 + m) for n_, (cx, cy, w, d, _, _, e) in PL.PADS.items() for m in ((9 if not e else 0),)] + [(PL.CX["tr"] + 55, PL.CX["tr"] + 112, 232, 336)]
sm = Mesh()
def road(pts, w, stop=None):
    P = [np.array(p) for p in pts]
    ROADS.append(([tuple(p) for p in P], w)); run = []
    def flush():
        if len(run) < 2: run.clear(); return
        A = []
        for i, p in enumerate(run):
            t = run[min(i + 1, len(run) - 1)] - run[max(i - 1, 0)]; t = t / np.linalg.norm(t); n_ = np.array((t[1], -t[0])); h = max(hz(*(p + n_ * o + t * q)) for o in np.linspace(-w / 2 - 2.4, w / 2 + 2.4, 7) for q in (-1.8, 0, 1.8)) + .06; A.append((p, n_, h))
        sec = [(-w / 2 - 2.6, -3.2, "E_stone_1"), (-w / 2 - 2.4, .24, "E_slab_1"), (-w / 2 - .35, .22, "E_stone_1"), (-w / 2, .24, "E_stone_1"), (-w / 2, .02, "E_basalt_0"), (0, .12, "E_basalt_0"), (w / 2, .02, "E_stone_1"), (w / 2, .24, "E_stone_1"), (w / 2 + .35, .22, "E_slab_1"), (w / 2 + 2.4, .24, "E_stone_1"), (w / 2 + 2.6, -3.2, None)]
        for (o0, h0, m_), (o1, h1, _) in zip(sec[:-1], sec[1:]): sm.grid([[(p[0] + n_[0] * o, p[1] + n_[1] * o, h + dh) for o, dh in ((o0, h0), (o1, h1))] for p, n_, h in A], m_)
        WALKS.append([(p[0], p[1], n_[0], n_[1], h + .24, w / 2 + 1.35) for p, n_, h in A]); run.clear()
    for p in P:
        if any(a - 3 < p[0] < b_ + 3 and c - 3 < p[1] < d_ + 3 for a, b_, c, d_ in ZONES0): flush()
        else: run.append(p)
    flush()
for P_, w_ in LANES: road(P_, w_)
to_blender("Strassen", sm, mat, COLL, False)
def road_check():
    """no road surface below the terrain, no gap under its edges (terrain as the browser draws it: two triangles per cell)"""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    V = [Vector((X0 + ST * j, Y1 - ST * i, float(DEM[i, j]))) for i in range(NY) for j in range(NX)]; T = BVHTree.FromPolygons(V, [f for i in range(NY - 1) for j in range(NX - 1) for f in ((i * NX + j, (i + 1) * NX + j, (i + 1) * NX + j + 1), (i * NX + j, (i + 1) * NX + j + 1, i * NX + j + 1), )])
    lo, hi, gap = 9, -9, -9
    for v, m in zip(sm.v, range(len(sm.v))):
        for x, y, z in v[::3]:
            h = T.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1)))[0]
            if h is None: continue
            d = z - h.z
            if d < -1: gap = max(gap, d)                  # lower edge of the side faces: must stay below ground
            else: lo, hi = min(lo, d), max(hi, d)
    print("Strassen: Oberflaeche %.2f bis %.2f m ueber Gelaende; Unterkante hoechstens %.2f m" % (lo, hi, gap)); assert lo > -.02 and gap < 0, "road floats or sinks"
road_check()
rv = Mesh(); P = np.array(PL.RIVER); D = []
for i in range(len(P)): t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t = t / np.linalg.norm(t); D.append(np.array((t[1], -t[0])))
rv.grid([[(p[0] + n_[0] * o, p[1] + n_[1] * o, PL.WATER) for o in (-PL.RIVER_W / 2 - 8, 0, PL.RIVER_W / 2 + 8)] for p, n_ in zip(P, D)], "E_water_0"); to_blender("Tiber_Wasser", rv, mat, COLL, False)
def near_road(x, y, m): return any(float(PL.seg_dist(np.array(x), np.array(y), p)) < w / 2 + m for p, w in ROADS)
hs, gardens = [], []; bx, by = 67.0, 53.0
for i in range(int((X1 - X0) / bx)):
    for k in range(int((Y1 - Y0) / by)):
        x, y = X0 + (i + .5) * bx + 8, Y0 + (k + .5) * by + 6; w, d = 29.8, 22.8
        if any(a < x + w and b_ > x - w and c < y + d and d_ > y - d for a, b_, c, d_ in ZONES) or abs(x) > 1370: continue
        q = [(x + a * w, y + c * d) for a in (-1, 0, 1) for c in (-1, 0, 1)]
        if min(float(PL.seg_dist(np.array(a), np.array(c), PL.RIVER)) for a, c in q) < PL.RIVER_W / 2 + 26 or any(near_road(a, c, 3.2) for a, c in q): gardens.append((x, y)); continue
        h = [hz(a, c) for a, c in q]
        if max(h) - min(h) > 4.6 or rng.random() < .07: gardens.append((x, y)); continue
        hs.append((x, y, max(h) + .15)); INST.setdefault("Haus_%d" % rng.integers(0, 8), []).append([x, y, max(h) + .15, pi * rng.integers(0, 2), 1, 1, 1])
print("Wohnbloecke", len(hs), "Gaerten", len(gardens))
def plant(k, x, y, s=1.0, zz=None): INST.setdefault("Baum_" + k, []).append([x, y, hz(x, y) if zz is None else zz, rng.uniform(0, 6.28), s, s, s])
free = lambda x, y: not any(a - 2 < x < b_ + 2 and c - 2 < y < d_ + 2 for a, b_, c, d_ in ZONES) and not near_road(x, y, 4) and float(PL.seg_dist(np.array(x), np.array(y), PL.RIVER)) > PL.RIVER_W / 2 + 12
for x, y in gardens:
    for _ in range(int(rng.integers(3, 8))):
        a, c = x + rng.uniform(-30, 30), y + rng.uniform(-23, 23)
        if free(a, c) and not any(abs(a - u) < 33 and abs(c - v) < 26 for u, v, _ in hs) and X0 < a < X1 and Y0 < c < Y1: plant(["eiche", "olive", "zypresse", "pinie"][rng.integers(0, 4)], a, c, rng.uniform(.8, 1.2))
for x, y in ((PL.CX["pal"] + 60, 0),): [plant("zypresse", PL.CX["pal"] + 67 if s_ else PL.CX["pal"] + 93, PL.CY["pal"] + v, .7, LV["Palatin"] + .3) for v in range(-62, 63, 9) for s_ in (0, 1)]
for sg in (-1, 1):
    for x in (30, 62, 94, 126):
        for y in range(-140, 11, 30): plant("eiche" if (x // 32 + y // 30) % 2 else "pinie", PL.CX["th"] + sg * x, PL.CY["th"] + y, .85, LV["Trajansthermen"])
for a in np.linspace(0, 2 * pi, 44, endpoint=False): x, y = 572 + 131 * math.cos(a), -255 + 114 * math.sin(a); (not near_road(x, y, 4)) and plant("pinie", x, y, rng.uniform(.85, 1.1))
for sx in (-130, 130):
    for y in range(-60, 61, 20): plant("eiche", sx + rng.uniform(-3, 3), y, rng.uniform(.8, 1.1)) if free(sx * 1.14, y) else None
print("Baeume", sum(len(v) for k, v in INST.items() if k.startswith("Baum")))
# ground map: red = paved lanes, green = lush, blue = bare earth (2 m per pixel)
from PIL import Image, ImageDraw, ImageFilter
gw, gh = int((X1 - X0) / 2), int((Y1 - Y0) / 2); px = lambda x, y: ((x - X0) / 2, (Y1 - y) / 2); chan = [Image.new("L", (gw, gh), 0) for _ in range(3)]; dr = [ImageDraw.Draw(c) for c in chan]
for x, y, _ in hs: dr[2].rectangle([*px(x - 36, y + 29), *px(x + 36, y - 29)], fill=170); dr[0].rectangle([*px(x - 33.4, y + 26.4), *px(x + 33.4, y - 26.4)], fill=210)
for x, y in gardens: dr[1].ellipse([*px(x - 34, y + 28), *px(x + 34, y - 28)], fill=210)
for p, w in ROADS: dr[2].line([px(*q) for q in p], fill=235, width=int(w / 2 + 6))
for a, b_, c, d_ in ZONES: dr[2].rectangle([*px(a - 6, d_ + 6), *px(b_ + 6, c - 6)], fill=200)
dr[1].line([px(*q) for q in PL.RIVER], fill=230, width=int(PL.RIVER_W / 2 + 34))
Image.merge("RGB", [c.filter(ImageFilter.GaussianBlur(1.6 if i == 0 else 3)) for i, c in enumerate(chan)]).save(os.path.join(ROOT, "viewer", "tex", "boden.png"), optimize=True)
# terrain and the land beyond it, rising to the hills on the horizon (Alban Hills south-east, Sabine and Tiburtine mountains east and north-east, Janiculum west)
def plain(name, v, f, m): me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(f)); me.update(); o = bpy.data.objects.new(name, me); COLL.objects.link(o)
COLOR["GELAENDE_GROUND"] = (.4, .4, .3)
plain("Gelaende", [(X0 + ST * j, Y1 - ST * i, float(DEM[i, j])) for i in range(NY) for j in range(NX)], [(i * NX + j, (i + 1) * NX + j, (i + 1) * NX + j + 1, i * NX + j + 1) for i in range(NY - 1) for j in range(NX - 1)], mat("GELAENDE_GROUND"))
ed = [(X0 + ST * j, Y0) for j in range(0, NX - 1, 4)] + [(X1, Y0 + ST * i) for i in range(0, NY - 1, 4)] + [(X1 - ST * j, Y1) for j in range(0, NX - 1, 4)] + [(X0, Y1 - ST * i) for i in range(0, NY - 1, 4)]
rings = [0, 60, 200, 450, 900, 1600, 2600, 3900, 5400, 6800, 8200, 9600]; V, F = [], []; n = len(ed); bump = lambda a, c, w: math.exp(-(((a - c + pi) % (2 * pi) - pi) / w) ** 2)
def ridge(a): return sum(math.sin(a * k + p) * q for k, p, q in ((7, 1.1, .16), (13, .4, .13), (23, 2.2, .09), (41, .9, .06), (67, 1.7, .04)))
for k, d in enumerate(rings):
    for x, y in ed:
        a = math.atan2(y, x - 100); u, v = x + math.cos(a) * d, y + math.sin(a) * d; e = hz(x, y); t = min(1, d / 700); far = max(0, (d - 3000) / 5600)
        m_ = 330 * bump(a, -.80, .30) + 300 * bump(a, .15, .45) + 270 * bump(a, .85, .40) + 90 * bump(a, 2.2, .7); near = 62 * bump(a, 3.10, .42) * math.exp(-((d - 700) / 520) ** 2)
        z = e * (1 - t) + 30 * t + near + t * 9 * math.sin(u * .0031 + 1) * math.sin(v * .0027) + (m_ * min(1, far) * (1 + ridge(a) * 1.3) if far > 0 else 0) - (0.0 if k else 0); V.append((u, v, z))
for k in range(len(rings) - 1):
    for i in range(n): j = (i + 1) % n; F.append((k * n + i, (k + 1) * n + i, (k + 1) * n + j, k * n + j))
plain("Umland", V, F, mat("GELAENDE_GROUND"))

# ================================================================= prototypes for instances, two levels of detail
def proto(name, m0, m1=None, m2=None):
    for lod, m_ in ((0, m0), (1, m1), (2, m2)):
        if m_: o = to_blender("P_%s__%d" % (name, lod), m_, mat, COLL, not name.startswith("Baum")); o["proto"] = name; o["lod"] = lod; PRO.append(o)
PRO = []
for k, (o_, c_, s_) in CK.items(): proto("S_" + k, column(o_, c_, s_), column(o_, c_, s_, 1))
for i in range(8): proto("Haus_%d" % i, block(i), block(i, lod=1), block(i, lod=2))
for k in ("pinie", "zypresse", "eiche", "olive"): proto("Baum_" + k, tree(k), tree(k, 1))
jo = Mesh(); z = 0
for lv, h in enumerate((8.2, 7.0, 6.2)):          # one bay of the Circus facade, 7 m
    wall(jo, (-3.5, 0), (3.5, 0), z - (.4 if lv == 0 else 0), z + h, 1.6, [(1.5, 5.5, z + (.0 if lv == 0 else .9), z + h - 2.0, "a")], "E_ashlar_0", frame="E_ashlar_0", back=False); jo.quad((3.5, -.02, z), (3.5, -.02, z), (3.5, -.02, z), (3.5, -.02, z), "E_ashlar_0") if False else None
    for s_ in (-1, 1): jo.box(*sorted((s_ * 3.5, s_ * 3.05)), -.28, 0, z, z + h - 1.2, "E_ashlar_0")
    jo.grid([[(x_, -o_, zz) for o_, zz in entab_profile(z + h - 1.2, 1.2, .55, .3)] for x_ in (-3.5, 3.5)], "E_ashlar_0"); jo.quad((-3.5, 1.6, z + .02), (-3.5, 3.5, z + .02), (3.5, 3.5, z + .02), (3.5, 1.6, z + .02), "E_slab_1"); jo.quad((-3.5, 3.4, z), (3.5, 3.4, z), (3.5, 3.4, min(z + h - .3, 18.4)), (-3.5, 3.4, min(z + h - .3, 18.4)), "E_dark_0"); z += h
wall(jo, (-3.5, 0), (3.5, 0), z, 28.0, .9, [(2.6, 4.4, z + 2.0, z + 4.0, "w")], "E_ashlar_0", frame="E_ashlar_0"); jo.grid([[(x_, -o_, zz) for o_, zz in entab_profile(26.8, 1.2, .6)] for x_ in (-3.5, 3.5)], "E_ashlar_0")
jl = Mesh(); jl.quad((-3.5, 0, -.4), (3.5, 0, -.4), (3.5, 0, 28), (-3.5, 0, 28), "E_ashlar_0"); jl.quad((-3.5, .9, 28), (-3.5, .9, 21), (3.5, .9, 21), (3.5, .9, 28), "E_ashlar_0"); z = 0
for h in (8.2, 7.0, 6.2): jl.quad((-2, -.05, z + .5), (2, -.05, z + .5), (2, -.05, z + h - 2.2), (-2, -.05, z + h - 2.2), "E_dark_0"); z += h
proto("Circusjoch", jo, jl)
# people (tools/figures/): passers-by on the pavements, groups on squares, courts and in halls
bpy.context.view_layer.update(); DG = bpy.context.evaluated_depsgraph_get()
from mathutils import Vector as Vec
def free(x, y, z):
    """floor under the feet and nothing within reach (pillars, walls, plinths)"""
    if any(math.hypot(x - v[0], y - v[1]) < .9 + .5 * v[4] * (k.startswith("Fig_st") or k.startswith("Fig_gold")) * 1.6 for k, l in INST.items() if k[:2] in ("S_", "Fi") for v in l if abs(v[2] - z) < 6): return None
    h = sc.ray_cast(DG, Vec((x, y, z + 1.6)), Vec((0, 0, -1)), distance=2.4)
    if not h[0]: return None
    for a in range(6):
        if sc.ray_cast(DG, Vec((x, y, h[1].z + .9)), Vec((math.cos(a * pi / 3), math.sin(a * pi / 3), 0)), distance=.55)[0]: return None
    return h[1].z + .012
KINDS = ["mann_tunika", "mann_zeigt", "mann_toga", "alter_toga", "frau_palla", "frau_stola", "kind", "geht"]
def group(x, y, z, n, toga=.3):
    for i in range(n):
        a = 2 * pi * i / n + rng.uniform(-.3, .3); r_ = 0 if n == 1 else .62 + .12 * n; px_, py_ = x + r_ * math.cos(a), y + r_ * math.sin(a); f = free(px_, py_, z)
        if f is None: continue
        k = rng.choice(["mann_toga", "alter_toga"]) if rng.random() < toga else rng.choice(["mann_tunika", "mann_tunika", "mann_zeigt", "frau_palla", "frau_stola", "frau_stola", "kind"])
        INST.setdefault("Fig_" + k, []).append([px_, py_, f, a - pi / 2 + rng.uniform(-.35, .35) if n > 1 else rng.uniform(0, 6.28)] + [rng.uniform(.95, 1.05)] * 3)
def area(x0, x1, y0, y1, z, n, toga=.3):
    for _ in range(n): group(rng.uniform(x0, x1), rng.uniform(y0, y1), z, int(rng.choice([1, 2, 2, 3, 3, 4])), toga)
CXY = PL.CX, PL.CY
area(-70, 85, -34, 34, 14, 46, .5); area(-70, 15, -92, -60, 15.2, 9, .6); area(CXY[0]["tr"] - 42, CXY[0]["tr"] + 42, CXY[1]["tr"] - 50, CXY[1]["tr"] + 50, LV["Trajansforum"], 42, .5)
area(CXY[0]["pan"] - 26, CXY[0]["pan"] + 26, CXY[1]["pan"] + 40, CXY[1]["pan"] + 120, LV["Pantheon"], 26, .4); area(CXY[0]["pan"] - 16, CXY[0]["pan"] + 16, CXY[1]["pan"] - 16, CXY[1]["pan"] + 16, LV["Pantheon"] + 1.3, 7, .5)
area(CXY[0]["th"] - 150, CXY[0]["th"] + 150, CXY[1]["th"] - 160, CXY[1]["th"] + 160, LV["Trajansthermen"], 60, .15); area(CXY[0]["pal"] - 95, CXY[0]["pal"] + 95, CXY[1]["pal"] - 75, CXY[1]["pal"] + 75, LV["Palatin"], 30, .6)
for w_ in WALKS:                                  # pavements: walkers in both directions, small groups standing
    L_ = [0]; [L_.append(L_[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1])) for a_, b_ in zip(w_[:-1], w_[1:])]
    if L_[-1] < 25: continue
    for sd in (-1, 1):
        line = [(p[0] + sd * p[2] * p[5], p[1] + sd * p[3] * p[5], p[4]) for p in w_]
        for k_ in range(int(L_[-1] / 38)):
            u0 = rng.uniform(0, max(1, L_[-1] - 90)); seg_ = [[round(float(c), 2) for c in q] for q, l_ in zip(line, L_) if u0 <= l_ <= u0 + 90]
            if len(seg_) > 1: WAYS[rng.choice(["geht_mann", "geht_frau", "geht_mann2"])].append(seg_)
        for k_ in range(int(L_[-1] / 75)):
            i_ = int(rng.integers(0, len(line))); group(line[i_][0], line[i_][1], line[i_][2], int(rng.choice([2, 2, 3])), .15)
print("Menschen", sum(len(v) for k, v in INST.items() if k.startswith("Fig_") and "st_" not in k), "Gehende", sum(map(len, WAYS.values())), "Statuen", sum(len(v) for k, v in INST.items() if "st_" in k))
# export: static city + prototypes + instance table
sc["stadt"] = json.dumps({"inst": {k: [[round(float(c), 3) for c in t] for t in v] for k, v in INST.items()}, "ways": WAYS, "ground": [X0, X1, Y0, Y1]}, separators=(",", ":"))
VIEW = os.path.join(ROOT, "viewer"); tmp = os.path.join(ROOT, "modell", "rom_stufe_e.glb"); bpy.ops.export_scene.gltf(filepath=tmp, export_format="GLB", export_extras=True, export_texcoords=False)
raw = open(tmp, "rb").read(); open(os.path.join(VIEW, "model.b64.txt"), "w").write(base64.b64encode(gzip.compress(raw, 9)).decode()); print("GLB %.1f MB, Paket %.1f MB" % (len(raw) / 1e6, os.path.getsize(os.path.join(VIEW, "model.b64.txt")) / 1e6))
fs = {o["proto"] + str(o["lod"]): len(o.data.polygons) for o in PRO}; print({k: v for k, v in fs.items()}); print("statisch", sum(len(o.data.polygons) for o in bpy.data.objects) - sum(fs.values()), "Instanzen", {k: len(v) for k, v in INST.items()})
# in the .blend file the instances are real linked objects
from mathutils import Matrix, Euler
for o in PRO: o.hide_render = True; o.hide_set(True) if False else None; o.location = (0, 0, -500)
P0 = {o["proto"]: o for o in PRO if o["lod"] == 0}
for k, v in INST.items():
    if k not in P0: continue                      # figures live in tools/figures/
    cn = bpy.data.collections.new(k); COLL.children.link(cn)
    for i, (x, y, z, a, sx, sy, sz) in enumerate(v): o = bpy.data.objects.new("%s_%04d" % (k, i), P0[k].data); o.location = (x, y, z); o.rotation_euler = (0, 0, a); o.scale = (sx, sy, sz); cn.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "modell", "rom_stufe_e.blend"), compress=True); print("fertig", {k: round(v, 1) for k, v in LV.items()})
