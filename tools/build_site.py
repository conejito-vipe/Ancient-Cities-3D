#!/usr/bin/env python3
"""Builds the GitHub Pages site in docs/ from <city>/city.json (order: site/order.json) and the Ephesos viewer sources.

    python3 tools/build_site.py

docs/index.html            overview of all cities
docs/<city>/index.html     one area per city (placeholder page for cities in progress)
docs/ephesos/              the Ephesos viewer (built from ephesos/viewer/)
"""
import glob, html, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
REPO_URL = "https://github.com/conejito-vipe/Ancient-Cities-3D"
E = html.escape


def t(en, de):
    """Bilingual text; the page switches between the two spans."""
    return f'<span lang="en">{en}</span><span lang="de">{de}</span>'


def tt(pair):
    return t(E(pair[0]), E(pair[1]))


CSS = """
:root{--bg:#f2f5f6;--fg:#14262d;--muted:#506770;--accent:#17697a;--accent-fg:#fff;--card:#fff;--line:rgba(20,38,45,.14);--wip:#8a5a00;--wip-bg:#fbefd2;--live:#0d5a43;--live-bg:#d6f1e6}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0e1a1f;--fg:#e3eef1;--muted:#98acb4;--accent:#62bccb;--accent-fg:#0a1418;--card:#152329;--line:rgba(227,238,241,.16);--wip:#f0c76a;--wip-bg:#3a2f12;--live:#7fe0b8;--live-bg:#10382b;color-scheme:dark}}
:root[data-theme=dark]{--bg:#0e1a1f;--fg:#e3eef1;--muted:#98acb4;--accent:#62bccb;--accent-fg:#0a1418;--card:#152329;--line:rgba(227,238,241,.16);--wip:#f0c76a;--wip-bg:#3a2f12;--live:#7fe0b8;--live-bg:#10382b;color-scheme:dark}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 Inter,system-ui,-apple-system,"Segoe UI",sans-serif}
html[data-lang=en] [lang=de],html[data-lang=de] [lang=en]{display:none}
a{color:var(--accent)}
a:focus-visible,button:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:4px}
.wrap{max-width:1080px;margin:0 auto;padding:0 max(16px,env(safe-area-inset-left,0px))}
header.top{padding:28px 0 8px;display:flex;gap:16px;align-items:flex-start;justify-content:space-between;flex-wrap:wrap}
h1,h2,h3{font-family:"Space Grotesk",Inter,sans-serif;line-height:1.15;margin:0}
h1{font-size:clamp(28px,5vw,42px);letter-spacing:.01em}
h2{font-size:22px;margin:40px 0 14px}
h3{font-size:19px}
.lead{color:var(--muted);max-width:60ch;margin:10px 0 0}
body{padding-top:52px}
.pill{display:inline-block;font-size:12.5px;font-weight:600;border-radius:99px;padding:2px 10px;white-space:nowrap}
.pill.live{color:var(--live);background:var(--live-bg)}
.pill.wip{color:var(--wip);background:var(--wip-bg)}
.feature{display:grid;grid-template-columns:1.1fr 1fr;gap:0;background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;margin-top:26px}
.feature .art{min-height:220px;background:linear-gradient(160deg,#17697a 0%,#2c8a8a 45%,#d9c9a3 100%);position:relative}
.feature .art svg{position:absolute;inset:0;width:100%;height:100%}
.feature .body{padding:26px;display:flex;flex-direction:column;gap:12px;align-items:flex-start}
.chips{display:flex;flex-wrap:wrap;gap:8px;padding:0;margin:0;list-style:none}
.chips li{font-size:13px;border:1px solid var(--line);border-radius:99px;padding:3px 11px;color:var(--muted)}
.btn{display:inline-block;background:var(--accent);color:var(--accent-fg);text-decoration:none;font-weight:600;border-radius:10px;padding:10px 18px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.card{position:relative;display:flex;flex-direction:column;gap:8px;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;transition:transform .15s,border-color .15s}
.card:hover{transform:translateY(-2px);border-color:var(--accent)}
.card .stretch{color:inherit;text-decoration:none}
.card .stretch::after{content:"";position:absolute;inset:0;border-radius:14px}
.card .meta{color:var(--muted);font-size:14px}
.card p{margin:0;font-size:15px}
.card .more{margin-top:auto;font-weight:600;color:var(--accent);font-size:14px;text-decoration:none}
.card a.vlink{position:relative;z-index:1;align-self:flex-start;margin-top:0}
.row{display:flex;justify-content:space-between;gap:8px;align-items:center}
table{border-collapse:collapse;width:100%;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
td,th{text-align:left;padding:9px 14px;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child td{border-bottom:0}
td.id{font-family:ui-monospace,Menlo,monospace;font-size:13.5px;color:var(--muted);white-space:nowrap;width:1%}
.banner{background:var(--wip-bg);color:var(--wip);border-radius:12px;padding:12px 16px;margin-top:22px;font-weight:500}
ul.plain{padding-left:20px;margin:0}
ul.plain li{margin:6px 0}
details{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:0;margin:10px 0}
details summary{cursor:pointer;padding:12px 16px;font-weight:600}
details .in{padding:0 16px 14px}
.src li{margin:8px 0}
.src .lic{color:var(--muted);font-size:13.5px}
footer{color:var(--muted);font-size:14px;padding:36px 0 48px}
nav.crumb{padding-top:22px;font-size:14px}
@media (max-width:720px){.feature{grid-template-columns:1fr}.feature .art{min-height:140px}}
@media (prefers-reduced-motion:reduce){a.card{transition:none}html{scroll-behavior:auto}}
"""

