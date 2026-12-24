"""Building parts for Timgad on top of kit.py. Frames: a along the azimuth, b to the right. First lines after bauten.py of Pompeii."""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from gelaende import ground, g1, gz
from kit import Frame, polys
KALK, SAND, SANDD, PUTZ, TILE, MARM, HOLZ, ROT, BLAU, ZIEG = "#dccfb3", "#c9ab7c", "#b0936a", "#ddcfb4", "#bf7f5a", "#ebe6dc", "#6e4b2e", "#9a4030", "#aaaba6", "#b8765a"
DUNKEL = "#2b2520"
def arch(x0, x1, z0, h, n=12):
    r = (x1 - x0) / 2; m = (x0 + x1) / 2; zs = z0 + h - r
    return Polygon([(x0, z0), (x1, z0)] + [(m + r * math.cos(math.pi * i / n), zs + r * math.sin(math.pi * i / n)) for i in range(n + 1)])
def bx(K, n, mat, F, a0, a1, b0, b1, z0, z1, col, bottom=False, top=None): K.prism(n, mat, F.rect(a0, a1, b0, b1), z0, z1, col, top=top, bottom=bottom)
def wall(K, n, mat, F, a0, b0, a1, b1, z0, z1, th, col, holes=(), off=0.):
    p0, p1 = F.xy(a0, b0), F.xy(a1, b1); s = box(0, z0, math.dist(p0, p1), z1)
    K.panel(n, mat, p0, p1, s.difference(unary_union(list(holes))) if holes else s, th, col, off)
def stairs(K, n, mat, F, a0, a1, b0, b1, z0, z1, col, k=None):
    """steps rising from a1 (low) to a0 (high)"""
    k = k or max(1, round((z1 - z0) / .2))
    for i in range(k): x = a0 + (a1 - a0) * (k - i) / k; bx(K, n, mat, F, min(a0, x), max(a0, x), b0, b1, z0 + (z1 - z0) * i / k - (0 if i else .4), z0 + (z1 - z0) * (i + 1) / k, col)
def gable(K, n, F, a0, a1, b0, b1, z, over=.5, pitch=.3, tmat="putz", tcol=PUTZ, col=TILE):
    m = (b0 + b1) / 2; w = (b1 - b0) / 2; zr = z + pitch * w
    for sg in (-1, 1): K.plane_roof(n + "_Dach", F.rect(a0 - over, a1 + over, *sorted((m, m + sg * (w + over)))), lambda x, y, sg=sg: zr - pitch * sg * (F.inv(x, y)[1] - m), col, .16)
    for a in (a0 + .1, a1 - .1):
        q = [F.p(a, b0, z), F.p(a, b1, z), F.p(a, m, zr - .1)]; K.face(n + "_Dachgiebel", tmat, q, tcol); K.face(n + "_Dachgiebel", tmat, q[::-1], tcol)
    K.prism(n + "_Dach", "dach", F.rect(a0 - over, a1 + over, m - .16, m + .16), zr - .1, zr + .12, col)
    return zr
def entab(K, n, F, a0, a1, b0, b1, z, h, w, col=KALK, mat="kalk"):
    R = lambda e: F.rect(a0 - e, a1 + e, b0 - e, b1 + e); I = R(-w / 2)
    K.prism(n, mat, R(w / 2).difference(I), z, z + h * .4, col, bottom=True); K.prism(n, mat, R(w / 2 - .05).difference(I), z + h * .4, z + h * .78, col); K.prism(n, mat, R(w / 2 + .3).difference(I), z + h * .78, z + h, col, bottom=True)
def beam(K, n, F, a0, a1, b, z, h, w, col=KALK, mat="kalk"):
    bx(K, n, mat, F, a0, a1, b - w / 2, b + w / 2, z, z + h * .7, col, True); bx(K, n, mat, F, a0 - .08, a1 + .08, b - w / 2 - .1, b + w / 2 + .1, z + h * .7, z + h, col, True)
