"""Bodenanpassung für die Karthago-Stufen (ohne eigene Wirkung beim Import).

strip():        Band (Straße, Mauer) entlang einer Linie, das in kurzen Abschnitten dem Gelände folgt:
                Oberkante = Gelände + h_top, Unterkante = Gelände - h_bot, links und rechts getrennt abgetastet.
ground_pads():  Ebnet das Höhenraster unter Gebäuden auf deren Unterkante ein (Terrassen), damit nichts schwebt
                oder im Hang steckt. Muss nach allen Objekten und vor dem Geländenetz laufen.
"""
import math

import numpy as np


def strip(name, p, q, width, h_top, h_bot, material, hz, add, step=4.0):
    import bpy
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    n = max(1, int(math.ceil(L / step)))
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    nx, ny = -uy * width / 2, ux * width / 2                          # halbe Breite quer zur Linie
    v, f = [], []
    for k in range(n + 1):
        cx, cy = p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n
        for sx, sy in ((cx + nx, cy + ny), (cx - nx, cy - ny)):      # links, rechts
            g = hz(sx, sy)
            v += [(sx, sy, g - h_bot), (sx, sy, g + h_top)]             # unten, oben
    for k in range(n):
        a, b = 4 * k, 4 * (k + 1)                                     # a+0 lu, a+1 lo, a+2 ru, a+3 ro
        f += [(a + 1, a + 3, b + 3, b + 1),                            # oben
              (a, b, b + 2, a + 2),                                    # unten
              (a, a + 1, b + 1, b),                                    # links
              (a + 2, b + 2, b + 3, a + 3)]                            # rechts
    e = 4 * n
    f += [(0, 2, 3, 1), (e, e + 1, e + 3, e + 2)]                     # Stirnseiten
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return add(name, me, material)


def ground_pads(objects, DEM, X0, Y1, STEP, hz, skip=(), max_above=8.0):
    """Für jedes Objekt, dessen Unterkante höchstens max_above über dem Gelände in seiner Mitte liegt, die Rasterpunkte
    unter seinem Grundriss (plus eine Rasterweite Rand) auf die Unterkante setzen. Bei Überschneidung gewinnt das
    Objekt mit der größten Grundfläche (das Gebäude vor seinen Möbeln), bei Gleichstand die tiefere Unterkante."""
    N = DEM.shape[0]
    best_area = np.zeros_like(DEM); best_z = np.full_like(DEM, np.nan)
    used = 0
    for ob in objects:
        if ob.type != "MESH" or any(s in ob.name for s in skip):
            continue
        ws = [ob.matrix_world @ v.co for v in ob.data.vertices]
        if not ws:
            continue
        xs = [w.x for w in ws]; ys = [w.y for w in ws]
        x0, x1, y0, y1, zb = min(xs), max(xs), min(ys), max(ys), min(w.z for w in ws)
        if zb - hz((x0 + x1) / 2, (y0 + y1) / 2) > max_above:            # Dächer, Obergeschosse
            continue
        area = (x1 - x0) * (y1 - y0)
        j0 = max(0, int(math.floor((x0 - STEP - X0) / STEP))); j1 = min(N - 1, int(math.ceil((x1 + STEP - X0) / STEP)))
        i0 = max(0, int(math.floor((Y1 - y1 - STEP) / STEP))); i1 = min(N - 1, int(math.ceil((Y1 - y0 + STEP) / STEP)))
        if j0 > j1 or i0 > i1:
            continue
        ba = best_area[i0:i1 + 1, j0:j1 + 1]; bz = best_z[i0:i1 + 1, j0:j1 + 1]
        win = (area > ba) | ((area == ba) & ~(bz <= zb))
        ba[win] = area; bz[win] = zb
        used += 1
    m = ~np.isnan(best_z)
    DEM[m] = best_z[m]
    ground_pads.mask = m                                              # bebaute Fläche (für Bodenarten und Bewuchs)
    return used, int(m.sum())
