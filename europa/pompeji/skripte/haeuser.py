"""Houses: rooms from wall lines, doors, atria, gardens with porticoes, roofs, painted walls, shops."""
import math, random, hashlib
import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import Point, Polygon, LineString, box
import grundriss as G
from kit import Frame, polys, L, unary_union
T = .21                                              # half wall thickness (assumption: walls 0.42 m)
SL = math.tan(math.radians(17))                      # roof pitch 15-20 deg (Q47)
FACADE = ["#e6dcc6", "#ddd0b5", "#efe7d6", "#d9c7a4", "#e2d3b8", "#d8b98c"]
SOCKEL = ["#8d2f22", "#8d2f22", "#7b2b20", "#a8702a", "#4b4643", "#b3a58c"]
ROOM = [("#5a1c17", "#9e3223", "#e8dfcb"), ("#3a2f2b", "#c08a2c", "#ece4d2"), ("#7d2a1e", "#e6dcc4", "#efe8da"), ("#2c2826", "#2f2a29", "#b7472f"), ("#a03a26", "#d3a646", "#efe6d0"),
        ("#e4dac4", "#e4dac4", "#efe8da"), ("#cfc4ae", "#dcd2bd", "#e9e1d0"), ("#4a5a58", "#93a79a", "#ebe4d3")]
FLOORC = ["#b5806a", "#a97764", "#c9c0ae", "#c2b8a5", "#b0917a"]
def rnd(*a): return random.Random(int(hashlib.md5(repr(a).encode()).hexdigest()[:12], 16))
def mbr(p):
    """Frame (a = long side), length, width, fill"""
    m = p.minimum_rotated_rectangle
    if m.geom_type != "Polygon": return None
    c = list(m.exterior.coords); e = [math.dist(c[i], c[i + 1]) for i in range(2)]; i = 0 if e[0] >= e[1] else 1
    az = math.degrees(math.atan2(c[i + 1][0] - c[i][0], c[i + 1][1] - c[i][1])); o = m.centroid
    return Frame(o.x, o.y, az), max(e), min(e), p.area / max(m.area, 1e-6)

# ---------- generator for blocks and parcels without mapped walls (assumption)
def gen_house(F, a0, a1, b0, depth, sgn, R):
    """one plot: width along a, street at b0, going inward by sgn; returns wall lines"""
    out = []; w = a1 - a0; P = lambda a, d: F.xy(a, b0 + sgn * d)
    def ln(p, q, gaps=()):
        """wall p->q in plot coordinates with door gaps (position, width) measured along it"""
        l = math.dist(p, q); s = 0; u = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
        for m, g in sorted(gaps):
            if m - g / 2 > s: out.append(LineString([P(p[0] + u[0] * s, p[1] + u[1] * s), P(p[0] + u[0] * (m - g / 2), p[1] + u[1] * (m - g / 2))]))
            s = m + g / 2
        if l > s: out.append(LineString([P(p[0] + u[0] * s, p[1] + u[1] * s), P(*q)]))
    ln((a0, 0), (a0, depth))
    if w < 8 or depth < 15:                          # shop with back rooms
        ln((a0, 0), (a1, 0), [(w / 2, min(3.2, w - 1.6))]); d1 = min(5.5, depth * .5); ln((a0, d1), (a1, d1), [(w * .7, 1.1)])
        if depth > 9: ln((a0, depth - 3.4), (a1, depth - 3.4), [(w * .4, 1.1)])
        if depth > 9 and w > 7: ln((a0 + w * .55, 0), (a0 + w * .55, d1), [(d1 * .6, 1.1)])
        return out
    s1 = 5.0 + R.random(); fw = 2.0; c = a0 + w * R.uniform(.42, .58)
    shop = R.random() < .65
    ln((a0, 0), (a1, 0), ([((c - fw / 2 - a0) / 2, min(3., (c - fw / 2 - a0) - 1.2))] if shop else []) + [(c - a0, 1.3)] + ([((c + fw / 2 + a1) / 2 - a0, min(3., (a1 - c - fw / 2) - 1.2))] if shop else []))
    ln((c - fw / 2, 0), (c - fw / 2, s1)); ln((c + fw / 2, 0), (c + fw / 2, s1))
    both = w > 12.5; cw = 3.1 if both else max(2.6, w * .27); la, ra = (a0 + cw, a1 - cw) if both else (a0 + cw, a1)
    ad = min(11., max(7.5, depth * .32)); s2 = s1 + ad
    ln((a0, s1), (a1, s1), [((a0 + c - fw / 2) / 2 - a0, 1.)] * (not shop) + [(c - a0, 1.35)] + [((c + fw / 2 + a1) / 2 - a0, 1.)] * (not shop))
    n = 2 if ad < 9 else 3
    for x, y in ([(la, a0), (ra, a1)] if both else [(la, a0)]):
        ln((x, s1), (x, s2), [(ad * (i + .5) / n, 1.) for i in range(n)])
        for i in range(1, n): ln((x, s1 + ad * i / n), (y, s1 + ad * i / n))
    td = min(4.6, max(3.2, (depth - s2) * .45)); s3 = s2 + td; m = (la + ra) / 2; tw = min(4.2, (ra - la) * .62)
    ln((a0, s2), (a1, s2), [(m - a0, min(2.4, tw - .9))]); ln((m - tw / 2, s2), (m - tw / 2, s3), []); ln((m + tw / 2, s2), (m + tw / 2, s3), [])
    if depth - s3 > 4:
        ln((a0, s3), (a1, s3), [((m - tw / 2 + a0) / 2 - a0, 1.1), (m - a0, 2.2), ((m + tw / 2 + a1) / 2 - a0, 1.1)])
        if depth - s3 > 13:
            s4 = depth - 4.2; ln((a0, s4), (a1, s4), [(w * .2, 1.1), (w * .5, 2.2), (w * .8, 1.1)]); ln((a0 + w * .36, s4), (a0 + w * .36, depth)); ln((a0 + w * .66, s4), (a0 + w * .66, depth))
    else: ln((a0, s3), (a1, s3), [(w * .3, 1.), (w * .7, 1.)])
    return out
