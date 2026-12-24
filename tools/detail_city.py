"""Building blocks for whole cities in the detail standard, first written for Rome stage E: halls, courts, temples, plinths, paving, instances.
Built on detail_kit.py. Call start() once, then use Bld(name) ... put(x, y, z, rot). Fronts look towards -y; rot turns counter-clockwise."""
import json, math
import bpy
import numpy as np
from detail_kit import *
rng = np.random.default_rng(12); pi = math.pi
COLOR = {  # linear base colours; the neutral texture multiplies them
    "E_ashlar_0": (.80, .66, .48), "E_ashlar_1": (.55, .47, .36), "E_slab_0": (.78, .68, .54), "E_slab_1": (.50, .43, .34), "E_stone_1": (.72, .62, .48), "E_marble_0": (.72, .67, .59), "E_marble_1": (.80, .66, .36), "E_marble_2": (.46, .24, .26), "E_marble_3": (.42, .50, .42),
    "E_brick_0": (.60, .30, .19), "E_brick_1": (.70, .43, .28), "E_basalt_0": (.24, .235, .23), "E_plaster_0": (.86, .74, .55), "E_plaster_1": (.80, .73, .60), "E_plaster_2": (.80, .58, .36), "E_plaster_3": (.74, .46, .33), "E_plaster_4": (.88, .78, .62), "E_plaster_5": (.70, .60, .46), "E_plaster_red": (.46, .13, .09),
    "E_tile_0": (.66, .30, .17), "E_tile_1": (.58, .25, .15), "E_tile_2": (.72, .38, .23), "E_wood_0": (.20, .12, .07), "E_wood_1": (.30, .19, .11), "E_wood_2": (.12, .20, .17), "E_dark_0": (.018, .015, .012), "E_cloth_0": (.62, .50, .32), "E_cloth_1": (.40, .10, .07), "E_cloth_2": (.66, .62, .52),
    "E_granite_0": (.42, .40, .39), "E_granite_1": (.50, .33, .29), "E_bronze_0": (.42, .26, .11), "E_gold_0": (.80, .52, .16), "E_water_0": (.05, .13, .14), "E_sand_0": (.70, .54, .34), "E_bark_0": (.13, .085, .055),
    "E_leaf_pine": (.050, .085, .028), "E_leaf_cypress": (.030, .058, .026), "E_leaf_oak": (.060, .085, .030), "E_leaf_olive": (.17, .19, .11)}
for k in list(COLOR):
    if k.startswith("E_tile_"): COLOR[k.replace("tile", "tilez")] = COLOR[k]
    if k.startswith("E_leaf_"): COLOR[k.replace("leaf", "foliage")] = tuple(1.35 * c for c in COLOR[k])
class _S: pass
W_ = _S()
def start(seed=12):
    global COLL, sc, MC
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; COLL = sc.collection; MC = {}; W_.sc, W_.COLL = sc, COLL; rng.bit_generator.state = np.random.default_rng(seed).bit_generator.state; return sc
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
        print("%-22s %7d faces, %d columns" % (s.name, s.m.faces() + s.r.faces(), len(s.c)), flush=True)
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

