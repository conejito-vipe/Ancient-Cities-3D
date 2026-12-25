#!/usr/bin/env python3
"""Builds the GitHub Pages site in docs/ from <continent>/<city>/city.json (order: site/order.json) and the Ephesos viewer sources.

    python3 tools/build_site.py

docs/index.html            world map of all cities (site/map.json) with history per place
docs/<city>/index.html     one area per city (placeholder page for cities in progress)
docs/ephesos/              the Ephesos viewer (built from asien/ephesos/viewer/)

City folders lie in one folder per continent; the published addresses stay docs/<city>/ without the continent.
"""
import glob, html, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
REPO_URL = "https://github.com/conejito-vipe/Ancient-Cities-3D"
E = html.escape
CONTINENTS = ("afrika", "asien", "europa", "nordamerika", "suedamerika")


def cpath(slug):
    """<continent>/<slug>, the city's folder relative to the repo."""
    hits = [f"{k}/{slug}" for k in CONTINENTS if os.path.isdir(os.path.join(ROOT, k, slug))]
    if len(hits) != 1:
        sys.exit(f"{slug}: expected exactly one folder <continent>/{slug}, found {hits or 'none'}")
    return hits[0]


def cdir(slug):
    return os.path.join(ROOT, *cpath(slug).split("/"))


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

import mobile_bar
import walk_core
from site_ui import HEAD_JS, FOOT_JS, CTL_HTML, CTL_CSS

FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600&display=swap">'


def page(title, desc, body, depth, extra_css=""):
    return f"""<!doctype html>
<html lang="en" data-lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
{HEAD_JS}{FONTS}<style>{CSS}{CTL_CSS}{extra_css}</style></head><body>
{CTL_HTML}
{body}
{FOOT_JS}</body></html>
"""


def stage_letter(slug):
    """Letter of the newest built model stage (from modell/<city>_stufe_X.glb), or None."""
    stages = sorted(glob.glob(os.path.join(cdir(slug), "modell", "*_stufe_*.glb")))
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
    d = json.load(open(os.path.join(cdir("ephesos"), "daten", "ephesus_alles_komplett_v5.json"), encoding="utf-8"))["source_research_prio_1_to_5"]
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
        ("MakeHuman: body, shapes and rig of the people and statues (tools/figures/)", "MakeHuman: Körper, Formen und Skelett der Menschen und Statuen (tools/figures/)", "https://github.com/makehumancommunity/makehuman", "CC0 1.0"),
        ("Poly Haven: Horse Statue 01 (horses)", "Poly Haven: Horse Statue 01 (Pferde)", "https://polyhaven.com/a/horse_statue_01", "CC0 1.0"),
        ("Poly Haven: Marble Bust 01 (heads of male statues)", "Poly Haven: Marble Bust 01 (Köpfe männlicher Statuen)", "https://polyhaven.com/a/marble_bust_01", "CC0 1.0"),
        ("ambientCG: PBR textures (colour, normal, roughness), used in the Ephesos viewer", "ambientCG: PBR-Texturen (Farbe, Normal, Rauheit), im Ephesos-Viewer verwendet", "https://ambientcg.com/", "CC0 1.0"),
        ("three.js r128: 3D rendering in the browser", "three.js r128: 3D-Darstellung im Browser", "https://threejs.org/", "MIT"),
        ("Blender (bpy): procedural modelling and glTF export", "Blender (bpy): prozedurale Modellierung und glTF-Export", "https://www.blender.org/", "GPL"),
        ("Inter and Space Grotesk fonts via Google Fonts", "Schriften Inter und Space Grotesk über Google Fonts", "https://fonts.google.com/", "OFL"),
    ]
    tl = "".join(f'<li><a href="{u}" rel="noopener">{t(E(a), E(b))}</a><br><span class="lic">{E(l)}</span></li>' for a, b, u, l in tools)
    return f"""<h2 id="sources">{t("Sources", "Quellen")}</h2>
<details open><summary>{t("Ephesos: data and research references", "Ephesos: Daten und Recherchequellen")}</summary><div class="in">
<p>{t("The Ephesos model takes positions from OpenStreetMap (© OpenStreetMap contributors, ODbL 1.0), terrain from the Copernicus DEM GLO-30 and sizes and materials from the project data set v5 in <code>ephesos/daten/</code>. The data file lists these sources; licences are as stated there and often unconfirmed.",
     "Das Ephesos-Modell nutzt Positionen aus OpenStreetMap (© OpenStreetMap contributors, ODbL 1.0), Gelände aus dem Copernicus DEM GLO-30 sowie Maße und Materialien aus dem Projektdatensatz v5 in <code>ephesos/daten/</code>. Die Datendatei nennt diese Quellen; die Lizenzen stehen so dort und sind oft unbestätigt.")}</p>
<ul class="plain src">{"".join(items)}</ul></div></details>
<details open><summary>{t("Assets and tools", "Assets und Werkzeuge")}</summary><div class="in"><ul class="plain src">{tl}</ul></div></details>
<details><summary>{t("Other cities", "Weitere Städte")}</summary><div class="in"><p>{t("Sources for the other cities are not verified yet; checking them is the first step for each area.", "Die Quellen der übrigen Städte sind noch nicht verifiziert; ihre Prüfung ist jeweils der erste Schritt im Bereich.")}</p></div></details>"""


