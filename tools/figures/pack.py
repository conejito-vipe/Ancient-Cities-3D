"""Packs the simulated figures for the browser: three levels of detail, baked soft shadow, 16-bit coordinates.
python3 pack.py <dir with .pkl> <out dir>  ->  walker.bin (avatar and passers-by), people.bin, statues.bin (gzip)"""
import gzip
import json
import pickle
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree

import chariot as CH
import horse as H
import people as P

IN, OUT = sys.argv[1:3]
rng = np.random.default_rng(5); d = rng.normal(size=(40, 3)); DIRS = d / np.linalg.norm(d, axis=1)[:, None]


def merge(parts):
    """-> V (frames, n, 3), F, colour, mask, N (frames, n, 3)"""
    clean = []; k_ = 0; parts = list(parts)
    for i, (v, f, c, q) in enumerate(parts):                    # upper garments a little further out
        if (q == 2).mean() > .9 and v.ndim == 2: k_ += 1; parts[i] = (v + P.normals(v, f) * (.006 + .007 * k_), f, c, q)
    outer = [(p[0], p[1]) for p in parts if (p[3] == 2).mean() > .9]
    for v, f, k, q in parts:                                   # drop hidden inner cloth and vertices without faces
        ok = np.ones(len(k), bool)
        if outer and v.ndim == 2 and (q == 1).mean() > .5: ok = P.grow(P.visible(v, f, outer, reach=.09), f, 1)
        f = [t for t in f if all(ok[i] for i in t)]; u = np.unique([i for t in f for i in t]); m_ = {int(a): i for i, a in enumerate(u)}
        clean.append((v[:, u] if v.ndim == 3 else v[u], [[m_[i] for i in t] for t in f], k[u], q[u]))
    parts = clean; fr = max(len(p[0]) if p[0].ndim == 3 else 1 for p in parts); V, N, F, c, m = [], [], [], [], []; o = 0
    for v, f, k, q in parts:
        v = v if v.ndim == 3 else np.repeat(v[None], fr, 0); V.append(v); N.append(np.stack([P.normals(x, f) for x in v])); F += [[i + o for i in t] for t in f]; c.append(k); m.append(q); o += v.shape[1]
    return np.concatenate(V, 1), F, np.concatenate(c), np.concatenate(m), np.concatenate(N, 1)


def ao(V, F, N, reach=.55):
    t = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(q) for q in F]); out = np.ones(len(V))
    for i in range(len(V)):
        n = N[i]; h = 0; w = 0; p = Vector(V[i] + n * .006)
        for d in DIRS:
            k = d @ n
            if k < .08: continue
            w += k
            if t.ray_cast(p, Vector(d), reach)[0]: h += k
        out[i] = 1 - .66 * h / max(w, 1e-6)
    E = np.unique(np.sort(np.array([(q[i], q[(i + 1) % len(q)]) for q in F for i in range(len(q))]), 1), axis=0); dg = np.bincount(E.ravel(), minlength=len(V))
    for _ in range(3): s = np.zeros(len(V)); np.add.at(s, E[:, 0], out[E[:, 1]]); np.add.at(s, E[:, 1], out[E[:, 0]]); out = .4 * out + .6 * s / np.maximum(dg, 1)
    return out


