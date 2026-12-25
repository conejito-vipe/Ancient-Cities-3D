"""Babylon, stage D: numpy mesh builder with a local frame, building parts, and a compact GLB writer.
Taken over from asien/priene/skripte/kern.py (same project) and adapted: materials of Neo-Babylonian building.

Coordinates: x = east, y = north, z = metres (local model frame of Babylon, see lage.py). glTF export: (x, z, -y).
Geometry is collected per material; repeated parts are written once and placed as nodes (the viewer makes instances of them).
"""
import json, math, os, struct
import numpy as np
import mapbox_earcut as earcut
from shapely.geometry import Polygon, MultiPolygon
from shapely.geometry.polygon import orient

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "daten", "texturen_d")

# name: texture, tile size in m, roughness, normal map, tint, options
MAT = {
    "Lehmziegel": ("lehmziegel.jpg", 1.98, .95, .9, (.80, .74, .66), ""),     # sun-dried brick, bricks 33 cm
    "Brannt":     ("brannt.jpg", 1.98, .9, .9, (.80, .76, .70), ""),          # baked brick with bitumen joints
    "Glasur":     ("glasur.jpg", 1.98, .35, .7, (.85, .88, .95), ""),         # blue glazed brick
    "Fries":      ("fries.jpg", 2.0, .35, 0, (.9, .9, .9), ""),               # glazed rosette frieze, u along the wall, v = band height
    "Putz":       ("putz.jpg", 3.0, .95, .6, (.86, .84, .78), ""),            # mud plaster with white gypsum wash (Koldewey ch. XLVI)
    "Pflaster":   ("pflaster.jpg", 4.2, .85, 1.0, (.80, .78, .74), ""),       # limestone slabs 1.05 m
    "Brekzie":    ("brekzie.jpg", 3.96, .8, 1.0, (.85, .80, .78), ""),        # red breccia slabs 0.66 m
    "Lehm":       ("boden.jpg", 3.0, 1.0, .8, (.62, .56, .45), ""),           # beaten earth, mud floors and roofs
    "Erde":       ("erde.jpg", 4.0, 1.0, 0, (.70, .66, .58), ""),             # terrain (tinted by vertex colours)
    "Kiesel":     ("kiesel.jpg", 2.0, .8, .8, (.7, .7, .7), ""),
    "Holz":       ("holz.jpg", 1.6, .8, .7, (.62, .52, .44), ""),
    "Palmstamm":  ("palmstamm.jpg", 1.2, .95, .8, (.9, .85, .8), ""),
    "Farbe":      (None, 1.0, .8, 0, (.82, .82, .82), ""),
    "Bitumen":    (None, 1.0, .4, 0, (.06, .055, .05), ""),
    "Gold":       (None, 1.0, .35, 0, (1, 1, 1), "metall"),
    "Laub":       ("pflanzen.png", 1.0, .9, 0, (.84, .86, .8), "laub"),
    "Wasser":     ("wasser.jpg", 14.0, .1, .5, (.62, .72, .70), ""),
    "Relief_Loewe": ("relief_loewe.jpg", 1.0, .4, 0, (.95, .95, .95), ""),
    "Relief_Stier": ("relief_stier.jpg", 1.0, .4, 0, (.95, .95, .95), ""),
    "Relief_Drache": ("relief_muschhusch.jpg", 1.0, .4, 0, (.95, .95, .95), ""),
}


def lin(c):
    """sRGB 0..1 or 0..255 -> linear"""
    c = np.asarray(c, float)
    if c.max() > 1.001:
        c = c / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


W1 = (1., 1., 1.)
PALETTE = dict(weiss=(.93, .92, .88), rot=(.55, .17, .12), purpur=(.42, .09, .12), blau=(.17, .3, .55), gelb=(.8, .6, .27), schwarz=(.13, .13, .14),
               hellblau=(.5, .64, .72), creme=(.86, .8, .66), holz=(.42, .29, .18), gruen=(.3, .42, .24), bronze=(.38, .27, .13), gold=(.8, .6, .22),
               haut=(.72, .5, .36), haar=(.13, .09, .06), ton=(.66, .38, .25), kohle=(.09, .08, .08), stroh=(.75, .64, .4), feuer=(1., .5, .1))
F = {k: tuple(lin(v)) for k, v in PALETTE.items()}