MAP_CSS = """
.wide{max-width:1600px;margin:0 auto;padding:0 max(16px,env(safe-area-inset-left,0px))}
:root{--water:#f4f8f9;--lab:rgba(255,255,255,.94)}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--water:#0a1316;--lab:rgba(21,35,41,.94)}:root:not([data-theme=light]) .map img{filter:brightness(.42) saturate(.6)}}
:root[data-theme=dark]{--water:#0a1316;--lab:rgba(21,35,41,.94)}
:root[data-theme=dark] .map img{filter:brightness(.42) saturate(.6)}
.bar{display:flex;flex-wrap:wrap;gap:10px 20px;align-items:center;justify-content:space-between;margin-top:20px}
.seg{display:flex;flex-wrap:wrap;gap:8px}
.chip{font:500 14px Inter,system-ui,sans-serif;min-height:44px;padding:0 16px;border-radius:99px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}
.chip[aria-pressed=true]{background:var(--accent);color:var(--accent-fg);border-color:var(--accent)}
.mapcard{margin-top:14px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px}
.mapscroll{overflow-x:auto;border-radius:10px}
.map{position:relative;aspect-ratio:2.2/1;min-width:680px;overflow:hidden;border-radius:10px;background:var(--water)}
.map img{position:absolute;max-width:none;transition:left .6s ease,top .6s ease,width .6s ease,height .6s ease}
.zoomrect{position:absolute;left:46.36%;top:18.73%;width:20.61%;height:20.61%;border:2px dashed var(--accent);border-radius:10px;background:transparent;cursor:pointer;padding:0}
.zoomrect span{position:absolute;left:50%;top:-34px;transform:translateX(-50%);white-space:nowrap;font:600 12.5px/1 Inter,sans-serif;color:var(--accent-fg);background:var(--accent);padding:6px 9px;border-radius:6px}
.back{position:absolute;left:12px;top:12px;z-index:3}
.mk{position:absolute;width:44px;height:44px;margin:-22px 0 0 -22px;padding:0;border:0;background:none;cursor:pointer;display:flex;align-items:center;justify-content:center}
.dot{width:14px;height:14px;border-radius:50%;border:2px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.35)}
.s-live{background:var(--live)}.s-wip{background:var(--wip)}.dot.s-idea{background:var(--card);border:2px dashed var(--muted);box-shadow:none}
.mk.sel .dot{width:20px;height:20px;outline:3px solid var(--accent);outline-offset:2px}
.lab{position:absolute;white-space:nowrap;font:500 12.5px/1 Inter,sans-serif;color:var(--fg);background:var(--lab);padding:4px 7px;border-radius:6px;pointer-events:none}
.lab.off{visibility:hidden}.mk:hover,.mk:focus-visible{z-index:5}.mk:hover .lab.off,.mk:focus-visible .lab.off{visibility:visible}
.lab-r{left:32px;top:50%;transform:translateY(-50%)}.lab-l{right:32px;top:50%;transform:translateY(-50%)}.lab-t{bottom:30px;left:50%;transform:translateX(-50%)}.lab-b{top:30px;left:50%;transform:translateX(-50%)}
.mini{position:absolute;width:7px;height:7px;margin:-3.5px 0 0 -3.5px;border-radius:50%}
.mini.s-idea,.ldot.s-idea{background:var(--card);border:1.5px solid var(--muted)}
.ldot{flex:none;width:12px;height:12px;border-radius:50%}
.legend{display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center;padding:12px 4px 2px;font-size:13px;color:var(--muted)}
.legend>span{display:inline-flex;align-items:center;gap:8px}
.detail{margin-top:14px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:24px;scroll-margin-top:60px}
.dhead{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:16px 32px}
.dhead h2{margin:8px 0 6px;font-size:32px}
.dmeta{margin:0;color:var(--muted);font-size:15px}.dmeta code{font-size:13px}
.pill.idea{color:var(--muted);background:var(--line)}
.btns{display:flex;flex-wrap:wrap;gap:8px}
.btn.ghost{background:transparent;color:var(--accent);box-shadow:inset 0 0 0 1px var(--accent)}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr));gap:12px;margin-top:20px}
.facts article{background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.facts h3{margin:0 0 8px;font:600 12.5px Inter,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}
.facts p{margin:0;font-size:15px}
.dsrc{margin:16px 0 0;font-size:13px;color:var(--muted)}
.places h3{margin:26px 0 12px;font-size:20px}
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}
.item{display:flex;align-items:center;gap:10px;width:100%;min-height:52px;padding:8px 12px;border:1px solid var(--line);border-radius:10px;background:var(--card);text-align:left;cursor:pointer;font:inherit;color:inherit}
.item.on{border-color:var(--accent);box-shadow:inset 0 0 0 1px var(--accent)}
.item b{display:block;font-size:15px}.item small{display:block;font-size:12.5px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.item>span:last-child{min-width:0}
@media (prefers-reduced-motion:reduce){.map img{transition:none}}
"""

