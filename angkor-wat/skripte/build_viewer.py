"""Baut den Angkor-Wat-Viewer: viewer/index.html und viewer/model.b64.txt (gzip + base64 der Stufe D).

Aufruf: python3 skripte/build_viewer.py
Kameras kommen aus daten/angkor_wat_daten_v5.json. Blender (x, y, z) wird nach glTF (x, z, -y) umgerechnet.
"""
import base64, gzip, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
GLB = os.path.join(ROOT, "modell", "angkor_wat_stufe_d.glb")
TPL = os.path.join(ROOT, "viewer", "index.template.html")
OUT_HTML = os.path.join(ROOT, "viewer", "index.html")
OUT_B64 = os.path.join(ROOT, "viewer", "model.b64.txt")
J = json.load(open(os.path.join(ROOT, "daten", "angkor_wat_daten_v5.json"), encoding="utf-8"))["ephesus_3d_master"]

def gl(p):  # Blender -> glTF
    return [round(float(p[0]), 2), round(float(p[2]), 2), round(-float(p[1]), 2)]

cams = {c["id"]: c for c in J["camera_presets"]}
VIEWS = {
    "Gesamt": {"label": "Gesamt / Overview", "p": gl([-420, -340, 210]), "t": gl([20, 0, 78])},
    "Zentrum": {"label": "Zentrum / Sanctuary", "p": gl([-200, -170, 96]), "t": gl([0, 0, 92])},
    "Innen Galerie": {"label": "Innen: Galeriegang / Gallery", "p": gl([-30, -89.2, 66.7]), "t": gl([-120, -89.2, 66.7])},
    "Innen Zelle": {"label": "Innen: Zelle / Cella", "p": gl([-4.0, 0.0, 79.7]), "t": gl([25.0, 0.0, 79.7])},   # Ziel >= 20 m (OrbitControls minDistance)
    "Innen Pavillon": {"label": "Innen: Eckpavillon SW / Corner pavilion", "p": gl([-135.7, -96.0, 66.7]), "t": gl([-135.7, -70.0, 69.5])},
    "Westdamm": {"label": "Westdamm / Causeway", "p": gl(cams["CAM_AW_02_MOAT_CAUSEWAY_APPROACH"]["location_local"]),
                 "t": gl(cams["CAM_AW_02_MOAT_CAUSEWAY_APPROACH"]["target_local"])},
}

tpl = open(TPL, encoding="utf-8").read()
assert tpl.count("__VIEWS__") == 1
open(OUT_HTML, "w", encoding="utf-8").write(tpl.replace("__VIEWS__", json.dumps(VIEWS, ensure_ascii=False)))
raw = open(GLB, "rb").read()
open(OUT_B64, "w", encoding="ascii").write(base64.b64encode(gzip.compress(raw, 9)).decode("ascii"))
print("viewer:", OUT_HTML, "modell-bytes:", len(raw))
