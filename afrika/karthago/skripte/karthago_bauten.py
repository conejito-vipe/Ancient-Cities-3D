"""Bauteile für den Detail-Standard (tools/DETAIL_STANDARD.md): Bögen, Arkadenjoche, Kreisring-Segmente, Straßenprofil,
Vorlagen für Instanzen. Kein eigener Effekt beim Import; Blender-Objekte nur über die übergebenen Hilfsfunktionen."""
import math


def _bm_box(bm, cx, cy, cz, sx, sy, sz):
    import bmesh
    from mathutils import Matrix
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)))


def arch_bay_mesh(name, bay_w, open_w, h_st, storeys, depth, material, project_uv, slices=8, vous=9):
    """Arkadenjoch: je Geschoss zwei halbe Pfeiler, Rundbogen (Öffnung bis zum Kämpfer rechteckig, darüber in Scheiben
    angenähert), Bogenstirn aus Keilsteinen und Gesimsband. Lokal: x quer, y Wandtiefe (Außenseite -y), z oben."""
    import bpy, bmesh
    bm = bmesh.new()
    r = open_w / 2; pier = (bay_w - open_w) / 2
    for s in range(storeys):
        z0 = s * h_st; hs = h_st - r - 1.2                               # Kämpferhöhe, 1,2 m Band über dem Scheitel
        for sg in (-1, 1):                                              # Pfeiler bis zur Geschossoberkante
            _bm_box(bm, sg * (open_w / 2 + pier / 2), 0, z0 + h_st / 2, pier, depth, h_st)
        for j in range(slices):                                         # Bogenzwickel in Scheiben
            za, zb = hs + r * j / slices, hs + r * (j + 1) / slices
            half = math.sqrt(max(0.0, r * r - ((za + zb) / 2 - hs) ** 2))
            wpc = r - half
            if wpc > 0.02:
                for sg in (-1, 1):
                    _bm_box(bm, sg * (half + wpc / 2), 0, z0 + (za + zb) / 2, wpc, depth, zb - za)
        _bm_box(bm, 0, 0, z0 + hs + r + 0.6, open_w, depth, 1.2)          # Wand über dem Bogenscheitel
        for k in range(vous):                                           # Keilsteine der Bogenstirn (außen, 0,15 m vor)
            a = math.pi * (k + 0.5) / vous
            vx, vz = (r + 0.25) * math.cos(a), hs + (r + 0.25) * math.sin(a)
            bmesh.ops.create_cube(bm, size=1.0, matrix=__import__("mathutils").Matrix.Translation((vx, -depth / 2 - 0.08, z0 + vz))
                                  @ __import__("mathutils").Matrix.Rotation(-(a - math.pi / 2), 4, "Y")
                                  @ __import__("mathutils").Matrix.Diagonal((math.pi * (r + 0.25) / vous * 0.92, 0.18, 0.5, 1)))
        _bm_box(bm, 0, -0.15, z0 + h_st - 0.2, bay_w, depth + 0.3, 0.4)  # Gesimsband
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if "tile" in material: project_uv(me, material["tile"])
    me.materials.append(material)
    return me