MAP_JS = r"""<script>(function(){
var D=JSON.parse(document.getElementById('mapdata').textContent),P=D.places,lang='en',st={view:'med',filter:'all',sel:null};
var U={en:{live:'Live',wip:'In progress',idea:'Proposal',stage:'Model stage ',ctx:'Historical context',who:'Builders and peoples',fd:'Discovery and excavation',why:'Why it matters',src:'Sources',viewer:'Open 3D viewer',area:'Open section',noproj:'Not part of the project yet.',med:'Mediterranean: ',places:' places',all:'All places',groups:['Live','In progress','Proposals'],E:'E',dec:'.'},
de:{live:'Live',wip:'In Arbeit',idea:'Vorschlag',stage:'Modell Stufe ',ctx:'Geschichtliche Einordnung',who:'Erbauer und Völker',fd:'Entdeckung und Ausgrabung',why:'Warum besonders',src:'Quellen',viewer:'3D-Viewer öffnen',area:'Bereich öffnen',noproj:'Noch nicht im Projekt.',med:'Mittelmeerraum: ',places:' Orte',all:'Alle Orte',groups:['Live','In Arbeit','Vorschläge'],E:'O',dec:','}};
var V={med:{x0:-12,x1:56,y0:51.91,y1:21,img:['-247.06%','-90.88%','529.41%','485.29%']},world:{x0:-165,x1:165,y0:80,y1:-70,img:['-4.55%','0%','109.09%','100%']}};
var $=function(i){return document.getElementById(i)},img=$('mapimg'),marks=$('marks');
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function T(o){return o?(o[lang]||o.en):''}
function inMed(p){return p.lon>=-12&&p.lon<=56&&p.lat>=21&&p.lat<=51.91}
function shown(p){return st.filter==='all'||st.filter===p.status}
function byId(id){for(var i=0;i<P.length;i++)if(P[i].id===id)return P[i]}
function status(p){var u=U[lang];return p.status==='live'?u.live:p.status==='idea'?u.idea:(p.stage?u.stage+p.stage:u.wip)}
function coord(p){var u=U[lang],f=function(v){return Math.abs(v).toFixed(2).replace('.',u.dec)};return f(p.lat)+'° '+(p.lat>=0?'N':'S')+' · '+f(p.lon)+'° '+(p.lon>=0?u.E:'W')}
function renderMap(){
  var v=V[st.view],med=st.view==='med',h='',n=0;
  img.style.left=v.img[0];img.style.top=v.img[1];img.style.width=v.img[2];img.style.height=v.img[3];
  P.forEach(function(p){
    if(!shown(p))return;if(inMed(p))n++;
    var x=(p.lon-v.x0)/(v.x1-v.x0)*100,y=(v.y0-p.lat)/(v.y0-v.y1)*100;
    if(x<0||x>100||y<0||y>100)return;
    var pos='left:'+x.toFixed(2)+'%;top:'+y.toFixed(2)+'%';
    if(!med&&inMed(p)){h+='<span class="mini s-'+p.status+'" style="'+pos+'" aria-hidden="true"></span>';return}
    h+='<button type="button" class="mk'+(p.id===st.sel?' sel':'')+'" style="'+pos+'" data-id="'+p.id+'" aria-label="'+esc(T(p.name)+', '+status(p))+'"><span class="dot s-'+p.status+'"></span><span class="lab lab-'+p.side+'">'+esc(T(p.name))+'</span></button>';
  });
  marks.innerHTML=h;placeLabels();
  var sm=marks.querySelector('.mk.sel'),sc=marks.closest('.mapscroll');
  if(sm&&sc.scrollWidth>sc.clientWidth)sc.scrollLeft=Math.max(0,sm.offsetLeft+22-sc.clientWidth/2);
  $('zoomrect').hidden=med;$('zoomlab').textContent=U[lang].med+n+U[lang].places;$('back').hidden=!med;
  document.querySelectorAll('[data-v]').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===st.view))});
  document.querySelectorAll('[data-f]').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.f===st.filter))});
}
// Labels: own side first, then the other sides; a label that would still cover another one or a dot stays hidden until its place is selected or hovered.
function placeLabels(){
  var ms=[].slice.call(marks.querySelectorAll('.mk')),box=marks.closest('.map').getBoundingClientRect(),used=[];
  var dots=ms.map(function(m){var r=m.querySelector('.dot').getBoundingClientRect();return{m:m,l:r.left+2,r:r.right-2,t:r.top+2,b:r.bottom-2}});
  function hit(a,b){return a.left<b.r&&a.right>b.l&&a.top<b.b&&a.bottom>b.t}
  ms.sort(function(a,b){return b.classList.contains('sel')-a.classList.contains('sel')||(byId(b.dataset.id).status==='live')-(byId(a.dataset.id).status==='live')});
  ms.forEach(function(m){var l=m.querySelector('.lab'),own=byId(m.dataset.id).side,ok=false;
    [own].concat(['r','l','t','b'].filter(function(k){return k!==own})).some(function(k){l.className='lab lab-'+k;var q=l.getBoundingClientRect();
      ok=q.left>=box.left&&q.right<=box.right&&q.top>=box.top&&q.bottom<=box.bottom&&!used.some(function(u){return hit(q,u)})&&!dots.some(function(d){return d.m!==m&&hit(q,d)});
      if(ok)used.push({l:q.left,r:q.right,t:q.top,b:q.bottom});return ok});
    if(!ok){l.className='lab lab-'+own+(m.classList.contains('sel')?'':' off')}});
}
var rz;addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(placeLabels,150)});
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){placeLabels()});
function renderDetail(){
  var p=byId(st.sel),u=U[lang],b='';
  if(p.viewer)b+='<a class="btn" href="'+esc(p.viewer)+'">'+u.viewer+'</a>';
  if(p.area)b+='<a class="btn ghost" href="'+esc(p.area)+'">'+u.area+'</a>';
  if(p.status==='idea')b+='<span class="dmeta">'+u.noproj+'</span>';
  var f=[[u.ctx,p.context],[u.who,p.builders],[u.fd,p.discovery],[u.why,p.significance]].map(function(k){return '<article><h3>'+k[0]+'</h3><p>'+esc(T(k[1]))+'</p></article>'}).join('');
  var s=(p.sources||[]).map(function(x){return '<a href="'+esc(x)+'" rel="noopener">Wikipedia: '+esc(decodeURIComponent(x.split('/').pop()).replace(/_/g,' '))+'</a>'}).join(', ');
  $('detail').innerHTML='<div class="dhead"><div><span class="pill '+(p.status==='live'?'live':p.status==='idea'?'idea':'wip')+'">'+esc(status(p))+'</span><h2>'+esc(T(p.name))+'</h2><p class="dmeta">'+esc(T(p.period))+' · <code>'+coord(p)+'</code></p></div><div class="btns">'+b+'</div></div><div class="facts">'+f+'</div>'+(s?'<p class="dsrc">'+u.src+': '+s+'</p>':'');
  $('detail').setAttribute('aria-label',T(p.name));
}
function renderList(){
  var u=U[lang],h='';
  [['live',0],['wip',1],['idea',2]].forEach(function(g){
    if(st.filter!=='all'&&st.filter!==g[0])return;
    var L=P.filter(function(p){return p.status===g[0]});if(!L.length)return;
    h+='<h3>'+u.groups[g[1]]+' ('+L.length+')</h3><div class="pgrid">'+L.map(function(p){return '<button type="button" class="item'+(p.id===st.sel?' on':'')+'" data-pick="'+p.id+'"><span class="ldot s-'+p.status+'"></span><span><b>'+esc(T(p.name))+'</b><small>'+esc(T(p.period))+'</small></span></button>'}).join('')+'</div>';
  });
  $('plist').innerHTML=h;$('plist').setAttribute('aria-label',u.all);
}
function all(){renderMap();renderDetail();renderList()}
function select(id,jump){var p=byId(id);if(!p)return;st.sel=id;if(jump)st.view=inMed(p)?'med':'world';try{history.replaceState(null,'','#'+id)}catch(e){}all();if(jump)$('detail').scrollIntoView({block:'nearest'})}
marks.addEventListener('click',function(e){var b=e.target.closest('[data-id]');if(b)select(b.dataset.id,false)});
$('plist').addEventListener('click',function(e){var b=e.target.closest('[data-pick]');if(b)select(b.dataset.pick,true)});
$('zoomrect').addEventListener('click',function(){st.view='med';renderMap()});
$('back').addEventListener('click',function(){st.view='world';renderMap()});
document.querySelectorAll('[data-v]').forEach(function(b){b.addEventListener('click',function(){st.view=b.dataset.v;renderMap()})});
document.querySelectorAll('[data-f]').forEach(function(b){b.addEventListener('click',function(){st.filter=b.dataset.f;renderMap();renderList()})});
var h=location.hash.slice(1);st.sel=byId(h)?h:D.start;st.view=inMed(byId(st.sel))?'med':'world';
window.ac3dLang=function(l){lang=l==='de'?'de':'en';all()};
lang=document.documentElement.getAttribute('data-lang')==='de'?'de':'en';all();
})();</script>"""


