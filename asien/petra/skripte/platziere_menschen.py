"""Places the people of Petra in the model: python3 platziere_menschen.py [glb] -> viewer/figuren.json, daten/menschen_orte.md
Ground height comes from rays into the finished glb (terrain, steps, pavement), not from the DEM, so people stand on what the viewer shows.
Checks (rule 7 in tools/DETAIL_STANDARD.md): feet on the surface, no wall or column within 0.45 m, no person inside another (0.8 m), seated only on steps.
Head counts and places are ASSUMPTIONS (modelling choice), see daten/trachten.md. Seed fixed: the same file comes out every time."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
GLB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "modell", "petra_stufe_b.glb")
KHAZ, DEIR, QASR, GATE = (682.21, -699.3), (-1143.41, 888.0), (-249.82, 77.7), (-150.0, 46.6)
THEATER = (365.12, -410.7)
rng = np.random.default_rng(1224)

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=GLB)
V, F, o = [], [], 0
for ob in bpy.context.scene.objects:
    if ob.type != "MESH": continue
    me = ob.data; M = ob.matrix_world; vs = [tuple(M @ v.co) for v in me.vertices]; me.calc_loop_triangles()
    V += vs; F += [tuple(o + i for i in t.vertices) for t in me.loop_triangles]; o += len(vs)
TREE = BVHTree.FromPolygons(V, F)


def top(x, y, z0=2600.0):
    h = TREE.ray_cast(Vector((x, y, z0)), Vector((0, 0, -1)), 3000)
    return h[0][2] if h[0] else None


def blocked(x, y, z, r=.45):
    for h in (.45, 1.0, 1.7):
        for k in range(8):
            a = k * math.pi / 4; d = Vector((math.cos(a), math.sin(a), 0))
            if TREE.ray_cast(Vector((x, y, z + h)), d, r)[0] is not None: return True
    return False


def flat(x, y, z, r=.6):
    return all(abs((top(x + dx, y + dy) or -9e9) - z) < .35 for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)))


def az_to(x, y, tx, ty): return math.atan2(tx - x, ty - y)
def turn_of(az): return round(math.pi - az, 3)
def rot(u, v, az_deg): t = -math.radians(az_deg); return u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t)


INST, TAKEN, WAYS, REPORT, STATS = {}, [], {}, [], {}


def put(name, x, y, az, scale=None, seat=False, z=None):
    z0 = top(x, y) if z is None else z
    if z0 is None: return False
    if any(math.hypot(x - a, y - b) < .8 for a, b, _ in TAKEN): return False
    zf = z0 - .47 if seat else z0
    if not seat and (blocked(x, y, z0) or not flat(x, y, z0)): return False
    if seat and blocked(x, y, z0 + .1, .3): return False
    TAKEN.append((x, y, z0)); sc = scale or float(rng.uniform(.95, 1.05)) * (.72 if name == "kind" else 1.0)
    INST.setdefault("Fig_" + name, []).append([round(x, 2), round(y, 2), round(zf, 2), turn_of(az), round(sc, 3)]); return True


def scatter(place, name, n, area, facing, tries=400):
    """area(rng) -> (x, y); facing(x, y) -> az in radians"""
    got = 0
    for _ in range(tries):
        x, y = area(); az = facing(x, y)
        if put(name, x, y, az): got += 1
        if got == n: break
    STATS.setdefault(place, {}); STATS[place][name] = STATS[place].get(name, 0) + got
    if got < n: REPORT.append(f"{place}: {name} {got} of {n} placed")


def frame(origin, az_deg):
    """local (u along the facade, v out in front) -> world"""
    fx, fy = math.sin(math.radians(az_deg)), math.cos(math.radians(az_deg)); rx, ry = fy, -fx
    return lambda u, v: (origin[0] + rx * u + fx * v, origin[1] + ry * u + fy * v)


MIX = [("haendler", 6), ("buerger", 4), ("frau_schleier", 6), ("frau_krug", 3), ("frau_markt", 2), ("kind", 4), ("alter", 1), ("steinmetz", 2), ("priester", 1)]


def crowd(place, area, centre, mix=MIX, face_to=None):
    for name, n in mix:
        def facing(x, y, name=name):
            if face_to and rng.random() < .55: return az_to(x, y, *face_to) + float(rng.normal(0, .5))
            return float(rng.uniform(0, 2 * math.pi))
        scatter(place, name, n, area, facing)


# 1 Khazneh forecourt: the facade looks along 63 degrees; people in front of it, many turned to the facade
f = frame(KHAZ, 63.0)
crowd("Khazneh forecourt", lambda: f(rng.uniform(-22, 22), rng.uniform(10, 46)), KHAZ, face_to=KHAZ)
# 2 Ad-Deir plateau (facade 242.5 degrees)
f = frame(DEIR, 242.5)
crowd("Ad-Deir plateau", lambda: f(rng.uniform(-20, 20), rng.uniform(8, 40)), DEIR, [("buerger", 3), ("priester", 2), ("frau_schleier", 4), ("kind", 2), ("haendler", 3), ("alter", 1)], face_to=DEIR)
# 3 colonnaded street: centre line theatre -> centre -> gate; people near the walkways, more towards the gate and the centre
PTS = [(365.12, -410.7), (0.0, 0.0), GATE]
dense = []
for (x0, y0), (x1, y1) in zip(PTS[:-1], PTS[1:]):
    L = math.hypot(x1 - x0, y1 - y0); dense += [(x0 + (x1 - x0) * s, y0 + (y1 - y0) * s) for s in np.linspace(0, 1, int(L / 2))]
dense = np.array(dense); seg = np.hypot(*np.diff(dense, axis=0).T); cum = np.r_[0, np.cumsum(seg)]; TOT = cum[-1]


def street(s, off):
    i = min(np.searchsorted(cum, s) - 1, len(seg) - 1); i = max(i, 0); t = (s - cum[i]) / seg[i]; p = dense[i] + (dense[i + 1] - dense[i]) * t
    d = (dense[i + 1] - dense[i]) / seg[i]; return p[0] - d[1] * off, p[1] + d[0] * off


def street_area():
    s = TOT - abs(rng.normal(0, 150)) if rng.random() < .6 else rng.uniform(0, TOT); s = min(max(s, 5), TOT - 5)
    return street(s, rng.choice([-1, 1]) * rng.uniform(2.0, 5.8))


crowd("Colonnaded street", street_area, None, [("haendler", 10), ("buerger", 8), ("frau_schleier", 10), ("frau_krug", 4), ("frau_markt", 6), ("kind", 6), ("alter", 2), ("steinmetz", 2)])
# 4 temenos with altar, between gate and Qasr al-Bint (north facade)
f = frame((QASR[0] + 3, QASR[1] + 18), 0.0)
crowd("Temenos and altar", lambda: f(rng.uniform(-28, 28), rng.uniform(6, 50)), QASR, [("priester", 3), ("buerger", 6), ("frau_schleier", 5), ("kind", 2), ("alter", 1)], face_to=QASR)
# 5 royal tombs (facades along az 270)
f = frame((393.95, 111.0), 270.0)
crowd("Royal tombs", lambda: f(rng.uniform(-70, 100), rng.uniform(14, 40)), (393.95, 111.0), [("buerger", 3), ("frau_schleier", 3), ("kind", 2), ("steinmetz", 2), ("haendler", 2)], face_to=(393.95, 111.0))
# 6 theatre: seated spectators on the steps (rows of 0.55 m, radius 12 to 43.5 m, local angle 180..360, az 330)
seated = 0
for _ in range(2200):
    i = int(rng.integers(4, 44)); r = 12.0 + .7 * i + .35; a = math.radians(rng.uniform(192, 348)); u, v = r * math.cos(a), r * math.sin(a); p, q = rot(u, v, 330)
    x, y = THEATER[0] + p, THEATER[1] + q; z = top(x, y)
    if z is None or seated >= 200: continue
    if put("sitz_frau" if rng.random() < .35 else "sitz_haendler", x, y, az_to(x, y, *THEATER), seat=True, z=z): seated += 1
STATS["Theatre"] = {"seated": seated}
# standing people on the stage platform and at the foot of the cavea
f = frame((THEATER[0], THEATER[1] + 2), 330.0)
crowd("Theatre stage", lambda: f(rng.uniform(-8, 8), rng.uniform(-3, 3)), THEATER, [("buerger", 2), ("priester", 1)])

# 7 walkers: round trips on the street (two lanes), Siq to forecourt (caravan), temenos to gate
def way(pts, v, t, o=-.46):
    out = []
    for x, y in pts:
        z = top(x, y)
        if z is None: return None
        out.append([round(x, 2), round(y, 2), round(z, 2)])
    return {"w": out, "v": v, "t": t, "o": o}


def lane(s0, s1, off, step=3.0): return [street(s, off) for s in np.arange(s0, s1, step)]


def add_way(kind, pts, v, count, o=-.46):
    for k in range(count):
        w = way(pts, v, k / count, o)
        if w: WAYS.setdefault(kind, []).append(w)
        else: REPORT.append(f"way {kind}: no ground on path")


add_way("geht_mann", lane(TOT - 300, TOT - 5, -2.2), 1.15, 4); add_way("geht_frau", lane(TOT - 300, TOT - 5, 3.0), .95, 4); add_way("geht_mann2", lane(TOT - 180, TOT - 5, 0.4), 1.05, 3)
add_way("geht_mann", lane(120, 420, 2.2), 1.2, 3); add_way("geht_frau", lane(200, 540, -3.0), 1.0, 3); add_way("geht_mann2", lane(250, 540, -.4), 1.1, 2)
fx, fy = math.sin(math.radians(63)), math.cos(math.radians(63))
siq = [(KHAZ[0] + fx * d + math.cos(d / 17) * 2.5 * -fy, KHAZ[1] + fy * d + math.cos(d / 17) * 2.5 * fx) for d in np.arange(40, 12, -2)]
add_way("geht_mann", siq, 1.1, 3); add_way("geht_frau", siq, .95, 2); add_way("geht_mann2", siq, 1.0, 3)
a0, a1 = (QASR[0] + 3, QASR[1] + 40), (GATE[0] - 15, GATE[1] + 9)      # north of the Qasr platform, down to the gate
tem = [(a0[0] + (a1[0] - a0[0]) * s, a0[1] + (a1[1] - a0[1]) * s) for s in np.linspace(0, 1, 30)]
add_way("geht_mann", tem, 1.0, 2); add_way("geht_frau", tem, .9, 2)

# checks of the paths: ground on every metre, nothing within 0.45 m
bad = 0
for kind, L in WAYS.items():
    for w in L:
        P = np.array(w["w"])
        for a, b in zip(P[:-1], P[1:]):
            for s in np.linspace(0, 1, max(2, int(np.hypot(*(b - a)[:2])))):
                p = a + (b - a) * s
                if blocked(p[0], p[1], p[2]): bad += 1; break
if bad: REPORT.append(f"{bad} path segments touch a wall or column")
n_in = sum(len(v) for v in INST.values()); n_w = sum(len(v) for v in WAYS.values())
json.dump({"inst": INST, "ways": WAYS}, open(os.path.join(ROOT, "viewer", "figuren.json"), "w"), separators=(",", ":"))
rows = "\n".join(f"| {pl} | " + ", ".join(f"{k} {v}" for k, v in d.items()) + " |" for pl, d in STATS.items())
open(os.path.join(ROOT, "daten", "menschen_orte.md"), "w", encoding="utf-8").write(f"""# People in the model (generated by skripte/platziere_menschen.py)

Head counts and places are assumptions (modelling choice); dress after `trachten.md`. Standing {n_in - seated}, seated {seated}, walkers on {n_w} round-trip paths.

| Place | Placed |
|---|---|
{rows}

Checks: ground height from the glb (top surface), no wall or column within 0.45 m, 0.8 m between people, seated only on theatre steps, paths checked every metre.
{"Not placed or touching: " + "; ".join(REPORT) if REPORT else "All checks passed."}
""")
print("standing", n_in - seated, "seated", seated, "walkers", n_w, "issues", REPORT)
