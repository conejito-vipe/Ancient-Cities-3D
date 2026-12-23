#!/usr/bin/env python3
"""One-time import (the old viewers are overwritten): builds the walk-capable 3D viewer (with place list, coordinate HUD and minimap) for cities whose
viewer was made from another template. Input per city: its model (modell/*_stufe_X.glb, newest stage)
and its camera presets (parsed from the existing viewer). Output: <continent>/<city>/viewer/{index.template.html,
index.html, views.json, model.b64.txt, tex/}. Base page: tools/city_viewer_template.html (the Athen HUD)."""
import base64, glob, gzip, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from build_site import cdir
TPL = os.path.join(ROOT, "tools", "city_viewer_template.html")
TEX_SRC = os.path.join(cdir("ephesos"), "viewer", "tex")

def parse_views(slug):
    """Return list of (key, de, en, p, t) from the city's existing viewer."""
    src = open(os.path.join(cdir(slug), "viewer", "index.html"), encoding="utf-8").read()
    if slug == "karthago":
        out = []
        for m in re.finditer(r'\{ id: "([^"]+)", label: "([^"]+)", p: (\[[^\]]+\]), t: (\[[^\]]+\])', src):
            out.append((m.group(1), m.group(2), m.group(2), json.loads(m.group(3)), json.loads(m.group(4))))
        return out
    if slug == "machu-picchu":
        data = json.loads(re.search(r"var VIEWS = (\[.*?\]);", src, re.S).group(1))
        return [(v["key"], v["de"], v["en"], v["pos"], v["tgt"]) for v in data]
    if slug in ("petra", "angkor-wat"):
        data = json.loads(re.search(r"const VIEWS = (\{.*?\});", src, re.S).group(1))
        out = []
        for k, v in data.items():
            lab = v.get("label") or k
            de, en = (lab.split(" / ", 1) if " / " in lab else (lab, lab))
            out.append((k, de, en, v["p"], v["t"]))
        return out
    raise SystemExit("no parser for " + slug)

def safe(k):
    return re.sub(r"[^A-Za-z0-9]", "", k) or "V"

def build(slug):
    city = json.load(open(os.path.join(cdir(slug), "city.json"), encoding="utf-8"))
    name_en, name_de = city["name"]
    period_de, period_en = city.get("period", ["", ""])
    views = parse_views(slug)
    views[0] = ("Gesamtstadt", "Gesamtstadt", "Whole site") + views[0][3:]
    seen, vj, labels_de, labels_en = {}, {}, [], {}
    for key, de, en, p, t in views:
        k = "Gesamtstadt" if key == "Gesamtstadt" else safe(key)
        while k in seen: k += "x"
        seen[k] = 1
        vj[k] = {"p": [round(float(x), 2) for x in p], "t": [round(float(x), 2) for x in t]}
        labels_de.append([k, de]); labels_en[k] = en
    tpl = open(TPL, encoding="utf-8").read()
    js = lambda s: json.dumps(s, ensure_ascii=False)
    lst = "const LIST = [\n  [\"Ansichten\", [" + ", ".join("[%s, %s]" % (js(k), js(l)) for k, l in labels_de) + "]]\n];"
    enl = "const EN_LIST = { \"Ansichten\": \"Views\", " + ", ".join("%s: %s" % (js(k), js(v)) for k, v in labels_en.items()) + " };"
    tpl = re.sub(r"const LIST = \[.*?\n\];", lambda m: lst, tpl, count=1, flags=re.S)
    tpl = re.sub(r"const EN_LIST = \{.*?\};", lambda m: enl, tpl, count=1, flags=re.S)
    tpl = re.sub(r"<title>[^<]*</title>", "<title>%s 3D</title>" % name_de, tpl, count=1)
    tpl = re.sub(r'<meta name="claude:search" content="[^"]*">',
                 lambda m: '<meta name="claude:search" content="%s">' % (
                     "Interaktiver 3D-Viewer: %s (%s). Man dreht und zoomt das Modell, springt zu Ansichten und sieht Koordinaten und Minikarte." % (name_de, period_de)), tpl, count=1)
    tpl = re.sub(r'sub: "[^"]*"', lambda m: 'sub: %s' % js(period_de), tpl, count=1)
    tpl = re.sub(r'sub: "[^"]*"', lambda m: 'sub: %s' % js(period_en), tpl, count=1)
    tpl = re.sub(r'info1: ".*?",', lambda m: 'info1: %s,' % js("<b>Rekonstruktion nach Maßangaben</b>, kein Bauplan. Das Modell ist ein Zwischenstand, nicht alle Bauten sind fertig."), tpl, count=1, flags=re.S)
    tpl = re.sub(r'info1: ".*?",', lambda m: 'info1: %s,' % js("<b>Reconstruction from measured data</b>, not a building plan. The model is an interim stage; not all buildings are finished."), tpl, count=1, flags=re.S)
    tpl = re.sub(r'info2: ".*?",', lambda m: 'info2: %s,' % js("Das Gelände ist eine Näherung. Materialien sind vereinfacht."), tpl, count=1, flags=re.S)
    tpl = re.sub(r'info2: ".*?",', lambda m: 'info2: %s,' % js("The terrain is an approximation. Materials are simplified."), tpl, count=1, flags=re.S)
    tpl = re.sub(r'info3: ".*?",', lambda m: 'info3: %s,' % js("Texturen von ambientCG (CC0). Details: <a href=\"../../#sources\">Quellenübersicht</a>."), tpl, count=1, flags=re.S)
    tpl = re.sub(r'info3: ".*?",', lambda m: 'info3: %s,' % js("Textures from ambientCG (CC0). Details: <a href=\"../../#sources\">source overview</a>."), tpl, count=1, flags=re.S)
    tpl = tpl.replace("Athens", name_en).replace("Athen", name_de)
    d = os.path.join(cdir(slug), "viewer")
    os.makedirs(d, exist_ok=True)
    if not tpl.lstrip().lower().startswith("<meta charset") and "<meta charset" not in tpl[:200]:
        tpl = '<meta charset="utf-8">\n' + tpl
    open(os.path.join(d, "index.template.html"), "w", encoding="utf-8").write(tpl)
    vjs = json.dumps(vj, ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(d, "views.json"), "w", encoding="utf-8").write(vjs + "\n")
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(tpl.replace("__VIEWS__", vjs))
    glbs = sorted(glob.glob(os.path.join(cdir(slug), "modell", "*_stufe_*.glb")))
    raw = open(glbs[-1], "rb").read()
    open(os.path.join(d, "model.b64.txt"), "w").write(base64.b64encode(gzip.compress(raw, 9)).decode())
    os.makedirs(os.path.join(d, "tex"), exist_ok=True)
    for f in os.listdir(TEX_SRC):  # shared PBR set the HUD shader expects; keeps any city-own files
        if not os.path.exists(os.path.join(d, "tex", f)):
            shutil.copy(os.path.join(TEX_SRC, f), os.path.join(d, "tex", f))
    cj = os.path.join(cdir(slug), "city.json")
    c = json.load(open(cj, encoding="utf-8")); c["viewer"] = True
    open(cj, "w", encoding="utf-8").write(json.dumps(c, ensure_ascii=False, indent=2) + "\n")
    print(slug, "views", len(vj), "stage", os.path.basename(glbs[-1]), "bytes", len(raw))

if __name__ == "__main__":
    for s in (sys.argv[1:] or ["karthago"]):
        build(s)
