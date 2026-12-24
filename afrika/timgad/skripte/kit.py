"""Mesh kit for the Timgad model (copied from europa/pompeji/skripte/kit.py): writes GLB directly with numpy (no Blender needed).
Local frame: x = east, y = north, z = up (metres a.s.l.); the GLB is x, z, -y.
Every object is merged per name + material + 110 m cell; columns, trees etc. are shared meshes placed by nodes (instanced in the viewer)."""
import json, math, struct
import numpy as np
import mapbox_earcut as earcut
from shapely.geometry import Polygon, MultiPolygon, LineString, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

import shapely
from shapely.geometry.base import BaseGeometry
def _robust(op):
    """GEOS raises on slightly self-touching outlines from the map data: repair and retry"""
    def f(a, b, *r, **k):
        try: return op(a, b, *r, **k)
        except shapely.errors.GEOSException: return op(shapely.make_valid(a), shapely.make_valid(b), *r, **k)
    return f
for _n in ("intersection", "difference", "union"): setattr(BaseGeometry, _n, _robust(getattr(BaseGeometry, _n)))
_uu = unary_union
def unary_union(g):
    g = list(g) if not isinstance(g, BaseGeometry) else g
    try: return _uu(g)
    except shapely.errors.GEOSException: return _uu([shapely.make_valid(x) for x in g])

CELL = 150.0; ZORG = 1060.0   # centre of the quantised heights

def lin(c):
    """'#rrggbb' -> linear RGB 0..255 (glTF COLOR_0 is linear)."""
    c = c.lstrip("#"); v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(int(round(255 * (x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4))) for x in v)
_lin = {}
def L(c):
    if not isinstance(c, str): return c
    if c not in _lin: _lin[c] = lin(c)
    return _lin[c]

def polys(g):
    if g is None or g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    return [p for p in getattr(g, "geoms", []) for p in polys(p)]

def triangulate(p):
    p = orient(p); rings = [np.array(p.exterior.coords[:-1])[:, :2]] + [np.array(r.coords[:-1])[:, :2] for r in p.interiors]
    v = np.vstack(rings); ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
    t = earcut.triangulate_float64(v, ends).reshape(-1, 3)
    if len(t):                                       # counter-clockwise seen from above
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        neg = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]) < 0
        t[neg] = t[neg][:, ::-1]
    return v, t