def map_data(cities):
    """Places for the home map: project cities (name, period, status, links from city.json) plus proposals from site/map.json."""
    m = json.load(open(os.path.join(ROOT, "site", "map.json"), encoding="utf-8"))
    by_slug = {c["slug"]: c for c in cities}
    featured = next(c for c in cities if c["status"] == "live")
    places = []
    for p in m["places"]:
        q = {k: p[k] for k in ("id", "lat", "lon", "side", "context", "builders", "discovery", "significance", "sources")}
        c = by_slug.get(p.get("slug"))
        if c:
            q.update(name={"en": c["name"][0], "de": c["name"][1]}, period={"en": c["period"][0], "de": c["period"][1]},
                     status="live" if c["status"] == "live" else "wip", stage=None if c["status"] == "live" else stage_letter(c["slug"]))
            if c is featured:                       # its page is the viewer
                q["viewer"] = c.get("link", c["slug"] + "/")
            else:
                q["area"] = c["slug"] + "/"
                if has_viewer(c):
                    q["viewer"] = c["slug"] + "/viewer/"
        else:
            q.update(name=p["name"], period=p["period"], status="idea")
        places.append(q)
    missing = [c["slug"] for c in cities if c["slug"] not in {p.get("slug") for p in m["places"]}]
    if missing:
        sys.exit("site/map.json lacks a map entry for: " + ", ".join(missing))
    return {"start": featured["slug"], "places": places}


def overview(cities):
    data = map_data(cities)
    n_live = sum(p["status"] == "live" for p in data["places"])
    n_wip = sum(p["status"] == "wip" for p in data["places"])
    n_idea = sum(p["status"] == "idea" for p in data["places"])
    js_data = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    noscript = "".join(f'<li><a href="{c.get("link", c["slug"] + "/") if c["status"] == "live" and c is next(x for x in cities if x["status"] == "live") else c["slug"] + "/"}">{tt(c["name"])}</a></li>' for c in cities)
    idea_leg = f'''<span><span class="ldot s-idea" style="border-style:dashed"></span>{t("Proposal: not in the project yet", "Vorschlag: noch nicht im Projekt")}</span>''' if n_idea else ""
    chips = lambda attr, opts: "".join(f'<button type="button" class="chip" data-{attr}="{k}" aria-pressed="false">{t(en, de)}</button>' for k, en, de in opts)
    body = f"""<div class="wide"><header class="top"><div><h1>Ancient Cities 3D</h1>
<p class="lead">{t("Procedural 3D reconstructions of ancient cities, built with Blender and shown in the browser. Choose a place on the map to read its history and open its section or 3D viewer.", "Prozedurale 3D-Rekonstruktionen antiker Städte, mit Blender erstellt und im Browser gezeigt. Wählen Sie einen Ort auf der Karte, um seine Geschichte zu lesen und seinen Bereich oder 3D-Viewer zu öffnen.")}</p></div>
<p style="margin:8px 0 0;color:var(--muted);font-size:14px">{t(f"{n_live} live · {n_wip} in progress{f" · {n_idea} proposals" if n_idea else ""}", f"{n_live} live · {n_wip} in Arbeit{f" · {n_idea} Vorschläge" if n_idea else ""}")}</p></header>
<div class="bar"><div class="seg" role="group" aria-label="Filter">{chips("f", [("all", "All", "Alle"), ("live", "Live", "Live"), ("wip", "In progress", "In Arbeit"), *([("idea", "Proposals", "Vorschläge")] if n_idea else [])])}</div>
<div class="seg" role="group" aria-label="Map view / Kartenausschnitt">{chips("v", [("world", "World", "Welt"), ("med", "Mediterranean", "Mittelmeer")])}</div></div>
<section class="mapcard" aria-label="World map / Weltkarte"><div class="mapscroll"><div class="map">
<img id="mapimg" src="weltkarte.svg" alt="" width="3600" height="1500">
<button type="button" class="zoomrect" id="zoomrect" aria-label="Zoom to the Mediterranean / Mittelmeerraum vergrößern" hidden><span id="zoomlab"></span></button>
<button type="button" class="chip back" id="back" hidden>{t("← World view", "← Weltansicht")}</button>
<div id="marks"></div></div></div>
<div class="legend"><span><span class="ldot s-live"></span>{t("Live: 3D viewer published", "Live: 3D-Viewer veröffentlicht")}</span><span><span class="ldot s-wip"></span>{t("In progress: own section with viewer, model being built", "In Arbeit: eigener Bereich mit Viewer, Modell im Aufbau")}</span>{idea_leg}<span style="margin-left:auto">{t("Map: Natural Earth (public domain)", "Karte: Natural Earth (gemeinfrei)")}</span></div></section>
<section class="detail" id="detail" aria-live="polite"><noscript><ul class="plain">{noscript}</ul></noscript></section>
<section class="places" id="plist"></section>

{sources_html()}
<footer>{t("All models are reconstructions based on the listed data, not surveys. City texts on the map are checked against the Wikipedia articles named with each place. Source code and data:", "Alle Modelle sind Rekonstruktionen auf Basis der genannten Daten, keine Bauaufnahmen. Die Stadttexte der Karte sind an den bei jedem Ort genannten Wikipedia-Artikeln geprüft. Quellcode und Daten:")} <a href="{REPO_URL}">GitHub</a>.</footer></div>
<script type="application/json" id="mapdata">{js_data}</script>
{MAP_JS}"""
    return page("Ancient Cities 3D", "Procedural 3D reconstructions of ancient cities on a world map, with history, builders and excavation of each place.", body, 0, extra_css=MAP_CSS)


def has_viewer(c):
    """Opt-in: a city publishes its viewer only with "viewer": true in its city.json and a built viewer/index.html
    or a viewer/config.json (viewer made from the Ephesos template)."""
    v = os.path.join(cdir(c["slug"]), "viewer")
    return c.get("viewer") is True and any(os.path.isfile(os.path.join(v, f)) for f in ("index.html", "config.json"))


def viewer_config(slug):
    """Settings for a viewer made from the Ephesos template: the city's own viewer/config.json, else site/viewers.json, else None."""
    own = os.path.join(cdir(slug), "viewer", "config.json")
    if os.path.isfile(own):
        return json.load(open(own, encoding="utf-8"))
    return json.load(open(os.path.join(ROOT, "site", "viewers.json"), encoding="utf-8")).get(slug)