def stoa(K, n, F0, p, q, depth, nc, h, d, order, z, col=KALK, floor=.35, back=None, roof=True, step=None, eh=None, mat="kalk", pitch=.24, fcol=BLAU, ends=0., drop=1.2):
    """colonnade from p to q (frame coordinates), hall on the right; z = ground level (number) in front; back = wall colour"""
    A, B = F0.xy(*p), F0.xy(*q); l = math.dist(A, B); S = Frame(*A, math.degrees(math.atan2(B[0] - A[0], B[1] - A[1]))); eh = eh or .13 * h + .1; f = z + floor
    bx(K, n, "pflaster", S, -.4, l + .4, -.45, depth, z - drop, f, fcol)
    if floor > .3: bx(K, n, "kalk", S, -.75, l + .75, -.8, -.45, z - drop, z + floor / 2, "#cdc6b6")
    for i in range(nc): x, y = S.xy(l * i / (nc - 1), 0); K.column(order, h, d, x, y, f, S.rot, col, None, n, mat)
    beam(K, n, S, -d / 2, l + d / 2, 0, f + h, eh, d * .95, col, mat); zt = f + h + eh; hi = zt + pitch * depth
    if back: wall(K, n, "putz", S, 0, depth, l, depth, z - drop, hi - .02, .4, back, off=-.0)
    if roof: K.plane_roof(n + "_Dach", S.rect(-ends - .3, l + ends + .3, -.55, depth + .1), lambda x, y: zt + .16 + pitch * (S.inv(x, y)[1] + 0), TILE, .14)
    return S, l, hi
def tuer(K, n, S, a, b, z, w=1.3, h=2.5, side=1, col=HOLZ):
    """closed wooden door leaf with stone frame on a wall face at b; side = +1: outside is +b"""
    import pruefung; dz = z - g1(*S.xy(a, b + side * .9)); k = math.ceil(dz / .2 - .3) if .28 < dz < 2.4 else 0
    for i in range(1, k): t = tuple(sorted((b, b + side * (.35 + .3 * (k - i))))); bx(K, n, "kalk", S, a - w / 2 - .25, a + w / 2 + .25, *t, z - dz - .4, z - dz + dz * i / k, KALK)
    if k: bx(K, n, "kalk", S, a - w / 2 - .25, a + w / 2 + .25, *tuple(sorted((b, b + side * .35))), z - dz - .4, z, KALK)
    pruefung.TUEREN.append((*S.xy(a, b), z, w, side * S.v[0], side * S.v[1], n, k))
    o = lambda t: tuple(sorted((b, b + side * t)))
    bx(K, n, "holz", S, a - w / 2, a + w / 2, *o(.05), z, z + h, col); bx(K, n, "kalk", S, a - w / 2 - .22, a - w / 2, *o(.1), z, z + h, KALK); bx(K, n, "kalk", S, a + w / 2, a + w / 2 + .22, *o(.1), z, z + h, KALK); bx(K, n, "kalk", S, a - w / 2 - .3, a + w / 2 + .3, *o(.14), z + h, z + h + .28, KALK, True)
def fenster(K, n, S, a, b, z, w=.7, h=.9, side=1):
    import pruefung
    if g1(*S.xy(a, b + side * .7)) > z - .8: return
    pruefung.FENSTER.append((*S.xy(a, b), z, side * S.v[0], side * S.v[1], n))
    o = lambda t: tuple(sorted((b, b + side * t)))
    bx(K, n, "holz", S, a - w / 2, a + w / 2, *o(.02), z, z + h, DUNKEL); bx(K, n, "kalk", S, a - w / 2 - .12, a + w / 2 + .12, *o(.07), z - .12, z, KALK, True); bx(K, n, "holz", S, a - .03, a + .03, *o(.05), z, z + h, "#5a4a3a")