class Kit:
    def __init__(s):
        s.g = {}; s.shared = {}; s.nodes = []
    # ---- raw
    def add(s, name, mat, V, N, C, T):
        V = np.asarray(V, float).reshape(-1, 3)
        if not len(T): return
        if name.startswith("Haus_"): name = "Haus_Stadt_RW" if name.endswith("_RW") else "Haus_Stadt"   # few large meshes instead of many small ones
        elif name.startswith("Dachgiebel"): name = "Dach" + name[10:]
        c = V.mean(0); key = (name, mat, int(c[0] // CELL), int(c[1] // CELL))
        b = s.g.setdefault(key, [[], [], [], [], 0])
        N = np.broadcast_to(np.asarray(N, float), V.shape); C = np.broadcast_to(np.asarray(L(C) if isinstance(C, (str, tuple)) else C), V.shape)
        b[0].append(V); b[1].append(N); b[2].append(C); b[3].append(np.asarray(T).reshape(-1, 3) + b[4]); b[4] += len(V)
    def face(s, name, mat, P, C):
        """planar convex polygon given counter-clockwise from outside"""
        P = np.asarray(P, float); n = np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(n) < 1e-9 and len(P) > 3: n = np.cross(P[2] - P[0], P[3] - P[0])
        l = np.linalg.norm(n)
        if l < 1e-9: return
        s.add(name, mat, P, n / l, C, [(0, i, i + 1) for i in range(1, len(P) - 1)])
    # ---- polygons
    def flat(s, name, mat, g, z, C, up=True):
        for p in polys(g):
            if p.area < 1e-3: continue
            v, t = triangulate(p); zz = z(v[:, 0], v[:, 1]) if callable(z) else np.full(len(v), float(z))
            s.add(name, mat, np.c_[v, zz], (0, 0, 1 if up else -1), C, t if up else t[:, ::-1])
    def drape(s, name, mat, g, z, C, step=8.):
        """polygon cut by a grid, so that it follows the ground"""
        for p in polys(g):
            x0, y0, x1, y1 = p.bounds
            if max(x1 - x0, y1 - y0) <= step * 1.3: s.flat(name, mat, p, z, C); continue
            for i in range(int(x0 // step), int(x1 // step) + 1):
                for j in range(int(y0 // step), int(y1 // step) + 1):
                    c = box(i * step, j * step, (i + 1) * step, (j + 1) * step)
                    if p.intersects(c): s.flat(name, mat, p.intersection(c), z, C)
    def sides(s, name, mat, g, z0, z1, C):
        f0 = z0 if callable(z0) else (lambda x, y: z0); f1 = z1 if callable(z1) else (lambda x, y: z1)
        for p in polys(g):
            p = orient(p)
            for r in [p.exterior] + list(p.interiors):
                c = list(r.coords)
                for (ax, ay, *_), (bx, by, *_) in zip(c, c[1:]):
                    if math.hypot(bx - ax, by - ay) < .01: continue
                    s.face(name, mat, [(ax, ay, f0(ax, ay)), (bx, by, f0(bx, by)), (bx, by, f1(bx, by)), (ax, ay, f1(ax, ay))], C)
    def prism(s, name, mat, g, z0, z1, C, top=None, bottom=False, lid=True):
        s.sides(name, mat, g, z0, z1, C); lid and s.flat(name, mat, g, z1, top or C)
        if bottom: s.flat(name, mat, g, z0, C, up=False)
    def panel(s, name, mat, p0, p1, shape, th, C, off=0.):
        """vertical wall along p0->p1; shape = polygon in (s, z) with holes (doors, arches); th = thickness to the left"""
        d = np.array([p1[0] - p0[0], p1[1] - p0[1]], float); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]])
        q = lambda u, z, o: (p0[0] + d[0] * u + n[0] * (o + off), p0[1] + d[1] * u + n[1] * (o + off), z)
        for p in polys(shape):
            v, t = triangulate(p)
            s.add(name, mat, [q(a, b, 0) for a, b in v], (-n[0], -n[1], 0), C, t)
            s.add(name, mat, [q(a, b, th) for a, b in v], (n[0], n[1], 0), C, t[:, ::-1])
            p = orient(p)
            for r in [p.exterior] + list(p.interiors):
                c = list(r.coords)
                for a, b in zip(c, c[1:]):
                    if abs(a[0] - b[0]) + abs(a[1] - b[1]) > .005: s.face(name, mat, [q(*b, 0), q(*a, 0), q(*a, th), q(*b, th)], C)
    # ---- roofs
    def plane_roof(s, name, g, zf, C, th=.14, mat="dach", under="holz", undC="#8a6f52"):
        """roof slab over polygon g, zf(x, y) = plane"""
        for p in polys(g):
            if p.area < .05: continue
            v, t = triangulate(p); z = np.array([zf(a, b) for a, b in v]); V = np.c_[v, z]
            e = .5; x, y = v[0]; n = np.array([-(zf(x + e, y) - zf(x, y)) / e, -(zf(x, y + e) - zf(x, y)) / e, 1.]); n /= np.linalg.norm(n)
            s.add(name, mat, V, n, C, t); s.add(name, under, V - [0, 0, th], -n, undC, t[:, ::-1])
            s.sides(name, mat, p, lambda a, b: zf(a, b) - th, zf, C)
    def vault(s, name, mat, F, a0, a1, b0, b1, z, C, h=None, n=12, outer=True):
        """barrel vault, axis along a"""
        r = (b1 - b0) / 2; h = h or r; m = (b0 + b1) / 2
        P = [(m - r * math.cos(math.pi * i / n), z + h * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for (b, zz), (c, zc) in zip(P, P[1:]):
            q = [F.p(a0, b, zz), F.p(a1, b, zz), F.p(a1, c, zc), F.p(a0, c, zc)]
            s.face(name, mat, q[::-1] if outer else q, C)
        if outer:
            s.face(name, mat, [F.p(a0, b, zz) for b, zz in P][::-1], C); s.face(name, mat, [F.p(a1, b, zz) for b, zz in P], C)
    # ---- shared meshes
    def lathe(s, prof, seg=14, col="#ffffff", lobes=0, amp=0.):
        """profile [(r, z[, colour])] -> V, N, C, T with smooth normals around, hard along the profile"""
        V, N, C, T = [], [], [], []
        for a, b in zip(prof, prof[1:]):
            if abs(a[0] - b[0]) + abs(a[1] - b[1]) < 1e-6: continue
            dr, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dr, dz) or 1; k = len(V)
            c = L(b[2] if len(b) > 2 else col)
            for i in range(seg + 1):
                w = 2 * math.pi * i / seg; f = 1 + (amp * math.cos(lobes * w) if lobes else 0); cs, sn = math.cos(w), math.sin(w)
                V += [(a[0] * f * cs, a[0] * f * sn, a[1]), (b[0] * f * cs, b[0] * f * sn, b[1])]; N += [(cs * dz / l, sn * dz / l, -dr / l)] * 2; C += [c, c]
            for i in range(seg): T += [(k + 2 * i, k + 2 * i + 2, k + 2 * i + 3), (k + 2 * i, k + 2 * i + 3, k + 2 * i + 1)]
        return V, N, C, T
    def cube(s, x0, x1, y0, y1, z0, z1, col="#ffffff"):
        k = Kit(); k.prism("a", "b", box(x0, y0, x1, y1), z0, z1, col, bottom=True); b = list(k.g.values())
        V, N, C, T, n = [], [], [], [], 0
        for g in b: V.append(np.vstack(g[0])); N.append(np.vstack(g[1])); C.append(np.vstack(g[2])); T.append(np.vstack(g[3]) + n); n += g[4]
        return np.vstack(V), np.vstack(N), np.vstack(C), np.vstack(T)
    def define(s, key, name, mat, parts):
        V, N, C, T, n = [], [], [], [], 0
        for v, no, c, t in parts:
            v = np.asarray(v, float).reshape(-1, 3); V.append(v); N.append(np.asarray(no, float).reshape(-1, 3)); C.append(np.asarray(c).reshape(-1, 3)); T.append(np.asarray(t).reshape(-1, 3) + n); n += len(v)
        s.shared[key] = (name, mat, np.vstack(V), np.vstack(N), np.vstack(C), np.vstack(T))
    def put(s, key, x, y, z, rot=0., sc=1., name=None):
        s.nodes.append((key, name or s.shared[key][0], x, y, z, rot, sc))
    def column(s, order, h, d, x, y, z, rot=0., col="#e9e3d6", foot=None, name=None, mat="marmor", seg=None, d2=None):
        """column of total height h, lower diameter d. foot = colour of the painted lower third"""
        key = f"S_{order}_{h:.2f}_{d:.2f}_{col}_{foot}_{mat}"
        if key not in s.shared:
            r = d / 2; r2 = (d2 or d * .84) / 2; seg = seg or (18 if h > 5 else 10); P = []
            lob = dict(lobes=0)
            if order == "dorisch":
                hc = d * .42; f = foot or col
                sh = s.lathe([(r, 0, f), (r * .985, h * .33, f), (r2, h - hc, col), (r2 * 1.04, h - hc + .02, col), (r * 1.22, h - hc * .45, col)], seg, col)
                P = [sh, s.cube(-r * 1.28, r * 1.28, -r * 1.28, r * 1.28, h - hc * .45, h, col)]
            elif order == "ionisch":
                hc = d * .5; f = foot or col
                P = [s.cube(-r * 1.35, r * 1.35, -r * 1.35, r * 1.35, 0, d * .14, col),
                     s.lathe([(r * 1.3, d * .14), (r * 1.33, d * .26), (r * 1.1, d * .32), (r * 1.18, d * .42), (r, d * .48), (r * .985, h * .33, f), (r2, h - hc, col), (r2 * 1.15, h - hc * .6, col)], seg, col),
                     s.cube(-r * 1.15, r * 1.15, -r * 1.05, r * 1.05, h - hc * .55, h - hc * .12, col), s.cube(-r * 1.2, r * 1.2, -r * 1.2, r * 1.2, h - hc * .12, h, col)]
                for sx in (-1, 1):
                    v, n, c, t = s.lathe([(0, -r * 1.1), (hc * .33, -r * 1.1), (hc * .33, r * 1.1), (0, r * 1.1)], 8, col)
                    v = np.array(v); n = np.array(n); P.append((np.c_[v[:, 0] + sx * r * 1.15, v[:, 2], -v[:, 1] + h - hc * .52], np.c_[n[:, 0], n[:, 2], -n[:, 1]], c, t))
            else:                                       # Corinthian
                hc = d * 1.1; f = foot or col
                P = [s.cube(-r * 1.35, r * 1.35, -r * 1.35, r * 1.35, 0, d * .14, col),
                     s.lathe([(r * 1.3, d * .14), (r * 1.33, d * .26), (r * 1.1, d * .32), (r * 1.18, d * .42), (r, d * .48), (r * .985, h * .33, f), (r2, h - hc, col)], seg, col),
                     s.lathe([(r2 * 1.02, h - hc), (r2 * 1.12, h - hc * .68), (r2 * 1.34, h - hc * .62), (r2 * 1.14, h - hc * .6), (r2 * 1.2, h - hc * .36), (r2 * 1.5, h - hc * .28), (r2 * 1.25, h - hc * .27), (r2 * 1.5, h - hc * .12)], 16, col, 8, .09),
                     s.cube(-r * 1.38, r * 1.38, -r * 1.38, r * 1.38, h - hc * .12, h, col)]
            s.define(key, "Saeule_" + order, mat, P)
        s.put(key, x, y, z, rot, 1., name)
    # ---- export
    def export(s, path):
        mats, meshes, nodes, views, acc, blob, off, filt = {}, [], [], [], [], [], 0, []
        def buf(a, target):
            nonlocal off
            b = a.tobytes(); b += b"\0" * (-len(b) % 4); views.append(dict(buffer=0, byteOffset=off, byteLength=len(b), target=target)); blob.append(b); off += len(b); return len(views) - 1
        def material(m):
            if m not in mats: mats[m] = len(mats)
            return mats[m]
        def mesh(name, mat, V, N, C, T, org=(0, 0, 0), quant=None):
            V = np.asarray(V) - org; N = np.asarray(N); C = np.asarray(C); T = np.asarray(T)
            # merge equal vertices
            q = np.round(np.c_[V * 200, N * 60, C]).astype(np.int64); _, idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
            order = np.argsort(idx); rank = np.empty_like(order); rank[order] = np.arange(len(order)); idx = idx[order]; T = rank[inv][T]
            T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
            q_ = quant or (1 / 256 if name.startswith(('Gelaende', 'Umland')) or np.abs(V[idx]).max() < 126 else 1 / 128); s.q = q_
            P = np.c_[V[idx, 0], V[idx, 2], -V[idx, 1]] / q_
            if name.startswith(("Gelaende", "Umland")): P = np.round(P / 2).astype(np.float32) * 2 * q_
            else: P = np.round(P); assert np.abs(P).max() < 32767, (name, np.abs(P).max() * q_); P = P.astype(np.int16)
            Nq = np.c_[N[idx, 0], N[idx, 2], -N[idx, 1], np.zeros(len(idx))]; Nq = np.round(np.clip(Nq, -1, 1) * 127).astype(np.int8)
            Cq = np.c_[C[idx], np.full(len(idx), 255)].astype(np.uint8)
            views_ = []
            for a, ct, ty, norm in ((P if P.dtype != np.int16 else np.c_[P, np.zeros(len(P), np.int16)], 5126 if P.dtype != np.int16 else 5122, "VEC3", 0), (Nq, 5120, "VEC3", 1), (Cq, 5121, "VEC4", 1)):
                v = buf(a, 34962)
                if ty == "VEC3" and ct != 5126: views[v]["byteStride"] = 4 if norm else 8
                filt.append((views[v]["byteOffset"], len(a), a.shape[1] * a.itemsize, a.itemsize))
                d = dict(bufferView=v, componentType=ct, count=len(a), type=ty)
                if norm: d["normalized"] = True
                else: d["min"] = P.min(0).tolist(); d["max"] = P.max(0).tolist()
                acc.append(d); views_.append(len(acc) - 1)
            I = T.astype(np.uint16 if len(P) < 65535 else np.uint32).ravel(); v = buf(I, 34963); filt.append((views[v]["byteOffset"], len(I), I.itemsize, I.itemsize))
            acc.append(dict(bufferView=v, componentType=5123 if I.dtype == np.uint16 else 5125, count=len(I), type="SCALAR"))
            meshes.append(dict(name=name, primitives=[dict(attributes=dict(POSITION=views_[0], NORMAL=views_[1], COLOR_0=views_[2]), indices=len(acc) - 1, material=material(mat))]))
            return len(meshes) - 1, len(T)
        tris = inst = 0
        for (name, mat, i, j), b in sorted(s.g.items(), key=lambda x: x[0]):
            org = ((i + .5) * CELL, (j + .5) * CELL, ZORG) if not name.startswith(("Gelaende", "Umland")) else (0, 0, 0)
            m, t = mesh(f"{name}", mat, np.vstack(b[0]), np.vstack(b[1]), np.vstack(b[2]), np.vstack(b[3]), org); tris += t
            nodes.append(dict(name=name, mesh=m, translation=[org[0], org[2], -org[1]], scale=[s.q] * 3) if org[2] else dict(name=name, mesh=m))
        used = {}
        for key, name, x, y, z, rot, sc in s.nodes:
            uk = (key, name.split("_")[0] if name.split("_")[0] in ("Spaet", "Weg", "Unsicher") else "")   # own mesh per switch group: the viewer instances by mesh
            if uk not in used: used[uk] = mesh(*s.shared[key][:2], *s.shared[key][2:], quant=1 / 2048)
            m, t = used[uk]; inst += t
            n = dict(name=name, mesh=m, translation=[round(x, 3), round(z, 3), round(-y, 3)])
            if rot: n["rotation"] = [0, round(math.sin(rot / 2), 5), 0, round(math.cos(rot / 2), 5)]
            n["scale"] = [round(sc, 3) / 2048] * 3
            nodes.append(n)
        PBR = {"dach": .85, "marmor": .45, "wasser": .08, "metall": .4}
        M = [dict(name=m, doubleSided=m in ("laub", "holz", "stoff"), pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=PBR.get(m, .9))) for m in mats]
        g = dict(asset=dict(version="2.0", generator="ancient-cities-3d timgad kit"), extensionsUsed=["KHR_mesh_quantization"], extensionsRequired=["KHR_mesh_quantization"],
                 scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=M, accessors=acc, bufferViews=views, buffers=[dict(byteLength=off)])
        js = json.dumps(g, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4); bb = b"".join(blob)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(bb))); f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack("<II", len(bb), 0x004E4942)); f.write(bb)
        head = 28 + len(js); s.packed = pack(open(path, "rb").read(), [(head + o, n, st, u) for o, n, st, u in filt])
        print(f"{path}: {len(meshes)} meshes, {len(nodes)} nodes, {tris:,} triangles merged + {inst:,} instanced, {(28 + len(js) + len(bb)) / 1e6:.1f} MB")

