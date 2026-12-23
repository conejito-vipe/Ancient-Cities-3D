"""Baut den Petra-Viewer: model.b64.txt (gzip + base64 der GLB-Datei) und index.html aus dem Template.

Run:  python3 -I baue_viewer.py
Eingabe: modell/petra_stufe_b.glb, viewer/views.json (Koordinaten lokal, Meter)
Ausgabe: viewer/model.b64.txt, viewer/index.html
"""
import base64, gzip, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
GLB = os.path.join(ROOT, "modell", "petra_stufe_b.glb")
VIEW = os.path.join(ROOT, "viewer")

with open(GLB, "rb") as f:
    raw = f.read()
payload = base64.b64encode(gzip.compress(raw, compresslevel=9)).decode("ascii")
with open(os.path.join(VIEW, "model.b64.txt"), "w") as f:
    f.write(payload)

views = json.load(open(os.path.join(VIEW, "views.json"), encoding="utf-8"))
tpl = open(os.path.join(VIEW, "index.template.html"), encoding="utf-8").read()
html = tpl.replace("__VIEWS__", json.dumps(views, ensure_ascii=False))
with open(os.path.join(VIEW, "index.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("model.b64.txt:", round(len(payload) / 1048576, 1), "MB; index.html erstellt")
