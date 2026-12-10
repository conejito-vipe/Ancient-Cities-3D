import bpy, bmesh, math, json, sys, os
import numpy as np
from mathutils import Vector, Matrix

OUT = sys.argv[-1]
SP = os.path.dirname(os.path.abspath(__file__)) + os.sep
SRC = os.path.join(OUT, "ephesos_stufe_c.blend"); DST = os.path.join(OUT, "ephesos_stufe_d.blend")
bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene
J = json.load(open(SP + "../daten/ephesus_alles_komplett_v5.json"))["ephesus_3d_master"]; S = {s["id"]: s for s in J["structures"]}
ROADS = {r["id"]: np.array([[p["x"], p["y"], p["z"]] for p in r["waypoints_local"]]) for r in J["road_axes"]}
exec(compile(open(SP + "kit_b.py").read(), "kit", "exec"))
mk("plaster", (0.87, 0.80, 0.69), 0.8)
for k in list(MAT):                      # vorhandene Materialien wiederverwenden
    old = bpy.data.materials.get("D_" + k); new = MAT[k]
    if old is not None and old is not new: MAT[k] = old; bpy.data.materials.remove(new)
src = open(SP + "build_stufe_c.py").read(); exec(compile(src[src.index("def resample"):src.index("# ------------------------------------------------ Domitianstempel")], "hc", "exec"))
srb = open(SP + "build_stufe_b.py").read(); exec(compile(srb[srb.index("def sweep"):srb.index("c5 = C(")], "hb", "exec"))

# Blockouts ersetzen, Dächer kennzeichnen
KILL = ("EP_02", "EP_08", "EP_09", "EP_10", "EP_14", "EP_16", "EP_17", "EP_19", "EP_20", "EP_22", "EP_23_", "EP_24", "EP_25", "EP_26", "EP_30", "EP_04_", "EP_11_")
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.name.startswith(KILL): bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.name.endswith("_terra") and not o.name.startswith("Haus") and "Dach" not in o.name: o.name = o.name[:-6] + "_Dach_terra"

# ---------------------------------------------------------------- Helfer
def merge(bm, tmp, off=(0, 0, 0)):
    bmesh.ops.translate(tmp, verts=tmp.verts, vec=off)
    me = bpy.data.meshes.new("tmp"); tmp.to_mesh(me); tmp.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
def prism_yz(bm, pts, x0, x1):
    t = bmesh.new(); prism_xz(t, pts, x0, x1)
    for v in t.verts: v.co.x, v.co.y = v.co.y, v.co.x
    merge(bm, t)
def seg(B, key, a, b, fx, t, z0, h, ax):
    if b - a < 1e-3 or h < 1e-3: return
    m = (a + b) / 2
    cube(B[key], m, fx, z0 + h / 2, b - a, t, h) if ax == "x" else cube(B[key], fx, m, z0 + h / 2, t, b - a, h)
def wall(B, key, ax, a, b, fx, t, z0, h, doors=()):
    cur = a
    for (c, w, hd) in sorted(doors):
        seg(B, key, cur, c - w / 2, fx, t, z0, h, ax); seg(B, key, c - w / 2, c + w / 2, fx, t, z0 + hd, h - hd, ax); cur = c + w / 2
    seg(B, key, cur, b, fx, t, z0, h, ax)
def rect_walls(B, key, w, d, t, z0, h, doors=None):
    D = doors or {}
    wall(B, key, "x", -w / 2, w / 2, -d / 2, t, z0, h, D.get("S", ())); wall(B, key, "x", -w / 2, w / 2, d / 2, t, z0, h, D.get("N", ()))
    wall(B, key, "y", -d / 2, d / 2, -w / 2, t, z0, h, D.get("W", ())); wall(B, key, "y", -d / 2, d / 2, w / 2, t, z0, h, D.get("E", ()))