def saal(K, n, F, L, W, z, h, col=SAND, mat="sandstein", doors=(), fen=0, fz=None, pitch=.32, th=.7, pil=0, drop=1.5, roof=True, dw=2., dh=3.6, fw=1.1, fh=1.8):
    """rectangular hall centred on F, length L along a; doors = [(side, pos)] with side in a0 a1 b0 b1; fen = windows per long side"""
    a, b = L / 2, W / 2; S = {"b0": (Frame(*F.xy(a, -b), F.az + 180), L), "b1": (Frame(*F.xy(-a, b), F.az), L), "a0": (Frame(*F.xy(-a, -b), F.az + 90), W), "a1": (Frame(*F.xy(a, b), F.az - 90), W)}
    K.prism(n, mat, F.rect(-a, a, -b, b).difference(F.rect(-a + th, a - th, -b + th, b - th)), z - drop, z + h, col); K.flat(n, "pflaster", F.rect(-a + th, a - th, -b + th, b - th), z + .03, BLAU)
    bx(K, n, mat, F, -a - .12, a + .12, -b - .12, b + .12, z - drop, z + .5, SANDD); K.prism(n, "kalk", F.rect(-a - .2, a + .2, -b - .2, b + .2).difference(F.rect(-a + th, a - th, -b + th, b - th)), z + h, z + h + .35, KALK, bottom=True)
    for s, p in doors: q, l = S[s]; tuer(K, n, q, l / 2 + p, .12 if False else .12, z, dw, min(dh, h * .6))
    for s in ("b0", "b1"):
        q, l = S[s]
        for i in range(fen): fenster(K, n, q, l * (i + .5) / fen, 0, z + (fz or h - fh - .7), fw, fh)
        for i in range(pil + 1 if pil else 0): bx(K, n, "kalk", q, max(0, l * i / pil - .28), min(l, l * i / pil + .28), 0, .2, z, z + h, KALK)
    if roof: gable(K, n, F, -a, a, -b, b, z + h + .35, .55, pitch, mat, col)
    return S
def temple(K, n, F, L, W, z, ph, nf, sides, h, d, cella, col=KALK, extra=(), door=2.4, pitch=.42, base=KALK):
    """podium temple without stairs, front at a = +L/2; cella = (a0, a1, half width); sides = a positions of side columns"""
    f, w = L / 2, W / 2; e = d * .8; bx(K, n, "sandstein", F, -f - .2, f + .1, -w - .2, w + .2, z - 1.5, z + .5, SANDD); bx(K, n, "sandstein", F, -f, f, -w, w, z + .5, z + ph - .35, base); bx(K, n, "kalk", F, -f - .2, f + .2, -w - .2, w + .2, z + ph - .35, z + ph, col, True)
    zz = z + ph; bf = w - e; pts = [(f - e, -bf + 2 * bf * i / (nf - 1)) for i in range(nf)] + [(a, s * bf) for a in sides for s in (-1, 1)] + list(extra)
    for a, b in pts: x, y = F.xy(a, b); K.column("korinthisch", h, d, x, y, zz, F.rot, col, None, n, "kalk")
    c0, c1, cw = cella; zc = zz + h; th = min(.9, .1 * h)
    for q in ((c0, cw, c0, -cw), (c0, -cw, c1, -cw), (c1, cw, c0, cw)): wall(K, n, "kalk", F, *q, zz, zc, th, "#e2d6bd", off=0)
    dh = min(h * .7, door * 2); wall(K, n, "kalk", F, c1, -cw, c1, cw, zz, zc, th, "#e2d6bd", [box(cw - door / 2, zz - .1, cw + door / 2, zz + dh)])
    for s in (-1, 1): K.panel(n, "holz", F.xy(c1 - th, s * door / 2), F.xy(c1 - th - door / 2 * .92, s * (door / 2 + .1)), box(0, zz + .02, door / 2, zz + dh - .05), .1, HOLZ)
    K.flat(n, "pflaster", F.rect(c0, c1, -cw, cw), zz + .02, "#cfc9bd"); eh = h * .2; ib = -f + e if sides else c0
    entab(K, n, F, ib, f - e, -bf, bf, zc, eh, d * .95, col); K.flat(n + "_Dachdecke", "holz", F.rect(ib, f - e, -bf, bf), zc + eh * .3, "#8b6f50", up=False)
    gable(K, n, F, ib - .3, f - e + .3, -bf - .3, bf + .3, zc + eh, .35, pitch, "kalk", col); return zz