def fewer(V, F, tris):
    """Collapses edges and snaps the result to original vertices, so colours, normals and frames carry over"""
    n0 = sum(len(q) - 2 for q in F); me = bpy.data.meshes.new("d"); me.from_pydata([tuple(v) for v in V], [], F); o = bpy.data.objects.new("d", me); bpy.context.scene.collection.objects.link(o)
    md = o.modifiers.new("t", "TRIANGULATE")
    if n0 > tris: md = o.modifiers.new("d", "DECIMATE"); md.ratio = tris / n0; md.use_collapse_triangulate = True
    q = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; W = np.array([v.co for v in q.vertices]); T = np.array([p.vertices[:] for p in q.polygons]); bpy.data.objects.remove(o)
    near = cKDTree(V).query(W)[1]; T = near[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; u, inv = np.unique(T, return_inverse=True); return u, inv.reshape(-1, 3)


class Pack:
    def __init__(s): s.h, s.b, s.o = {}, [], 0

    def arr(s, a):
        r = a.tobytes(); r += b"\0" * (-len(r) % 4); p = s.o; s.b.append(r); s.o += len(r); return p

    def add(s, name, parts, tris):
        V, F, c, m, N = merge(parts); a = ao(V[0], F, N[0]); lo, hi = V.min((0, 1)), V.max((0, 1)); sc = float((hi - lo).max() / 65000); L = []
        for t in tris:
            u, T = fewer(V[0], F, t); pos = np.round((V[:, u] - (lo + hi) / 2) / sc).astype(np.int16)
            pos = np.concatenate([pos[..., [0]], pos[..., [2]], -pos[..., [1]], np.repeat(m[u][None, :, None], len(V), 0).astype(np.int16)], -1); n = N[:, u]; n = np.concatenate([n[..., [0]], n[..., [2]], -n[..., [1]], n[..., [0]] * 0], -1)
            col = np.concatenate([np.clip(c[u], 0, 1), a[u, None]], 1); L.append(dict(n=len(u), t=len(T), p=s.arr(pos), m=s.arr(np.round(n * 127).astype(np.int8)), c=s.arr(np.round(col * 255).astype(np.uint8)), i=s.arr(T.astype(np.uint16))))
        ce = (lo + hi) / 2; s.h[name] = dict(f=len(V), s=sc, c=[round(float(x), 4) for x in (ce[0], ce[2], -ce[1])], h=round(float(hi[2]), 3), lod=L); print(name, [x["t"] for x in L], flush=True)

    def save(s, f):
        j = json.dumps(s.h, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); raw = np.uint32(len(j)).tobytes() + j + b"".join(s.b); open(f, "wb").write(gzip.compress(raw, 9)); print(f, round(len(gzip.compress(raw, 9)) / 1e6, 2), "MB")


load = lambda n: pickle.load(open(f"{IN}/{n}.pkl", "rb"))
sel = sys.argv[3:] or ["walker", "people", "statues"]
if "walker" in sel:
    p = Pack(); p.add("geht_mann", load("geht_mann"), [9000, 2200, 500]); p.save(f"{OUT}/walker.bin")
if "people" in sel:
    p = Pack()
    for n in ("geht_frau", "geht_mann2"): p.add(n, load(n), [3600, 1200, 350])
    for n in ("mann_tunika", "mann_zeigt", "mann_toga", "alter_toga", "frau_palla", "frau_stola", "kind", "sitz_mann", "sitz_frau", "jubel"): p.add(n, load(n), [8000, 2000, 320])
    p.save(f"{OUT}/people.bin")
if "statues" in sel:
    p = Pack(); one = lambda V, F: (V, F, np.ones((len(V), 3)), np.zeros(len(V), int)); mv = lambda q, off: [(v + off, f, c, m) for v, f, c, m in q]
    def hr(pose, off=(0, 0, 0)): V, F, q, sad = H.horse(pose); return one(V + off, F), sad
    for n in ("st_toga", "st_panzer", "st_goettin"): p.add(n, load(n), [14000, 3000, 450])
    h, sad = hr("walk"); r = load("reiter"); hip = np.array([0, .02, .93]); p.add("st_reiter", [h] + mv(r, np.array([0, sad[1] + .10, sad[2] - hip[2] + .02])), [22000, 5000, 700])
    q = []; poses = ("walk", "stand", "walk", "stand"); [q.append(hr(poses[i], (x, -2.05, 0))[0]) for i, x in enumerate((-1.14, -.38, .38, 1.14))]; q.append(one(*CH.chariot())); q += mv(load("lenker"), np.array([0, .12, .55])); p.add("st_quadriga", q, [42000, 9000, 1200])
    p.save(f"{OUT}/statues.bin")
