# ------------------------------------------------ Materialien
MAT = {}
def mk(key, rgb, rough, kind=None, **kw):
    m = bpy.data.materials.new("D_" + key); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Base Color"].default_value = (*[c * 0.85 for c in rgb], 1)
    for k, val in kw.items(): b.inputs[k].default_value = val
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if kind == "marble":
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.4; nz.inputs["Detail"].default_value = 12
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.4; cr.color_ramp.elements[0].color = (0.62, 0.60, 0.55, 1)
        cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (*[c * 0.85 for c in rgb], 1)
        bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.1
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"]); nt.links.new(nz.outputs["Fac"], bm_.inputs["Height"])
        nt.links.new(bm_.outputs["Normal"], b.inputs["Normal"])
    elif kind == "tiles":
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 9; wv.inputs["Distortion"].default_value = 0.4
        bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.5
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"]); nt.links.new(wv.outputs["Fac"], bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"], b.inputs["Normal"])
    MAT[key] = m
mk("marble", (0.93, 0.89, 0.83), 0.35, "marble"); mk("blue", (0.55, 0.59, 0.62), 0.3, "marble")
mk("brick", (0.71, 0.42, 0.31), 0.8); mk("terra", (0.77, 0.43, 0.27), 0.7, "tiles")
mk("gold", (0.83, 0.69, 0.22), 0.25, Metallic=1.0); mk("dark", (0.05, 0.04, 0.035), 0.9)
mk("stone", (0.84, 0.81, 0.76), 0.45, "marble"); mk("water", (0.10, 0.36, 0.42), 0.03, IOR=1.333)

# ------------------------------------------------ Bauteil-Kit
def newB(): return {k: bmesh.new() for k in MAT}
def tf(*parts):
    m = Matrix.Identity(4)
    for p in parts: m = m @ p
    return m
T = lambda x, y, z: Matrix.Translation((x, y, z)); Rz = lambda a: Matrix.Rotation(a, 4, "Z"); Rx = lambda a: Matrix.Rotation(a, 4, "X"); Ry = lambda a: Matrix.Rotation(a, 4, "Y")
def Sc(x, y, z): return Matrix.Diagonal((x, y, z, 1))
def cube(bm, x, y, z, w, d, h): bmesh.ops.create_cube(bm, size=1, matrix=tf(T(x, y, z), Sc(w, d, h)))   # z = Mitte
def cyl(bm, x, y, z, r1, r2, h, seg=24, rot=Matrix.Identity(4)): bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h, matrix=tf(T(x, y, z), rot))
def ball(bm, x, y, z, rx, ry, rz, rot=Matrix.Identity(4), sub=1): bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1, matrix=tf(T(x, y, z), rot, Sc(rx, ry, rz)))
def poly(bm, pts, smooth=False):
    vs = [bm.verts.new(p) for p in pts]
    try:
        f = bm.faces.new(vs); f.smooth = smooth
    except ValueError: pass
def lathe(bm, prof, seg=36, x=0, y=0, z=0):
    rings = []
    for (r, h) in prof: rings.append([bm.verts.new((x + r * math.cos(2 * math.pi * s / seg), y + r * math.sin(2 * math.pi * s / seg), z + h)) for s in range(seg)])
    for i in range(len(prof) - 1):
        for s in range(seg):
            try: bm.faces.new((rings[i][s], rings[i][(s + 1) % seg], rings[i + 1][(s + 1) % seg], rings[i + 1][s])).smooth = True
            except ValueError: pass
def prism_xz(bm, pts, y0, y1):
    a = [bm.verts.new((p[0], y0, p[1])) for p in pts]; b = [bm.verts.new((p[0], y1, p[1])) for p in pts]; n = len(pts)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(a[::-1]); bm.faces.new(b)
def arcpts(r, a0, a1, n=14, cx=0, cz=0): return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