from site_ui import HEAD_JS, FOOT_JS, CTL_HTML, CTL_CSS

FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600&display=swap">'


def page(title, desc, body, depth):
    return f"""<!doctype html>
<html lang="en" data-lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
{HEAD_JS}{FONTS}<style>{CSS}{CTL_CSS}</style></head><body>
{CTL_HTML}
{body}
{FOOT_JS}</body></html>
"""


def stage_letter(slug):
    """Letter of the newest built model stage (from modell/<city>_stufe_X.glb), or None."""
    stages = sorted(glob.glob(os.path.join(ROOT, slug, "modell", "*_stufe_*.glb")))
    return os.path.basename(stages[-1]).split("_stufe_")[1][0].upper() if stages else None


def status_pill(s, slug=None):
    if s == "live":
        return '<span class="pill live">' + t("Live", "Live") + "</span>"
    letter = stage_letter(slug) if slug else None
    if letter:
        return f'<span class="pill {s}">' + t(f"Model stage {letter}", f"Modell Stufe {letter}") + "</span>"
    return f'<span class="pill {s}">' + t("In progress", "In Arbeit") + "</span>"


ART = """<svg viewBox="0 0 400 220" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><g fill="#fff" fill-opacity=".85">
<rect x="60" y="150" width="280" height="8"/><rect x="70" y="142" width="260" height="8"/><rect x="82" y="96" width="236" height="10"/>
<path d="M70 96 L200 48 L330 96Z"/><g>""" + "".join(f'<rect x="{92 + i * 30}" y="106" width="10" height="36"/>' for i in range(8)) + """</g></g></svg>"""