def cavea(K, n, F, r0, bands, z, amin, amax, col=KALK, nseg=40, wedges=6, mat="kalk", clip=None):
    r, zz = r0, z; ang = [math.radians(amin + (amax - amin) * i / nseg) for i in range(nseg + 1)]; pt = lambda r, w: F.xy(r * math.cos(w), r * math.sin(w))
    for rows, dp, dh, land in bands:
        for i in range(rows + 1):
            d, hh = (land, 0) if i == rows else (dp, dh)
            if d <= 0: continue
            zz += hh
            for a, b in zip(ang, ang[1:]):
                q = Polygon([pt(r, a), pt(r + d, a), pt(r + d, b), pt(r, b)]); q = q.intersection(clip) if clip else q
                for g in polys(q): K.flat(n, mat, g, zz, col)
                p0, p1 = pt(r, a), pt(r, b)
                if hh and (not clip or clip.contains(LineString([p0, p1]))): K.face(n, mat, [(*p0, zz - hh), (*p1, zz - hh), (*p1, zz), (*p0, zz)], "#c9bda4")
            if hh and rows > 3:
                for k in range(1, wedges):
                    w = math.radians(amin + (amax - amin) * k / wedges); u = .4 / r; g = Polygon([pt(r - dp * .5, w - u), pt(r, w - u), pt(r, w + u), pt(r - dp * .5, w + u)]); K.prism(n, mat, g, zz - hh, zz - hh / 2, "#b9ad95")
            r += d
    return r, zz
def tonne(K, n, F, a0, a1, b0, b1, z, h, col="#5b5a58", wcol=SAND, base=None, mat="mosaik"):
    """barrel vault with walls below from base to z, windows in the end walls"""
    if base is not None: bx(K, n, "ziegel", F, a0, a1, b0, b1, base, z, wcol)
    K.vault(n + "_Dach", mat, F, a0, a1, b0, b1, z, col, h, 14); K.prism(n, "kalk", F.rect(a0 - .15, a1 + .15, b0 - .15, b1 + .15).difference(F.rect(a0 + .2, a1 - .2, b0 + .2, b1 - .2)), z - .3, z + .05, KALK, bottom=True)
    m = (b0 + b1) / 2; r = min((b1 - b0) * .28, h * .7)
    for a, s in ((a0, -1), (a1, 1)):                 # half-round thermal windows
        g = [(m + r * math.cos(math.pi * i / 10), z + .25 + r * math.sin(math.pi * i / 10)) for i in range(11)]; q = [F.p(a + s * .04, b, zz) for b, zz in g]; K.face(n, "holz", q if s < 0 else q[::-1], "#3a3f42")