def city_banner(c):
    if c["status"] == "live" and has_viewer(c):     # live: no work-in-progress banner, only the viewer button
        return f'<p style="margin-top:14px"><a class="btn" href="viewer/">{t("Open the 3D viewer →", "3D-Viewer öffnen →")}</a></p>'
    if has_viewer(c) and (viewer_config(c["slug"]) or {}).get("terrain_only"):
        return f'<div class="banner">{t("The viewer shows the real terrain only. Buildings follow after the source research.", "Der Viewer zeigt bisher nur das echte Gelände. Die Bauten folgen nach der Quellenrecherche.")}</div>' \
               f'<p style="margin-top:14px"><a class="btn" href="viewer/">{t("Open the 3D viewer →", "3D-Viewer öffnen →")}</a></p>'
    if has_viewer(c):
        return f'<div class="banner">{t("A first 3D model stage is built. Open the viewer below.", "Eine erste 3D-Modellstufe ist gebaut. Der Viewer ist unten verlinkt.")}</div>' \
               f'<p style="margin-top:14px"><a class="btn" href="viewer/">{t("Open the 3D viewer →", "3D-Viewer öffnen →")}</a></p>'
    if c.get("banner"):
        return f'<div class="banner">{tt(c["banner"])}</div>'
    stages = sorted(glob.glob(os.path.join(cdir(c["slug"]), "modell", "*_stufe_*.glb")))
    if stages:
        letter = os.path.basename(stages[-1]).split("_stufe_")[1][0].upper()
        return f'<div class="banner">{t(f"Stage {letter} of the 3D model is built. The viewer follows.", f"Stufe {letter} des 3D-Modells ist gebaut. Der Viewer folgt.")}</div>'
    return f'<div class="banner">{t("In progress: planning stage. There is no 3D model for this area yet.", "In Arbeit: Planungsstand. Für diesen Bereich gibt es noch kein 3D-Modell.")}</div>'


def copy_city_viewers(cities):
    """Each city's viewer/ (built index.html and model payload, no template) is published under docs/<slug>/viewer/.
    Cities with a viewer/config.json or an entry in site/viewers.json get their page built from the Ephesos template instead, so all viewers match."""
    for c in cities:
        src = os.path.join(cdir(c["slug"]), "viewer")
        if not has_viewer(c):
            continue
        dst = os.path.join(DOCS, c["slug"], "viewer")
        shutil.rmtree(dst, ignore_errors=True)
        os.makedirs(dst, exist_ok=True)
        for name in os.listdir(src):
            if name.endswith(".template.html") or name.startswith(".") or name in ("config.json", "README.md", "extra.js"):
                continue
            path = os.path.join(src, name)
            (shutil.copytree if os.path.isdir(path) else shutil.copyfile)(path, os.path.join(dst, name))
        out = os.path.join(dst, "index.html")
        cfg = viewer_config(c["slug"])
        html = ported_viewer(c, cfg) if cfg else open(out, encoding="utf-8").read()
        open(out, "w", encoding="utf-8").write(integrate_viewer(html, c["slug"]))


# Fallback palette for viewers that do not react to data-theme themselves (same values as the site).
VIEWER_THEME_CSS = """
:root[data-theme=light]{--bg:#dfe7ea;--fg:#14262d;--muted:#506770;--accent:#17697a;--accent-fg:#fff;--panel:rgba(255,255,255,.88);--line:rgba(20,38,45,.18);color-scheme:light}
:root[data-theme=dark]{--bg:#0f1a1f;--fg:#e4eef1;--muted:#97aab2;--accent:#62bccb;--accent-fg:#0b1519;--panel:rgba(16,27,32,.88);--line:rgba(228,238,241,.18);color-scheme:dark}
"""
# Pages that mark text with lang="de" / lang="en" show only the chosen language.
VIEWER_LANG_CSS = """
html[data-lang=de] body [lang=en]:not(.ctl *),html[data-lang=en] body [lang=de]:not(.ctl *){display:none!important}
html[data-lang=de] body [lang=de],html[data-lang=en] body [lang=en]{display:revert!important}
"""


def figures_tag(html, depth):
    """Shared people, statues and avatar (tools/figures/), loaded by every viewer from docs/assets/figures/"""
    import hashlib
    src, dst = os.path.join(ROOT, "tools", "figures"), os.path.join(DOCS, "assets", "figures")
    os.makedirs(dst, exist_ok=True)
    h = hashlib.md5()
    for f, a in (("figures.js", src), ("walker.bin", os.path.join(src, "data")), ("people.bin", os.path.join(src, "data")), ("statues.bin", os.path.join(src, "data")),
                 ("inka_walker.bin", os.path.join(src, "data")), ("inka_people.bin", os.path.join(src, "data")),
                 ("nabataer_walker.bin", os.path.join(src, "data")), ("nabataer_people.bin", os.path.join(src, "data"))):
        b = open(os.path.join(a, f), "rb").read(); h.update(b); open(os.path.join(dst, f), "wb").write(b)
    html = re.sub(r"<!-- figures -->.*?\n", "", html)
    i = html.rfind("</body>"); i = i if i >= 0 else len(html)
    return html[:i] + f'\n<!-- figures --><script src="{"../" * depth}assets/figures/figures.js?v={h.hexdigest()[:8]}"></script>\n' + html[i:]