def line_pts(p0, p1, sp):
    n = max(1, round(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / sp)); return [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
def rect_pts(x0, y0, x1, y1, sp, sides="SNWE"):
    p = []
    if "S" in sides: p += line_pts((x0, y0), (x1, y0), sp)
    if "N" in sides: p += line_pts((x0, y1), (x1, y1), sp)
    if "W" in sides: p += line_pts((x0, y0), (x0, y1), sp)[1:-1]
    if "E" in sides: p += line_pts((x1, y0), (x1, y1), sp)[1:-1]
    return p
def ent_rect(B, x0, y0, x1, y1, z0, h, sides="SNWE"):
    wd, ln = x1 - x0, y1 - y0
    if "S" in sides: cube(B["marble"], (x0 + x1) / 2, y0, z0 + h / 2, wd + 1.4, 1.4, h)
    if "N" in sides: cube(B["marble"], (x0 + x1) / 2, y1, z0 + h / 2, wd + 1.4, 1.4, h)
    if "W" in sides: cube(B["marble"], x0, (y0 + y1) / 2, z0 + h / 2, 1.4, ln, h)
    if "E" in sides: cube(B["marble"], x1, (y0 + y1) / 2, z0 + h / 2, 1.4, ln, h)
def shed_ring(B, key, xi, yi, xo, yo, zi, zo, th=0.22):
    for sg in (-1, 1):
        prism_xz(B[key], [(sg * xi, zi), (sg * xo, zo), (sg * xo, zo + th), (sg * xi, zi + th)], -yo, yo)
        prism_yz(B[key], [(sg * yi, zi), (sg * yo, zo), (sg * yo, zo + th), (sg * yi, zi + th)], -xo, xo)
def barrel(B, key, xc, w, y0, y1, z0, th=0.8):
    ro, ri = w / 2 + th, w / 2; a = [(xc + ro * math.cos(t), z0 + ro * math.sin(t)) for t in np.linspace(0, math.pi, 14)]; b = [(xc + ri * math.cos(t), z0 + ri * math.sin(t)) for t in np.linspace(math.pi, 0, 14)]
    prism_xz(B[key], a + b, y0, y1)
def arch_gate(B, key, openings, W, d, H, hd, cap=True):
    cur = -W / 2
    for xc, w in sorted(openings):
        if xc - w / 2 - cur > 0.01: cube(B[key], (cur + xc - w / 2) / 2, 0, H / 2, xc - w / 2 - cur, d, H)
        r = w / 2; zs = hd - r; arc = arcpts(r, math.pi, 0, 12, xc, zs); prism_xz(B[key], arc + [(xc + r, H), (xc - r, H)], -d / 2, d / 2); cur = xc + w / 2
    if W / 2 - cur > 0.01: cube(B[key], (cur + W / 2) / 2, 0, H / 2, W / 2 - cur, d, H)
    if cap: cube(B["marble"], 0, 0, H + 0.3, W + 0.8, d + 0.8, 0.6)
def road_az(x, y):
    best = (1e18, 0)
    for P in ROADS.values():
        R = resample(P, 2.0)
        for i in range(len(R) - 1):
            dd = math.hypot(R[i, 0] - x, R[i, 1] - y)
            if dd < best[0]: best = (dd, math.degrees(math.atan2(R[i + 1, 0] - R[i, 0], R[i + 1, 1] - R[i, 1])) % 360)
    return best[1]
VIEWS = {}
def reg(key, E, s, L, W, H):
    R = max(L, W) * 0.55; k = E.matrix_world
    p = k @ Vector((R * 0.8, -R * 0.8, 0.45 * R + 6)); t = k @ Vector((0, 0, min(H, 12) * 0.45))
    VIEWS[key] = {"p": [round(p.x, 1), round(p.z, 1), round(-p.y, 1)], "t": [round(t.x, 1), round(t.z, 1), round(-t.y, 1)]}
def bld(name, sid, az=None):
    s = S[sid]; c = C("Detail_" + name); E = holder(name, s["local_x_m"], s["local_y_m"], s["elevation_m"], s["azimuth_deg"] if az is None else az, c)
    bpy.context.view_layer.update(); return c, E, s, newB(), newB()
def base(B, W, L, d=3.0, key="stone"): cube(B[key], 0, 0, -d / 2, W + 1, L + 1, d)

# ---------------------------------------------------------------- Odeon-Innenansicht (Registrierung)
oe = bpy.data.objects["Odeon"]; k = oe.matrix_world
p = k @ Vector((0, 3.5, 1.7)); t = k @ Vector((0, -11, 6.5)); VIEWS["OdeonInnen"] = {"p": [round(p.x, 1), round(p.z, 1), round(-p.y, 1)], "t": [round(t.x, 1), round(t.z, 1), round(-t.y, 1)]}

# ---------------------------------------------------------------- Stadion (EP_09)
c, E, s, B, Bd = bld("Stadion", "EP_09"); L, W = s["length_m"], s["width_m"]; hw = W / 2; y0, y1 = -L / 2 + 14, L / 2 - hw
rows, rise, tread = 24, 0.5, 0.85
prof = [(hw, -9), (hw, 0.5)]
for i in range(rows): prof += [(hw + i * tread, 0.5 * (i + 1)), (hw + (i + 1) * tread, 0.5 * (i + 1))]
prof += [(hw + rows * tread, -9)]
for sg in (-1, 1): prism_xz(B["stone"], [(sg * x, z) for x, z in prof], y0, y1)
t_ = bmesh.new(); revolve(t_, prof, 0, math.pi, 28); merge(B["stone"], t_, (0, y1, 0))
cube(B["stone"], 0, (y0 + y1 + hw) / 2, -0.04, W, y1 - y0 + hw, 0.1)
cube(B["marble"], 0, (y0 + y1) / 2, 0.45, 1.6, y1 - y0 - 20, 0.9)    # Laufbahnteiler
emit("Stadion", B, E, c)
gate_B = newB(); arch_gate(gate_B, "marble", [(-7, 5), (0, 6), (7, 5)], 24, 3.0, 13, 7); cube(gate_B["marble"], 0, 0, 14.2, 25, 3.5, 0.5)
G = bpy.data.objects.new("Stadion_Tor", None); G.parent = E; G.location = (0, -L / 2 + 7, 0); c.objects.link(G); emit("Stadion_Tor", gate_B, G, c); reg("Stadion", E, s, L, W, 14)

# ---------------------------------------------------------------- Höfe: Gymnasien, Staatsagora
def court(name, sid, cw, cl, Hc=6.2, Dc=0.7, sp=3.6, wallh=11.0, wallkey="stone", doors=None, zin=None):
    c, E, s, B, Bd = bld(name, sid); L, W = s["length_m"], s["width_m"]; base(B, W, L)
    rect_walls(B, wallkey, W, L, 1.2, 0, wallh, doors or {"S": [(0, 5, 5.5)], "E": [(0, 4, 5)], "W": [(0, 4, 5)]})
    cube(B["stone"], 0, 0, 0.05, cw, cl, 0.1)
    put_cols(name + "_c", E, c, rect_pts(-cw / 2, -cl / 2, cw / 2, cl / 2, sp), Dc, Hc, 0.1)
    ent_rect(B, -cw / 2, -cl / 2, cw / 2, cl / 2, Hc + 0.1, 1.0)
    shed_ring(Bd, "terra", cw / 2, cl / 2, W / 2 - 0.4, L / 2 - 0.4, Hc + 1.1, wallh - 1.2)
    return c, E, s, B, Bd, L, W
c, E, s, B, Bd, L, W = court("Vedius", "EP_10", 58, 80, wallkey="brick")
cube(B["brick"], 0, L / 2 - 9, 7, 24, 14, 14); barrel(B, "brick", 0, 18, L / 2 - 16, L / 2 - 2, 14)           # Kaisersaal mit Tonne
emit("Vedius", B, E, c); emit("Vedius_Dach", Bd, E, c); reg("Vedius", E, s, L, W, 14)
c, E, s, B, Bd, L, W = court("Ostgymnasium", "EP_25", 62, 60)
cube(B["stone"], 0, L / 2 - 10, 6, 30, 16, 12); emit("Ostgymnasium", B, E, c); emit("Ostgymnasium_Dach", Bd, E, c); reg("Ostgymnasium", E, s, L, W, 14)
c, E, s, B, Bd, L, W = court("Staatsagora", "EP_23", 40, 142, Hc=5.6, Dc=0.62, sp=3.8, wallh=8.5, wallkey="marble", doors={"S": [(0, 6, 6)], "N": [(0, 6, 6)], "E": [(-30, 4, 5), (30, 4, 5)], "W": [(-30, 4, 5), (30, 4, 5)]})
cyl(B["stone"], 0, 0, 0.3, 4, 4, 0.6, 32); cyl(B["water"], 0, 0, 0.62, 3.6, 3.6, 0.05, 32); emit("Staatsagora", B, E, c); emit("Staatsagora_Dach", Bd, E, c); reg("Staatsagora", E, s, L, W, 9)

# ---------------------------------------------------------------- Basilika Stoa (EP_22)
c, E, s, B, Bd = bld("BasilikaStoa", "EP_22"); L, W = s["length_m"], s["width_m"]; base(B, W, L)
wall(B, "marble", "y", -L / 2, L / 2, W / 2, 1.2, 0, 11, [(yy, 3.2, 5.2) for yy in np.arange(-66, 67, 22)])
put_cols("BasilikaStoa_a", E, c, line_pts((-W / 2 + 0.6, -L / 2), (-W / 2 + 0.6, L / 2), 4.4), 0.8, 7.4, 0.1)
put_cols("BasilikaStoa_b", E, c, line_pts((-1.5, -L / 2), (-1.5, L / 2), 4.4), 0.9, 9.4, 0.1)
cube(B["marble"], -W / 2 + 0.6, 0, 8.4, 1.3, L + 1, 1.0); cube(B["marble"], -1.5, 0, 10.4, 1.4, L + 1, 1.0); cube(B["marble"], -W / 2 + 0.6, 0, 9.9, 0.5, L, 2.0)
for sx in (-1, 1): cube(B["marble"], 0, sx * L / 2, 6, W, 1.2, 12)
roof(Bd, 0, W, -L / 2, L / 2, 10.9, 3.6); emit("BasilikaStoa", B, E, c); emit("BasilikaStoa_Dach", Bd, E, c); reg("BasilikaStoa", E, s, L, W, 14)

# ---------------------------------------------------------------- Thermen: Scholastikia (EP_14), Varius-Bad (EP_24)
def bath(name, sid):
    c, E, s, B, Bd = bld(name, sid); L, W = s["length_m"], s["width_m"]; base(B, W, L)
    rect_walls(B, "brick", W, L, 1.4, 0, 9, {"S": [(0, 4, 5.5)]}); cube(B["marble"], 0, 0, 0.05, W - 2, L - 2, 0.1)
    n = 3; vw = (W - 2) / n
    for i in range(n):
        xc = -W / 2 + 1 + vw * (i + .5)
        if i: wall(B, "brick", "y", -L / 2 + 1, L / 2 - 1, xc - vw / 2, 1.0, 0, 9, [(-L / 6, 4, 5), (L / 6, 4, 5)])
        barrel(Bd, "brick", xc, vw - 1.0, -L / 2 + 1, L / 2 - 1, 9)
    t_ = bmesh.new(); revolve(t_, [(r * 8.5, 9 + 8.5 * math.sqrt(max(0, 1 - r * r)) * 0.9) for r in np.linspace(1, 0.02, 10)] + [(0.1, 9 + 7.9)], 0, math.pi, 14); merge(Bd["brick"], t_, (0, L / 2 - 1, 0))
    cube(B["dark"], 0, L / 2 + 0.01, 3.5, 3, 0.1, 5)
    emit(name, B, E, c); emit(name + "_Dach", Bd, E, c); reg(name, E, s, L, W, 14)
bath("Scholastikia", "EP_14"); bath("VariusBad", "EP_24")

# ---------------------------------------------------------------- Prytaneion (EP_20): dorische Tempelfront
c, E, s, B, Bd = bld("Prytaneion", "EP_20"); L, W = s["length_m"], s["width_m"]; base(B, W, L, 3.5)
cube(B["marble"], 0, 0, 0.5, W - 2, L - 2, 1.0); steps(B, 0, 18, L / 2 - 1, 4, 0.25, 0.5)
cube(B["stone"], 0, -5, 1.0 + 4.0, W - 6, L - 14, 8.0)
put_cols("Prytaneion", E, c, line_pts((-W / 2 + 4, L / 2 - 5), (W / 2 - 4, L / 2 - 5), (W - 8) / 5), 0.95, 7.0, 1.0)
for xx in (-W / 2 + 4, W / 2 - 4): put_cols("PrytaneionS" + str(xx), E, c, line_pts((xx, L / 2 - 5), (xx, L / 2 - 15), 3.5), 0.95, 7.0, 1.0)
entab(B, 0, W - 6 + 1.4, L / 2 - 5, 1.8, 8.0, 1.4); pediment(B, 0, W - 6, L / 2 - 5, 1.8, 9.4, 2.4); cube(B["dark"], 0, L / 2 - 6.9, 3.5, 3, 0.1, 5)
roof(Bd, 0, W - 6, -L / 2 + 6, L / 2 - 4, 9.0, 2.6); emit("Prytaneion", B, E, c); emit("Prytaneion_Dach", Bd, E, c); reg("Prytaneion", E, s, L, W, 12)

# ---------------------------------------------------------------- Tore (Ausrichtung nach nächster Straße)
def gate(name, sid, openings, W, d, H, hd, cols=False):
    s = S[sid]; c, E, s, B, Bd = bld(name, sid, road_az(s["local_x_m"], s["local_y_m"])); base(B, W + 2, d + 2, 2.5)
    arch_gate(B, "marble", openings, W, d, H, hd)
    for xx in (-W / 2 + 0.1, W / 2 - 0.1): cube(B["stone"], xx, 0, H + 0.9, 1.6, d + 1.0, 1.8)
    if cols:
        for xx in np.linspace(-W / 2 + 1.5, W / 2 - 1.5, 4): cube(B["dark"], xx, -d / 2 - 0.02, hd + 1.2, 0.9, 0.05, 1.8)
    emit(name, B, E, c); reg(name, E, s, W, d, H)
gate("Mazeus", "EP_02", [(-4.6, 3.2), (0, 4.4), (4.6, 3.2)], 14.5, 4.2, 11.5, 6.8)
gate("Heraklestor", "EP_16", [(0, 5.4)], 10.5, 3.5, 8.0, 5.8)
gate("Magnesisches", "EP_26", [(0, 6.0)], 24, 6.0, 12.0, 7.0)
gate("Hafentor", "EP_30", [(-5.5, 4.2), (0, 5.2), (5.5, 4.2)], 18, 6.0, 13.0, 8.0)

# ---------------------------------------------------------------- Memmiusbau (EP_17), Pollio (EP_19)
c, E, s, B, Bd = bld("Memmius", "EP_17"); L, W = s["length_m"], s["width_m"]; base(B, W, L, 2.5)
cube(B["marble"], 0, 0, 2.0, W, L, 4.0); steps(B, 0, 6, L / 2, 3, 0.3, 0.5)
cube(B["stone"], 0, 0, 6.0, W - 1.5, L - 1.5, 4.0)
for xx in np.linspace(-W / 2 + 2, W / 2 - 2, 3):
    cube(B["dark"], xx, -(L - 1.5) / 2 - 0.03, 6.0, 1.3, 0.1, 2.6); statue(B, xx, -(L - 1.5) / 2 - 0.4, 4.0, 2.0)
put_cols("Memmius", E, c, line_pts((-W / 2 + 1, -L / 2 + 0.2), (W / 2 - 1, -L / 2 + 0.2), 3.0), 0.4, 3.6, 8.0)
cube(B["marble"], 0, 0, 12.2, W - 3, L - 3, 1.6); pediment(B, 0, W - 3, -(L - 3) / 2, 1.0, 13.0, 1.8)
emit("Memmius", B, E, c); reg("Memmius", E, s, L, W, 13)
c, E, s, B, Bd = bld("Pollio", "EP_19"); L, W = s["length_m"], s["width_m"]; base(B, W, L, 2.5)
cube(B["marble"], 0, -L / 2 + 0.8, 3.5, W, 1.4, 7.0); cube(B["stone"], 0, 0, 0.35, W - 1, L - 2, 0.7); cube(B["water"], 0, 1.0, 0.62, W - 3, L - 5, 0.1)
for xx in np.linspace(-W / 2 + 2, W / 2 - 2, 5): cube(B["dark"], xx, -L / 2 + 1.55, 3.2, 1.6, 0.1, 3.8); statue(B, xx, -L / 2 + 1.9, 1.2, 1.9)
cube(B["marble"], 0, -L / 2 + 0.8, 7.3, W + 0.8, 1.8, 0.6); emit("Pollio", B, E, c); reg("Pollio", E, s, L, W, 9)

# ---------------------------------------------------------------- Marienkirche (EP_08)
c, E, s, B, Bd = bld("Marienkirche", "EP_08"); L, W = s["length_m"], s["width_m"]; base(B, W, L, 3.0, "brick")
nw = 24.0; yn0, yn1 = -L / 2 + 62, L / 2 - 22; wal = 13.0
wall(B, "brick", "y", yn0, yn1, -nw / 2, 1.6, 0, wal, [(yy, 2.4, 7.0) for yy in np.arange(yn0 + 14, yn1 - 8, 12)])
wall(B, "brick", "y", yn0, yn1, nw / 2, 1.6, 0, wal, [(yy, 2.4, 7.0) for yy in np.arange(yn0 + 14, yn1 - 8, 12)])
wall(B, "brick", "x", -nw / 2, nw / 2, yn0, 1.6, 0, wal, [(0, 4.5, 7.5)])
t_ = bmesh.new(); revolve(t_, [(nw / 2 - 0.8, 0), (nw / 2 + 0.8, 0), (nw / 2 + 0.8, wal), (nw / 2 - 0.8, wal)], 0, math.pi, 20); merge(B["brick"], t_, (0, yn1, 0))
t_ = bmesh.new(); revolve(t_, [(r * (nw / 2 - 0.8), wal + (nw / 2) * 0.5 * math.sqrt(max(0, 1 - r * r))) for r in np.linspace(1, 0.02, 9)], 0, math.pi, 20); merge(Bd["brick"], t_, (0, yn1, 0))
put_cols("MarienkircheN", E, c, [(x, y) for x in (-7.2, 7.2) for y in np.arange(yn0 + 5, yn1 - 3, 4.2)], 0.8, 8.0, 0.0)
for sx in (-7.2, 7.2): cube(B["marble"], sx, (yn0 + yn1) / 2, 8.5, 1.0, yn1 - yn0 - 4, 1.0)
at0, at1 = -L / 2 + 8, yn0 - 4; cube(B["stone"], 0, (at0 + at1) / 2, 0.05, nw + 2, at1 - at0, 0.1)
put_cols("MarienkircheA", E, c, rect_pts(-nw / 2 + 2, at0, nw / 2 - 2, at1, 4.0), 0.7, 5.4, 0.1); ent_rect(B, -nw / 2 + 2, at0, nw / 2 - 2, at1, 5.5, 0.9)
roof(Bd, 0, nw + 1.2, yn0, yn1, wal - 0.2, 5.0); emit("Marienkirche", B, E, c); emit("Marienkirche_Dach", Bd, E, c); reg("Marienkirche", E, s, 120, nw, 16)

# ---------------------------------------------------------------- Säulenstraßen: Kuretenstraße (EP_11), Marmorstraße (EP_04)
def street(name, rid, hw, sides, depth, Hc, wallh):
    P = ROADS[rid]; path = resample(P, 4.0); path[:, 2] += 0.08; cp = resample(P, 3.4)
    c = C("Detail_" + name); E = holder(name, 0, 0, 0, 0, c); me_ = column(0.6, Hc); i = 0
    for k, p in enumerate(cp):
        q = cp[min(k + 1, len(cp) - 1), :2] - cp[max(k - 1, 0), :2]; q = q / (np.hypot(*q) + 1e-9); nl = np.array([-q[1], q[0]])
        for sg in sides:
            o = bpy.data.objects.new(f"{name}_s{i}", me_); i += 1; o.location = (p[0] + sg * nl[0] * (hw + 0.7), p[1] + sg * nl[1] * (hw + 0.7), p[2] + 0.08); o.parent = E; c.objects.link(o)
    for sg in sides:
        near, far = sg * (hw + 0.1), sg * (hw + depth + 0.1); lo, hi = sorted((sg * (hw + 0.1), sg * (hw + 1.3)))
        sweep(f"{name}_Gebaelk{sg}", path, [(lo, Hc), (hi, Hc), (hi, Hc + 1.0), (lo, Hc + 1.0)], "marble", E, c)
        lo, hi = sorted((far, far + sg * 0.5)); sweep(f"{name}_Wand{sg}", path, [(lo, -0.2), (hi, -0.2), (hi, wallh), (lo, wallh)], "stone", E, c)
        sweep(f"{name}_Dach{sg}", path, [(near, Hc + 0.6), (far, wallh - 0.2), (far, wallh - 0.05), (near, Hc + 0.75)], "terra", E, c)
        a, b = sorted((sg * hw, far)); sweep(f"{name}_Boden{sg}", path, [(a, -0.1), (b, -0.1), (b, 0.1), (a, 0.1)], "stone", E, c)
    return E
street("Kuretenstrasse", "ROAD_EMBOLOS_KURETEN", 5.25, (-1, 1), 4.0, 5.0, 7.0)
street("Marmorstrasse", "ROAD_MARBLE_STREET", 4.75, (-1,), 5.0, 5.0, 6.5)

tx = bpy.data.texts.new("views_d"); tx.write(json.dumps(VIEWS))
json.dump(VIEWS, open(os.path.join(OUT, "views_d.json"), "w"))
bpy.ops.wm.save_as_mainfile(filepath=DST)
try: bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "ephesos_stufe_d.glb"), export_format="GLB", export_cameras=False)
except Exception as ex: print("GLTF-Fehler:", ex)
print("Objekte:", len(bpy.data.objects), "Ansichten:", list(VIEWS))
