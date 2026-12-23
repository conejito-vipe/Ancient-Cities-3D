"""Plan of Pompeii: ground heights, insula blocks, rooms and houses.
Excavated blocks use the real wall lines from OpenStreetMap (daten/osm_pompeji.json, ODbL). Blocks without mapped walls get
typical atrium houses from a generator: an assumption, marked _RW in the object names."""
import csv, json, math, os, random
import numpy as np
from scipy.interpolate import RBFInterpolator, RegularGridInterpolator
from shapely import STRtree, prepare
from shapely.geometry import Point, Polygon, MultiPolygon, LineString, MultiLineString, box
from shapely.ops import unary_union, linemerge
from shapely import affinity
from kit import Frame, polys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten"); RE = os.path.join(D, "recherche")
rows = lambda p: list(csv.DictReader(open(os.path.join(RE, p), encoding="utf-8")))
OSM = json.load(open(os.path.join(D, "osm_pompeji.json"), encoding="utf-8"))
LAT0, LON0 = 40.75, 14.4861; _f = math.radians(LAT0)
KX = 111412.84 * math.cos(_f) - 93.5 * math.cos(3 * _f); KY = 111132.92 - 559.82 * math.cos(2 * _f) + 1.175 * math.cos(4 * _f)
ll = lambda r: ((float(r["lon"]) - LON0) * KX, (float(r["lat"]) - LAT0) * KY)
B = {r["id"]: r for r in rows("bauwerke.csv")}
def fr(i, az=None): r = B[i]; return Frame(float(r["x_m"]), float(r["y_m"]), float(az if az is not None else r["ausrichtung_azimut_grad"]))
def dims(i): r = B[i]; return float(r["laenge_plan_m"]), float(r["breite_plan_m"])

# ---------- ground
_l = open(os.path.join(D, "pompeji_dem_cop30.asc")).read().split("\n")
DEM = np.array([list(map(float, x.split())) for x in _l[6:] if x.strip()])
_dem = RegularGridInterpolator((np.linspace(-1500, 1500, DEM.shape[0]), np.linspace(-1500, 1500, DEM.shape[1])), DEM[::-1], bounds_error=False, fill_value=None)
RING = Polygon(OSM["ring"][0]["p"]).buffer(0)
_pts = []
for r in rows("ergaenzung/insulae.csv"):
    if r["bodenhoehe_median_m"] and r["insula"] not in ("VI.17", "VII.16", "VIII.2", "II.6"): _pts.append((*ll(r), float(r["bodenhoehe_median_m"])))
for r in rows("ergaenzung/brunnen_wassertuerme_masse.csv"):
    if r["strassenniveau_m"] and r["lat"]: _pts.append((*ll(r), float(r["strassenniveau_m"])))
for r in B.values():
    if r["bodenhoehe_antik_m"] and r["x_m"] and r["id"][0] in "FTBHM" and r["id"] not in ("B04", "T01", "T02", "M02") and r["id"][:2] != "MT": _pts.append((float(r["x_m"]), float(r["y_m"]), float(r["bodenhoehe_antik_m"])))
_P = np.array(_pts); _, _u = np.unique(np.round(_P[:, :2] / 3), axis=0, return_index=True); _P = _P[_u]
for _ in range(2):                                   # drop outliers of more than 2.2 m against the smoothed neighbours
    _rb = RBFInterpolator(_P[:, :2], _P[:, 2], smoothing=60, kernel="thin_plate_spline", neighbors=40)
    _ok = np.abs(_rb(_P[:, :2]) - _P[:, 2]) < 2.2; _P = _P[_ok]
_gx = np.arange(-460, 881, 7.5); _gy = np.arange(-275, 491, 7.5)
_G = _rb(np.array([(x, y) for y in _gy for x in _gx])).reshape(len(_gy), len(_gx))
_city = RegularGridInterpolator((_gy, _gx), _G, bounds_error=False, fill_value=None)
def dem(x, y): return _dem(np.c_[np.ravel(y), np.ravel(x)]).reshape(np.shape(x))
def city(x, y): return _city(np.c_[np.ravel(y), np.ravel(x)]).reshape(np.shape(x))
FLAT = []                                            # (polygon, z): levelled areas (arena, orchestra, terraces)
def ground(x, y):
    """ancient ground inside the wall, present-day Copernicus terrain outside, 14 m transition outside the wall"""
    x = np.asarray(x, float); y = np.asarray(y, float); sh = x.shape; X, Y = x.ravel(), y.ravel()
    import shapely
    d = shapely.distance(RING, shapely.points(X, Y)); k = np.clip(d / 14, 0, 1); k = k * k * (3 - 2 * k)
    z = np.where(k < 1, city(X, Y), 0) * (1 - k) + dem(X, Y) * k
    for p, h in FLAT:
        dd = shapely.distance(p, shapely.points(X, Y)); w = np.clip(1 - dd / 5, 0, 1); z = z * (1 - w) + h * w
    return z.reshape(sh)
