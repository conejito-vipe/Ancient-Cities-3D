"""Human body for the figures: MakeHuman base mesh, shapes and rig weights (all CC0), posed by linear blend skinning.

Axes as in Blender: x = the figure's left, -y = front, z up, metres. SRC holds the downloaded files (see SOURCES.md)."""
import json
import os

import numpy as np

SRC = os.environ.get("FIG_SRC", "src")
UNI = "-averagemuscle-averageweight"


def rot(axis, deg):
    a = np.array(axis, float); a /= np.linalg.norm(a); t = np.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def load_obj():
    V, G, g = [], {}, None
    for l in open(os.path.join(SRC, "base.obj")):
        if l.startswith("v "):
            V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("g "):
            g = l.split()[1]
        elif l.startswith("f "):
            G.setdefault(g, []).append([int(p.split("/")[0]) - 1 for p in l.split()[1:]])
    return np.array(V), G


def target(name):
    D = np.zeros((19158, 3))
    for l in open(os.path.join(SRC, name + ".target")):
        if l[0] != "#" and l.strip():
            i, x, y, z = l.split(); D[int(i)] = [float(x), float(y), float(z)]
    return D


BASE, GROUPS = load_obj()
RIG = json.load(open(os.path.join(SRC, "default.mhskel")))
WEI = json.load(open(os.path.join(SRC, "default_weights.mhw")))["weights"]
BODY_F = GROUPS["body"]
NB = 13380                                                  # vertices of the skin
EYES = GROUPS["helper-l-eye"] + GROUPS["helper-r-eye"]
ORDER = []


def _order(b):
    if b in ORDER: return
    p = RIG["bones"][b]["parent"]
    if p: _order(p)
    ORDER.append(b)


for _b in RIG["bones"]: _order(_b)


class Body:
    def __init__(s, shape, height):
        """shape = {target: weight}; height in metres"""
        V = BASE.copy()
        for k, w in shape.items(): V += w * target(k)
        V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
        z = V[:NB, 2]; f = height / (z.max() - z.min())
        s.V = (V - [0, 0, z.min()]) * f; s.V[:, 1] -= 0.0
        J = RIG["joints"]
        s.head = {b: s.V[J[d["head"]]].mean(0) for b, d in RIG["bones"].items()}
        s.tail = {b: s.V[J[d["tail"]]].mean(0) for b, d in RIG["bones"].items()}
        s.W = {b: (np.array([i for i, _ in w], int), np.array([x for _, x in w])) for b, w in WEI.items() if w}
        s.sum = np.zeros(len(s.V))
        for i, w in s.W.values(): np.add.at(s.sum, i, w)

    def pose(s, P):
        """P = {bone: 3x3 rotation in body axes, relative to the parent}; '@' = (rotation, offset) of the whole figure"""
        R, T = {}, {}
        for b in ORDER:
            p = RIG["bones"][b]["parent"]; h = s.head[b]
            Rp, Tp = (R[p], T[p]) if p else (np.eye(3), np.zeros(3))
            L = P.get(b)
            if L is None: R[b], T[b] = Rp, Tp
            else: R[b] = Rp @ L; T[b] = Rp @ h + Tp - R[b] @ h
        if "@" in P:
            A, t = P["@"]
            for b in ORDER: R[b], T[b] = A @ R[b], A @ T[b] + t
        O = np.zeros_like(s.V)
        for b, (i, w) in s.W.items(): O[i] += w[:, None] * (s.V[i] @ R[b].T + T[b])
        n = s.sum > 1e-6; O[n] /= s.sum[n, None]; O[~n] = s.V[~n]
        s.R, s.T = R, T
        return O

    def joint(s, b, end="head"):
        return s.R[b] @ (s.head if end == "head" else s.tail)[b] + s.T[b]


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def pose(body, **k):
    """Readable pose. Angles in degrees, L/R = the figure's sides.
    armL=(abduction from hanging, forward swing, inward turn), elbL, legL=(forward, outward), kneeL, footL, spine=(bend, lean, twist), head=(nod, tilt, turn), curl"""
    P = {}
    for S, sg in (("L", 1), ("R", -1)):
        a = body.head["upperarm01." + S]; b = body.tail["upperarm02." + S]; c = body.tail["lowerarm02." + S]
        d = b - a; rest = np.degrees(np.arctan2(sg * d[0], -d[2]))            # present angle away from the body
        ab, fw, tw = k.get("arm" + S, (8, 0, 0))
        clav = max(0, ab - 60) * 0.35
        P["clavicle." + S] = rot(Y, -sg * clav * 0.6)
        ax = d / np.linalg.norm(d)
        P["upperarm01." + S] = rot(X, -fw) @ rot(Y, -sg * (ab - clav * 0.6 - rest)) @ rot(ax, -sg * tw)
        # elbow: hinge perpendicular to upper arm, bends the forearm to the front
        h = np.cross(ax, [0, -1, 0]); e = k.get("elb" + S, 12)
        P["lowerarm01." + S] = rot(h, e)
        fa = (c - b) / np.linalg.norm(c - b)
        P["lowerarm02." + S] = rot(fa, -sg * k.get("roll" + S, 0))
        P["wrist." + S] = rot(h, k.get("wrist" + S, 0))
        cu = k.get("curl" + S, k.get("curl", 15))
        for f in range(1, 6):
            for j in range(1, 4):
                n = f"finger{f}-{j}.{S}"
                if n in RIG["bones"]:
                    fd = body.tail[n] - body.head[n]
                    if f == 1: P[n] = rot(np.cross(fd, [0, -1, -.4]), cu * 0.25)
                    else: P[n] = rot(np.cross(fd, [-sg * 1, 0, -.75]), cu)
        fwd, out = k.get("leg" + S, (0, 3))
        lr = body.tail["upperleg02." + S] - body.head["upperleg01." + S]; r0 = np.degrees(np.arctan2(sg * lr[0], -lr[2]))
        P["upperleg01." + S] = rot(Z, sg * k.get("turn" + S, 6)) @ rot(X, -fwd) @ rot(Y, -sg * (out - r0))
        P["lowerleg01." + S] = rot(X, k.get("knee" + S, 0))
        P["foot." + S] = rot(X, -k.get("foot" + S, 0))
    be, le, tw = k.get("spine", (0, 0, 0))
    for b in ("spine04", "spine03", "spine02", "spine01"): P[b] = rot(X, be / 4) @ rot(Y, le / 4) @ rot(Z, tw / 4)
    n, t, u = k.get("head", (0, 0, 0))
    for b in ("neck01", "neck03", "head"): P[b] = rot(X, n / 3) @ rot(Y, t / 3) @ rot(Z, u / 3)
    P["@"] = (rot(X, k.get("lean", 0)), np.array(k.get("at", (0, 0, 0)), float))
    return P


SHAPES = {
    "man": ({"caucasian-male-young": 1, "universal-male-young-averagemuscle-averageweight": 1}, 1.70),
    "strong": ({"caucasian-male-young": 1, "universal-male-young-maxmuscle-averageweight": .45, "universal-male-young-averagemuscle-averageweight": .55}, 1.76),
    "old": ({"caucasian-male-young": .4, "caucasian-male-old": .6, "universal-male-old-averagemuscle-averageweight": 1}, 1.67),
    "woman": ({"caucasian-female-young": 1, "universal-female-young-averagemuscle-averageweight": 1}, 1.58),
    "child": ({"caucasian-male-child": 1, "universal-male-child-averagemuscle-averageweight": 1}, 1.20),
}


def make(kind): return Body(*SHAPES[kind])