class Netz:
    def __init__(self, name=""):
        self.name = name
        self.p = {}                                      # material -> list of (V, N, UV, C, I)
        self.frame()

    # ---- local frame: origin and rotation (degrees, counter-clockwise from east)
    def frame(self, x=0., y=0., z=0., rot=0.):
        a = math.radians(rot)
        self.o, self.R = np.array([x, y, z], float), np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]])
        self.rot0 = rot
        return self

    def welt(self, x, y, z=0.):
        return self.R @ np.array([x, y, z], float) + self.o

    def roh(self, mat, V, N, UV, C, I, lokal=True):
        V, N = np.asarray(V, float), np.asarray(N, float)
        if lokal:
            V, N = V @ self.R.T + self.o, N @ self.R.T
        C = np.asarray(C, float)
        if C.ndim == 1:
            C = np.broadcast_to(C, (len(V), 3))
        self.p.setdefault(mat, []).append((V, N, np.asarray(UV, float), C, np.asarray(I, int)))

    def flaeche(self, P, mat, col=W1, uv=None, n=None):
        """planar convex polygon, counter-clockwise seen from outside"""
        P = np.asarray(P, float)
        if n is None:
            n = np.cross(P[1] - P[0], P[2] - P[0])
            if len(P) > 3 and np.dot(n, n) < 1e-12:
                n = np.cross(P[2] - P[0], P[3] - P[0])
            L = np.linalg.norm(n)
            if L < 1e-9:
                return
            n = n / L
        if uv is None:
            uv = self.uv(P, n, mat)
        uv = np.asarray(uv, float); uv = uv - np.floor(uv.min(0) + 1e-6)
        k = len(P)
        self.roh(mat, P, np.broadcast_to(n, P.shape), uv, col, [(0, i, i + 1) for i in range(1, k - 1)])

    def uv(self, P, n, mat):
        s = MAT[mat][1]
        if abs(n[2]) > .85:
            return P[:, :2] / s
        t = np.array([-n[1], n[0], 0]); t /= np.linalg.norm(t)
        b = np.cross(n, t)
        return np.stack([P @ t, P @ b], 1) / s

    def quader(self, x0, x1, y0, y1, z0, z1, mat, col=W1, unten=False, oben=True, matoben=None):
        a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for i in range(4):
            p, q = a[i], a[(i + 1) % 4]
            self.flaeche([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], mat, col)
        if oben:
            self.flaeche([(*p, z1) for p in a], matoben or mat, col)
        if unten:
            self.flaeche([(*p, z0) for p in a[::-1]], mat, col)

    def polygon(self, poly, z, mat, col=W1, unten=False):
        """horizontal polygon (shapely, with holes)"""
        if poly.is_empty:
            return
        if isinstance(poly, MultiPolygon) or poly.geom_type == "GeometryCollection":
            for g in poly.geoms:
                if g.geom_type in ("Polygon", "MultiPolygon"):
                    self.polygon(g, z, mat, col, unten)
            return
        poly = orient(poly)
        rs = [np.array(r.coords)[:-1, :2] for r in [poly.exterior, *poly.interiors]]
        v = np.concatenate(rs)
        ix = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1, 3).astype(int)
        a, b, c = v[ix[:, 0]], v[ix[:, 1]], v[ix[:, 2]]
        cr = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        ix = np.where((cr < 0)[:, None], ix[:, ::-1], ix)
        if unten:
            ix = ix[:, ::-1]
        V = np.column_stack([v, np.full(len(v), z)])
        self.roh(mat, V, np.tile([0, 0, -1. if unten else 1.], (len(v), 1)), v / MAT[mat][1], col, ix)

    def prisma(self, poly, z0, z1, mat, matoben=None, col=W1, coloben=None, unten=False):
        for g in (poly.geoms if hasattr(poly, "geoms") else [poly]):
            if g.geom_type != "Polygon" or g.area < 1e-4:
                continue
            g = orient(g)
            for r in [g.exterior, *g.interiors]:
                c = list(r.coords)
                for p, q in zip(c, c[1:]):
                    self.flaeche([(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], mat, col)
            self.polygon(g, z1, matoben or mat, coloben or col)
            if unten:
                self.polygon(g, z0, mat, col, True)

    def drehkoerper(self, prof, mat, col=W1, n=16, x=0., y=0., z=0., glatt=True, phase=0., kipp=None):
        """surface of revolution; prof = [(radius, height)] from bottom to top; repeat a point for a hard edge"""
        prof = np.asarray(prof, float)
        a = np.linspace(0, 2 * np.pi, n + 1) + phase
        ca, sa = np.cos(a), np.sin(a)
        s = MAT[mat][1]
        cols = np.asarray(col, float)
        for k in range(len(prof) - 1):
            (r0, h0), (r1, h1) = prof[k], prof[k + 1]
            if abs(r0 - r1) + abs(h0 - h1) < 1e-6:
                continue
            nr, nz = h1 - h0, r0 - r1
            L = math.hypot(nr, nz); nr, nz = nr / L, nz / L
            V = np.concatenate([np.stack([x + r0 * ca, y + r0 * sa, np.full(n + 1, z + h0)], 1), np.stack([x + r1 * ca, y + r1 * sa, np.full(n + 1, z + h1)], 1)])
            N = np.tile(np.stack([nr * ca, nr * sa, np.full(n + 1, nz)], 1), (2, 1))
            u = a * max(r0, r1) / s
            UV = np.concatenate([np.stack([u, np.full(n + 1, h0 / s)], 1), np.stack([u, np.full(n + 1, (h0 + L) / s)], 1)])
            I = []
            for i in range(n):
                if r0 > 1e-6: I.append((i, i + 1, i + n + 2) if r1 > 1e-6 else (i, i + 1, i + n + 1))
                if r1 > 1e-6: I.append((i, i + n + 2, i + n + 1))
            if kipp is not None:
                V, N = kipp(V), kipp(N, True)
            self.roh(mat, V, N, UV, cols, I)

    def ring(self, R0, z0, R1, z1, mat, col=W1):
        """band between two rings of points (n,2) at two heights, flat shaded"""
        n = len(R0)
        for i in range(n):
            j = (i + 1) % n
            self.flaeche([(*R0[i], z0), (*R0[j], z0), (*R1[j], z1), (*R1[i], z1)], mat, col)

    def zug(self, pfad, prof, mat, col=W1, zu=True, mats=None, enden=True):
        """moulding: profile [(outward offset, height)] swept along a path (outside is to the right of the walking direction = ccw polygon) with mitred corners"""
        P = np.asarray(pfad, float); n = len(P)
        d = np.roll(P, -1, 0) - P
        if not zu:
            d[-1] = d[-2]
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        nn = np.stack([d[:, 1], -d[:, 0]], 1)
        M = np.zeros_like(P)
        for i in range(n):
            a, b = nn[i - 1], nn[i]
            if not zu and i == 0: a = b
            if not zu and i == n - 1: b = a = nn[n - 2]
            m = a + b; M[i] = m / max(np.dot(m, a), .2)
        for k in range(len(prof) - 1):
            (o0, h0), (o1, h1) = prof[k], prof[k + 1]
            if abs(o0 - o1) + abs(h0 - h1) < 1e-6: continue
            mm, cc = mat, col
            if mats and mats.get(k): mm, cc = mats[k]
            Lk = 0.
            for i in range(n if zu else n - 1):
                j = (i + 1) % n
                a, b, c, e = P[i] + M[i] * o0, P[j] + M[j] * o0, P[j] + M[j] * o1, P[i] + M[i] * o1
                uv = None
                if mm == "Ornament":
                    s = {0: 0, 1: 1, 2: 2, 3: 3}[int(cc[3])] if len(cc) > 3 else 0
                    L = np.linalg.norm(P[j] - P[i]) / MAT[mm][1]
                    uv = np.array([(0, 1 - (s + 1) / 4 + .004), (L, 1 - (s + 1) / 4 + .004), (L, 1 - s / 4 - .004), (0, 1 - s / 4 - .004)])
                self.flaeche([(*a, h0), (*b, h0), (*c, h1), (*e, h1)], mm, cc[:3], uv)
        if not zu and enden:                              # end caps
            for i, s in ((0, 1), (n - 1, -1)):
                q = [(*(P[i] + M[i] * o), h) for o, h in prof] + [(*P[i], prof[-1][1]), (*P[i], prof[0][1])]
                pts = np.array(q)
                t = d[min(i, n - 2)]
                loc = Polygon([(np.dot(p[:2] - P[i], nn[min(i, n - 2)]), p[2]) for p in pts]).buffer(0)
                for g in (loc.geoms if hasattr(loc, "geoms") else [loc]):
                    if g.is_empty: continue
                    v = np.array(orient(g).exterior.coords)[:-1]
                    ix = earcut.triangulate_float64(v, np.array([len(v)], np.uint32)).reshape(-1, 3).astype(int)
                    V = np.array([(*(P[i] + nn[min(i, n - 2)] * a), h) for a, h in v])
                    N = np.tile([*(-t * s), 0], (len(V), 1))
                    c = np.cross(V[ix[:, 1]] - V[ix[:, 0]], V[ix[:, 2]] - V[ix[:, 0]]) @ N[0]
                    ix = np.where((c < 0)[:, None], ix[:, ::-1], ix)
                    self.roh(mat, V, N, v / MAT[mat][1], col, ix)

    def netz(self, o, x=0., y=0., z=0., rot=0., s=1., col=None):
        """copies another mesh into this one (local frame)"""
        a = math.radians(rot); c, q = math.cos(a), math.sin(a)
        R = np.array([[c, -q, 0], [q, c, 0], [0, 0, 1.]])
        for m, L in o.p.items():
            for V, N, UV, C, I in L:
                self.roh(m, (V * s) @ R.T + (x, y, z), N @ R.T, UV, C if col is None else C * np.asarray(col), I)

    def dreiecke(self):
        return sum(len(p[4]) for L in self.p.values() for p in L)

    def fertig(self):
        out = {}
        for m, L in self.p.items():
            V, N, U, C, I, k = [], [], [], [], [], 0
            for v, nn, u, c, i in L:
                V.append(v); N.append(nn); U.append(u); C.append(c); I.append(i + k); k += len(v)
            out[m] = [np.concatenate(a) for a in (V, N, U, C, I)]
        return out

    def leer(self):
        return not self.p


class Szene:
    def __init__(self):
        self.meshes, self.nodes = {}, []

    def teil(self, name, netz):
        """unique part, kept at its place"""
        if netz.leer(): return
        self.meshes[name] = netz
        self.nodes.append((name, name, None))

    def vorlage(self, key, netz):
        self.meshes[key] = netz

    def setze(self, name, key, x, y, z, rot=0., s=1.):
        self.nodes.append((name, key, (x, y, z, rot, s)))

    def zaehle(self):
        t = {k: m.dreiecke() for k, m in self.meshes.items()}
        return sum(t[k] for _, k, _ in self.nodes), sum(t.values()), len(self.nodes)

    def schreibe(self, pfad):
        bufs, views, accs, mats, texs, imgs, meshes, nodes, mi, off = [], [], [], [], [], [], [], [], {}, 0

        def view(b, target=None):
            nonlocal off
            b = bytes(b); pad = -len(b) % 4
            views.append(dict(buffer=0, byteOffset=off, byteLength=len(b), **({"target": target} if target else {})))
            bufs.append(b + b"\0" * pad); off += len(b) + pad
            return len(views) - 1

        def tex(f):
            for i, im in enumerate(imgs):
                if im["name"] == f: return i
            imgs.append(dict(name=f, mimeType="image/png" if f.endswith("png") else "image/jpeg", bufferView=view(open(os.path.join(TEX, f), "rb").read())))
            texs.append(dict(source=len(imgs) - 1, sampler=0))
            return len(texs) - 1

        def mat(n):
            if n not in mi:
                t, s, r, nk, tint, opt = MAT[n]
                pbr = dict(baseColorFactor=[*[round(float(v), 4) for v in lin(tint)], 1], metallicFactor=.0 if opt != "metall" else .6, roughnessFactor=r)
                m = dict(name="MAT_" + n, pbrMetallicRoughness=pbr)
                if t: pbr["baseColorTexture"] = dict(index=tex(t))
                if nk: m["normalTexture"] = dict(index=tex(t.rsplit(".", 1)[0] + "_n.jpg"), scale=nk)
                if opt == "laub": m.update(alphaMode="MASK", alphaCutoff=.45, doubleSided=True)
                mi[n] = len(mats); mats.append(m)
            return mi[n]

        def acc(a, ct, typ, target, norm=False, mm=False):
            d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a) if typ != "SCALAR" else a.size, type=typ)
            if norm: d["normalized"] = True
            if mm: d["min"], d["max"] = a.min(0)[:3].tolist(), a.max(0)[:3].tolist()
            accs.append(d); return len(accs) - 1

        midx, org, qs = {}, {}, {}
        for key, nz in self.meshes.items():
            data = nz.fertig()
            if not data: continue
            unique = any(k == key and t is None for _, k, t in self.nodes)
            o = np.zeros(3)
            if unique:
                al = np.concatenate([d[0] for d in data.values()]); o = np.round((al.min(0) + al.max(0)) / 2)
            org[key] = o
            qs[key] = max(1 / 2048, max(np.abs(d[0] - o).max() for d in data.values()) / 32700)      # 16-bit positions, node scale restores metres
            prim = []
            for m, (V, N, U, C, I) in data.items():
                V = (V - o) / qs[key]
                V = np.column_stack([np.round(np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)), np.zeros(len(V))]).astype("<i2")
                N = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1)
                N = np.column_stack([np.round(np.clip(N, -1, 1) * 127), np.zeros(len(N))]).astype("i1")
                U = np.stack([U[:, 0], 1 - U[:, 1]], 1)
                U = (np.round(U * 1024) / 1024).astype("<f4")
                C = np.column_stack([np.round(np.clip(C, 0, 1) * 255), np.full(len(C), 255)]).astype("u1")
                rec = np.concatenate([V.view("u1").reshape(len(V), -1), N.view("u1").reshape(len(N), -1), U.view("u1").reshape(len(U), -1), C], 1)
                _, first, inv = np.unique(rec.view(f"V{rec.shape[1]}").ravel(), return_index=True, return_inverse=True)
                order = np.argsort(first); rank = np.empty_like(order); rank[order] = np.arange(len(order))
                first = first[order]; I = rank[inv.ravel()[I]]
                I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
                V, N, U, C = V[first], N[first], U[first], C[first]
                at = dict(POSITION=acc(V, 5122, "VEC3", 34962, mm=True)); views[-1]["byteStride"] = 8
                at["NORMAL"] = acc(N, 5120, "VEC3", 34962, True); views[-1]["byteStride"] = 4
                if MAT[m][0]: at["TEXCOORD_0"] = acc(U, 5126, "VEC2", 34962)
                if (C != 255).any(): at["COLOR_0"] = acc(C, 5121, "VEC4", 34962, True)
                big = len(V) > 65535
                prim.append(dict(attributes=at, indices=acc(I.astype("<u4" if big else "<u2").reshape(-1), 5125 if big else 5123, "SCALAR", 34963), material=mat(m)))
            midx[key] = len(meshes); meshes.append(dict(name=key, primitives=prim))
        for name, key, t in self.nodes:
            if key not in midx: continue
            nd = dict(name=name, mesh=midx[key])
            if t is None:
                o = org[key]; nd["translation"] = [float(o[0]), float(o[2]), float(-o[1])]; nd["scale"] = [float(qs[key])] * 3
            else:
                x, y, z, rot, s = t
                nd["translation"] = [round(float(x), 3), round(float(z), 3), round(float(-y), 3)]
                if rot: nd["rotation"] = [0, round(math.sin(math.radians(rot) / 2), 6), 0, round(math.cos(math.radians(rot) / 2), 6)]
                nd["scale"] = [float(s * qs[key])] * 3
            nodes.append(nd)
        g = dict(asset=dict(version="2.0", generator="Ancient-Cities-3D asien/babylon/skripte", copyright="Terrain synthetic (assumption). Textures: ambientCG (CC0) via asien/priene and procedural. Relief photos: Wikimedia Commons, Mary Harrsch (CC BY 2.0), Osama Shukir Muhammed Amin (CC BY-SA 4.0)."),
                 extensionsUsed=["KHR_mesh_quantization"], extensionsRequired=["KHR_mesh_quantization"],
                 scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, textures=texs, images=imgs,
                 samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=accs, bufferViews=views, buffers=[dict(byteLength=off)])
        j = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode()
        j += b" " * (-len(j) % 4)
        b = b"".join(bufs)
        with open(pfad, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(b)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(b), 0x004E4942) + b)
        return os.path.getsize(pfad)
