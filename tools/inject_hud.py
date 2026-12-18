#!/usr/bin/env python3
"""Adds the coordinate HUD and minimap (tools/hud_inject.js) to existing city viewers. Idempotent:
the block is wrapped in <!-- hud --> ... <!-- /hud --> and replaced on every run."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = open(os.path.join(ROOT, "tools", "hud_inject.js"), encoding="utf-8").read()
BLOCK = """<!-- hud -->
<style>
canvas#mini{position:fixed!important;left:auto!important;right:14px!important;top:auto!important;bottom:60px!important;width:170px!important;height:170px!important;border-radius:8px;border:1px solid rgba(255,255,255,.35);box-shadow:0 2px 10px rgba(0,0,0,.5);z-index:6;background:#142024}
div#geo{position:fixed!important;left:50%!important;right:auto!important;top:58px!important;transform:translateX(-50%);color:#e9e2d3;font:500 12px/1.45 ui-monospace,SFMono-Regular,Menlo,monospace;text-shadow:0 1px 3px #000;z-index:6;background:rgba(15,25,28,.6);padding:6px 12px;border-radius:8px;pointer-events:none;white-space:nowrap;text-align:center}
div#geo b{font-weight:600;color:#8fd3e0}
@media (max-width:700px){canvas#mini{display:none!important}div#geo{top:auto!important;bottom:8px!important;left:8px!important;right:8px!important;transform:none;white-space:normal;font-size:10.5px;padding:4px 7px}}
</style>
<div id="geo"><div id="geoTxt"></div></div>
<canvas id="mini" width="340" height="340"></canvas>
<script>
""" + JS + """
</script>
<!-- /hud -->"""
def patch(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<!-- hud -->.*?<!-- /hud -->\n?", "", s, flags=re.S)
    if "window.__viewer" not in s:  # publish scene, camera and controls for the HUD (viewers keep them in a closure)
        s, n = re.subn(r"(controls = new THREE\.OrbitControls\([^;]*;)", r"\1 window.__viewer = {scene: scene, camera: camera, controls: controls};", s, count=1)
        if not n: raise SystemExit("no controls line in " + path)
    i = s.rfind("</body>")
    if i < 0: raise SystemExit("no </body> in " + path)
    s = s[:i] + BLOCK + "\n" + s[i:]
    open(path, "w", encoding="utf-8").write(s); print("hud ->", path)
if __name__ == "__main__":
    for p in sys.argv[1:]: patch(os.path.join(ROOT, p))
