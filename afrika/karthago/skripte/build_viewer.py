"""Baut den Karthago-Viewer aus dem Template (Ansichtenliste, Koordinaten-HUD, Minikarte, Rücklink).

Aufruf:  python3 -I skripte/build_viewer.py
Eingabe: modell/karthago_stufe_c.glb, modell/ansichten_stufe_c.json (von build_stufe_c.py), viewer/index.template.html
Ausgabe: viewer/model.b64.txt (gzip + base64 der GLB), viewer/views.json, viewer/index.html
"""
import base64, gzip, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
VIEW = os.path.join(ROOT, "viewer")

# Ansicht-ID -> (Schlüssel, Gruppe, Deutsch, Englisch); Reihenfolge = Reihenfolge in der Liste
LABELS = [
    ("CAM_CAR_03_OVERVIEW_CITY_SEA", "Gesamtstadt", "Übersicht", "Gesamtstadt und Meer", "Whole city and sea"),
    ("CAM_CAR_01_BYRSA_TO_HARBORS", "Byrsa", "Übersicht", "Byrsa und Häfen", "Byrsa and harbours"),
    ("HAFEN", "Hafen", "Bauwerke", "Kriegshafen (Cothon)", "Military harbour (Cothon)"),
    ("CAM_CAR_02_THERMAE_AND_COAST", "Thermen", "Bauwerke", "Thermen und Küste", "Baths and coast"),
    ("AMPHI", "Amphitheater", "Bauwerke", "Amphitheater", "Amphitheatre"),
    ("TEMPELTUER", "Tempel", "Bauwerke", "Eshmun-Tempel, Eingang mit Stelen", "Temple of Eshmun, entrance with stelae"),
    ("STELE", "Stele", "Bauwerke", "Tophet, Stele AO 23538", "Tophet, stele AO 23538"),
    ("CAM_C_THERMEN_INNEN", "ThermenInnen", "Innenräume", "Thermen, innen", "Baths, interior"),
    ("CAM_C_TEMPEL_INNEN", "TempelInnen", "Innenräume", "Eshmun-Tempel, Cella", "Temple of Eshmun, cella"),
    ("CAM_C_TOPHET_HOF", "Hofhaus", "Innenräume", "Hofhaus im Wohnviertel", "Courtyard house"),
]
GROUP_EN = {"Übersicht": "Overview", "Bauwerke": "Structures", "Innenräume": "Interiors"}

cams = {v["id"]: v for v in json.load(open(os.path.join(ROOT, "modell", "ansichten_stufe_c.json"), encoding="utf-8"))}
views, groups, en = {}, {}, dict(GROUP_EN)
for cid, key, grp, de, en_ in LABELS:
    v = cams[cid]
    yup = lambda a: [a[0], a[2], round(-a[1], 2)]                       # Blender (x, y Nord, z oben) -> three.js (x, y oben, z Süd)
    views[key] = {"p": yup(v["p"]), "t": yup(v["t"])}
    groups.setdefault(grp, []).append([key, de]); en[key] = en_

js = lambda s: json.dumps(s, ensure_ascii=False)
lst = "const LIST = [\n" + ",\n".join("  [%s, [%s]]" % (js(g), ", ".join("[%s, %s]" % (js(k), js(l)) for k, l in items))
                                      for g, items in groups.items()) + "\n];"
enl = "const EN_LIST = { " + ", ".join("%s: %s" % (js(k), js(v)) for k, v in en.items()) + " };"

tpl = open(os.path.join(VIEW, "index.template.html"), encoding="utf-8").read()
tpl = re.sub(r"const LIST = \[.*?\n\];", lambda m: lst, tpl, count=1, flags=re.S)
tpl = re.sub(r"const EN_LIST = \{.*?\};", lambda m: enl, tpl, count=1, flags=re.S)
open(os.path.join(VIEW, "index.template.html"), "w", encoding="utf-8").write(tpl)

vjs = json.dumps(views, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(VIEW, "views.json"), "w", encoding="utf-8").write(vjs + "\n")
open(os.path.join(VIEW, "index.html"), "w", encoding="utf-8").write(tpl.replace("__VIEWS__", vjs))

raw = open(os.path.join(ROOT, "modell", "karthago_stufe_c.glb"), "rb").read()
payload = base64.b64encode(gzip.compress(raw, 9)).decode("ascii")
open(os.path.join(VIEW, "model.b64.txt"), "w").write(payload)
print("Ansichten:", len(views), "| model.b64.txt:", round(len(payload) / 1048576, 1), "MB")