def integrate_viewer(html, slug):
    """Same controls on every viewer, added when the site is built (city folders stay untouched):
    language and theme switch (DE/US flags, sun/moon) with the stored choice, and the coordinate HUD + minimap
    (tools/hud_inject.js) where a viewer has none of its own. Idempotent."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("inject_hud", os.path.join(ROOT, "tools", "inject_hud.py"))
    hud = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hud)
    def head_pos(h):                                 # end of <head>; fragments without one: after <meta charset>
        i = h.find("</head>")
        if i >= 0:
            return i
        m = re.search(r"<meta charset[^>]*>\n?", h)
        return m.end() if m else 0

    def body_start(h):                               # start of the visible page: after <body>, else before the first canvas
        m = re.search(r"<body[^>]*>", h)
        return m.end() if m else max(h.find("<canvas"), 0)

    def body_end(h):
        i = h.rfind("</body>")
        return i if i >= 0 else len(h)
    own_theme = "data-theme" in html                 # decided on the viewer as built, before anything is added
    if "ac3d-lang" not in html:                      # stored language/theme before first paint
        i = head_pos(html)
        html = html[:i] + HEAD_JS + "\n" + html[i:]
    extra = ""
    m = re.search(r'(<div class="trow">)(<a [^>]*>.*?</a>)?(<div><h1>)', html)
    if m:                                            # same round back button as Ephesos, to the world map
        html = html[:m.start()] + m.group(1) + '<a id="bBack" href="../../" title="All cities / Alle Städte" aria-label="All cities / Alle Städte">←</a>' + m.group(3) + html[m.end():]
        extra += BACK_CSS
    html = html.replace(SCALE_JS[0], SCALE_JS[1])
    for q in ('\\"', "'"):                         # source links in viewer notes: the page sits one level deeper than Ephesos
        html = html.replace(f"href={q}../#sources{q}", f"href={q}../../#sources{q}")
    if 'class="ctl"' not in html:
        extra += CTL_CSS
        if re.search(r"#bar\{position:fixed;left:0;right:0;top:0", html):   # full-width top bar: switch goes to the bottom right
            extra += ".ctl{top:auto!important;bottom:max(12px,env(safe-area-inset-bottom,0px));left:auto;right:max(12px,env(safe-area-inset-right,0px));transform:none}\n"
            extra += "#bar{z-index:6}\ndiv#geo{top:74px!important}\n"   # the bar sat behind the canvas; HUD below the bar
        i = body_start(html)
        html = html[:i] + "\n" + CTL_HTML + "\n" + html[i:]
        i = body_end(html)
        html = html[:i] + "\n" + FOOT_JS + "\n" + html[i:]
    extra += VIEWER_CTL_CSS
    if not own_theme:
        extra += VIEWER_THEME_CSS
    extra += VIEWER_LANG_CSS
    if 'id="bLang"' in html and "function applyLang" in html:   # viewer with its own DE/EN button: follow the shared switch
        i = body_end(html)
        html = html[:i] + '<script>(function(){var b=document.getElementById("bLang");if(b)b.hidden=true;var p=window.ac3dLang;window.ac3dLang=function(l){if(p)p(l);try{lang=l==="de"?"de":"en";applyLang()}catch(e){}};var d=document.documentElement.getAttribute("data-lang");if(d)window.ac3dLang(d)})();</script>\n' + html[i:]
    i = head_pos(html)
    html = html[:i] + "<style>" + extra + "</style>\n" + html[i:]
    has_own_hud = 'id="geo"' in html and "<!-- hud -->" not in html
    if not has_own_hud:
        html = re.sub(r"<!-- hud -->.*?<!-- /hud -->\n?", "", html, flags=re.S)
        if "window.__viewer" not in html:
            html, n = re.subn(r"(controls = new THREE\.OrbitControls\([^;]*;)", r"\1 window.__viewer = {scene: scene, camera: camera, controls: controls};", html, count=1)
            if not n:
                sys.exit("no OrbitControls line for the HUD in " + slug)
        i = body_end(html)
        html = html[:i] + "\n" + hud.BLOCK + "\n" + html[i:]
    return mobile_bar.inject(walk_core.inject(figures_tag(html, 2)))                   # phone interface: bar at the bottom, the same in every city


def next_steps(c):
    if c["status"] == "live":                       # live cities have no planning steps left
        return ""
    return f"""<h2>{t("Next steps", "Nächste Schritte")}</h2><ol class="plain" style="padding-left:20px">
<li>{t("Verify the data with the prepared research brief: real terrain data, plans and dimensions, licences.", "Die Daten mit dem vorbereiteten Rechercheauftrag prüfen: echte Geländedaten, Pläne und Maße, Lizenzen.")}</li>
<li>{t("Build terrain and structures with the Blender scripts and the building kit from the Ephesos pipeline.", "Gelände und Bauwerke mit den Blender-Skripten und dem Bauteil-Kit der Ephesos-Pipeline erstellen.")}</li>
<li>{t("Publish a browser viewer in this area, with walk mode.", "Einen Browser-Viewer mit Rundgang in diesem Bereich veröffentlichen.")}</li></ol>"""


def city_footer(c):
    if c["status"] == "live":                       # live: point to the city's own sources and assumptions
        return f'<footer>{t("Sources, licences and assumptions are listed in the", "Quellen, Lizenzen und Annahmen stehen im")} <a href="{REPO_URL}/tree/main/{cpath(c["slug"])}/daten">{t("data folder on GitHub", "Datenordner auf GitHub")}</a>.</footer>'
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


BACK_CSS = "#bBack{flex:none!important;display:grid!important;place-items:center;width:28px!important;height:28px!important;padding:0!important;margin:0!important;border-radius:50%!important;border:1.5px solid var(--muted)!important;color:var(--muted)!important;text-decoration:none!important;font:600 15px/1 Inter,sans-serif!important;opacity:1!important;white-space:nowrap}\n#bBack:hover{color:var(--accent)!important;border-color:var(--accent)!important}\n@media (max-width:760px){#bBack{width:24px!important;height:24px!important;font-size:13px!important}}\n"
VIEWER_CTL_CSS = """
.ctl{--ctl-bg:var(--panel);top:max(12px,env(safe-area-inset-top,0px));left:50%;right:auto;transform:translateX(-50%);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px)}
@media (max-width:760px){
 .ctl{top:max(8px,env(safe-area-inset-top,0px))!important;left:auto!important;right:max(8px,env(safe-area-inset-right,0px))!important;transform:none!important;padding:2px}
 .ctl button{width:28px;height:28px}
 #ui{grid-template-rows:auto auto auto 1fr auto!important}
 #title{grid-row:1!important;max-width:calc(100% - 146px)!important;z-index:3}
 #title h1{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 #title .trow>div{min-width:0}
 #side{grid-row:2!important;justify-self:start!important;max-width:100%!important;align-items:flex-start}
 #side>.panel:first-child{padding:4px!important}
 #side details>div{left:0;right:auto!important}
 #views{grid-row:5!important}
 #geo,body.walk #geo{top:116px!important}
}
"""


SCALE_JS = (' + " · Abstand zum Ziel " + ',
            ' + (document.documentElement.getAttribute("data-lang") === "de" ? " · Abstand zum Ziel " : " · distance to target ") + ')


def ported_views(slug, cfg):
    """Views of a city as {key: {p, t, de, en}} in glTF coordinates, read from the city's own viewer data."""
    src = os.path.join(cdir(slug), "viewer")
    if cfg["views"] == "views.json":                       # local x=East, y=North, z=up -> glTF (x, z, -y)
        raw = json.load(open(os.path.join(src, "views.json"), encoding="utf-8"))
        g = lambda v: [v[0], v[2], -v[1]]
        return {k: {"p": g(v["p"]), "t": g(v["t"]), "de": v["de"], "en": v["en"]} for k, v in raw.items()}
    html = open(os.path.join(src, "index.html"), encoding="utf-8").read()
    if cfg["views"] == "angkor":
        raw = json.loads(re.search(r"const VIEWS = (\{.*?\});", html).group(1))
        lab = cfg["labels"]
        return {k: {"p": v["p"], "t": v["t"], "de": lab[k][0], "en": lab[k][1]} for k, v in raw.items()}
    if cfg["views"] == "machu":
        raw = json.loads(re.search(r"var VIEWS = (\[.*?\]);", html).group(1))
        return {v["key"]: {"p": v["pos"], "t": v["tgt"], "de": v["de"], "en": v["en"]} for v in raw}
    sys.exit("unknown view source for " + slug)