def gen_fill(g, R, both=True):
    """fills polygon g with plots along its long axis"""
    m = mbr(g)
    if not m: return []
    F, l, b, _ = m; out = [LineString(g.exterior.coords)] if False else []; rowsn = [(-b / 2, 1), (b / 2, -1)] if b > 27 and both else [(-b / 2, 1)]
    dep = b / len(rowsn)
    if len(rowsn) == 2: out.append(LineString([F.xy(-l / 2, 0), F.xy(l / 2, 0)]))
    for b0, sg in rowsn:
        a = -l / 2
        while a < l / 2 - .5:
            w = R.choice([6.5, 9.5, 11, 12.5, 13.5, 15, 16.5]) if dep > 15 else R.choice([4.5, 5.5, 6.5, 7.5]); e = a + w
            if l / 2 - e < 5: e = l / 2
            if e - a > 20: e = (a + e) / 2
            out += gen_house(F, a, e, b0, dep, sg, R); a = e
        out.append(LineString([F.xy(l / 2, 0 if len(rowsn) == 2 else -b / 2), F.xy(l / 2, b0 if len(rowsn) == 2 else b / 2)]))
    if len(rowsn) == 1: out.append(LineString([F.xy(-l / 2, b / 2), F.xy(l / 2, b / 2)]))
    gi = g.buffer(-.1, join_style="mitre"); return [q for w in out for q in getattr(w.intersection(gi), "geoms", [w.intersection(gi)]) if q.geom_type == "LineString" and q.length > .3]

def rooms_of(g, W):
    """free space of block g between the walls W -> rooms (door gaps up to 1.4 m close), door pieces"""
    free = g.buffer(-.02, join_style="mitre").difference(W); rm = []
    def grow(c, free_, r): return c.buffer(r + .03, join_style="mitre", mitre_limit=2.5).intersection(free_)
    for p in polys(free):
        for c in polys(p.buffer(-.7, join_style="mitre")):
            if c.area < .25: continue
            q = max(polys(grow(c, p, .7)), key=lambda s: s.area)
            sub = [s for s in polys(q.buffer(-1.25, join_style="mitre")) if s.area > 1.5]
            if q.area > 45 and len(sub) > 1: rm += [max(polys(grow(s, q, 1.25)), key=lambda t: t.area) for s in sub]
            else: rm.append(q)
    done = None; res = []
    for q in sorted(rm, key=lambda p: -p.area):
        q = q.buffer(0, join_style="mitre") if done is None else q.difference(done).buffer(-.02, join_style="mitre").buffer(.02, join_style="mitre")
        for s in polys(q):
            if s.area > 1.2: s = s.simplify(.06); res.append(s if s.geom_type == "Polygon" else s.convex_hull)
        done = unary_union(res) if len(res) % 1 == 0 else done
    left = [p for p in polys(free.difference(done.buffer(.01, join_style="mitre") if done else Point(0, 0).buffer(.01, join_style="mitre"))) if p.area > .03]
    for p in list(left):
        if p.area > 2.5 and p.buffer(-.35, join_style="mitre").area > .8: res.append(p.simplify(.05)); left.remove(p)
    return res, left

# known houses: courts and atria on their real position (OSM outlines, dimensions from daten/recherche); (kind, a0, a1, b0, b1, build walls)
# walls = True: no inner walls are mapped, rooms around the court are filled in (assumption)
SPEC = {"H01": [("atrium0", 24.4, 40.5, 2.2, 12.0, 0), ("garten", -.9, 18.4, -7.9, 16.2, 0), ("garten", -42.8, -6.7, -13.6, 16.2, 0)],
        "H03": [("garten", -10, 12.2, -8.4, 7, 1), ("atrium", 14.6, 25, -.5, 10.5, 1)], "H05": [("atrium", -7, 5, -19, -2.5, 1), ("garten", -4, 13, 2, 18, 1)], "H09": [("atrium", -8.5, 2, 4.5, 15.5, 1), ("garten", -11, 3, -8, 0, 1)]}
def spec_of(g): return [(G.fr(k), q) for k, v in SPEC.items() for q in v if g.contains(Point(G.B[k]["x_m"] and float(G.B[k]["x_m"]), float(G.B[k]["y_m"])))]
def spec_lines(F, a0, a1, b0, b1, g, W):
    """walls with doors around a court and partitions from there to the next wall"""
    out = []; o = unary_union([p["g"] for p in G.flae if p["g"].area > 250 and p["g"].contains(Point(F.xy((a0 + a1) / 2, (b0 + b1) / 2)))] or [g]).intersection(g)
    for p, q, n in (((a0, b0), (a1, b0), (0, -1)), ((a0, b1), (a1, b1), (0, 1)), ((a0, b0), (a0, b1), (-1, 0)), ((a1, b0), (a1, b1), (1, 0))):
        l = math.dist(p, q); u = ((q[0] - p[0]) / l, (q[1] - p[1]) / l); k = max(1, round(l / 4.8)); at = lambda s, d=0: F.xy(p[0] + u[0] * s + n[0] * d, p[1] + u[1] * s + n[1] * d)
        for i in range(k):
            s0, s1 = l * i / k, l * (i + 1) / k; m = (s0 + s1) / 2; out += [LineString([at(s0), at(m - .6)]), LineString([at(m + .6), at(s1)])]
        for i in range(k + 1):
            r = LineString([at(l * i / k, .3), at(l * i / k, 13)]).difference(W.union(G.HANDALL)).intersection(o); r = min(polys_l(r), key=lambda e: e.distance(Point(at(l * i / k))), default=None)
            if r is not None and r.length > .8 and r.distance(Point(at(l * i / k))) < 1: out.append(LineString([at(l * i / k), r.coords[-1]]))
    return [e for w in out for e in polys_l(w.intersection(o)) if e.length > .2]