COLS = {}
def column(D, H):
    """Korinthische Säule: Basis, 24 Kanneluren (Entasis), Astragal, Kapitell. Rückgabe Mesh (gecacht)."""
    key = (round(D, 3), round(H, 3))
    if key in COLS: return COLS[key]
    bm = bmesh.new(); k = D; R = D / 2
    cube(bm, 0, 0, 0.11 * k, 1.45 * k, 1.45 * k, 0.22 * k)
    prof = [(0.66, .22), (0.66, .26), (0.64, .32), (0.60, .40), (0.60, .40), (0.55, .43), (0.53, .50), (0.55, .57), (0.60, .60), (0.62, .62), (0.62, .64), (0.60, .66), (0.55, .69), (0.53, .76), (0.55, .83), (0.58, .86), (0.56, .94), (0.53, 1.0), (0.50, 1.04)]
    lathe(bm, [(r * k, h * k) for r, h in prof], 32)
    zb = 1.04 * k; zs_h = H - 1.04 * k - 1.06 * k; N, K, rings = 24, 6, 8; vs = []
    for ri in range(rings + 1):
        tt = ri / rings; z = zb + zs_h * tt; r = R * (1 - 0.15 * tt) + 0.02 * k * math.sin(math.pi * tt); dep = 0.045 * k * (1 - 0.15 * tt); row = []
        for f in range(N):
            for q in range(K):
                u = (q + 0.5) / K; ang = 2 * math.pi * (f + u) / N
                rr = r - dep * math.sqrt(max(0, 1 - (2 * (u - 0.08) / 0.84 - 1) ** 2)) if 0.08 < u < 0.92 else r
                row.append(bm.verts.new((rr * math.cos(ang), rr * math.sin(ang), z)))
        vs.append(row)
    M = N * K
    for ri in range(rings):
        for s in range(M):
            try: bm.faces.new((vs[ri][s], vs[ri][(s + 1) % M], vs[ri + 1][(s + 1) % M], vs[ri + 1][s])).smooth = True
            except ValueError: pass
    zs = zb + zs_h; lathe(bm, [(0.43 * k, 0), (0.46 * k, .04 * k), (0.46 * k, .09 * k), (0.43 * k, .13 * k)], 32, z=zs - 0.02 * k)
    zc = zs + 0.11 * k; Hc = 0.82 * k; rb, rt = 0.42 * k, 0.60 * k
    lathe(bm, [(rb + (rt - rb) * (i / 10) ** 1.7, zc + Hc * i / 10) for i in range(11)], 32)
    for row, (h0, ln, wd) in enumerate([(0.04, 0.42, 0.15), (0.32, 0.40, 0.13)]):
        for q in range(8):
            ang = 2 * math.pi * (q + 0.5 * row) / 8; rr = rb + (rt - rb) * ((h0 + 0.18) * k / Hc) ** 1.7 + 0.05 * k
            ball(bm, rr * math.cos(ang), rr * math.sin(ang), zc + (h0 + ln / 2) * k, 0.04 * k, wd * k, ln / 2 * k, tf(Rz(ang), Ry(math.radians(-14))))
    za = zc + Hc
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(bm, sx * 0.46 * k, sy * 0.46 * k, za - 0.12 * k, 0.13 * k, 0.13 * k, 0.09 * k, 12, tf(Rz(math.radians(45) * sx * sy), Rx(math.pi / 2)))
    cube(bm, 0, 0, za + 0.065 * k, 1.28 * k, 1.28 * k, 0.13 * k)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"Saeule_{D:.2f}x{H:.1f}"); bm.to_mesh(mesh); bm.free(); mesh.materials.append(MAT["marble"]); COLS[key] = mesh; return mesh

def entab(B, xc, w, yc, d, z0, h, dent=True):
    cube(B["marble"], xc, yc, z0 + .17 * h, w, d, .34 * h); cube(B["marble"], xc, yc, z0 + .49 * h, w + .02 * h, d, .30 * h)
    if dent:
        n = int(w / (.18 * h)); s = w / n
        for i in range(n):
            for yy in (yc + d / 2 - .02 * h, yc - d / 2 + .02 * h): cube(B["marble"], xc - w / 2 + s * (i + .5), yy, z0 + .68 * h, .10 * h, .10 * h, .09 * h)
    cube(B["marble"], xc, yc, z0 + .72 * h + .14 * h, w + .2 * h, d + .2 * h, .28 * h)
def pediment(B, xc, w, yc, d, z0, rise, seg=False):
    if seg:
        pts = [(xc - w / 2, z0), (xc + w / 2, z0)] + [(xc + (w / 2) * math.cos(t), z0 + rise * math.sin(t)) for t in np.linspace(0, math.pi, 16)[1:-1]]
        pts = [(xc + (w / 2) * math.cos(t), z0 + rise * math.sin(t)) for t in np.linspace(0, math.pi, 18)]
    else: pts = [(xc - w / 2, z0), (xc + w / 2, z0), (xc, z0 + rise)]
    prism_xz(B["marble"], pts, yc - d / 2, yc + d / 2)
    sh = .16 * rise; inner = [(p[0] * 0.8 + xc * 0.2, z0 + (p[1] - z0) * 0.72 + 0.06) for p in pts]
    prism_xz(B["blue"], inner, yc + d / 2 - 0.02, yc + d / 2 + 0.05)
def statue(B, x, y, z, hgt=2.0):
    cyl(B["marble"], x, y, z + hgt * .35, hgt * .12, hgt * .09, hgt * .7, 10); ball(B["marble"], x, y, z + hgt * .86, hgt * .08, hgt * .08, hgt * .1); cube(B["marble"], x, y, z + 0.1, hgt * .3, hgt * .3, 0.2)
def steps(B, xc, w, y_front, n, rise, tread, z0=0):
    for i in range(n): top = z0 + (n - i) * rise; cube(B["marble"], xc, y_front + tread * (i + .5), top / 2 + z0 / 2, w, tread, top - z0 if z0 else top) if z0 == 0 else cube(B["marble"], xc, y_front + tread * (i + .5), (z0 + top) / 2, w, tread, top - z0)
def roof(B, xc, w, y0, y1, z0, rise):
    prism_xz(B["terra"], [(xc - w / 2 - .3, z0), (xc + w / 2 + .3, z0), (xc, z0 + rise)], y0, y1)

coll = {}
def C(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); coll[name] = c; return c
def holder(name, x, y, z, az_front, c):
    e = bpy.data.objects.new(name, None); e.location = (x, y, z); e.rotation_euler = (0, 0, -math.radians(az_front)); c.objects.link(e); return e
def emit(name, B, parent, c):
    for k, bm in B.items():
        if len(bm.faces) == 0: bm.free(); continue
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); m = bpy.data.meshes.new(f"{name}_{k}"); bm.to_mesh(m); bm.free()
        o = bpy.data.objects.new(f"{name}_{k}", m); o.parent = parent; c.objects.link(o); m.materials.append(MAT[k])
def put_cols(name, parent, c, pts, D, H, z):
    me_ = column(D, H)
    for i, (x, y) in enumerate(pts):
        o = bpy.data.objects.new(f"{name}_s{i}", me_); o.parent = parent; o.location = (x, y, z); c.objects.link(o)