def ported_viewer(c, cfg):
    """A city viewer built from the Ephesos template: same layout, controls, HUD, walk mode on every device."""
    slug, tpl = c["slug"], open(os.path.join(cdir("ephesos"), "viewer", "index.template.html"), encoding="utf-8").read()
    key = lambda k: re.sub(r"\W", "", k)                  # keys become URL hashes: no spaces
    views = {key(k): v for k, v in ported_views(slug, cfg).items()}
    cfg = dict(cfg, groups=[[a, b, [key(k) for k in ks]] for a, b, ks in cfg["groups"]], start=key(cfg["start"]), walk=key(cfg["walk"]))
    out = tpl

    def rep(a, b, n=1):
        nonlocal out
        assert out.count(a) == n, (slug, a[:70], out.count(a))
        out = out.replace(a, b)
    name_en, name_de = c["name"]
    h1 = E(name_de) if name_en == name_de else f'<span lang="en">{E(name_en)}</span><span lang="de">{E(name_de)}</span>'
    rep("<title>Ephesos 3D</title>", f"<title>{E(name_en)} 3D</title>")
    out = re.sub(r'<meta name="claude:search"[^>]*>\n', "", out)
    rep("<h1>Ephesos</h1>", f"<h1>{h1}</h1>")
    rep("<h2>Ephesos</h2>", f"<h2>{h1}</h2>")
    rep('aria-label="3D-Modell der Stadt Ephesos"', f'aria-label="3D-Modell: {E(name_de)}"')
    vj = {k: {"p": v["p"], "t": v["t"]} for k, v in views.items()}
    rep("const VIEWS = __VIEWS__;", "const VIEWS = " + json.dumps(vj, ensure_ascii=False) + ";")
    groups = [[g_de, [[k, views[k]["de"]] for k in keys]] for g_de, _, keys in cfg["groups"]]
    en_list = {g_de: g_en for g_de, g_en, _ in cfg["groups"]}
    en_list.update({k: v["en"] for k, v in views.items()})
    out = re.sub(r"const LIST = \[.*?\n\];", lambda m: "const LIST = " + json.dumps(groups, ensure_ascii=False) + ";", out, count=1, flags=re.S)
    out = re.sub(r"const HIDE = \{.*?\};", "const HIDE = {};", out, count=1)
    out = re.sub(r"const EN_LIST = \{.*?\};", lambda m: "const EN_LIST = " + json.dumps(en_list, ensure_ascii=False) + ";", out, count=1, flags=re.S)
    per, info = c["period"], cfg["info"]
    for li, lang in ((1, "de"), (0, "en")):
        start = out.index(f"  {lang}: {{ sub: ")
        end = out.index("walkStart:", start)
        sub = per[li]
        block = (f'  {lang}: {{ sub: {json.dumps(sub, ensure_ascii=False)}, infoAria: {json.dumps("Hinweise zum Modell" if lang == "de" else "Notes on the model")}, '
                 f'canvasAria: {json.dumps(("3D-Modell: " if lang == "de" else "3D model: ") + c["name"][li], ensure_ascii=False)}, viewsAria: {json.dumps("Ansichten" if lang == "de" else "Views")}, '
                 f'jumpAria: {json.dumps("Springen" if lang == "de" else "Jump")}, jump: {json.dumps("Sprung" if lang == "de" else "Jump")},\n'
                 + "".join(f"    info{i + 1}: {json.dumps(t_, ensure_ascii=False)},\n" for i, t_ in enumerate(info[lang])) + "    ")
        out = out[:start] + block + out[end:]
        for key, labels in cfg.get("toggles", {}).items():
            out = re.sub(rf'(  {lang}: \{{ sub: .*?){key}: "[^"]*"', lambda m: m.group(1) + f'{key}: {json.dumps(labels[0 if lang == "de" else 1], ensure_ascii=False)}', out, count=1, flags=re.S)
    first = next(iter(views))
    rep('goTo(VIEWS[start] ? start : "Stadtkern", true);', f'goTo(VIEWS[start] ? start : {json.dumps(cfg.get("start", first))}, true);')
    rep("VIEWS.Celsus", f'VIEWS[{json.dumps(cfg["walk"])}]', 2)
    # model specifics: own UV textures and colours (no triplanar ambientCG textures), lights from the file off,
    # payload with or without gzip, terrain and categories by the city's mesh names
    rep("const COLORS = [[/marble/i, 0xe9e2d3], [/stone/i, 0xd8d2c5], [/blue/i, 0x8d969e]];", "const COLORS = [];")
    if cfg.get("terrain_tex"):                             # ground texture shared with Ephesos, no copy per city
        rep("function kindOf(n) {", 'function kindOf(n) { return /Gelaende/i.test(n) ? "terrain" : null;')
        out = out.replace('loadTex("tex/', 'loadTex("../../ephesos/tex/')
    else:
        rep("function kindOf(n) {", "function kindOf(n) { return null;")
    if "water" in cfg:                                     # sea level for walk mode and minimap (inland places: none)
        rep("WATER = 2.4;", f'WATER = {cfg["water"]};')
    rep("if (/Gelaende/i.test(n)) m.color.setHex(0xcfd0b4); ", "")
    rep("const catOf = n => /^Baum/.test(n) ? \"baum\" : /^Haus[_\\d]/.test(n) ? \"haus\" : /Dach/.test(n) ? \"dach\"",
        "const catOf = n => /^(Baum|Busch|Palme)/.test(n) ? \"baum\" : /^Haus[_\\d]/.test(n) ? \"haus\" : /Dach|^Decke/.test(n) ? \"dach\"")
    rep("if (arr.length < 6) {", "if (arr.length < 6 || /^Relief_/.test(arr[0].name)) {")
    rep('buf = await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();',
        'buf = u8[0] === 0x1f ? await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer() : u8.buffer;')
    rep("scene.add(gltf.scene); prepare(gltf.scene);",
        "gltf.scene.traverse(o => { if (o.isLight) o.visible = false; }); scene.add(gltf.scene); prepare(gltf.scene);"
        ' [["tTrees", "baum"], ["tHouses", "haus"], ["tRoof", "dach"], ["tMauer", "mauer"]].forEach(([id, k]) => { if (!cat[k].length) $(id).closest("label").hidden = true; }); ' + ('' if cfg.get("terrain_tex") else '$("tTex").closest("label").hidden = true;'))
    rep("/Gelaende|Terrain/i.test(o.name", f'/{cfg["terrain"]}/i.test(o.name')
    rep("Ein Klick auf eine Ansicht links setzt dich dorthin.", "Ein Klick auf einen Ort setzt dich dorthin.")
    rep("Clicking a view on the left places you there.", "Clicking a place puts you there.")
    rep(SCALE_JS[0], SCALE_JS[1])
    if not info["de"][1]:                                   # empty note line is not shown
        rep('<p class="note" data-i18n="info2"></p>', "")
    if cfg.get("extra"):                                   # opt-in: the city's own script (textures, payload decoder, notes), overrides template functions
        rep("async function load() {", open(os.path.join(cdir(slug), "viewer", cfg["extra"]), encoding="utf-8").read() + "\nasync function load() {")
    if cfg.get("relief"):                                  # Angkor: clicking a relief names its scene (labels from the city's viewer)
        atpl = open(os.path.join(cdir(slug), "viewer", "index.template.html"), encoding="utf-8").read()
        labels = re.search(r"(const MOTIV_LABEL = \{.*?\n\};\nconst WAND = \{.*?\};)", atpl, re.S).group(1)
        out = out.replace("</style>", "#motiv{position:fixed;z-index:8;left:50%;transform:translateX(-50%);bottom:max(16px,env(safe-area-inset-bottom,0px));max-width:min(calc(100vw - 32px),440px);padding:8px 12px;font-size:13px}\n@media (max-width:760px){#motiv{bottom:max(64px,calc(env(safe-area-inset-bottom,0px) + 56px))}}\n</style>", 1)
        out = out.rstrip() + """
<div id="motiv" class="panel" role="status" hidden></div>
<script>
""" + labels + """
(function () {
  const pick = s => { const p = String(s).split(" / "); return LANG === "de" ? p[0] : (p[1] || p[0]); };
  const ray = new THREE.Raycaster(), ptr = new THREE.Vector2(), box = $("motiv"); let downAt = null, reliefs = null;
  canvas.addEventListener("pointerdown", e => { downAt = [e.clientX, e.clientY]; });
  canvas.addEventListener("pointerup", e => {
    if (walk.on || !downAt || Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 5) { downAt = null; return; }
    downAt = null;
    if (!reliefs || !reliefs.length) { reliefs = []; scene.traverse(o => { if (o.isMesh && o.name.startsWith("Relief_")) reliefs.push(o); }); }
    const r = canvas.getBoundingClientRect(); ptr.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ptr, camera); const hit = ray.intersectObjects(reliefs, false)[0];
    if (!hit) { box.hidden = true; return; }
    const parts = hit.object.name.split("_"), motiv = parts.slice(3, -1).join("_");   // Relief_<wall>_<wing>_<scene>_<no>
    box.textContent = pick(WAND[parts[1]] || "") + " · " + pick(MOTIV_LABEL[motiv] || motiv) + (LANG === "de" ? " · Platte " : " · panel ") + parts[parts.length - 1];
    box.hidden = false;
  });
})();
</script>
"""
    return '<meta charset="utf-8">\n' + out


