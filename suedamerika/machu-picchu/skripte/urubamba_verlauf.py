"""Course of the Urubamba around the site, derived from the Copernicus 50 m grid: cheapest path along the valley floor.

Run: python3 -I urubamba_verlauf.py     Out: daten/urubamba_verlauf.json  ([x, y, z m a.s.l.], upstream to downstream)
The course is a computed valley line, not a survey; the river width used in the model (35 m) is an assumption.
"""
import json, os
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten")
Z = np.loadtxt(os.path.join(D, "machu_picchu_umland_50m.asc"), skiprows=6)
n = Z.shape[0]
low = Z.min()
cost = np.exp((Z - low) / 25.0)
idx = np.arange(n * n).reshape(n, n)
r, c, w = [], [], []
for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
    a = idx[: n - di, max(0, -dj): n - max(0, dj)]
    b = idx[di:, max(0, dj): n + min(0, dj)]
    v = (cost.ravel()[a] + cost.ravel()[b]) / 2 * np.hypot(di, dj)
    r += [a.ravel(), b.ravel()]; c += [b.ravel(), a.ravel()]; w += [v.ravel()] * 2
G = coo_matrix((np.concatenate(w), (np.concatenate(r), np.concatenate(c))), shape=(n * n,) * 2).tocsr()
edge = np.zeros((n, n), bool); edge[[0, -1], :] = edge[:, [0, -1]] = True
out = idx[edge][Z[edge].argmin()]                                    # outlet: lowest point of the border
i, j = np.unravel_index(out, (n, n))
east = np.zeros((n, n), bool); east[:, -1] = True
src = idx[east][Z[east].argmin()]                                    # inlet: lowest point of the east border (the river comes from Cusco)
_, pred = dijkstra(G, indices=src, return_predecessors=True)
path = [out]
while path[-1] != src:
    path.append(pred[path[-1]])
path = path[::-1]
P = np.array([(-3000 + 50 * (q % n), 3000 - 50 * (q // n), Z.ravel()[q]) for q in path], float)
S = gaussian_filter1d(P, 1.5, axis=0, mode="nearest")
S[:, 2] = np.minimum.accumulate(gaussian_filter1d(P[:, 2], 4, mode="nearest"))
json.dump([[round(float(v), 1) for v in q] for q in S], open(os.path.join(D, "urubamba_verlauf.json"), "w"))
print(len(S), "points", S[0], S[-1])