def sources_html():
    d = json.load(open(os.path.join(ROOT, "ephesos", "daten", "ephesus_alles_komplett_v5.json"), encoding="utf-8"))["source_research_prio_1_to_5"]
    items, seen = [], set()
    for key, lst in d.items():
        for e in lst:
            if not isinstance(e, dict):
                continue
            url = e.get("direktlink", "")
            if not str(url).startswith("http") or url in seen:
                continue
            seen.add(url)
            lic = e.get("lizenz", "")
            lic_en = "licence unconfirmed" if lic.lower().startswith("unbest") else "licence: " + lic
            lic_de = "Lizenz unbestätigt" if lic.lower().startswith("unbest") else "Lizenz: " + lic
            items.append(f'<li><a href="{E(url)}" rel="noopener">{E(e.get("fund", url))}</a><br><span class="lic">{t(E(lic_en), E(lic_de))}</span></li>')
    tools = [
        ("ambientCG: PBR textures (colour, normal, roughness), used in the Ephesos viewer", "ambientCG: PBR-Texturen (Farbe, Normal, Rauheit), im Ephesos-Viewer verwendet", "https://ambientcg.com/", "CC0 1.0"),
        ("three.js r128: 3D rendering in the browser", "three.js r128: 3D-Darstellung im Browser", "https://threejs.org/", "MIT"),
        ("Blender (bpy): procedural modelling and glTF export", "Blender (bpy): prozedurale Modellierung und glTF-Export", "https://www.blender.org/", "GPL"),
        ("Inter and Space Grotesk fonts via Google Fonts", "Schriften Inter und Space Grotesk über Google Fonts", "https://fonts.google.com/", "OFL"),
    ]
    tl = "".join(f'<li><a href="{u}" rel="noopener">{t(E(a), E(b))}</a><br><span class="lic">{E(l)}</span></li>' for a, b, u, l in tools)
    return f"""<h2 id="sources">{t("Sources", "Quellen")}</h2>
<details open><summary>{t("Ephesos: data and research references", "Ephesos: Daten und Recherchequellen")}</summary><div class="in">
<p>{t("The Ephesos model is built from the project data set v5 (structures, coordinates, materials) in <code>ephesos/daten/</code>. The data file lists these sources; licences are as stated there and often unconfirmed.",
     "Das Ephesos-Modell entsteht aus dem Projektdatensatz v5 (Bauwerke, Koordinaten, Materialien) in <code>ephesos/daten/</code>. Die Datendatei nennt diese Quellen; die Lizenzen stehen so dort und sind oft unbestätigt.")}</p>
<ul class="plain src">{"".join(items)}</ul></div></details>
<details open><summary>{t("Assets and tools", "Assets und Werkzeuge")}</summary><div class="in"><ul class="plain src">{tl}</ul></div></details>
<details><summary>{t("Other cities", "Weitere Städte")}</summary><div class="in"><p>{t("Sources for the other cities are not verified yet; checking them is the first step for each area.", "Die Quellen der übrigen Städte sind noch nicht verifiziert; ihre Prüfung ist jeweils der erste Schritt im Bereich.")}</p></div></details>"""


def overview(cities):
    live = [c for c in cities if c["status"] == "live"]
    f = live[0]                                    # featured city (Ephesos); further live cities appear as cards
    wip = [c for c in cities if c is not f]
    chips = "".join(f"<li>{tt(c)}</li>" for c in f["chips"])
    cards = "".join(
        f"""<div class="card"><div class="row"><h3><a class="stretch" href="{c["slug"]}/">{tt(c["name"])}</a></h3>{status_pill(c["status"], c["slug"])}</div>
<div class="meta">{tt(c["period"])}</div><p>{tt(c["summary"])}</p><span class="more">{t("Open area →", "Bereich öffnen →")}</span>{f'<a class="more vlink" href="{c["slug"]}/viewer/">{t("Open 3D viewer →", "3D-Viewer öffnen →")}</a>' if has_viewer(c) else ""}</div>"""
        for c in wip)
    body = f"""<div class="wrap"><header class="top"><div><h1>Ancient Cities 3D</h1>
<p class="lead">{t("Procedural 3D reconstructions of ancient cities, built with Blender and shown in the browser. Every city has its own area.", "Prozedurale 3D-Rekonstruktionen antiker Städte, mit Blender erstellt und im Browser gezeigt. Jede Stadt hat ihren eigenen Bereich.")}</p></div></header>
<section class="feature"><div class="art">{ART}</div><div class="body"><span>{status_pill("live")}</span><h2 style="margin:0">{tt(f["name"])}</h2>
<div style="color:var(--muted)">{tt(f["period"])}</div><p style="margin:0">{tt(f["summary"])}</p><ul class="chips">{chips}</ul>
<a class="btn" href="{f["link"]}">{t("Open the 3D viewer →", "3D-Viewer öffnen →")}</a></div></section>
<h2>{t("In progress", "In Arbeit")} ({len(wip)})</h2>
<p class="lead" style="margin-top:-6px">{t("Planning stage or first model stage built. Each area shows its status.", "Planungsstand oder erste Modellstufe gebaut. Jeder Bereich zeigt seinen Stand.")}</p>
<div class="grid" style="margin-top:16px">{cards}</div>
{sources_html()}
<footer>{t("All models are reconstructions based on the listed data, not surveys. Source code and data:", "Alle Modelle sind Rekonstruktionen auf Basis der genannten Daten, keine Bauaufnahmen. Quellcode und Daten:")} <a href="{REPO_URL}">GitHub</a>.</footer></div>"""
    return page("Ancient Cities 3D", "Procedural 3D reconstructions of ancient cities: Ephesos (live) and eight more in progress.", body, 0)


def has_viewer(c):
    """Opt-in: a city publishes its viewer only with "viewer": true in its city.json and a built viewer/index.html."""
    return c.get("viewer") is True and os.path.isfile(os.path.join(ROOT, c["slug"], "viewer", "index.html"))


