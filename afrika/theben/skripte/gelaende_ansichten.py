#!/usr/bin/env python3
"""Camera views for the terrain-only viewer of Thebes. Run after tools/new_city.py theben, which writes generic views.

    python3 tools/new_city.py theben && python3 afrika/theben/skripte/gelaende_ansichten.py

The origin lies between the two river banks, so the generic view "Zentrum" would show empty fields.
Positions: daten/recherche/bauwerke.csv (OpenStreetMap contributors, ODbL)."""
import csv, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.dirname(HERE)
rows = open(os.path.join(CITY, "daten", "theben_dem_cop30.asc")).read().split("\n")
E = -float(rows[2].split()[1])
STEP = float(rows[4].split()[1])
Z = [[float(v) for v in r.split()] for r in rows[6:] if r.strip()]
B = {r["id"]: (float(r["x_m"]), float(r["y_m"])) for r in csv.DictReader(open(os.path.join(CITY, "daten", "recherche", "bauwerke.csv"), encoding="utf-8"))}


def h(x, y):
    return Z[round((E - y) / STEP)][round((x + E) / STEP)]


def cam(target, dx, dy, up):
    tx, ty = target
    top = max(h(tx + dx * k / 20, ty + dy * k / 20) for k in range(21))
    t = h(tx, ty)
    return {"p": [round(tx + dx), round(ty + dy), round(max(t + up, top + up * .35), 1)], "t": [round(tx), round(ty), round(t, 1)]}


v = os.path.join(CITY, "viewer")
views = json.load(open(os.path.join(v, "views.json"), encoding="utf-8"))
views.pop("Zentrum", None)
views["Karnak"] = dict(cam(B["K01"], -520, 260, 260), de="Karnak", en="Karnak")
views["Luxor"] = dict(cam(B["L01"], -420, 330, 230), de="Luxortempel", en="Luxor Temple")
views["MedinetHabu"] = dict(cam(B["W01"], 430, -470, 260), de="Medinet Habu", en="Medinet Habu")
views["Ramesseum"] = dict(cam(B["W10"], 420, -350, 240), de="Ramesseum", en="Ramesseum")
views["DeirElBahari"] = dict(cam(B["W12"], 620, -290, 240), de="Deir el-Bahari", en="Deir el-Bahari")
views["TalDerKoenige"] = dict(cam(B["W25"], 380, 480, 330), de="Tal der Könige", en="Valley of the Kings")
json.dump(views, open(os.path.join(v, "views.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
cfg = json.load(open(os.path.join(v, "config.json"), encoding="utf-8"))
cfg["walk"] = "Karnak"
cfg["groups"] = [["Übersicht", "Overview", ["Gesamt"]],
                 ["Ostufer", "East bank", ["Karnak", "Luxor"]],
                 ["Westufer", "West bank", ["MedinetHabu", "Ramesseum", "DeirElBahari", "TalDerKoenige"]],
                 ["Himmelsrichtungen", "Directions", ["Norden", "Osten", "Sueden", "Westen"]]]
json.dump(cfg, open(os.path.join(v, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
