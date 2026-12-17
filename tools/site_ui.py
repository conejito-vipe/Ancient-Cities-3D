"""Shared UI control: language flags (DE / US) + light/dark (sun / moon). Used by every page incl. city viewers."""

FLAG_DE = '<svg viewBox="0 0 15 10" width="20" height="14" aria-hidden="true"><rect width="15" height="3.4" fill="#111"/><rect y="3.3" width="15" height="3.4" fill="#d00"/><rect y="6.6" width="15" height="3.4" fill="#fc0"/></svg>'
FLAG_US = ('<svg viewBox="0 0 19 10" width="20" height="14" aria-hidden="true"><rect width="19" height="10" fill="#fff"/>'
           + "".join(f'<rect y="{i*1.54:.2f}" width="19" height="0.77" fill="#b22234"/>' for i in range(7))
           + '<rect width="8" height="5.4" fill="#3c3b6e"/>'
           + "".join(f'<circle cx="{1.2+c*1.9:.1f}" cy="{1.0+r*1.5:.1f}" r=".3" fill="#fff"/>' for r in range(3) for c in range(4))
           + '</svg>')
SUN = '<svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.2" fill="currentColor"/><path d="M12 2.5v2.4M12 19.1v2.4M2.5 12h2.4M19.1 12h2.4M5.3 5.3l1.7 1.7M17 17l1.7 1.7M5.3 18.7 7 17M17 7l1.7-1.7"/></svg>'
MOON = '<svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><path d="M20.5 14.6A8.6 8.6 0 0 1 9.4 3.5a8.8 8.8 0 1 0 11.1 11.1z" fill="currentColor"/></svg>'

CTL_HTML = (f'<div class="ctl" role="group" aria-label="Language and theme / Sprache und Darstellung">'
            f'<button type="button" data-l="de" title="Deutsch" aria-label="Deutsch">{FLAG_DE}</button>'
            f'<button type="button" data-l="en" title="English (US)" aria-label="English (US)">{FLAG_US}</button><i></i>'
            f'<button type="button" data-t="light" title="Hell / Light" aria-label="Hell / Light">{SUN}</button>'
            f'<button type="button" data-t="dark" title="Dunkel / Dark" aria-label="Dunkel / Dark">{MOON}</button></div>')

CTL_CSS = """
.ctl{position:fixed;top:max(10px,env(safe-area-inset-top,0px));right:max(10px,env(safe-area-inset-right,0px));z-index:50;display:flex;align-items:center;gap:2px;padding:3px;border-radius:99px;background:var(--ctl-bg,var(--card));border:1px solid var(--line);box-shadow:0 2px 10px rgba(0,0,0,.18)}
.ctl button{display:grid;place-items:center;width:34px;height:30px;border:0;border-radius:99px;background:none;color:var(--muted);cursor:pointer;padding:0;opacity:.6}
.ctl button svg{display:block;border-radius:2px}
.ctl button[aria-pressed=true]{opacity:1;background:var(--line);color:var(--fg);box-shadow:inset 0 0 0 1.5px var(--accent)}
.ctl button:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.ctl i{width:1px;height:18px;background:var(--line);margin:0 3px}
"""

# runs in <head>: no flash of wrong language/theme
HEAD_JS = """<script>(function(){var d=document.documentElement,l,t;try{l=localStorage.getItem('ac3d-lang');t=localStorage.getItem('ac3d-theme')}catch(e){}
l=l==='de'?'de':'en';d.setAttribute('data-lang',l);d.lang=l;if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light';d.setAttribute('data-theme',t)})();</script>"""

# runs at end of <body>; calls window.ac3dLang(l) / window.ac3dTheme(t) if the page defines them
FOOT_JS = """<script>(function(){var d=document.documentElement,c=document.querySelector('.ctl');if(!c)return;
function st(k,v){try{localStorage.setItem(k,v)}catch(e){}}
function mark(){c.querySelectorAll('[data-l]').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.l===d.getAttribute('data-lang')))});c.querySelectorAll('[data-t]').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.t===d.getAttribute('data-theme')))})}
c.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
if(b.dataset.l){d.setAttribute('data-lang',b.dataset.l);d.lang=b.dataset.l;st('ac3d-lang',b.dataset.l);if(window.ac3dLang)window.ac3dLang(b.dataset.l)}
if(b.dataset.t){d.setAttribute('data-theme',b.dataset.t);st('ac3d-theme',b.dataset.t);if(window.ac3dTheme)window.ac3dTheme(b.dataset.t)}mark()});
mark();if(window.ac3dLang)window.ac3dLang(d.getAttribute('data-lang'))})();</script>"""