def city_banner(c):
    if c["status"] == "live" and has_viewer(c):     # live: no work-in-progress banner, only the viewer button
        return f'<p style="margin-top:14px"><a class="btn" href="viewer/">{t("Open the 3D viewer →", "3D-Viewer öffnen →")}</a></p>'
    if has_viewer(c):
        return f'<div class="banner">{t("A first 3D model stage is built. Open the viewer below.", "Eine erste 3D-Modellstufe ist gebaut. Der Viewer ist unten verlinkt.")}</div>' \
               f'<p style="margin-top:14px"><a class="btn" href="viewer/">{t("Open the 3D viewer →", "3D-Viewer öffnen →")}</a></p>'
    if c.get("banner"):
        return f'<div class="banner">{tt(c["banner"])}</div>'
    stages = sorted(glob.glob(os.path.join(ROOT, c["slug"], "modell", "*_stufe_*.glb")))
    if stages:
        letter = os.path.basename(stages[-1]).split("_stufe_")[1][0].upper()
        return f'<div class="banner">{t(f"Stage {letter} of the 3D model is built. The viewer follows.", f"Stufe {letter} des 3D-Modells ist gebaut. Der Viewer folgt.")}</div>'
    return f'<div class="banner">{t("In progress: planning stage. There is no 3D model for this area yet.", "In Arbeit: Planungsstand. Für diesen Bereich gibt es noch kein 3D-Modell.")}</div>'


def copy_city_viewers(cities):
    """Each city's viewer/ (built index.html and model payload, no template) is published under docs/<slug>/viewer/."""
    for c in cities:
        src = os.path.join(ROOT, c["slug"], "viewer")
        if not has_viewer(c):
            continue
        dst = os.path.join(DOCS, c["slug"], "viewer")
        shutil.rmtree(dst, ignore_errors=True)
        os.makedirs(dst, exist_ok=True)
        for name in os.listdir(src):
            if name.endswith(".template.html") or name.startswith("."):
                continue
            path = os.path.join(src, name)
            (shutil.copytree if os.path.isdir(path) else shutil.copyfile)(path, os.path.join(dst, name))


def next_steps(c):
    if c["status"] == "live":                       # live cities have no planning steps left
        return ""
    return f"""<h2>{t("Next steps", "Nächste Schritte")}</h2><ol class="plain" style="padding-left:20px">
<li>{t("Verify the data with the prepared research brief: real terrain data, plans and dimensions, licences.", "Die Daten mit dem vorbereiteten Rechercheauftrag prüfen: echte Geländedaten, Pläne und Maße, Lizenzen.")}</li>
<li>{t("Build terrain and structures with the Blender scripts and the building kit from the Ephesos pipeline.", "Gelände und Bauwerke mit den Blender-Skripten und dem Bauteil-Kit der Ephesos-Pipeline erstellen.")}</li>
<li>{t("Publish a browser viewer in this area, with walk mode.", "Einen Browser-Viewer mit Rundgang in diesem Bereich veröffentlichen.")}</li></ol>"""


def city_footer(c):
    if c["status"] == "live":                       # live: point to the city's own sources and assumptions
        return f'<footer>{t("Sources, licences and assumptions are listed in the", "Quellen, Lizenzen und Annahmen stehen im")} <a href="{REPO_URL}/tree/main/{c["slug"]}/daten">{t("data folder on GitHub", "Datenordner auf GitHub")}</a>.</footer>'
    return f'<footer>{t("Sources are not verified yet. See the", "Die Quellen sind noch nicht verifiziert. Siehe die")} <a href="../#sources">{t("source overview", "Quellenübersicht")}</a>.</footer>'


