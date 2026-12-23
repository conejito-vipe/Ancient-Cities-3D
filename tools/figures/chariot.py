"""Racing and triumphal chariot: curved front, two spoked wheels, pole and yoke. Faces -y."""
import numpy as np


def chariot(horses=4):
    V, F = [], []
    def grid(P, closed=False):
        o = len(V); n, m = len(P), len(P[0]); [V.append(p) for r in P for p in r]
        for i in range(n if closed else n - 1):
            for j in range(m - 1): a, b = o + i * m + j, o + ((i + 1) % n) * m + j; F.append([a, a + 1, b + 1, b])
    def ring(c, r, t, n=28):
        for r0, r1 in ((r, r - t),): grid([[(c + s, r0 * np.cos(a), .42 + r0 * np.sin(a)) for s in (-.03,)] + [(c + .03, r0 * np.cos(a), .42 + r0 * np.sin(a)), (c + .03, r1 * np.cos(a), .42 + r1 * np.sin(a)), (c - .03, r1 * np.cos(a), .42 + r1 * np.sin(a)), (c - .03, r0 * np.cos(a), .42 + r0 * np.sin(a))] for a in np.linspace(0, 2 * np.pi, n, endpoint=False)], True)
    def rod(a, b, r, n=7):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u)
        grid([[tuple(a + (u * np.cos(t) + v * np.sin(t)) * r), tuple(b + (u * np.cos(t) + v * np.sin(t)) * r)] for t in np.linspace(0, 2 * np.pi, n, endpoint=False)], True)
    for c in (-.72, .72):
        ring(c, .42, .06); ring(c, .09, .05)
        for k in range(8): t = np.pi * k / 4; rod((c, .06 * np.cos(t), .42 + .06 * np.sin(t)), (c, .37 * np.cos(t), .42 + .37 * np.sin(t)), .018)
    rod((-.78, 0, .42), (.78, 0, .42), .035)
    box = lambda t, z: (.50 * np.sin(t) * (1 + .06 * (z > .9)), .28 - .72 * max(0, np.cos(t)) ** .8 + .12 * (abs(t) > np.pi / 2) * (abs(t) - np.pi / 2), z)
    ts = np.linspace(-2.1, 2.1, 27); top = lambda t: 1.0 + .22 * max(0, np.cos(t))
    grid([[box(t, .52 + (top(t) - .52) * q) for q in (0, .08, .1, .5, .9, .93, 1)] for t in ts]); grid([[tuple(np.array(box(t, z)) * [.95, .95, 1]) for z in (top(t), .52)] for t in ts])
    for a, b in zip(ts[:-1], ts[1:]): rod(box(a, top(a)), box(b, top(b)), .025, 5)
    grid([[(x * .5, y, .53) for y in (-.42, .5)] for x in (-1, 1)]); rod((0, -.3, .45), (0, -2.9, .95), .035)
    w = .36 * horses; rod((-w * .8, -2.45, 1.32), (w * .8, -2.45, 1.32), .03); rod((0, -2.45, .9), (0, -2.45, 1.32), .025)
    return np.array(V, float), F
