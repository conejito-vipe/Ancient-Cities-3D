"""Turns the shared viewer page (asien/ephesos/viewer/index.template.html) into the page of a city in the detail standard:
textured city with levels of detail (detail_viewer.js), light, texts, views. Used by the build_viewer.py of a city."""
import json, math, os, re
TOOLS = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(TOOLS, "..", "asien", "ephesos", "viewer", "index.template.html")


def once(t, a, b):
    assert t.count(a) == 1, f"expected once, found {t.count(a)}: {a[:80]!r}"; return t.replace(a, b)
def rx(t, p, new):
    m = re.search(p, t, re.S); assert m, p[:80]; return t[:m.start()] + new + t[m.end():]
def to3(p): return [round(p[0], 2), round(p[2], 2), round(-p[1], 2)]
def views3(views): return {k: {"p": to3(p), "t": to3(t)} for k, (p, t) in views.items()}


def page(name_de, name_en, period, search, views, groups, info, model_bytes, start, walk_start, texrot=0.0, light=(205, 40), hide=None, tex="tex"):
    """views: key -> (camera, target) in local metres; groups: [(de, en, [(key, de, en)])]; info: ([3 de], [3 en]); texrot: turn of the city grid in radians"""
    t = open(TEMPLATE, encoding="utf-8").read()
    t = rx(t, r'<meta name="claude:search"[^>]*>', f'<meta name="claude:search" content="{search}">'); t = once(t, "<title>Ephesos 3D</title>", f"<title>{name_de} 3D</title>")
    t = rx(t, r"const VIEWS = __VIEWS__;", "const VIEWS = " + json.dumps(views3(views), ensure_ascii=False) + ";")
    t = rx(t, r"const LIST = \[.*?\n\];", "const LIST = " + json.dumps([[g, [[k, d] for k, d, _ in v]] for g, _, v in groups], ensure_ascii=False) + ";"); t = rx(t, r"const HIDE = \{.*?\};", "const HIDE = " + json.dumps(hide or {}) + ";")
    t = rx(t, r"const EN_LIST = \{.*?\};", "const EN_LIST = " + json.dumps({**{g: e for g, e, _ in groups}, **{k: e for _, _, v in groups for k, _, e in v}}, ensure_ascii=False) + ";")
    for i in range(3):
        L = t.split("\n"); h = [j for j, l in enumerate(L) if l.lstrip().startswith(f"info{i + 1}:")]; assert len(h) == 2
        for j, v in zip(h, (info[0][i], info[1][i])): L[j] = L[j][:len(L[j]) - len(L[j].lstrip())] + f'info{i + 1}: {json.dumps(v, ensure_ascii=False)},'
        t = "\n".join(L)
    t = once(t, 'goTo(VIEWS[start] ? start : "Stadtkern", true)', f'goTo(VIEWS[start] ? start : "{start}", true)'); t = t.replace("VIEWS.Celsus", f"VIEWS.{walk_start}"); t = once(t, "4270104", str(model_bytes)); t = t.replace('sub: "Römische Kaiserzeit, ca. 130–160 n. Chr."', f'sub: "{period[0]}"').replace('sub: "Roman Imperial period, c. AD 130–160"', f'sub: "{period[1]}"')
    if name_de != "Ephesos": t = t.replace("Ephesos", name_de)
    t = once(t, "controls.maxPolarAngle = Math.PI / 2 - 0.02", "controls.maxPolarAngle = Math.PI * 0.92"); t = once(t, "toneMappingExposure = 1.05", "toneMappingExposure = 0.56")
    t = once(t, "new THREE.HemisphereLight(0xcfe0ee, 0x8c8672, 0.8)", "new THREE.HemisphereLight(0xbcd3ea, 0x8a7a60, 0.42)"); t = once(t, "new THREE.DirectionalLight(0xfff1de, 2.3)", "new THREE.DirectionalLight(0xffe2ba, 3.1)"); t = once(t, "sun.shadow.normalBias = 0.8", "sun.shadow.normalBias = 0.25")
    t = rx(t, r"degToRad\(180\), el = THREE\.MathUtils\.degToRad\(70\);[^\n]*", f"degToRad({light[0]}), el = THREE.MathUtils.degToRad({light[1]});   // fixed sun, chosen for the picture, no date")
    if texrot:                                       # masonry, paving and tiles run along the city grid, not along north
        c, s = "%.6f" % math.cos(texrot), "%.6f" % math.sin(texrot)
        t = once(t, "vWP = wp4.xyz; vWN = normalize(mat3(modelMatrix) * on_);", f"vWP = wp4.xyz; vWN = normalize(mat3(modelMatrix) * on_); vWP.xz = vec2(vWP.x * {c} - vWP.z * {s}, vWP.x * {s} + vWP.z * {c}); vWN.xz = vec2(vWN.x * {c} - vWN.z * {s}, vWN.x * {s} + vWN.z * {c});")
        t = once(t, "wn = normalize(mix(vWN, wn, tpNK * tpOn));", f"wn = normalize(mix(vWN, wn, tpNK * tpOn)); wn.xz = vec2(wn.x * {c} + wn.z * {s}, -wn.x * {s} + wn.z * {c});")
    js = open(os.path.join(TOOLS, "detail_viewer.js"), encoding="utf-8").read(); t = once(t, "// ---- Rundgang (Avatar", js + "\n// ---- Rundgang (Avatar")
    t = once(t, "prepare(gltf.scene); setSun(); setup();", "buildDetail(gltf.scene); setSun(); setup(); detailTick(true);"); t = once(t, "terr.includes(o) || !isVis(o)) return;", "terr.includes(o) || !isVis(o) || o.userData.detail) return;")
    t = once(t, "solids.push(o); });\n}", "solids.push(o); });\n  solids.push(...DET.solids);\n}"); t = once(t, "stepFlight(now); if (walk.on)", "stepFlight(now); detailTick(); if (walk.on)"); return t.replace('"tex/', f'"{tex}/')