def arch_ring_mesh(name, r, thick, material, project_uv, vous=11):
    """Bogenstirn (Halbkreis aus Keilsteinen) für Blendbögen über Fenstern. Lokal: x quer, Bogen in der x-z-Ebene."""
    import bpy, bmesh
    from mathutils import Matrix
    bm = bmesh.new()
    for k in range(vous):
        a = math.pi * (k + 0.5) / vous
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((r + thick / 2) * math.cos(a), 0, (r + thick / 2) * math.sin(a)))
                              @ Matrix.Rotation(-(a - math.pi / 2), 4, "Y") @ Matrix.Diagonal((math.pi * (r + thick / 2) / vous * 0.92, 0.3, thick, 1)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if "tile" in material: project_uv(me, material["tile"])
    me.materials.append(material)
    return me


def arc_ring(name, cx, cy, r_in, r_out, z0, h, a0, a1, material, add, seg=48):
    """Kreisring-Segment von Winkel a0 bis a1 (Grad, mathematisch), geschlossen (Stirnseiten)."""
    import bpy, bmesh
    v, f = [], []
    for k in range(seg + 1):
        a = math.radians(a0 + (a1 - a0) * k / seg); c, s = math.cos(a), math.sin(a)
        for r in (r_in, r_out):
            for z in (z0, z0 + h):
                v.append((cx + r * c, cy + r * s, z))
    for k in range(seg):
        i, j = 4 * k, 4 * (k + 1)
        f += [(i + 1, j + 1, j + 3, i + 3), (i, i + 2, j + 2, j), (i, j, j + 1, i + 1), (i + 2, i + 3, j + 3, j + 2)]
    e = 4 * seg
    f += [(0, 1, 3, 2), (e, e + 2, e + 3, e + 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return add(name, me, material)


def proto(build, join_ctx):
    """Baut ein Bauteil am Ursprung und fasst es getrennt nach Dach/kein Dach zu je einem Mesh zusammen.
    Gibt {False: Mesh, True: Mesh} zurück; die Vorlagen-Objekte werden entfernt."""
    import bpy
    before = set(bpy.data.objects); build()
    obs = [o for o in bpy.data.objects if o not in before]
    groups = {key: [o for o in obs if ("Dach" in o.name) == key] for key in (False, True)}
    out = {}
    for key, grp in groups.items():
        if not grp:
            continue
        if len(grp) > 1:
            with join_ctx(active_object=grp[0], object=grp[0], selected_objects=grp, selected_editable_objects=grp):
                bpy.ops.object.join()
        out[key] = grp[0].data
        bpy.data.objects.remove(grp[0])
    return out


def street_profile(name, p, q, width, kerb_w, kerb_h, material, hz, add, step=8.0, lift=0.25, depth=0.6):
    """Straße als ein Band mit Querschnitt: Fahrbahn und beidseitig erhöhte Bordsteine (kerb_w breit, kerb_h hoch),
    folgt dem Gelände (links und rechts getrennt abgetastet)."""
    import bpy, bmesh
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    n = max(1, int(math.ceil(L / step)))
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    nx, ny = -uy, ux
    offs = [width / 2, width / 2 - kerb_w, width / 2 - kerb_w, -width / 2 + kerb_w, -width / 2 + kerb_w, -width / 2]
    ups = [kerb_h, kerb_h, 0.0, 0.0, kerb_h, kerb_h]
    v, f = [], []
    for k in range(n + 1):
        cx, cy = p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n
        gl, gr = hz(cx + nx * width / 2, cy + ny * width / 2), hz(cx - nx * width / 2, cy - ny * width / 2)
        for o, u in zip(offs, ups):
            t = (width / 2 - o) / width; g = gl * (1 - t) + gr * t
            v.append((cx + nx * o, cy + ny * o, g + lift + u))
        v.append((cx - nx * width / 2, cy - ny * width / 2, gr - depth)); v.append((cx + nx * width / 2, cy + ny * width / 2, gl - depth))
    m = 8
    for k in range(n):
        a, b = m * k, m * (k + 1)
        for i in range(5):                                             # Oberseite (Bord, Kante, Fahrbahn, Kante, Bord)
            f.append((a + i, b + i, b + i + 1, a + i + 1))
        f.append((a + 5, b + 5, b + 6, a + 6))                         # rechte Seite
        f.append((a + 6, b + 6, b + 7, a + 7))                         # Unterseite
        f.append((a + 7, b + 7, b + 0, a + 0))                         # linke Seite
    e = m * n
    f.append(tuple(range(0, 8))); f.append(tuple(range(e + 7, e - 1, -1)))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return add(name, me, material)


# ------------------------------------------------------------------ Hindernisse, Treppen, Straßen mit Treppenstücken
def inside(obstacles, x, y):
    """obstacles: ('rect', cx, cy, w, l, az_deg) oder ('ell', cx, cy, a, b)."""
    for o in obstacles:
        if o[0] == "rect":
            _, cx, cy, w, l, az = o
            a = math.radians(az); dx, dy = x - cx, y - cy
            lx, ly = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
            if abs(lx) <= w / 2 and abs(ly) <= l / 2:
                return True
        else:
            _, cx, cy, a, b = o
            if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 <= 1:
                return True
    return False


def clip(p, q, obstacles, step=2.0, min_len=6.0):
    """Teilstrecken von p nach q außerhalb der Hindernisse (Straßen enden vor den Gebäuden)."""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(L / step))
    pts = [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n + 1)]
    out, run = [], []
    for pt in pts:
        if inside(obstacles, *pt):
            if len(run) > 1: out.append((run[0], run[-1]))
            run = []
        else:
            run.append(pt)
    if len(run) > 1: out.append((run[0], run[-1]))
    return [(a, b) for a, b in out if math.hypot(b[0] - a[0], b[1] - a[1]) >= min_len]


def _step_box(bm, cx, cy, ux, uy, length, width, z_bot, z_top):
    import bmesh
    from mathutils import Matrix
    ang = math.atan2(uy, ux)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, (z_bot + z_top) / 2)) @ Matrix.Rotation(ang, 4, "Z")
                          @ Matrix.Diagonal((length, width, z_top - z_bot, 1)))


