#!/usr/bin/env python3
"""Baut den Babylon-Viewer nach docs/babylon/viewer/.

    python3 babylon/skripte/build_viewer.py

Quelle: babylon/viewer/ (Vorlage, Ansichten, Texturen) und babylon/modell/babylon_stufe_b.glb.
Die gemeinsamen Seitenteile (Sprache, Umschalter) kommen aus tools/build_site.py; das Skript
ändert dort nichts. docs/ wird nur für diesen Viewer-Ordner geschrieben.
"""
import base64, gzip, os, shutil, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(CITY, ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_site as bs  # gemeinsame Seitenteile, nur gelesen

VIEW = os.path.join(CITY, "viewer")
GLB = os.path.join(CITY, "modell", "babylon_stufe_b.glb")
DST = os.path.join(ROOT, "docs", "babylon", "viewer")

BACK_CSS = ("#bBack{flex:none;display:grid;place-items:center;width:28px;height:28px;border-radius:50%;"
            "border:1.5px solid var(--muted);color:var(--muted);text-decoration:none;font:600 15px/1 Inter,sans-serif}\n"
            "#bBack:hover{color:var(--accent);border-color:var(--accent)}\n")


def main():
    tpl = open(os.path.join(VIEW, "index.template.html"), encoding="utf-8").read()
    views = open(os.path.join(VIEW, "views.json"), encoding="utf-8").read().strip()
    out = tpl.replace("__VIEWS__", views)

    def rep(a, b):
        nonlocal out
        assert out.count(a) == 1, a[:60]
        out = out.replace(a, b)

    rep('<div class="trow"><div><h1>Babylon</h1>',
        '<div class="trow"><a id="bBack" href="../../" title="All cities / Alle Städte" aria-label="All cities / Alle Städte">←</a><div><h1>Babylon</h1>')
    rep("#bInfo[aria-expanded=", BACK_CSS + "#bInfo[aria-expanded=")
    rep('<meta name="viewport"', bs.HEAD_JS + '\n<meta name="viewport"')
    rep("</style>\n\n<canvas", bs.CTL_CSS + bs.VIEWER_CTL_CSS + "</style>\n\n" + bs.CTL_HTML + "\n<canvas")
    out = out.rstrip() + "\n" + bs.FOOT_JS + "\n"

    if os.path.isdir(DST):
        shutil.rmtree(DST)
    os.makedirs(DST)
    with open(os.path.join(DST, "index.html"), "w", encoding="utf-8") as f:
        f.write('<meta charset="utf-8">\n' + out)
    payload = base64.b64encode(gzip.compress(open(GLB, "rb").read(), 9))
    with open(os.path.join(DST, "model.b64.txt"), "wb") as f:
        f.write(payload)
    shutil.copytree(os.path.join(VIEW, "tex"), os.path.join(DST, "tex"))
    print("Viewer gebaut:", DST, f"({len(payload) // 1024} KB Modell-Payload)")


if __name__ == "__main__":
    main()