g1 = lambda x, y: float(ground(np.array([x]), np.array([y]))[0])

# ---------- public areas built by hand (cut out of the blocks)
def pub(i, da=0, db=0): l, b = dims(i); return fr(i).rect(-l / 2 - da, l / 2 + da, -b / 2 - db, b / 2 + db)
HAND = {i: pub(i, .4, .4) for i in ("F01", "F02", "F03", "F04", "F09", "F10", "F11", "F12", "F18", "F19", "T02", "T06", "T07", "T08")}
HAND["A02"] = fr("A02").rect(-79, 63.5, -56.5, 51)
HAND["T03"] = fr("T03").rect(-37, 37, -33.5, 33.5)
HAND["T01"] = Polygon(fr("T01").ell(0, 0, 33, 33)).union(fr("T01").rect(0, 45, -23, 23))
HAND["A01"] = Polygon(fr("A01").ell(0, 0, 76, 60))
_tf = next(f for f in OSM["flaeche"] if f["name"].startswith("Foro Triangolare")); HAND["T04"] = Polygon(_tf["p"]).buffer(0)
HAND["F13"] = pub("F13", .2, .2)
HANDALL = unary_union(list(HAND.values()))
# public buildings on their mapped walls: name start in OSM -> (id, wall height, area from which a room is open)
MAPPED = {"Edificio di Eumachia": ("Eumachia", 9.0, 190), "Macellum": ("Macellum", 6.0, 300), "Santuario dei Lari": ("Larenheiligtum", 9.0, 170), "Tempio di Vespasiano": ("Vespasiantempel", 6.5, 60),
          "Terme Stabiane": ("Stabianer_Thermen", 6.2, 230), "Terme del Foro": ("Forumsthermen", 6.0, 160), "Terme Repubblicane": ("Republikanische_Thermen", 5.0, 150)}
flae = [dict(f, g=Polygon(f["p"]).buffer(0)) for f in OSM["flaeche"]]
flae = [f for f in flae if 4 < f["g"].area < 4600 and not f["name"].startswith(("Scavi", "Necropoli", "Foro", "Torre", "Villa", "Porta", "Arc", "Granai", "Cippus", "Terme centrali", "Tempi", "santuario", "Tomb", "Stalla (III", "Ingresso", "Steps", "Teatro", "Fountain", "Scav", "Basilica", "Mensa", "Castellum")) or f["name"].startswith("Tempio di Vesp")]
MZ = {v[0]: (next(f["g"] for f in flae if f["name"].startswith(k)), *v[1:]) for k, v in MAPPED.items()}
GARD = [Polygon(g["p"]).buffer(0) for g in OSM["garten"] if len(g["p"]) > 3]
GARDENS = unary_union([g for g in GARD if g.area > 12 and g.area < 3000])

# ---------- walls
W0 = [LineString(m["p"]) for m in OSM["mauer"]]
wt = STRtree(W0)
extra = []
for f in flae:                                       # outlines of houses and shops that have no wall line of their own
    ln = LineString(f["g"].exterior.coords); near = [W0[i] for i in wt.query(ln.buffer(1.4))]
    r = ln.difference(unary_union(near).buffer(1.3, cap_style="flat")) if near else ln
    done = [e for e in extra if e.distance(ln) < 1]
    if done: r = r.difference(unary_union(done).buffer(1.0, cap_style="flat"))
    for q in getattr(r, "geoms", [r]):
        if q.length > 2.5: extra.append(q)
WALLS = [w for w in W0 + extra if w.length > .3]
wt = STRtree(WALLS)

# ---------- blocks
def rect(r): x, y = ll(r); return Frame(x, y, float(r["ausrichtung_grad"])), float(r["laenge_m"]), float(r["breite_m"])
BLOCKS = []; AUSSEN = []                                          # dict(id, g, gen)
SKIP = {"VI.17", "VII.16", "VIII.2", "I.17", "I.19", "I.18", "III.3", "III.4", "III.5", "III.6", "III.7", "III.2", "V.6", "V.7", "IX.7", "II.6", "II.7", "VIII.7", "VII.7", "VI.1", "VII.2", "VII.12", "VIII.1", "V.2", "V.3", "IX.10", "IX.11",
        "III.1", "III.8", "III.9", "III.10", "III.11", "III.12", "IV.1", "IV.2", "IV.3", "IV.4", "IV.5", "VII.6", "VII.15", "VII.1", "VII.4", "VII.5", "VII.3", "P_III.14", "P_IV.5"}
