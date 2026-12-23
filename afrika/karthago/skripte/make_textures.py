"""Erzeugt nahtlose, prozedurale PBR-Texturen (512 px) für Karthago. Keine Fremdbilder, daher ohne Lizenzfragen.
Ausgabe je Set: <name>_color.jpg, <name>_normal.png, <name>_rough.jpg in ../tex/
Aufruf: python3 make_textures.py   (benötigt numpy und Pillow)"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "tex")
N = 512


def vnoise(rng, cells):
    """Periodisches Wertrauschen (nahtlos), Größe N x N."""
    g = rng.random((cells, cells))
    t = np.arange(N) / N * cells
    i0 = np.floor(t).astype(int); f = t - i0
    f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cells; i0 = i0 % cells
    a = g[np.ix_(i0, i0)]; b = g[np.ix_(i0, i1)]; c = g[np.ix_(i1, i0)]; d = g[np.ix_(i1, i1)]
    fx, fy = f[None, :], f[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(rng, base=4, octaves=5):
    out, amp, tot = np.zeros((N, N)), 1.0, 0.0
    for o in range(octaves):
        out += amp * vnoise(rng, base * 2 ** o); tot += amp; amp *= 0.5
    return out / tot


def normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.stack([-dx, dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)


def save(name, color, height, rough, nstr):
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(np.clip(color, 0, 255).astype(np.uint8)).save(os.path.join(OUT, f"{name}_color.jpg"), quality=88)
    Image.fromarray(normal_from_height(height, nstr)).save(os.path.join(OUT, f"{name}_normal.png"))
    Image.fromarray((np.clip(rough, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, f"{name}_rough.jpg"), quality=88)
    print("ok", name)


def tint(base, t, k):
    """t: 0..1 Graustufe -> Farbe zwischen dunkel (k=0) und hell (k=1) um base (RGB 0..1)."""
    base = np.array(base) * 255
    return base[None, None, :] * (0.82 + 0.3 * t[..., None]) * (0.9 + 0.2 * k[..., None])


def sandstone(rng):
    """Kissenquader (Ashlar) aus Sandstein: 8 Lagen je Kachel, versetzte Stoßfugen, Tonvariation je Block, Meißelspuren."""
    n = fbm(rng, 4, 6); g = fbm(rng, 16, 3)
    rows, row_h = 8, N // 8
    yi = np.arange(N)
    r = yi // row_h                                              # Lage je Zeile
    yy = (yi % row_h) / row_h                                    # Position in der Lage (0..1)
    xb = np.arange(N)[None, :] / N * 4 + 0.5 * (r[:, None] % 2)  # 4 Blöcke je Kachel, jede zweite Lage versetzt
    xx = xb % 1
    joint = (yy[:, None] < 0.04) | (yy[:, None] > 0.96) | (xx < 0.03) | (xx > 0.97)
    blk = rng.random((rows, 8))
    tone = 0.85 + 0.25 * blk[np.broadcast_to(r[:, None], (N, N)), np.floor(xb).astype(int) % 8]
    chisel = (vnoise(rng, 128) > 0.6).astype(float) * 0.08
    h = 0.5 * n + 0.2 * g + 0.22 * (~joint) - 0.25 * joint + chisel
    base = tint((0.79, 0.66, 0.49), n, g)
    col = base * tone[..., None] * np.where(joint[..., None], 0.7, 1.0)
    save("sandstone", col, h, 0.72 + 0.15 * g + 0.1 * joint, 3.0)


def relief(rng):
    """Flachrelief-Platte: gerahmtes Feld mit einem typologischen Wellenband (Mäander-Schema), kein Motiv einer Quelle."""
    n = fbm(rng, 8, 4)
    x = np.arange(N)[None, :] / N; y = np.arange(N)[:, None] / N
    frame = (x < 0.06) | (x > 0.94) | (y < 0.06) | (y > 0.94)
    band = (y > 0.42) & (y < 0.58)
    meander = ((np.floor(x * 16) % 2 == 0) & (np.abs(((y * 16) % 1) - 0.5) < 0.2)).astype(float)
    h = 0.25 * n + 0.45 * frame + 0.35 * band * meander + 0.12 * band
    col = tint((0.80, 0.68, 0.52), n, n) * (1 - 0.05 * frame[..., None])
    save("relief", col, h, 0.7 + 0.1 * n, 4.0)


def marble(rng):
    n = fbm(rng, 3, 5)
    x = np.arange(N)[None, :] / N
    veins = np.abs(np.sin((x * 6 + fbm(rng, 4, 5) * 5) * np.pi))
    v = (veins < 0.04).astype(float) * 0.55 + (veins < 0.10).astype(float) * 0.15
    h = 0.15 * n - 0.1 * v
    col = np.stack([0.92, 0.90, 0.85], -1)[None, None, :] * 255 * (0.97 + 0.04 * n[..., None])
    col = col * (1 - v[..., None] * 0.18)
    save("marble", col, h, 0.32 + 0.1 * n - 0.05 * v, 1.0)


def granite(rng):
    n = fbm(rng, 8, 4)
    speck = vnoise(rng, 128)
    dots = ((speck > 0.72) | (speck < 0.1)).astype(float)
    h = 0.4 * n + 0.2 * dots
    base = np.array([0.60, 0.38, 0.34]) * 255
    col = base[None, None, :] * (0.85 + 0.25 * n[..., None]) * (1 - 0.25 * dots[..., None]) \
          + 25 * dots[..., None] * np.array([1, 1, 1])
    save("granite", col, h, 0.42 + 0.1 * n, 2.0)


def paving(rng):
    bs = 128                                       # Platten 128 px, Fugen 6 px
    y, x = np.mgrid[0:N, 0:N]
    row = (y // bs)
    xo = x + (row % 2) * (bs // 2)                 # versetzter Verband
    bx, by = xo // bs, y // bs
    jitter = rng.random((N // bs + 2, N // bs + 2))
    lx, ly = xo % bs, y % bs
    joint = (lx < 6) | (ly < 6)
    shade = jitter[by % (N // bs + 2), bx % (N // bs + 2)]
    n = fbm(rng, 16, 3)
    h = np.where(joint, -0.8, 0.0) + 0.3 * shade + 0.2 * n
    base = np.array([0.81, 0.77, 0.68]) * 255
    col = base[None, None, :] * (0.86 + 0.2 * shade[..., None]) * (0.92 + 0.1 * n[..., None])
    col = np.where(joint[..., None], col * 0.6, col)
    save("paving", col, h, 0.66 + 0.12 * n - 0.1 * joint, 2.5)


def plaster(rng):
    n = fbm(rng, 6, 4); g = fbm(rng, 24, 2)
    cracks = np.abs(vnoise(rng, 16) - 0.5) < 0.012
    h = 0.25 * n + 0.1 * g - 0.3 * cracks
    col = np.array([0.93, 0.90, 0.85])[None, None, :] * 255 * (0.95 + 0.06 * n[..., None]) * (1 - 0.12 * cracks[..., None])
    save("plaster", col, h, 0.6 + 0.1 * g, 1.5)


def terrain(rng):
    n = fbm(rng, 6, 6); g = fbm(rng, 32, 2)
    h = 0.5 * n + 0.2 * g
    base = np.array([0.80, 0.70, 0.55]) * 255
    col = base[None, None, :] * (0.82 + 0.25 * n[..., None]) * (0.95 + 0.08 * g[..., None])
    save("terrain", col, h, 0.85 - 0.1 * n, 2.0)


def mosaic(rng):
    """Geometrisches Mosaik: 8-px-Steinchen in fester Palette, Rahmenband."""
    pal = np.array([[0.72, 0.23, 0.17], [0.82, 0.62, 0.22], [0.15, 0.35, 0.60], [0.93, 0.90, 0.84], [0.12, 0.12, 0.14]]) * 255
    t = 8
    ty, tx = np.mgrid[0:N // t, 0:N // t]
    idx = rng.integers(0, len(pal), size=(N // t, N // t))
    # Muster: Rauten im Zentrum, Mäander am Rand
    cx, cy = (tx - (N // t) / 2), (ty - (N // t) / 2)
    rhombus = (np.abs(cx) + np.abs(cy)) < (N // t) / 3
    idx[rhombus] = 1
    idx[(np.abs(cx) + np.abs(cy)) < (N // t) / 6] = 0
    border = (tx < 3) | (ty < 3) | (tx > N // t - 4) | (ty > N // t - 4)
    idx[border] = 2
    small = pal[idx]
    col = np.repeat(np.repeat(small, t, 0), t, 1)
    jit = 0.92 + 0.12 * rng.random((N, N))
    col = col * jit[..., None]
    gap = (np.arange(N)[:, None] % t < 1) | (np.arange(N)[None, :] % t < 1)
    col[gap] *= 0.7
    h = np.where(gap, -0.6, 0.0) + 0.1 * jit
    save("mosaic", col, h, np.where(gap, 0.9, 0.35), 2.5)


def fresco(rng):
    """Punisch-römische Wandmalerei: Sockel (Eisenoxidrot), Felder (Ocker/Ägyptischblau), Scheinmarmor, Fries."""
    y, x = np.mgrid[0:N, 0:N]
    n = fbm(rng, 8, 4)
    plaster = np.array([0.93, 0.90, 0.85]) * 255
    col = np.repeat(plaster[None, None, :], N, 0).repeat(N, 1) * (0.96 + 0.05 * n[..., None])
    dado = y >= 430                                             # Sockel unten
    col[dado] = np.array([0.65, 0.23, 0.17]) * 255 * (0.9 + 0.15 * n[dado][:, None])
    band = (y >= 415) & (y < 430)
    col[band] = np.array([0.82, 0.62, 0.22]) * 255
    px = (x // 128) % 2                                         # Felder: abwechselnd Blau und Ocker
    field = (y >= 60) & (y < 410) & (x % 128 > 8) & (x % 128 < 120)
    col[field & (px == 0)] = np.array([0.14, 0.35, 0.62]) * 255 * (0.92 + 0.12 * n[field & (px == 0)][:, None])
    col[field & (px == 1)] = np.array([0.82, 0.62, 0.22]) * 255 * (0.92 + 0.12 * n[field & (px == 1)][:, None])
    frieze = (y >= 20) & (y < 60)                               # Mäanderband oben
    zig = ((x // 16) % 2 == 0) & (np.abs(((y - 20) % 40) - 20) < ((x % 16) + 2))
    col[frieze] = plaster
    col[frieze & zig] = np.array([0.12, 0.12, 0.14]) * 255
    h = 0.15 * n + 0.1 * (field.astype(float)) + 0.1 * (dado.astype(float))
    save("fresco", col, h, 0.6 + 0.1 * n, 1.2)


def quay(rng):
    """Kaiquader des Cothon: 6 Lagen x 2 Blöcke je Kachel (4,6 m) = Quader 2,30 x 0,77 m (Ennabli 1992: 2,30 x 2,20 x 0,75 m)."""
    n = fbm(rng, 4, 6); g = fbm(rng, 16, 3)
    rows, row_h = 6, N // 6
    yi = np.arange(N); r = np.minimum(yi // row_h, rows - 1)
    yy = (yi - r * row_h) / row_h
    xb = np.arange(N)[None, :] / N * 2 + 0.5 * (r[:, None] % 2)
    xx = xb % 1
    joint = (yy[:, None] < 0.03) | (yy[:, None] > 0.97) | (xx < 0.012) | (xx > 0.988)
    blk = rng.random((rows, 4))
    tone = 0.85 + 0.25 * blk[np.broadcast_to(r[:, None], (N, N)), np.floor(xb).astype(int) % 4]
    h = 0.5 * n + 0.2 * g + 0.22 * (~joint) - 0.25 * joint
    col = tint((0.76, 0.64, 0.47), n, g) * tone[..., None] * np.where(joint[..., None], 0.7, 1.0)
    save("quay", col, h, 0.75 + 0.15 * g + 0.1 * joint, 3.0)


def roof_tiles(rng):
    """Dachziegel (tegulae und imbrices): 8 Reihen x 5 Bahnen je Kachel (3 m), Wulst der Deckziegel, Tonvariation."""
    n = fbm(rng, 8, 4)
    y = (np.arange(N)[:, None] / N * 8) % 1; x = (np.arange(N)[None, :] / N * 5) % 1
    row = (np.arange(N)[:, None] / N * 8).astype(int); col = (np.arange(N)[None, :] / N * 5).astype(int)
    rib = np.exp(-((x - 0.5) / 0.09) ** 2)                            # Deckziegel (imbrex) in der Bahnmitte
    step = np.clip((1 - y) * 1.2, 0, 1) * 0.25                         # Überlappung der Reihen
    tone = 0.85 + 0.3 * rng.random((8, 5))[np.broadcast_to(row % 8, (N, N)), np.broadcast_to(col % 5, (N, N))]
    h = 0.6 * rib + step + 0.1 * n
    base = np.array([0.66, 0.36, 0.22])[None, None, :] * 255
    col_ = base * (tone * (0.85 + 0.25 * rib - 0.3 * (y < 0.04)))[..., None] * (0.92 + 0.1 * n[..., None])
    save("dachziegel", col_, h, 0.7 + 0.1 * n, 3.0)


def street_slabs(rng):
    """Römisches Straßenpflaster: unregelmäßige Kalksteinplatten (Voronoi, etwa 0,8-1,2 m bei 4 m Kachel), Fugen."""
    pts = rng.random((22, 2)); pts = np.concatenate([pts + [dx, dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    yy, xx = np.mgrid[0:N, 0:N] / N
    d = np.sqrt((xx[..., None] - pts[:, 0]) ** 2 + (yy[..., None] - pts[:, 1]) ** 2)
    srt = np.sort(d, axis=-1); idx = np.argmin(d, axis=-1) % 22
    joint = (srt[..., 1] - srt[..., 0]) < 0.012
    n = fbm(rng, 8, 4); tone = 0.8 + 0.3 * rng.random(22)[idx]
    h = 0.4 * n + 0.4 * (~joint) - 0.2 * joint
    col_ = np.array([0.72, 0.70, 0.64])[None, None, :] * 255 * (tone * (0.9 + 0.15 * n))[..., None] * np.where(joint[..., None], 0.55, 1.0)
    save("pflaster", col_, h, 0.75 + 0.1 * n + 0.1 * joint, 3.0)


def plaster_colours(rng):
    """Putzfarben der Wohnhäuser: Ocker und helles Rot (Kalkputz mit Erdpigmenten; Farbwahl Annahme)."""
    for name, rgb in (("putz_ocker", (0.86, 0.72, 0.50)), ("putz_rot", (0.80, 0.55, 0.46))):
        n = fbm(rng, 6, 4); g = fbm(rng, 24, 2)
        cracks = np.abs(vnoise(rng, 16) - 0.5) < 0.012
        h = 0.25 * n + 0.1 * g - 0.3 * cracks
        col_ = np.array(rgb)[None, None, :] * 255 * (0.94 + 0.08 * n[..., None]) * (1 - 0.12 * cracks[..., None])
        save(name, col_, h, 0.65 + 0.1 * g, 1.5)


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    for f in (sandstone, relief, marble, granite, paving, plaster, terrain, mosaic, fresco, quay, roof_tiles, street_slabs, plaster_colours):
        f(rng)