def bogenbau(K, n, F, W, T, z, H, op, col=SAND, mat="sandstein", cols=(), hc=5.7, d=.65, ped=1.4, attic=1.5, niches=()):
    """gate or arch: passage along a, width W along b, openings [(b centre, w, h)], detached columns at b positions on both fronts"""
    p0, p1 = F.xy(T / 2, -W / 2), F.xy(T / 2, W / 2); s = box(0, z - 1, W, z + H - attic).difference(unary_union([arch(b - w / 2 + W / 2, b + w / 2 + W / 2, z - 1.1, h + 1.1) for b, w, h in op] + [box(b - w / 2 + W / 2, z + zz, b + w / 2 + W / 2, z + zz + h) for b, w, zz, h in ()]))
    K.panel(n, mat, p0, p1, s, T, col, -T); zt = z + H - attic; fl = .8 if cols else .25
    if cols:
        ze = z + ped + hc
        for b in cols:
            for sg in (-1, 1): bx(K, n, "sandstein", F, *sorted((sg * T / 2, sg * (T / 2 + 1.35))), b - .55, b + .55, z - 1, z + ped, "#d0a86a"); K.column("korinthisch", hc, d, *F.xy(sg * (T / 2 + .75), b), z + ped, F.rot, KALK, None, n, "kalk"); bx(K, n, "kalk", F, *sorted((sg * T / 2, sg * (T / 2 + .14))), b - d / 2, b + d / 2, z + ped, ze, KALK)
            for sg in (-1, 1): bx(K, n, "kalk", F, *sorted((sg * T / 2, sg * (T / 2 + 1.15))), b - .45, b + .45, ze, ze + 1.0, KALK, True); bx(K, n, "kalk", F, *sorted((sg * T / 2, sg * (T / 2 + 1.4))), b - .65, b + .65, ze + 1.0, ze + 1.35, KALK, True)
        for sg in (-1, 1): bx(K, n, "kalk", F, *sorted((sg * T / 2, sg * (T / 2 + .2))), -W / 2 - .1, W / 2 + .1, ze, ze + 1.35, KALK, True)
    for b, w, h in op:                              # archivolts
        for sg in (-1, 1):
            r0 = w / 2; zs = z + h - r0; g = [F.xy(0, 0)]; q = lambda r, t: (F.p(sg * (T / 2 + .1), b + r * math.cos(t), zs + r * math.sin(t)))
            for i in range(12): t, u = math.pi * i / 12, math.pi * (i + 1) / 12; f = [q(r0, t), q(r0 + .45, t), q(r0 + .45, u), q(r0, u)]; K.face(n, "kalk", f if sg < 0 else f[::-1], KALK)
            for sb in (-1, 1): bx(K, n, "kalk", F, *sorted((sg * T / 2, sg * (T / 2 + .1))), *sorted((b + sb * r0, b + sb * (r0 + .45))), z, zs, KALK)
    for b, w, zz, h in niches:
        for sg in (-1, 1):
            f = [F.p(sg * (T / 2 + .03), b - w / 2, z + zz), F.p(sg * (T / 2 + .03), b + w / 2, z + zz), F.p(sg * (T / 2 + .03), b + w / 2, z + zz + h), F.p(sg * (T / 2 + .03), b - w / 2, z + zz + h)]; K.face(n, "putz", f if sg < 0 else f[::-1], "#7d6c55")
            bx(K, n, "kalk", F, *sorted((sg * T / 2, sg * (T / 2 + .6))), b - w / 2 - .45, b + w / 2 + .45, z + zz - .25, z + zz, KALK, True); bx(K, n, "kalk", F, *sorted((sg * T / 2, sg * (T / 2 + .5))), b - w / 2 - .4, b + w / 2 + .4, z + zz + h, z + zz + h + .25, KALK, True)
            for sb in (-1, 1): K.column("korinthisch", h, .2, *F.xy(sg * (T / 2 + .35), b + sb * (w / 2 + .2)), z + zz, F.rot, "#a4513f", None, n, "marmor")
    bx(K, n, "kalk", F, -T / 2 - .3, T / 2 + .3, -W / 2 - .3, W / 2 + .3, zt - .35, zt, KALK, True); bx(K, n, mat, F, -T / 2 + .1, T / 2 - .1, -W / 2 + .1, W / 2 - .1, zt, z + H - .25, col); bx(K, n, "kalk", F, -T / 2 - .1, T / 2 + .1, -W / 2 - .1, W / 2 + .1, z + H - .25, z + H, KALK, True)
def halbring(F, r0, r1, a0, a1, n=24): return Polygon(F.ell(0, 0, r0, r0, n, math.radians(a0), math.radians(a1)) + F.ell(0, 0, r1, r1, n, math.radians(a0), math.radians(a1))[::-1])
def becken(K, n, F, a0, a1, b0, b1, z, tief=1., rand=.35, col=KALK):
    g = F.rect(a0, a1, b0, b1); K.prism(n, "kalk", g.buffer(rand, join_style="mitre").difference(g), z - 1.2, z + .5, col); K.flat(n + "_Wasser", "wasser", g, z + .28, "#3a6f78")
