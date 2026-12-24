"""Phone interface for every viewer (binding, see tools/DETAIL_STANDARD.md "Phone interface"): one slim bar at the bottom,
everything else in a sheet. Injected by tools/build_site.py; the viewers' own controls are moved, not duplicated."""

BLOCK = r"""<!-- mbar --><style>
#mb,#ms,#mtoast,#mgeo,#mback{display:none}
body.mbar #mback{display:grid;place-items:center;position:fixed;left:max(8px,env(safe-area-inset-left,0px));top:max(8px,env(safe-area-inset-top,0px));z-index:27;width:44px;height:44px;border-radius:50%;background:rgba(18,28,33,.52);border:1px solid rgba(255,255,255,.35);color:#fff;-webkit-tap-highlight-color:transparent}#mback svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}#mback:focus-visible{outline:2px solid #ffd34d;outline-offset:1px}
body.mbar #ui,body.mbar>.ctl,body.mbar #scale,body.mbar #hint,body.mbar #geo{display:none!important}
body.mbar #mb{position:fixed;left:50%;bottom:max(10px,env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:30;display:flex;gap:2px;padding:4px;border-radius:28px;background:rgba(18,28,33,.52);border:1px solid rgba(255,255,255,.3);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);color:#fff}
#mb button{display:grid;justify-items:center;gap:1px;min-width:64px;min-height:46px;padding:5px 8px;border:0;border-radius:23px;background:none;color:inherit;font:500 11px/1.2 Inter,system-ui,sans-serif;cursor:pointer;-webkit-tap-highlight-color:transparent}
#mb button[aria-expanded=true]{background:rgba(255,255,255,.24)}#mb svg{width:21px;height:21px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
#mb button:focus-visible,#ms button:focus-visible{outline:2px solid #ffd34d;outline-offset:1px}
body.mbar #ms{display:block;position:fixed;left:0;right:0;bottom:0;z-index:29;max-height:min(66vh,560px);max-width:560px;margin:auto;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding:10px max(16px,env(safe-area-inset-right,0px)) calc(78px + env(safe-area-inset-bottom,0px)) max(16px,env(safe-area-inset-left,0px));border-radius:20px 20px 0 0;background:var(--bg);color:var(--fg);box-shadow:0 -4px 22px rgba(0,0,0,.28);transform:translateY(105%);visibility:hidden;transition:transform .22s,visibility .22s;touch-action:pan-y;font:400 15px/1.4 Inter,system-ui,sans-serif}
body.mbar #ms.on{transform:none;visibility:visible}#ms::before{content:"";display:block;width:40px;height:4px;border-radius:2px;background:var(--line);margin:0 auto 10px}
#ms>section{display:none}#ms>section.on{display:block}
#ms #views{display:grid!important;grid-template-columns:1fr 1fr;gap:6px;width:100%;box-sizing:border-box;max-height:none!important;overflow:visible;padding:0;margin:0;background:none!important;border:0;box-shadow:none;backdrop-filter:none;-webkit-backdrop-filter:none}#ms #views #bViews{display:none!important}#ms #views.collapsed>:not(#bViews){display:block}
#ms #views h2{grid-column:1/-1;margin:10px 2px 0}#ms #views h2:first-of-type{margin-top:2px}#ms #views button{font-size:15px;padding:11px 12px;margin:0;line-height:1.25;border-radius:12px;background:var(--panel);white-space:normal;overflow-wrap:anywhere}#ms #views button[aria-current=true]{background:var(--accent);color:var(--accent-fg)}
#ms #mini{display:block!important;position:static!important;width:min(100%,46vh)!important;height:auto!important;aspect-ratio:1;margin:0 auto;border-radius:14px}
#ms #title{display:block;position:static;max-width:none;width:auto;padding:0 0 10px;margin:0;background:none;border:0;box-shadow:none;backdrop-filter:none;-webkit-backdrop-filter:none}#ms #title p{display:block;max-width:none}#ms #title .trow>div{flex:1;max-width:none}
#ms .mrow,#ms label.row{display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%;min-height:46px;box-sizing:border-box;padding:8px 14px;margin:0 0 6px;border:0;border-radius:12px;background:var(--panel);color:var(--fg);font:400 15px/1.3 Inter,system-ui,sans-serif;text-align:left;cursor:pointer}#ms label.row{flex-direction:row-reverse}#ms label.row input{width:20px;height:20px;accent-color:var(--accent)}
#ms #bPers{background:var(--accent);color:var(--accent-fg)}#ms .ctl{position:static!important;transform:none!important;display:flex;width:max-content;margin:0 0 8px;box-shadow:none}
body.mbar #mgeo{display:block;position:fixed;right:0;top:max(8px,env(safe-area-inset-top,0px));z-index:27;margin:0;padding:5px max(8px,env(safe-area-inset-right,0px)) 5px 9px;border:0;border-radius:10px 0 0 10px;background:rgba(18,28,33,.42);color:#fff;font:500 11.5px/1.35 ui-monospace,SFMono-Regular,Menlo,monospace;text-align:right;white-space:pre;font-variant-numeric:tabular-nums;cursor:pointer}
body.mbar #pad{left:max(20px,env(safe-area-inset-left,0px));bottom:calc(86px + env(safe-area-inset-bottom,0px));width:104px;height:104px;background:rgba(255,255,255,.10);border-color:rgba(255,255,255,.5);opacity:.6}
body.mbar #pad i{width:42px;height:42px;margin:-21px;background:rgba(255,255,255,.75)}
body.mbar #jump{right:max(20px,env(safe-area-inset-right,0px));bottom:calc(100px + env(safe-area-inset-bottom,0px));width:56px;height:56px;font-size:0;color:#fff;background:rgba(18,28,33,.42);border:1px solid rgba(255,255,255,.4)}
body.mbar #jump::before{content:"";display:block;width:14px;height:14px;margin:6px auto 0;border:solid #fff;border-width:3px 0 0 3px;transform:rotate(45deg)}
body.mbar.walk #pad,body.mbar.walk #jump{display:block}body.mbar.sheet #mb{background:rgba(18,28,33,.86)}body.mbar.sheet #pad,body.mbar.sheet #jump{display:none!important}
body.mbar #mtoast{display:block;position:fixed;left:50%;bottom:calc(210px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:28;max-width:80vw;width:max-content;padding:9px 15px;border-radius:18px;background:rgba(18,28,33,.62);color:#fff;font:500 13px/1.4 Inter,system-ui,sans-serif;text-align:center;opacity:0;pointer-events:none;transition:opacity .5s}body.mbar #mtoast.on{opacity:1}
@media (prefers-reduced-motion:reduce){body.mbar #ms,body.mbar #mtoast{transition:none}}
</style>
<div id="ms" role="dialog"><section data-s="places"></section><section data-s="map"></section><section data-s="show"></section></div>
<a id="mback"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></a>
<div id="mtoast" role="status"></div><button id="mgeo" type="button"></button>
<nav id="mb"><button type="button" data-b="places" aria-expanded="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s7-6.500 7-11.500a7 7 0 0 0-14 0C5 14.500 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.300"/></svg><span></span></button>
<button type="button" data-b="map" aria-expanded="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14"/></svg><span></span></button>
<button type="button" data-b="show" aria-expanded="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s4-6.500 10-6.500S22 12 22 12s-4 6.500-10 6.500S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg><span></span></button>
<button type="button" data-b="walk"><svg viewBox="0 0 24 24" aria-hidden="true"><path></path></svg><span></span></button></nav>
<script>(function(){
var $=function(i){return document.getElementById(i)},d=document.documentElement,B=document.body,ms=$("ms"),mb=$("mb"),open=null,moved=[],tt;
var T={de:{places:"Orte",map:"Karte",show:"Anzeige",walk:"Rundgang",end:"Ende",back:"Alle St\u00e4dte",geo:"Koordinaten kopieren",copied:"Koordinaten kopiert",k:["O","N","H"],toast:"Kreis links: gehen \u00b7 Ziehen: umsehen"},en:{places:"Places",map:"Map",show:"Display",walk:"Walk",end:"Exit",back:"All cities",geo:"Copy coordinates",copied:"Coordinates copied",k:["E","N","H"],toast:"Circle on the left: walk \u00b7 Drag: look around"}};
function L(){return T[d.getAttribute("data-lang")==="de"?"de":"en"]}
var sec=function(k){return ms.querySelector('[data-s="'+k+'"]')};
/* coordinates: always visible at the top right edge; a tap copies them */
var gt=$("geoTxt"),mg=$("mgeo");function geo(){if(!gt||!B.classList.contains("mbar"))return;var x=gt.textContent.match(/[-\u2212]?\d+(?:[.,]\d+)?/g)||[],k=L().k,o="";for(var i=0;i<3&&x[i]!==undefined;i++)o+=(i?"\n":"")+k[i]+" "+x[i];if(mg.textContent!==o)mg.textContent=o}
if(gt)new MutationObserver(geo).observe(gt,{childList:true,subtree:true,characterData:true});
function toast(x){var t=$("mtoast");t.textContent=x;t.classList.add("on");clearTimeout(tt);tt=setTimeout(function(){t.classList.remove("on")},4000)}
mg.addEventListener("click",function(){var b=$("geoCopy");if(b){b.click();toast(L().copied)}});
var bk=$("mback"),bo=$("bBack");bk.href=bo?bo.getAttribute("href"):"../../";
function label(){var t=L(),w=B.classList.contains("walk");mb.querySelectorAll("button").forEach(function(b){var k=b.dataset.b;b.lastElementChild.textContent=k==="walk"&&w?t.end:t[k]});mb.querySelector('[data-b="walk"] path').setAttribute("d",w?"M6 6l12 12M18 6L6 18":"M12 7.500a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM12 8v6l-3 6M12 14l3 6M8 11l4-2 4 2");mg.title=mg.ariaLabel=t.geo;bk.title=t.back;bk.setAttribute("aria-label",t.back);geo();ms.setAttribute("aria-label",open?t[open]:"");var p=$("bPers");if(p)p.hidden=!w&&B.classList.contains("mbar")}
function show(k){open=k;B.classList.toggle("sheet",!!k);ms.classList.toggle("on",!!k);if(k){ms.querySelectorAll("section").forEach(function(s){s.classList.toggle("on",s.dataset.s===k)});ms.scrollTop=0}mb.querySelectorAll("[aria-expanded]").forEach(function(b){b.setAttribute("aria-expanded",String(b.dataset.b===k))});label()}
function mv(el,to){if(!el)return;var m=document.createComment("mb");el.parentNode.insertBefore(m,el);moved.push([m,el]);to.appendChild(el)}
function on(){if(B.classList.contains("mbar"))return;var s=sec("show");mv($("views"),sec("places"));mv($("mini"),sec("map"));mv($("title"),s);mv($("bPers"),s);mv(document.querySelector("body>.ctl"),s);
 document.querySelectorAll("#side details label.row").forEach(function(l){if(!l.hidden&&l.style.display!=="none")mv(l,s)});document.querySelectorAll("#side details .motiv,#motiv").forEach(function(l){mv(l,s)});B.classList.add("mbar");label()}
function off(){if(!B.classList.contains("mbar"))return;show(null);moved.reverse().forEach(function(p){p[0].parentNode.replaceChild(p[1],p[0])});moved=[];B.classList.remove("mbar");var p=$("bPers");if(p)p.hidden=false}
mb.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;var k=b.dataset.b;if(k!=="walk"){show(open===k?null:k);return}show(null);$(B.classList.contains("walk")?"bExit":"bWalk").click()});
ms.addEventListener("click",function(e){if(e.target.closest("#views button:not(#bViews),#bPers"))show(null)});
var cv=document.querySelector("canvas:not(#mini)");if(cv)cv.addEventListener("pointerdown",function(){if(open)show(null)},true);addEventListener("keydown",function(e){if(e.key==="Escape"&&open)show(null)});
var was=false;new MutationObserver(function(){var w=B.classList.contains("walk");if(w===was)return;was=w;label();if(!w||!B.classList.contains("mbar"))return;
 try{if(walk.pitch>.12||walk.pitch<-.4)walk.pitch=-.12}catch(e){}
 toast(L().toast)}).observe(B,{attributes:true,attributeFilter:["class"]});
new MutationObserver(label).observe(d,{attributes:true,attributeFilter:["data-lang"]});
var q=matchMedia("(max-width:760px),(max-height:520px) and (pointer:coarse)");function chk(){q.matches?on():off()}q.addEventListener?q.addEventListener("change",chk):q.addListener(chk);chk();label()})();</script><!-- /mbar -->"""


def inject(html):
    import re
    html = re.sub(r"<!-- mbar -->.*?<!-- /mbar -->\n?", "", html, flags=re.S)
    i = html.rfind("</body>"); i = i if i >= 0 else len(html)
    return html[:i] + "\n" + BLOCK + "\n" + html[i:]