def _stair_profile(bm, p, ux, uy, treads, width, zlow):
    """Treppe als ein Stufenprofil: treads = [(Länge, Höhe der Trittfläche)], quer extrudiert, mit Seitenflächen."""
    nx, ny = -uy * width / 2, ux * width / 2
    s = 0.0; prof = []
    for tl, zt in treads:
        prof += [(s, zt), (s + tl, zt)]; s += tl
    def P(si, z, side):
        return bm.verts.new((p[0] + ux * si + side * nx, p[1] + uy * si + side * ny, z))
    L_ = [P(si, z, 1) for si, z in prof]; R_ = [P(si, z, -1) for si, z in prof]
    for i in range(len(prof) - 1):                                     # Tritt- und Stoßflächen
        bm.faces.new((L_[i], R_[i], R_[i + 1], L_[i + 1]))
    for side, row in ((1, L_), (-1, R_)):                              # Seitenflächen je Stufe bis zur Unterkante
        for i in range(0, len(prof) - 1, 2):
            b0, b1 = P(prof[i][0], zlow, side), P(prof[i + 1][0], zlow, side)
            q = (b0, b1, row[i + 1], row[i])
            bm.faces.new(q if side < 0 else q[::-1])
    bl0, br0, bl1, br1 = P(0, zlow, 1), P(0, zlow, -1), P(s, zlow, 1), P(s, zlow, -1)
    bm.faces.new((bl0, bl1, br1, br0))                                  # Unterseite
    bm.faces.new((L_[0], bl0, br0, R_[0])); bm.faces.new((R_[-1], br1, bl1, L_[-1]))   # Stirnseiten


def stair_run(bm, p, q, width, hz, rise=0.17, depth=0.6):
    """Treppe von p nach q, Stufenhöhe höchstens rise; jede Stufe liegt auf der Höhe ihres höheren Endes."""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    za, zb = hz(*p), hz(*q); dz = zb - za
    n = max(1, int(math.ceil(abs(dz) / rise))); tl = L / n
    zlow = min(za, zb) - depth
    _stair_profile(bm, p, ux, uy, [(tl, za + dz * ((i + 1) / n if dz > 0 else i / n) + 0.25) for i in range(n)], width, zlow)
    return n


def street_run(name, p, q, width, kerb_w, kerb_h, road_mat, stair_mat, hz, add, step=8.0, max_slope=0.12):
    """Straße mit Bordstein; Abschnitte steiler als max_slope (12 %) werden zu Treppen. Gibt die Zahl der Stufen zurück."""
    import bpy, bmesh
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(math.ceil(L / step)))
    pts = [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n + 1)]
    steep = [abs(hz(*pts[k + 1]) - hz(*pts[k])) / (L / n) > max_slope for k in range(n)]
    bm = bmesh.new(); steps = 0; k = 0; part = 0
    while k < n:
        j = k
        while j < n and steep[j] == steep[k]: j += 1
        a, b = pts[k], pts[j]
        if steep[k]:
            steps += stair_run(bm, a, b, width, hz)
        else:
            street_profile(f"{name}_{part}", a, b, width, kerb_w, kerb_h, road_mat, hz, add, step=step); part += 1
        k = j
    if steps:
        me = bpy.data.meshes.new(f"{name}_Treppe"); bm.to_mesh(me)
        add(f"{name}_Treppe", me, stair_mat)
    bm.free()
    return steps


def stair_up(name, top, out, width, z_top, hz, add, material, rise=0.17, tread=0.34, max_steps=400):
    """Freitreppe von einer Plattformkante (top, Höhe z_top) nach außen (Richtung out) bis zum Gelände; Wangen beidseitig.
    Gibt den Fußpunkt und die Lauflänge zurück."""
    import bpy, bmesh
    ux, uy = out; bm = bmesh.new(); k = 0; treads = []; zmin = z_top
    while k < max_steps:
        c = (top[0] + ux * tread * (k + 0.5), top[1] + uy * tread * (k + 0.5))
        zt = z_top - rise * k
        g = hz(*c)
        if zt <= g + 0.05: break
        treads.append((tread, zt)); zmin = min(zmin, g); k += 1
    if treads:
        _stair_profile(bm, top, ux, uy, treads, width, zmin - 0.6)
    run = tread * k
    for sg in (-1, 1):                                                 # Treppenwangen (0,6 m breit, 0,9 m über den Stufen)
        nx, ny = -uy * sg * (width / 2 + 0.3), ux * sg * (width / 2 + 0.3)
        for i in range(0, k, 6):
            c = (top[0] + ux * tread * (i + 3) + nx, top[1] + uy * tread * (i + 3) + ny)
            _step_box(bm, c[0], c[1], ux, uy, tread * 6 + 0.02, 0.6, hz(*c) - 0.6, z_top - rise * i + 0.9)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    add(name, me, material)
    return (top[0] + ux * run, top[1] + uy * run), run