INNER = RING.buffer(-7)
taken = HANDALL.buffer(0)
osmbuf = unary_union([w.buffer(4.2) for w in WALLS if INNER.contains(w.centroid)])
closed = unary_union([Polygon(p.exterior) for p in polys(osmbuf)]).buffer(-4.0, join_style="mitre")
INS = rows("ergaenzung/insulae.csv")
for r in sorted(INS, key=lambda r: r["status"] != "ausgegraben"):
    if r["insula"] in SKIP: continue
    F, l, b = rect(r); R = F.rect(-l / 2, l / 2, -b / 2, b / 2); gen = r["status"] != "ausgegraben"
    if gen or r["insula"] == "VI.16": g = R.buffer(-.4).difference(taken.buffer(3.4, join_style="mitre")).intersection(RING.buffer(-13))
    else: g = R.intersection(closed).union(R.buffer(-1.6, join_style="mitre")).difference(taken.buffer(.3, join_style="mitre")).intersection(RING.buffer(-3))
    g = g.buffer(-1.2, join_style="mitre").buffer(1.2, join_style="mitre")
    for p in polys(g):
        if p.area > 90: BLOCKS.append(dict(id=r["insula"], g=Polygon(p.exterior), gen=gen, az=float(r["ausrichtung_grad"]))); taken = taken.union(p)
STREETAX = [LineString(p) for p in ()]
def axis(p):
    m = p.minimum_rotated_rectangle.exterior.coords; e = max(zip(m, m[1:]), key=lambda s: math.dist(*s)); return math.degrees(math.atan2(e[1][0] - e[0][0], e[1][1] - e[0][1])) % 180
closed2 = unary_union([Polygon(p.exterior) for p in polys(unary_union([osmbuf] + [f["g"].buffer(4.2) for f in flae]))]).buffer(-4.0, join_style="mitre")
WEGE = [LineString(w["p"]) for w in OSM["weg"]]        # today's paths follow the ancient streets
WEGE = [w for w in WEGE if w.length > 12 and sum(w.intersects(WALLS[i]) for i in wt.query(w)) <= 1 + w.length / 40 and not any(f['g'].area > 300 and w.intersection(f['g']).length > .6 * w.length for f in flae)]
rest = closed2.difference(taken.buffer(1.7, join_style="mitre")).difference(unary_union([w.buffer(1.75) for w in WEGE])).intersection(RING.buffer(2))
rest = rest.buffer(-1.3, join_style="mitre").buffer(1.3, join_style="mitre")
for n, p in enumerate(sorted(polys(rest), key=lambda p: -p.area)):
    if p.area > 70: BLOCKS.append(dict(id=f"R{n}", g=Polygon(p.exterior), gen=False, az=axis(p))); taken = taken.union(p)
for i, F_, l, b in [(i, fr(i, B[i]["ausrichtung_azimut_grad"] or 146), 70 if i != "V03" else 82, 66 if i != "V03" else 44) for i in ("V01", "V02", "V03")]:
    z = F_.rect(-l / 2, l / 2, -b / 2, b / 2); ww = [w.buffer(2.6) for w in WALLS if z.contains(w.centroid)]
    pg = [Polygon(f["p"]).buffer(0) for f in OSM["flaeche"] if i == "V01" and f["name"] == "Villa dei Misteri"]
    if pg: BLOCKS.append(dict(id=i, g=Polygon(max(polys(pg[0]), key=lambda p: p.area).exterior), gen=True, az=F_.az)); AUSSEN.append(BLOCKS[-1]["g"])   # outline mapped, rooms generated
    elif ww: BLOCKS.append(dict(id=i, g=max((Polygon(p.exterior) for p in polys(unary_union(ww).buffer(-2.4, join_style="mitre"))), key=lambda p: p.area), gen=False, az=F_.az)); AUSSEN.append(BLOCKS[-1]["g"])
if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, sys
    f = plt.figure(figsize=(17.7, 10)); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(-440, 870); a.set_ylim(-260, 480)
    for b in BLOCKS: a.fill(*b["g"].exterior.xy, c="#f3c98b" if b["gen"] else "#b8d8f0" if b["id"][0] != "R" else "#c8f0b8"); c = b["g"].centroid; a.text(c.x, c.y, b["id"], fontsize=7)
    for p in polys(HANDALL): a.fill(*p.exterior.xy, c="#f0b0b0")
    for w in WALLS: a.plot(*w.xy, c="k", lw=.4)
    for w in WEGE: a.plot(*w.xy, c="orange", lw=.6)
    a.plot(*RING.exterior.xy, c="r", lw=.8); C = a.contour(_gx, _gy, _G, 30, linewidths=.4); a.clabel(C, fontsize=6)
    f.savefig(sys.argv[1], dpi=110); print(len(BLOCKS), len(_P), len(extra))