def viewer():
    src = os.path.join(cdir("ephesos"), "viewer")
    built = os.path.join(src, "index.html")        # stage I and later: page made by asien/ephesos/skripte/build_viewer.py
    tpl = open(built if os.path.exists(built) else os.path.join(src, "index.template.html"), encoding="utf-8").read().replace('<meta charset="utf-8">\n', "", 1)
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
    rep(SCALE_JS[0], SCALE_JS[1])
    out = out.rstrip() + "\n" + FOOT_JS + "\n"
    dst = os.path.join(DOCS, "ephesos")
    os.makedirs(dst, exist_ok=True)
    open(os.path.join(dst, "index.html"), "w", encoding="utf-8").write('<meta charset="utf-8">\n' + mobile_bar.inject(walk_core.inject(figures_tag(out, 1))))
    shutil.copyfile(os.path.join(src, "model.b64.txt"), os.path.join(dst, "model.b64.txt"))
    shutil.rmtree(os.path.join(dst, "tex"), ignore_errors=True)
    shutil.copytree(os.path.join(src, "tex"), os.path.join(dst, "tex"))        # also used by the viewers of other cities
    if os.path.isdir(os.path.join(src, "tex_i")):
        shutil.copytree(os.path.join(src, "tex_i"), os.path.join(dst, "tex_i"), dirs_exist_ok=True)


def load_cities():
    """Each city is self-contained in <continent>/<slug>/ (rule: development only in its own folder); site/order.json sets the page order."""
    order = json.load(open(os.path.join(ROOT, "site", "order.json"), encoding="utf-8"))
    allowed = set(CONTINENTS) | {"docs", "site", "tools", ".git", ".github"}
    stray = [n for n in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, n)) and n not in allowed]
    stray += [f"{k}/{n}" for k in CONTINENTS if os.path.isdir(os.path.join(ROOT, k)) for n in os.listdir(os.path.join(ROOT, k))
              if os.path.isdir(os.path.join(ROOT, k, n)) and n not in order]
    if stray:
        sys.exit("Folders outside the layout (every city needs its own folder <continent>/<city>/ listed in site/order.json): " + ", ".join(stray))
    cities = []
    for slug in order:
        c = json.load(open(os.path.join(cdir(slug), "city.json"), encoding="utf-8"))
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
    shutil.copyfile(os.path.join(ROOT, "site", "weltkarte.svg"), os.path.join(DOCS, "weltkarte.svg"))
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