class Block:
    def __init__(s, b):
        s.id, s.g, s.gen = b["id"], b["g"], b["gen"]; R = rnd("block", s.id); g = s.g
        zone = next(((k, z) for k, z in G.MZ.items() if z[0].intersection(g).area > .5 * z[0].area), None); s.zones = [(k, *z) for k, z in G.MZ.items() if z[0].intersection(g).area > .3 * z[0].area]
        zz = unary_union([z[1] for z in s.zones]) if s.zones else None
        lines = [] if s.gen else [q for i in G.wt.query(g.buffer(.5, join_style="mitre")) for q in polys_l(G.WALLS[i].intersection(g.buffer(.4, join_style="mitre")))]
        if s.gen:                                    # keep mapped walls at the edge of unexcavated blocks
            lines = gen_fill(g, R)
        wu = unary_union([w.buffer(1.7, cap_style="flat") for w in lines]) if lines else Point(0, 0).buffer(.01, join_style="mitre")
        if not s.gen and lines:                      # cut off strips outside the outer walls (sidewalk, not house)
            W1 = unary_union([w.buffer(T, cap_style="square", join_style="mitre") for w in lines]).intersection(g); cut = []
            for p in rooms_of(g, W1)[0]:
                m = mbr(p); ct = p.buffer(.06, join_style="mitre").intersection(g.exterior).length
                if m and (p.area / max(m[1], 1) < 2.3 and m[1] > 5 and ct > .55 * m[1]): cut.append(p.buffer(.05, join_style="mitre"))
            if cut:
                q = max(polys(g.difference(unary_union(cut)).buffer(-.3, join_style="mitre").buffer(.3, join_style="mitre")), key=lambda q: q.area); g = s.g = Polygon(q.exterior)
        gb = g.buffer(-T, join_style="mitre"); gb = max(polys(gb), key=lambda q: q.area); ring = LineString(gb.exterior.coords); s.filler = []
        for q in polys_l(ring.difference(wu)):
            if q.length < 2.4: continue
            s.filler.append(q); l = q.length; n = max(1, int(l // 11)); cut = [q.interpolate((i + .5) * l / n).buffer(.65, join_style="mitre") for i in range(n)] if l > 5 else []
            lines += polys_l(q.difference(unary_union(cut))) if cut else [q]
        W = unary_union([w.buffer(T, cap_style="square", join_style="mitre") for w in lines]).intersection(g)
        s.spec = spec_of(g); sl = [q for F_, v in s.spec if v[5] for q in spec_lines(F_, *v[1:5], g, W)]
        if sl: W = W.union(unary_union([w.buffer(T, cap_style="square", join_style="mitre") for w in sl])).intersection(g)
        rm, dr = rooms_of(g, W)
        # large empty areas without walls: generated houses, unless they are known gardens or public
        fil = unary_union(s.filler).buffer(.6, join_style="mitre") if s.filler else None; s.fill_geo = []; add = []
        if not s.gen:
            for p in rm:
                if p.area < 210 or p.intersection(G.GARDENS).area > .15 * p.area or zz is not None and p.intersection(zz).area > .3 * p.area: continue
                street = p.buffer(.8, join_style="mitre").intersection(g.exterior).length; fl = p.exterior.intersection(fil).length if fil is not None else 0
                if s.id in ("II.5", "I.22", "VI.12") or (s.id[:2] == "I." and int(s.id[2:]) > 10 or s.id[:3] == "II.") and R.random() < .55 and fl < 60: continue
                if street > 9 or fl > 9 or p.area > 900:
                    q = p.buffer(-.3, join_style="mitre"); add += gen_fill(q if q.geom_type == "Polygon" else p, R, both=mbr(p)[2] > 34); s.fill_geo.append(p)
        if add:
            W = W.union(unary_union([w.buffer(T, cap_style="square", join_style="mitre") for w in add])).intersection(g); rm, dr = rooms_of(g, W)
        s.force = {}
        for F_, v in s.spec:
            R_ = F_.rect(*v[1:5]).buffer(-T if v[5] else 0, join_style="mitre").difference(W); R_ = max(polys(R_), key=lambda q: q.area); new = []
            for p in rm:
                if p.intersects(R_): new += [q for q in polys(p.difference(R_.buffer(.01)).buffer(-.05, join_style="mitre").buffer(.05, join_style="mitre")) if q.area > 1]
                else: new.append(p)
            rm = new + [R_]; s.force[R_.wkb] = v[0]
        s.W, s.rooms, s.doors = W, rm, dr; n = len(rm); s.tree = STRtree(rm) if n else None
        # door graph -> houses
        par = list(range(n)); siz = [p.area for p in rm]
        def find(i):
            while par[i] != i: i = par[i]
            return i
        s.zone = [next((z for z in s.zones if z[1].contains(p.representative_point())), None) for p in rm]
        s.open_street = [False] * n; s.dinfo = []
        for d in dr:
            db = d.buffer(.12, join_style="mitre"); t = [int(i) for i in s.tree.query(db) if rm[i].intersects(db)] if n else []; ex = db.intersection(g.exterior).length > .5
            s.dinfo.append((t, ex))
            if ex:
                for i in t: s.open_street[i] = True
            for i in t[1:]:
                a, c = find(t[0]), find(i)
                if a != c and siz[a] + siz[c] < 1400 and (s.zone[a] is None) == (s.zone[c] is None): par[c] = a; siz[a] += siz[c]
        for i, p in enumerate(rm):                   # wide shop fronts
            q = p.buffer(.05, join_style="mitre").intersection(g.exterior)
            if q.length > 1.2: s.open_street[i] = True
        s.house = [("Z", s.zone[i][0]) if s.zone[i] else find(i) for i in range(n)]
        # room types
        s.type = []; s.info = [mbr(p) for p in rm]
        for i, p in enumerate(rm):
            m = s.info[i]; z = s.zone[i]
            if m is None: s.type.append("raum"); continue
            if p.wkb in s.force: s.type.append(s.force[p.wkb].rstrip('0')); continue
            F, l, w, fi = m; inner = p.distance(g.exterior) > 1.5; gd = p.intersection(G.GARDENS).area > .45 * p.area
            if z: s.type.append("hof" if p.area > z[3] and w > 7 else "raum"); continue
            if gd and p.area > 20: ty = "garten"
            elif s.gen and p.area > 30 and w > 4 and p.distance(g.exterior) > 12.5: ty = "garten"
            elif 26 < p.area <= 205 and 4.6 < w < 12.6 and l < 18.5 and fi > .72 and (inner or p.area > 70 and not s.gen): ty = "atrium"
            elif p.area > 165 and w > 7.5: ty = "garten"
            elif 18 < p.area < 60 and not inner and w > 4 and s.gen and not s.open_street[i] and R.random() < .8: ty = "garten"
            elif s.gen and p.area > 60 and not inner: ty = "garten"
            else: ty = "raum"
            s.type.append(ty)
        for h in set(s.house):                       # at most two atria per house, the others get normal roofs
            a = sorted((i for i in range(n) if s.house[i] == h and s.type[i] == "atrium"), key=lambda i: -rm[i].area)
            for i in a[2:]:
                if rm[i].wkb not in s.force: s.type[i] = "raum"
        s.H = {}
        for h in set(s.house):
            ii = [i for i in range(n) if s.house[i] == h]; r = rnd(s.id, str(h)); ar = sum(rm[i].area for i in ii)
            if isinstance(h, tuple): H = next(z for z in s.zones if z[0] == h[1])[2]
            elif ar > 700: H = 5.6
            else: H = r.choice([4.0, 4.3, 4.6, 5.0, 6.7, 7.1]) if ar < 160 else r.choice([4.4, 4.8, 5.2, 5.5, 6.8])
            c = unary_union([rm[i] for i in ii]).centroid; gz = np.median(G.ground(np.array([rm[i].centroid.x for i in ii]), np.array([rm[i].centroid.y for i in ii])))
            hi = max(G.g1(rm[i].centroid.x, rm[i].centroid.y) for i in ii)
            s.H[h] = dict(H=H, z=max(gz + .25 + H, hi + 3.6), r=r, area=ar, fas=r.randrange(6), soc=r.randrange(6))
def polys_l(g):
    if g.is_empty: return []
    if g.geom_type == "LineString": return [g]
    return [q for p in getattr(g, "geoms", []) for q in polys_l(p)]
FL = .25                                             # floor above street level
fz = lambda x, y: G.ground(x, y) + FL

def build(K, bl, detail=True):
    """adds block bl to kit K"""
    s = bl; g = s.g; rm = s.rooms; n = len(rm); tag = "_RW" if s.gen else ""
    if not n: K.flat("Boden_Block", "erde", g, fz, "#a08a68"); return
    N = lambda t: f"Haus_{t}{tag}"
    # ---- wall polygons per house
    cells = {}
    for i, p in enumerate(rm): cells.setdefault(s.house[i], []).append(p.buffer(T + .04, join_style="mitre"))
    done = None; HW = []
    for h, c in sorted(cells.items(), key=lambda x: -s.H[x[0]]["z"]):
        u = unary_union(c + [d for d, (t, e) in zip(s.doors, s.dinfo) if t and s.house[t[0]] == h]); w = s.W.intersection(u)
        if done is not None: w = w.difference(done)
        done = u if done is None else done.union(u)
        w = w.buffer(-.015, join_style="mitre").buffer(.015, join_style="mitre")
        HW += [(h, p) for p in polys(w.simplify(.05)) if p.area > .02]
    rest = [p for p in polys(s.W.difference(done.buffer(.01, join_style="mitre"))) if p.area > .05]
    for p in rest: i = int(s.tree.nearest(p)); HW.append((s.house[i], p))
    wt = STRtree([p for _, p in HW]); dt = STRtree(s.doors) if s.doors else None
    lint = {}
    for k, d in enumerate(s.doors):
        t, ex = s.dinfo[k]; c = d.centroid; b = mbr(d); wide = b and b[1] > 2.1
        lint[k] = (2.75 if ex and wide else 2.3)
    for h, p in HW:
        hh = s.H[h]; z = hh["z"]; K.flat(N("Mauerkrone"), "putz", p, z, "#cbbfa8")
        p = shapely.geometry.polygon.orient(p); two = hh["H"] > 6.2
        for ring in [p.exterior] + list(p.interiors):
            c = list(ring.coords)
            for a, b in zip(c, c[1:]):
                l = math.dist(a, b)
                if l < .05: continue
                nx, ny = (b[1] - a[1]) / l, -(b[0] - a[0]) / l; q = Point((a[0] + b[0]) / 2 + nx * .06, (a[1] + b[1]) / 2 + ny * .06)
                za, zb = [float(v) for v in fz(np.array([a[0], b[0]]), np.array([a[1], b[1]]))]
                def band(name, mat, lo, hi, col, zlo=None):
                    """band between heights above the floor; hi None = wall top"""
                    ta, tb = (za + hi, zb + hi) if hi is not None else (z, z); la, lb = (za + lo, zb + lo) if zlo is None else (zlo, zlo)
                    if max(ta - la, tb - lb) > .01: K.face(name, mat, [(a[0], a[1], la), (b[0], b[1], lb), (b[0], b[1], min(tb, z)), (a[0], a[1], min(ta, z))], col)
                o = [int(i) for i in wt.query(q) if HW[i][1].contains(q)]
                if o:
                    z2 = s.H[HW[o[0]][0]]["z"]
                    if z2 < z - .02: band(N("Giebel"), "putz", 0, None, "#d8ccb4", z2)
                    continue
                i = [int(i) for i in s.tree.query(q) if rm[i].contains(q)]
                if i:
                    i = i[0]; ty = s.type[i]; zn = s.zone[i]
                    if zn: P = ("#6d2a20", "#d9cfb9", "#e9e2d2") if zn[0].endswith("Thermen") else ("#b9a58a", "#ddd5c5", "#e8e2d6")
                    elif ty == "garten": P = [("#7d2a1e", "#c39138", "#e9dfc8"), ("#3b302a", "#9e3a28", "#e6dcc6"), ("#8d2f22", "#e3d8c0", "#e9e0cd"), ("#5c4a38", "#d9cbab", "#e9e0cd"), ("#7b2b20", "#d8c9a6", "#e6dcc6")][rnd(s.id, str(h), "hof").randrange(5 if hh["area"] > 300 else 5)]
                    elif s.open_street[i] and ty == "raum": P = ("#cfc2a8", "#ded4be", "#ded4be")
                    else: P = ROOM[rnd(s.id, i, "farbe").choice([0, 0, 1, 2, 2, 3, 4, 5, 6, 7] if hh["area"] > 200 else [2, 5, 5, 6, 6, 0, 4])]
                    if s.gen or ty == "raum" and not zn and (s.open_street[i] or rm[i].area < 9): nm = N("Hofwand") if ty in ("garten", "hof") else N("innen"); band(nm, "putz", -.35, 1.1, P[0]); band(nm, "putz", 1.1, None, P[1 if not s.gen else 2]); continue
                    nm = N("Hofwand") if ty in ("garten", "hof") else N("innen"); band(nm, "putz", -.35, .8, P[0]); band(nm, "putz", .8, 2.5, P[1]); band(nm, "putz", 2.5, None, P[2]); continue
                k = [int(i) for i in dt.query(q) if s.doors[i].distance(q) < .02] if dt is not None else []
                if k and g.contains(q): band(N("innen"), "putz", -.35, lint[k[0]], "#e0d6c0"); continue
                # facade
                zn = isinstance(h, tuple)
                if zn: band(N("Fassade"), "tuff" if h[1] in ("Eumachia", "Larenheiligtum") else "putz", -.8, None, "#d9d0bd"); continue
                band(N("Fassade"), "putz", -.8, 1.25, SOCKEL[hh["soc"]]); band(N("Fassade"), "putz", 1.25, None, FACADE[hh["fas"]])
                if l > 2.6 and detail:
                    r = rnd(s.id, round(q.x), round(q.y)); m = max(1, int(l // 3.4))
                    for j in range(m):
                        if r.random() < .3: continue
                        u = (j + .5) / m; x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); zf0 = za + (zb - za) * u
                        for zz, ww, hw in ([(2.55, .5, .35)] + ([(4.6, .8, .6)] if two else [])):
                            if zf0 + zz + hw > z - .15: continue
                            e = .02; f = lambda du, dz, o=e: (x + d[0] * du + nx * o, y + d[1] * du + ny * o, zf0 + zz + dz)
                            K.face(N("Fenster"), "holz", [f(-ww / 2, 0), f(ww / 2, 0), f(ww / 2, hw), f(-ww / 2, hw)], "#2a221c")
                            K.face(N("Fenster"), "putz", [f(-ww / 2 - .1, -.1, .012), f(ww / 2 + .1, -.1, .012), f(ww / 2 + .1, hw + .1, .012), f(-ww / 2 - .1, hw + .1, .012)], "#f0e9da")
    # ---- lintels and thresholds
    for k, d in enumerate(s.doors):
        t, ex = s.dinfo[k]; h = s.house[t[0]] if t else None
        K.flat(N("Schwelle"), "lava", d.simplify(.09), lambda x, y: fz(x, y) + .02, "#8f8a82")
        if h is None: continue
        c = d.centroid; zl = float(fz(c.x, c.y)) + lint[k]; z = max(s.H[s.house[i]]["z"] for i in t); hh = s.H[h]
        if zl < z - .1:
            d = d.simplify(.09)
            if d.area < .1 or s.gen and not ex: continue
            if ex: K.prism(N("Sturz"), "holz", d, zl, zl + .22, "#6b4f38", bottom=not s.gen, lid=False); zl += .22
            K.prism(N("Sturz"), "putz", d, zl, z, FACADE[hh["fas"]] if ex else "#e6ddca", bottom=not ex)
    # shop fronts: wide openings towards the street get a wooden lintel and wall above
    ext = LineString(g.exterior.coords); rest_edge = polys_l(ext.difference(s.W.buffer(.1, join_style="mitre"))); du = unary_union(s.doors).buffer(.1, join_style="mitre") if s.doors else None
    for e in rest_edge:
        if du is not None: e = e.difference(du)
        for q in polys_l(e):
            if q.length < .8 or q.length > 9: continue
            st = q.buffer(.36, cap_style="square").intersection(g); m = q.interpolate(.5, normalized=True); i = int(s.tree.nearest(m)); z = s.H[s.house[i]]["z"]; zl = float(fz(m.x, m.y)) + 2.9
            if s.type[i] != "raum" or zl > z - .1: continue
            st = max(polys(st.difference(s.W)), key=lambda p: p.area, default=None)
            if st is None: continue
            K.prism(N("Sturz"), "holz", st, zl, zl + .25, "#6b4f38", bottom=True, lid=False); K.prism(N("Sturz"), "putz", st, zl + .25, z, FACADE[s.H[s.house[i]]["fas"]])
    # ---- floors, roofs
    blockwall = s.W
    openu = unary_union([rm[i] for i in range(n) if s.type[i] in ("garten", "hof")]) if any(t in ("garten", "hof") for t in s.type) else None
    closedset = {}
    for i, p in enumerate(rm):
        ty = s.type[i]; F, l, w, fi = s.info[i] or (None, 0, 0, 0); h = s.house[i]; hh = s.H[h]; r = rnd(s.id, i); z = hh["z"]; zn = s.zone[i]
        if ty in ("garten", "hof"): garden(K, s, i, N, r); continue
        rich = hh["area"] > 260
        col = "#e6e0d2" if zn or rich and ty == "atrium" else r.choice(FLOORC) if not s.open_street[i] else "#a8967c"
        K.drape(N("Boden"), "mosaik" if (rich and ty == "atrium" or zn) else "putz", p, fz, col, 14)
        if ty == "atrium": atrium(K, s, i, N, r); continue
        closedset.setdefault(h, []).append(i)
        c = p.centroid; f0 = float(fz(c.x, c.y)); cz = z - .03
        if hh["H"] > 6.2 and not zn: cz = min(z - .1, f0 + 3.25)
        K.flat(f"Decke{tag}", "holz" if r.random() < .6 else "putz", p.buffer(.05, join_style="mitre"), cz, "#8b7257" if not zn else "#d9d0bd", up=False)
        if detail and s.open_street[i] and not zn and 8 < p.area < 60: shop(K, s, i, N, r)
    for h, ii in closedset.items(): roofs(K, s, h, ii, N)

def roofs(K, s, h, ii, N):
    """merges neighbouring rooms to roughly rectangular roof surfaces: lean-to roofs, wide ones with a gable"""
    rm = s.rooms; z = s.H[h]["z"]; G_ = [rm[i].buffer(T + .03, join_style="mitre", mitre_limit=2).intersection(s.g) for i in ii]; G_ = [max(polys(p), key=lambda q: q.area) for p in G_ if not p.is_empty]
    ch = True
    while ch and len(G_) > 1:
        ch = False; t = STRtree(G_)
        for a in sorted(range(len(G_)), key=lambda k: G_[k].area):
            best = None
            for b in t.query(G_[a].buffer(.1, join_style="mitre")):
                if b == a: continue
                u = G_[a].union(G_[b])
                if u.geom_type != "Polygon" or not G_[a].buffer(.05, join_style="mitre").intersection(G_[b]).area > .05: continue
                m = mbr(u); f = u.area / (m[1] * m[2])
                if f > .9 and m[2] < 10.5 and m[1] < 26 and (best is None or f > best[0]): best = (f, b, u)
            if best: G_ = [p for k, p in enumerate(G_) if k not in (a, best[1])] + [Polygon(best[2].exterior).simplify(.08)]; ch = True; break
    for p in G_: lean(K, s, p, z, N, rnd(s.id, round(p.centroid.x), round(p.centroid.y)))

def lean(K, s, p, z, N, r, zn=None):
    m = mbr(p)
    if not m: return
    F, l, w, fi = m; tag = N("")[5:]; D = f"Dach{tag}"; tile = r.choice(["#c98a63", "#c07f5a", "#cf9670", "#b97752", "#c48b69"])
    def side(b): q = Point(F.xy(0, b)); return (0 if not s.g.contains(q) else 1 if any(s.type[i] != "raum" and s.rooms[i].contains(q) for i in s.tree.query(q)) else 2)
    lo, hi = side(-w / 2 - .5), side(w / 2 + .5)
    over = s.g.buffer(.45, join_style="mitre").difference(s.g)   # eaves above the street
    P = p.union(p.buffer(.47, join_style="mitre").intersection(over)); P = max(polys(P), key=lambda q: q.area)
    if w > 6.8:
        zr = z + SL * w / 2; f = lambda x, y: zr - SL * abs(F.inv(x, y)[1])
        for sg in (-1, 1):
            h = P.intersection(F.rect(-l, l, 0, sg * w * 2)); K.plane_roof(D, h, (lambda x, y, sg=sg: zr - SL * sg * F.inv(x, y)[1]), tile)
        K.face(D, "dach", [F.p(-l / 2, -.16, zr + .02), F.p(l / 2, -.16, zr + .02), F.p(l / 2, 0, zr + .12), F.p(-l / 2, 0, zr + .12)][::-1], tile); K.face(D, "dach", [F.p(-l / 2, 0, zr + .12), F.p(l / 2, 0, zr + .12), F.p(l / 2, .16, zr + .02), F.p(-l / 2, .16, zr + .02)][::-1], tile)
    else:
        sg = -1 if lo < hi else 1 if hi < lo else r.choice([-1, 1]); f = lambda x, y: z + SL * (w / 2 - sg * F.inv(x, y)[1]); K.plane_roof(D, P, f, tile)
    q = p.buffer(-.04, join_style="mitre")           # gable wall below the roof plane
    for r_ in polys(q):
        if w > 6.8: r_ = shapely.segmentize(r_, 3)
        K.sides(f"Dachgiebel{tag}", "putz", r_, z - .02, lambda x, y: max(z - .02, f(x, y) - .1), "#d8ccb4")

def ringroof(K, D, outer, inner, z, tile, F, w2, l2, pitch=SL, zcap=None):
    """four roof planes from the rectangle outer (l2, w2) down to inner (a, b half sizes)"""
    a, b = inner; k = lambda x, y: max(0, max(abs(F.inv(x, y)[0]) - a, abs(F.inv(x, y)[1]) - b))
    big = 60
    q = [F.poly([(a, -b), (a, b), (a + big, b + big), (a + big, -b - big)]), F.poly([(-a, -b), (-a, b), (-a - big, b + big), (-a - big, -b - big)]), F.poly([(-a, b), (a, b), (a + big, b + big), (-a - big, b + big)]), F.poly([(-a, -b), (a, -b), (a + big, -b - big), (-a - big, -b - big)])]
    fs = [lambda x, y: z + pitch * (F.inv(x, y)[0] - a), lambda x, y: z + pitch * (-F.inv(x, y)[0] - a), lambda x, y: z + pitch * (F.inv(x, y)[1] - b), lambda x, y: z + pitch * (-F.inv(x, y)[1] - b)]
    for h, f in zip(q, fs): K.plane_roof(D, outer.intersection(h), f, tile)
    return lambda x, y: z + pitch * k(x, y)

def atrium(K, s, i, N, r):
    p = s.rooms[i]; F, l, w, fi = s.info[i]; h = s.H[s.house[i]]; tag = N("")[5:]; c = p.centroid; f0 = float(fz(c.x, c.y)); z = h["z"]
    a, b = max(.9, l * .17), max(.8, w * .16); zi = min(z - .1, max(f0 + 3.9, z - .9)); P = p.buffer(T + .03, join_style="mitre", mitre_limit=2).intersection(s.g); hole = F.rect(-a, a, -b, b); P = P.difference(hole)
    f = ringroof(K, f"Dach{tag}", P, (a, b), zi, r.choice(["#c98a63", "#c07f5a", "#cf9670"]), F, w, l)
    K.sides(f"Dachgiebel{tag}", "putz", Polygon(P.exterior).buffer(-.04, join_style="mitre"), z - .02, lambda x, y: max(z - .02, f(x, y) - .1), "#d8ccb4")
    # impluvium
    q = F.rect(-a, a, -b, b); K.prism(N("Impluvium"), "marmor", F.rect(-a - .3, a + .3, -b - .3, b + .3).difference(q), f0 - .2, f0 + .09, "#d8d0c0"); K.sides(N("Impluvium"), "marmor", Polygon(q.exterior.coords[::-1]), f0 - .2, f0 + .09, "#cfc7b6")
    K.flat("Wasser_Impluvium", "wasser", q, f0 + .04, "#2f6a70")
    if s.force.get(p.wkb) == "atrium0": pass           # Tuscan atrium without columns
    elif l * w > 120 or l * w > 80 and r.random() < .35:
        for sa in (-1, 1):
            for sb in (-1, 1): x, y = F.xy(sa * (a + .1), sb * (b + .1)); K.column("korinthisch" if w * l > 150 else "dorisch", zi - .12 - f0, .55 if l * w > 120 else .4, x, y, f0, F.rot, "#e6dfd0", "#8d2f22" if w * l < 150 else None, mat="putz_s")

def garden(K, s, i, N, r):
    p = s.rooms[i]; F, l, w, fi = s.info[i]; h = s.H[s.house[i]]; tag = N("")[5:]; zn = s.zone[i]; hof = s.type[i] == "hof"
    pd = 0
    c = p.centroid; c0 = float(fz(c.x, c.y)); rng = np.ptp(G.ground(*np.array(p.exterior.coords[:-1]).T))
    if w > 9 and fi > .62 and rng < 1.6 and (l * w < 1700 or zn): pd = 2.6 if w < 15 else 3.4
    if zn and zn[0] == "Eumachia": pd = 4.4
    if zn and zn[0] == "Vespasiantempel" or zn and "Lares" in zn[0] or zn and zn[0] == "Larenheiligtum": pd = 0
    if s.id == "II.5": pd = 0; vineyard(K, p, F, l, w, N); return
    if s.id == "I.22": pd = 0; orchard(K, p, F, l, w, N, r); return
    inn = p
    if pd:
        R_ = F.rect(-l / 2, l / 2, -w / 2, w / 2); a, b = l / 2 - pd, w / 2 - pd; I = F.rect(-a, a, -b, b); inn = p.intersection(I)
        ch = 4.0 if hof else 3.0 if w < 18 else 3.5; ch = min(ch, h["H"] - 1.2)
        if zn and zn[0] == "Eumachia": ch = 5.2
        if zn and zn[0] == "Stabianer_Thermen": ch = 2.78
        ring = p.difference(I); K.drape(N("Boden"), "mosaik" if h["area"] > 500 else "putz", ring, fz, "#d6cdbb" if h["area"] > 500 else "#b58a74", 14)
        zt = c0 + ch + .45; hmax = h["z"] - .1
        pit = min(SL, max(.05, (hmax - zt) / pd)); ringroof(K, f"Dach{tag}", p.buffer(T, join_style="mitre", mitre_limit=2).intersection(s.g).difference(I.buffer(-.35, join_style="mitre")), (a - .35, b - .35), zt, r.choice(["#c98a63", "#c07f5a", "#cf9670"]), F, w, l, pit)
        beam = I.buffer(.24, join_style="mitre").difference(I.buffer(-.24, join_style="mitre")); K.prism(N("Gebaelk"), "putz", beam, c0 + ch, zt + .02, "#e9e1cf", bottom=True)
        d = .4 if ch < 3.2 else .46; foot = None if zn else r.choice(["#8d2f22", "#8d2f22", "#b7862e", None]); ordn = "korinthisch" if zn and zn[0] == "Eumachia" else "dorisch"
        for L_, f in ((2 * a, lambda t: [(t, -b), (t, b)]), (2 * b, lambda t: [(-a, t), (a, t)])):
            n = max(1, round(L_ / (2.5 if ch < 3.2 else 2.9)))
            for k in range(n + 1):
                t = -L_ / 2 + L_ * k / n
                if L_ == 2 * b and k in (0, n) and L_ != 2 * a: continue
                for q in f(t):
                    x, y = F.xy(*q); K.column(ordn, ch, d if ordn == "dorisch" else .55, x, y, c0, F.rot, "#ece5d6", foot, mat="putz_s" if ordn == "dorisch" else "marmor")
        K.prism(N("Stylobat"), "tuff", beam, c0 - .3, c0 + .02, "#b9b3a6")
    if zn or hof: K.drape(N("Hof"), "travertin" if zn and "Thermen" not in zn[0] else "erde", inn, fz, "#d9d1c0" if zn and "Thermen" not in zn[0] else "#b8a585", 8); return
    K.drape(N("Garten"), "erde", inn, lambda x, y: fz(x, y) - .02, "#8f7a55", 10)
    # beds and plants
    m = [q for q in polys(inn.buffer(-.7, join_style="mitre")) if q.area > 4]
    for q in m:
        mm = mbr(q)
        if not mm: continue
        F2, l2, w2, _ = mm
        if w2 > 5 and h["area"] > 250:                # axial paths with box hedges and a small pool
            for sa in (-1, 1):
                for sb in (-1, 1):
                    bed = F2.rect(sa * .6, sa * l2 / 2, sb * .6, sb * w2 / 2).intersection(q)
                    K.drape(N("Garten"), "laub", bed.buffer(-.25, join_style="mitre"), lambda x, y: fz(x, y) + .03, "#5f7a3a", 10)
                    for e in polys(bed.buffer(-.1, join_style="mitre").difference(bed.buffer(-.4, join_style="mitre"))): K.prism(f"Busch_Hecke{tag}", "laub", e, fz, lambda x, y: fz(x, y) + .45, "#4c6a2e")
            K.prism(N("Becken"), "marmor", F2.rect(-1.4, 1.4, -.8, .8).difference(F2.rect(-1.15, 1.15, -.55, .55)), c0 - .1, c0 + .35, "#dcd5c6"); K.flat("Wasser_Becken", "wasser", F2.rect(-1.15, 1.15, -.55, .55), c0 + .25, "#2f6a70")
        else: K.drape(N("Garten"), "laub", q.buffer(-.2, join_style="mitre"), lambda x, y: fz(x, y) + .03, "#6f8544", 10)
        k = int(min(14, q.area / 22))
        for _ in range(k):
            a, b = r.uniform(-.45, .45) * l2, r.uniform(-.42, .42) * w2; x, y = F2.xy(a, b)
            if q.contains(Point(x, y)) and abs(a) > 1.6: K.put(r.choice(["obst", "obst", "strauch", "strauch", "zypresse" if q.area > 150 else "strauch", "lorbeer"]), x, y, float(fz(x, y)) - .05, r.random() * 6, r.uniform(.6, 1.05))

def vineyard(K, p, F, l, w, N):
    """II.5: vines 1.18 m apart (documented), here every second vine; trees along the paths"""
    K.drape("Garten_Weinberg", "erde", p, fz, "#8d7650", 10); q = p.buffer(-2, join_style="mitre")
    a = -l / 2 + 3
    while a < l / 2 - 3:
        if abs(a) > 1.8:
            b = -w / 2 + 3
            while b < w / 2 - 3:
                x, y = F.xy(a, b)
                if abs(b) > 1.8 and q.contains(Point(x, y)): K.put("rebe", x, y, float(fz(x, y)) - .05, F.rot)
                b += 2.36
        elif int(a * 10) % 2 == 0: pass
        a += 2.36
    for k in range(29):
        for sb in (-2.4, 2.4):
            x, y = F.xy(-l / 2 + 4 + (l - 8) * k / 28, sb)
            if q.contains(Point(x, y)): K.put("obst", x, y, float(fz(x, y)) - .05, k, .9)
def orchard(K, p, F, l, w, N, r):
    K.drape("Garten_Obst", "laub", p, fz, "#7d8a4c", 10); q = p.buffer(-1.5, join_style="mitre"); n = 0
    for i in range(int(l // 4)):
        for j in range(int(w // 4)):
            x, y = F.xy(-l / 2 + 2 + i * 4 + r.uniform(-.6, .6), -w / 2 + 2 + j * 4 + r.uniform(-.6, .6))
            if q.contains(Point(x, y)): K.put("obst", x, y, float(fz(x, y)) - .05, r.random() * 6, r.uniform(.7, 1.))

def shop(K, s, i, N, r):
    """masonry counter with sunken jars (thermopolium type) at the front of some shops: position is an assumption"""
    p = s.rooms[i]; q = p.buffer(.3, join_style="mitre").intersection(s.g.exterior); ql = [e for e in polys_l(q if q.geom_type != "MultiLineString" else shapely.line_merge(q)) if e.length > 1.6]
    if not ql: return
    e = max(ql, key=lambda e: e.length); a, b = e.interpolate(0), e.interpolate(e.length); l = e.length
    if r.random() < .55 and l > 2:
        d = ((b.x - a.x) / l, (b.y - a.y) / l); nn = (-d[1], d[0]); m = e.interpolate(.5, normalized=True)
        if not p.contains(Point(m.x + nn[0] * .8, m.y + nn[1] * .8)): nn = (-nn[0], -nn[1])
        o = lambda u, v: (a.x + d[0] * u + nn[0] * v, a.y + d[1] * u + nn[1] * v); z = float(fz(m.x, m.y)); ln = min(2.3, l * .58)
        c = Polygon([o(.35, .55), o(.35 + ln, .55), o(.35 + ln, 1.15), o(.95, 1.15), o(.95, 2.7), o(.35, 2.7)]).intersection(p.buffer(-.05, join_style="mitre"))
        for c in polys(c):
            if c.area < .8: continue
            col = r.choice(["#9e3223", "#c08a2c", "#d9cfb9", "#9e3223"]); K.prism(N("Theke"), "putz", c, z - .1, z + .85, col); K.prism(N("Theke"), "marmor", c.buffer(.04, join_style="mitre"), z + .85, z + .92, "#d8d2c8", bottom=True)
            for u in range(1, 4):
                w = Point(o(.35 + ln * u / 4, .85)).buffer(.16, 2)
                if c.contains(w): K.flat(N("Theke"), "holz", w, z + .925, "#2b201a")
    else:
        c = p.representative_point(); z = float(fz(c.x, c.y))
        for _ in range(r.randrange(2, 6)):
            x, y = c.x + r.uniform(-1.4, 1.4), c.y + r.uniform(-1.4, 1.4)
            if p.buffer(-.3, join_style="mitre").contains(Point(x, y)): K.put("amphore", x, y, z, r.random() * 6, r.uniform(.85, 1.1))
