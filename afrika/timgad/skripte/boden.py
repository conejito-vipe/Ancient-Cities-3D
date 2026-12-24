"""Terrain mesh: 5 m around the city, 30 m to 1.5 km, 300 m to 21 km (Copernicus GLO-30). Colours by slope, height and use."""
import numpy as np
import shapely
from shapely.ops import unary_union
from gelaende import ground, umland, FLAT, CF
from kit import Frame
import bauten as B
def farbe(x, y, z, sl, feld=True):
    n = lambda a, b, c: np.sin(x * a + 2.1 * np.sin(y * b + c)) * np.sin(y * a * .8 + 1.7 * np.sin(x * b * 1.3 + c)); c = np.zeros(x.shape + (3,)); g = np.array([[158, 143, 98.], [139, 131, 82], [171, 150, 104], [122, 122, 72]]); u = n(.011, .017, 1.) * .5 + .5; v = n(.031, .023, 4.) * .5 + .5
    c = g[0] * (1 - u)[..., None] + g[1] * u[..., None]; c = c * .72 + (g[2] * (1 - v)[..., None] + g[3] * v[..., None]) * .28
    if feld:                                         # field pattern in the plain (assumption)
        a, b = .9 * x + .43 * y, -.43 * x + .9 * y; k = (np.floor(a / 95) * 7.13 + np.floor(b / 62) * 3.71) % 1; w = np.clip((1068 - z) / 14, 0, 1) * np.clip(1 - sl / .16, 0, 1); f = np.array([[196, 170, 102.], [150, 122, 82], [128, 130, 76]])[(k * 2.999).astype(int)]; c = c * (1 - .5 * w[..., None]) + f * .5 * w[..., None]
    r = np.clip((sl - .22) / .3, 0, 1)[..., None]; c = c * (1 - r) + np.array([150, 134, 112.]) * r; wald = np.clip((z - 1250) / 250, 0, 1)[..., None] * (1 - r * .7); c = c * (1 - .55 * wald) + np.array([74, 88, 56.]) * .55 * wald
    return (np.clip(c, 0, 255) / 255) ** 2.2 * 255
def netz(K, xs, ys, Z, hole=None, name="Gelaende", fels=1.):
    X, Y = np.meshgrid(xs, ys); gy, gx = np.gradient(Z, ys[1] - ys[0], xs[1] - xs[0]); N = np.c_[-gx.ravel(), -gy.ravel(), np.ones(Z.size)]; N /= np.linalg.norm(N, axis=1)[:, None]; C = farbe(X, Y, Z, np.hypot(gx, gy) * fels); h, w = Z.shape; I = np.arange(h * w).reshape(h, w); q = [I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]]; k = np.ones(q[0].shape, bool) if hole is None else ~hole(X[:-1, :-1], Y[:-1, :-1]); a, b, c, d = (v[k] for v in q)
    return X, Y, C, lambda C: K.add(name, "Gelaende" if name == "Gelaende" else name, np.c_[X.ravel(), Y.ravel(), Z.ravel()], N, C.reshape(-1, 3), np.vstack([np.c_[a, b, c], np.c_[a, c, d]]))
def bauen(K, S, blocks):
    xs = np.arange(-600, 480.1, 5.); ys = np.arange(-780, 480.1, 5.); X, Y = np.meshgrid(xs, ys); Z = ground(X, Y)
    pav = unary_union([S["all"], S["walk"]]).buffer(-.3); bau = unary_union(list(blocks) + [f[0] for f in FLAT]); shapely.prepare(pav); shapely.prepare(bau); i1 = shapely.contains_xy(pav, X.ravel(), Y.ravel()).reshape(X.shape); i2 = shapely.contains_xy(bau.buffer(-.5), X.ravel(), Y.ravel()).reshape(X.shape); Z = Z - np.where(i1, .16, .02) - np.where(i2, .22, 0)
    th = shapely.contains_xy(B.TF.rect(-26, 15, -26, 26), X.ravel(), Y.ravel()).reshape(X.shape); Z = np.where(th, np.minimum(Z, 1061.7), Z)
    gx, gy = np.meshgrid(np.arange(-590, 470, 1.25), np.arange(-770, 470, 1.25)); m = shapely.contains_xy(unary_union([S["all"], S["walk"]]), gx.ravel(), gy.ravel()); px, py = gx.ravel()[m], gy.ravel()[m]; soll = ground(px, py) + .02
    for _ in range(5):                               # lower single vertices until no triangle cuts through a street
        i, j = ((py + 780) // 5).astype(int), ((px + 600) // 5).astype(int); u, v = (px + 600) / 5 - j, (py + 780) / 5 - i; a, b, c, d = Z[i, j], Z[i, j + 1], Z[i + 1, j + 1], Z[i + 1, j]; z = np.where(u >= v, a + (b - a) * u + (c - b) * v, a + (c - d) * u + (d - a) * v); e = z - soll; k = e > 0
        if not k.any(): break
        D = np.zeros_like(Z); [np.maximum.at(D, (i[k] + p, j[k] + q), e[k] + .03) for p in (0, 1) for q in (0, 1)]; Z = Z - D
    for k in (0, -1): Z[k] = np.interp(xs, xs[::6], Z[k][::6]); Z[:, k] = np.interp(ys, ys[::6], Z[:, k][::6])
    global CITY; CITY = (xs, ys, Z)
    _, _, C, f = netz(K, xs, ys, Z, fels=.4); core = S["core"].union(S["all"].buffer(6)).union(unary_union(blocks).buffer(4)); shapely.prepare(core); m = shapely.contains_xy(core, X.ravel(), Y.ravel()).reshape(X.shape); C[m] = (np.array([172, 150, 114]) / 255) ** 2.2 * 255; f(C)
    x2 = np.arange(-1500, 1500.1, 30.); y2 = np.arange(-1500, 1500.1, 30.); X2, Y2 = np.meshgrid(x2, y2); Z2 = ground(X2, Y2) - .02; e = np.maximum(abs(X2), abs(Y2)); w = np.clip((e - 1050) / 450, 0, 1); Z2 = Z2 * (1 - w) + umland(np.stack([Y2, X2], -1)) * w; *_, C2, f2 = netz(K, x2, y2, Z2, lambda x, y: (x >= -600) & (x < 480) & (y >= -780) & (y < 480)); f2(C2)
    x3 = np.arange(-21000, 21000.1, 300.); X3, Y3 = np.meshgrid(x3, x3); Z3 = umland(np.stack([Y3, X3], -1)); *_, C3, f3 = netz(K, x3, x3, Z3, lambda x, y: (x >= -1500) & (x < 1500) & (y >= -1500) & (y < 1500), "Umland"); f3(C3)