def pack(glb, filt):
    """delta + byte planes per buffer, so that gzip works far better; undone in the browser by viewer/extra.js"""
    b = np.frombuffer(glb, np.uint8).copy()
    for o, n, st, u in filt:
        t = {1: np.uint8, 2: np.uint16, 4: np.uint32}[u]; a = b[o:o + n * st].copy().view(t).reshape(n, st // u); d = a.copy(); d[1:] = a[1:] - a[:-1]
        b[o:o + n * st] = d.view(np.uint8).reshape(n, st).T.ravel()
    h = json.dumps(filt, separators=(",", ":")).encode(); h += b" " * (-len(h) % 4)
    return b"ACF1" + struct.pack("<I", len(h)) + h + b.tobytes()

class Frame:
    """local frame of a building: a along the azimuth (front), b to the right of it"""
    def __init__(s, x, y, az):
        w = math.radians(az); s.x, s.y, s.az = x, y, az; s.u = (math.sin(w), math.cos(w)); s.v = (math.cos(w), -math.sin(w)); s.rot = -w   # column front (local +y) looks along a
    def xy(s, a, b): return (s.x + a * s.u[0] + b * s.v[0], s.y + a * s.u[1] + b * s.v[1])
    def p(s, a, b, z): return (*s.xy(a, b), z)
    def rect(s, a0, a1, b0, b1): return Polygon([s.xy(a0, b0), s.xy(a0, b1), s.xy(a1, b1), s.xy(a1, b0)])
    def poly(s, P): return Polygon([s.xy(*q) for q in P])
    def ell(s, a, b, ra, rb, n=48, w0=0, w1=2 * math.pi): return [s.xy(a + ra * math.cos(w0 + (w1 - w0) * i / n), b + rb * math.sin(w0 + (w1 - w0) * i / n)) for i in range(n + 1)]
    def inv(s, x, y): dx, dy = x - s.x, y - s.y; return dx * s.u[0] + dy * s.u[1], dx * s.v[0] + dy * s.v[1]