def city_page(c):
    if c.get("structures"):
        rows = "".join(f'<tr><td class="id">{E(i)}</td><td>{t(E(en), E(de))}</td></tr>' for i, en, de in c["structures"])
        struct = f'<h2>{t("Planned structures", "Geplante Bauwerke")}</h2><table>{rows}</table>'
    else:
        struct = ""
    notes = "".join(f"<li>{tt(n)}</li>" for n in c["notes"])
    kind = t("Ancient city", "Antike Stadt") if c["kind"] == "city" else t("Ancient site", "Antike Stätte")
    body = f"""<div class="wrap"><nav class="crumb"><a href="../">← {t("All cities", "Alle Städte")}</a></nav>
<header class="top"><div><h1>{tt(c["name"])}</h1><p class="lead" style="margin-top:6px">{kind} · {tt(c["period"])}</p></div>
<div style="display:flex;gap:10px;align-items:center">{status_pill(c["status"], c["slug"])}</div></header>
{city_banner(c)}
<p style="margin-top:18px">{tt(c["summary"])}</p>{struct}
<h2>{t("Known data issues", "Bekannte Datenprobleme")}</h2><ul class="plain">{notes}</ul>
{next_steps(c)}
{city_footer(c)}</div>"""
    return page(f'{c["name"][0]} | Ancient Cities 3D', c["summary"][0], body, 1)


VIEWER_CTL_CSS = """
.ctl{--ctl-bg:var(--panel);top:max(12px,env(safe-area-inset-top,0px));left:50%;right:auto;transform:translateX(-50%);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px)}
@media (max-width:760px){.ctl{top:calc(max(8px,env(safe-area-inset-top,0px)) + 46px);left:auto;right:max(8px,env(safe-area-inset-right,0px));transform:none}}
"""


def viewer():
    src = os.path.join(ROOT, "ephesos", "viewer")
    tpl = open(os.path.join(src, "index.template.html"), encoding="utf-8").read()
    views = open(os.path.join(src, "views.json"), encoding="utf-8").read().strip()
    out = tpl.replace("__VIEWS__", views)

    def rep(a, b):
        nonlocal out
        assert out.count(a) == 1, a[:60]
        out = out.replace(a, b)
    rep('<div class="trow"><div><h1>Ephesos</h1>', '<div class="trow"><a id="bBack" href="../" title="All cities / Alle Städte" aria-label="All cities / Alle Städte">←</a><div><h1>Ephesos</h1>')
    rep("#bInfo[aria-expanded=", "#bBack{flex:none;display:grid;place-items:center;width:28px;height:28px;border-radius:50%;border:1.5px solid var(--muted);color:var(--muted);text-decoration:none;font:600 15px/1 Inter,sans-serif}\n#bBack:hover{color:var(--accent);border-color:var(--accent)}\n#bInfo[aria-expanded=")
    rep('<meta name="viewport"', HEAD_JS + '\n<meta name="viewport"')
    rep("</style>\n\n<canvas", CTL_CSS + VIEWER_CTL_CSS + "</style>\n\n" + CTL_HTML + "\n<canvas")
    out = out.rstrip() + "\n" + FOOT_JS + "\n"
    dst = os.path.join(DOCS, "ephesos")
    os.makedirs(dst, exist_ok=True)
    open(os.path.join(dst, "index.html"), "w", encoding="utf-8").write('<meta charset="utf-8">\n' + out)
    shutil.copyfile(os.path.join(src, "model.b64.txt"), os.path.join(dst, "model.b64.txt"))
    shutil.rmtree(os.path.join(dst, "tex"), ignore_errors=True)
    shutil.copytree(os.path.join(src, "tex"), os.path.join(dst, "tex"))


def load_cities():
    """Each city is self-contained in <slug>/ (rule: development only in its own folder); site/order.json sets the page order."""
    order = json.load(open(os.path.join(ROOT, "site", "order.json"), encoding="utf-8"))
    allowed = set(order) | {"docs", "site", "tools", ".git", ".github"}
    stray = [n for n in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, n)) and n not in allowed]
    if stray:
        sys.exit("Folders outside the layout (every city needs its own folder listed in site/order.json): " + ", ".join(stray))
    cities = []
    for slug in order:
        c = json.load(open(os.path.join(ROOT, slug, "city.json"), encoding="utf-8"))
        c["slug"] = slug
        cities.append(c)
    return cities


def main():
    cities = load_cities()
    for old in ("model.b64.txt", "tex"):       # the viewer used to live in the docs root
        p = os.path.join(DOCS, old)
        if os.path.isdir(p):
            shutil.rmtree(p)
        elif os.path.exists(p):
            os.remove(p)
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(overview(cities))
    viewer()
    copy_city_viewers(cities)
    featured = next(c for c in cities if c["status"] == "live")
    for c in cities:
        if c is featured:                           # its page is the viewer under docs/<slug>/
            continue
        d = os.path.join(DOCS, c["slug"])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(city_page(c))
    print("built", len(cities), "cities")


if __name__ == "__main__":
    main()
