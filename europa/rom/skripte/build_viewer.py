#!/usr/bin/env python3
"""Baut den Browser-Viewer für Rom aus viewer/index.template.html.

Erzeugt in viewer/:  index.html (eigenständige Seite), model.b64.txt (gzip + base64 des Stufe-D-glb),
views.json (Kameraansichten), tex/ (CC0-Texturen von ambientCG, umbenannt nach Materialart).

Die Seite lädt model.b64.txt und tex/ relativ zu sich selbst. Die Einbindung in die Projektseite
(docs/rom/viewer/) erfolgt im gemeinsamen tools/build_site.py, nur wenn city.json "viewer": true setzt.

Aufruf (aus dem Ordner rom/):   python3 skripte/build_viewer.py
"""
import base64
import gzip
import json
import os
import re
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
VIEW = os.path.join(ROOT, "viewer")
MODEL = os.path.join(ROOT, "modell")
DATA = os.path.join(ROOT, "daten")
GLB = os.path.join(MODEL, "rom_stufe_d.glb")
TEMPLATE = os.path.join(VIEW, "index.template.html")
TEX_SRC = os.path.join(MODEL, "textures")

# Materialart je Viewer-Kategorie -> ambientCG-Material (CC0), siehe skripte/texturen_holen.py
TEX_MAP = {
    "stone": "MAT_TRAVERTINE_ROMAN",
    "brick": "MAT_BRICK_OPUS_LATERICIUM",
    "marble": "MAT_MARBLE_WHITE_CARRARA",
    "granite": "MAT_MARBLE_COLORED_IMPERIAL",
    "paving": "MAT_BASALT_SELCIO_PAVEMENT",
    "plaster": "MAT_PLASTER_ROMAN",
    "terrain": "GELAENDE_GROUND",   # CC0, ambientCG Ground037; nur im Viewer
}

# Gelände-Höhe aus dem Stützpunkt-DEM (wie in den Bauskripten)
_DEM = np.loadtxt(os.path.join(DATA, "rom_dem_antik_stuetzpunkte_10m.asc"), skiprows=6)
sys.path.insert(0, HERE)
from planum import planiere
_DEM = planiere(_DEM)   # dieselben Bauterrassen wie im Modell
_NY, _NX = _DEM.shape


def hz(x, y):
    fj = min(max((x + 1200.0) / 10.0, 0), _NX - 1.001)
    fi = min(max((1100.0 - y) / 10.0, 0), _NY - 1.001)
    j, i = int(fj), int(fi)
    tj, ti = fj - j, fi - i
    return float((_DEM[i, j] * (1 - tj) + _DEM[i, j + 1] * tj) * (1 - ti)
                 + (_DEM[i + 1, j] * (1 - tj) + _DEM[i + 1, j + 1] * tj) * ti)


def fz(cx, cy, wx, wy):
    """Innenboden: höchste Geländehöhe unter dem Fußabdruck (wie im Bauskript)."""
    gx = np.linspace(cx - wx / 2, cx + wx / 2, 9)
    gy = np.linspace(cy - wy / 2, cy + wy / 2, 9)
    return max(hz(a, b) for a in gx for b in gy)


def cam_json(cid):
    """Kamera aus rom_daten_v6.json (lokale Meter, Höhe absolut)."""
    J = json.load(open(os.path.join(DATA, "rom_daten_v6.json"), encoding="utf-8"))["ephesus_3d_master"]
    c = next(c for c in J["camera_presets"] if c["id"] == cid)
    return tuple(c["location_local"]), tuple(c["target_local"])


# Ansichten in lokalen Metern (x Ost, y Nord, z Höhe). Umrechnung für glTF/three.js: (x, z, -y).
def views_local():
    v = {
        "Gesamtstadt": ((-1300, -1300, 1500), (200, 200, 0)),
        "Circus": ((-200, -1210, hz(33, -710) + 150), (33, -710, hz(33, -710) + 5)),
        "Trajansforum": ((-290, 166, hz(-91, 366) + 80), (-91, 396, hz(-91, 366) + 10)),
        "Palatin": ((-18, -527, hz(182, -377) + 90), (182, -377, hz(182, -377) + 15)),
        "Titusbogen": ((265, -260, hz(265, -200) + 25), (265, -200, hz(265, -200) + 8)),
        "Trajansthermen": ((610, -370, hz(910, -70) + 200), (910, -70, hz(910, -70) + 5)),
        # Kolosseum, Detailfassung (kolosseum_viewer.js): Platzhöhe 18 m, Mitte 572/-255
        "Kolosseum": ((572 + 128, -255 - 122, 18 + 5), (572 + 8, -255 + 2, 18 + 19)),
        "KolosseumFassade": ((572 + 62, -255 - 96, 18 + 1.8), (572 + 34, -255 - 62, 18 + 17)),
        "KolosseumArena": ((572 - 71.5, -255 - 9, 18 + 33.2), (572 + 28, -255 + 6, 18 + 15)),
        "KolosseumSand": ((572 - 30, -255 + 3, 18 + 1.8), (572 + 20, -255 - 4, 18 + 14)),
        "PantheonInnen": ((-696.08, 663.1, hz(-696, 677) + 1.7), (-696.08, 683.1, hz(-696, 677) + 25)),
        "PalatinInnen": ((182.31 - 15, -377.4, fz(182.31, -377.4, 210, 160) + 2), (182.31 + 10, -377.4, fz(182.31, -377.4, 210, 160) + 10)),
        "ThermenInnen": ((910 - 120, -70, fz(910, -70, 330, 340) + 2), (910 - 60, -70, fz(910, -70, 330, 340) + 8)),
        "BasilicaInnen": ((-141, 460, fz(-91, 458, 117, 55) + 2), (-51, 458, fz(-91, 458, 117, 55) + 10)),
    }
    for key, cid in [("Forum", "CAM_ROM_01_FORUM_PALATINE"), ("Pantheon", "CAM_ROM_03_PANTHEON_MARSELD")]:
        v[key] = cam_json(cid)
    return v


def to3(p):
    return [round(p[0], 2), round(p[2], 2), round(-p[1], 2)]


def views_json():
    return {k: {"p": to3(p), "t": to3(t)} for k, (p, t) in views_local().items()}


# In Innenansichten ausgeblendete Dächer (Dächer sind Annahmen; Schalter „Dächer“ im Viewer)
HIDE = {"BasilicaInnen": ["Basilica_Dach_RW"], "PalatinInnen": ["AulaRegia_Dach_RW"]}

LIST = [
    ["Übersicht", [["Gesamtstadt", "Gesamtstadt"], ["Forum", "Forum Romanum"], ["Circus", "Circus Maximus"]]],
    ["Monumente", [["Kolosseum", "Kolosseum"], ["KolosseumFassade", "Kolosseum, Fassade"], ["KolosseumArena", "Kolosseum, Ränge"], ["KolosseumSand", "Kolosseum, in der Arena"], ["Pantheon", "Pantheon"],
                   ["PantheonInnen", "Pantheon, Innenraum"], ["Trajansforum", "Trajansforum"],
                   ["BasilicaInnen", "Basilica Ulpia, Innenraum"]]],
    ["Weitere Bauten", [["Palatin", "Palatin"], ["PalatinInnen", "Palatin, Aula Regia (innen)"], ["Titusbogen", "Titusbogen"],
                        ["Trajansthermen", "Trajansthermen"], ["ThermenInnen", "Trajansthermen, Innenhalle"]]],
]

EN_LIST = {
    "Übersicht": "Overview", "Monumente": "Monuments", "Weitere Bauten": "More buildings",
    "Gesamtstadt": "Whole city", "Forum": "Roman Forum", "Circus": "Circus Maximus",
    "Kolosseum": "Colosseum", "KolosseumFassade": "Colosseum, facade", "KolosseumArena": "Colosseum, seating", "KolosseumSand": "Colosseum, in the arena", "Pantheon": "Pantheon",
    "PantheonInnen": "Pantheon, interior", "Trajansforum": "Trajan's Forum",
    "BasilicaInnen": "Basilica Ulpia, interior", "Palatin": "Palatine", "Titusbogen": "Arch of Titus",
    "Trajansthermen": "Baths of Trajan", "PalatinInnen": "Palatine, Aula Regia (interior)",
    "ThermenInnen": "Baths of Trajan, interior hall",
}

INFO_DE = [
    "<b>Rekonstruktion nach Maßangaben aus der Projektdatei</b>, kein Bauplan. Acht Wahrzeichen sind als Volumen mit Details modelliert; Innenräume gibt es für Pantheon, Kolosseum-Arena, Basilica Ulpia, Aula Regia und die Thermen-Innenhalle. Das Kolosseum ist eine eigene Detailfassung (Maße: Platner &amp; Ashby 1929; Kapitelle, Ränge, Sonnensegel und Zuschauer teils Annahmen). Wohnhäuser fehlen.",
    "Das Gelände beruht auf einem Stützpunkt-Modell (Copernicus GLO-30 ist ein Oberflächenmodell mit Gebäuden und dient nur als Vergleich). Innenräume, Dächer von Basilica Ulpia und Aula Regia sowie unbelegte Maße sind Richtwerte und im Objektnamen mit _RW markiert; die Dächer lassen sich abschalten. Texturen von ambientCG (CC0), Farben nach Fotoproben angepasst.",
    "Quellen: Recherche-Paket v5 im Projekt (Maße mit Quellen, Unsicherheiten markiert). Details: <a href='../#sources'>Quellenübersicht</a>.",
]
INFO_EN = [
    "<b>Reconstruction from measurements in the project file</b>, not a building plan. Eight landmarks are modelled as volumes with details; interiors exist for the Pantheon, the Colosseum arena, the Basilica Ulpia, the Aula Regia and the baths' interior hall. Houses are missing. The Colosseum is a separate detail version (sizes: Platner &amp; Ashby 1929; capitals, seating, awning and spectators partly assumed).",
    "The terrain rests on a control-point model (Copernicus GLO-30 is a surface model with buildings and serves only as a comparison). Interiors, the roofs of the Basilica Ulpia and the Aula Regia and unsourced dimensions are estimates, marked _RW in the object names; the roofs can be switched off. Textures from ambientCG (CC0), colours adjusted from photo samples.",
    "Sources: research package v5 in the project (dimensions with sources, uncertainties marked). Details: <a href='../#sources'>source overview</a>.",
]


def replace_once(text, old, new):
    n = text.count(old)
    assert n == 1, f"erwartet 1 Treffer, gefunden {n}: {old[:70]!r}"
    return text.replace(old, new)


def replace_regex_once(text, pattern, new, flags=re.S):
    m = re.search(pattern, text, flags)
    assert m, f"Muster nicht gefunden: {pattern[:70]!r}"
    return text[:m.start()] + new + text[m.end():]


def replace_nth_lines(text, prefix, values):
    """Ersetzt nacheinander jede Zeile, die mit prefix beginnt (de, dann en)."""
    lines = text.split("\n")
    hits = [i for i, l in enumerate(lines) if l.lstrip().startswith(prefix)]
    assert len(hits) == len(values), f"{prefix}: {len(hits)} Treffer, {len(values)} Werte"
    for i, v in zip(hits, values):
        indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
        lines[i] = f'{indent}{prefix} "{v}",'
    return "\n".join(lines)


KIND_OF = '''function kindOf(n) {
  if (/^boden_/.test(n)) return "boden";
  if (/Gelaende|Umland/i.test(n)) return "terrain";
  if (/basalt|pavement|Strasse|ROAD_/i.test(n)) return "paving";
  if (/brick|lateric|lehm/i.test(n)) return "brick";
  if (/plaster|putz/i.test(n)) return "plaster";
  if (/COLORED|granit/i.test(n)) return "granite";
  if (/marble|marmor/i.test(n)) return "marble";
  if (/travert|stone|kalk/i.test(n)) return "stone";
  return null;
}'''


def build_html():
    t = open(TEMPLATE, encoding="utf-8").read()

    t = replace_regex_once(t, r'<meta name="claude:search"[^>]*>',
                           '<meta name="claude:search" content="Interaktiver 3D-Viewer des kaiserzeitlichen Rom. Forum, Kolosseum, Pantheon, Trajansforum, Circus Maximus, Palatin und Trajansthermen, mit Innenräumen von Pantheon, Kolosseum-Arena und Basilica Ulpia.">')
    t = replace_once(t, "<title>Ephesos 3D</title>", "<title>Rom 3D</title>")
    t = replace_once(t, "<h1>Ephesos</h1>", "<h1>Rom</h1>")
    t = replace_once(t, "<h2>Ephesos</h2>", "<h2>Rom</h2>")
    t = replace_once(t, '<div class="trow"><div><h1>Rom</h1>',
                     '<div class="trow"><a href="../" aria-label="Zurück zur Übersicht" title="Zurück zur Übersicht" style="font-size:13px;color:var(--muted);text-decoration:none;white-space:nowrap;margin-right:10px">← Übersicht</a><div><h1>Rom</h1>')
    t = replace_regex_once(t, r"const VIEWS = __VIEWS__;", "const VIEWS = " + json.dumps(views_json(), ensure_ascii=False) + ";")
    t = replace_regex_once(t, r"const LIST = \[.*?\n\];", "const LIST = " + json.dumps(LIST, ensure_ascii=False) + ";")
    t = replace_regex_once(t, r"const HIDE = \{.*?\};", "const HIDE = " + json.dumps(HIDE) + ";")
    t = replace_regex_once(t, r"const EN_LIST = \{.*?\};", "const EN_LIST = " + json.dumps(EN_LIST, ensure_ascii=False) + ";")

    t = replace_nth_lines(t, "info1:", [INFO_DE[0], INFO_EN[0]])
    t = replace_nth_lines(t, "info2:", [INFO_DE[1], INFO_EN[1]])
    t = replace_nth_lines(t, "info3:", [INFO_DE[2], INFO_EN[2]])
    t = t.replace('sub: "Römische Kaiserzeit, ca. 130–160 n. Chr."', 'sub: "Römische Kaiserzeit, ca. 100–150 n. Chr."')
    t = t.replace('sub: "Roman Imperial period, c. AD 130–160"', 'sub: "Roman Imperial period, c. AD 100–150"')
    t = t.replace("der Stadt Ephesos", "der Stadt Rom")
    t = t.replace("city of Ephesos", "city of Rome")

    # Start- und Spawn-Punkt (Viewer-Vorlage nutzt Celsus als Startpunkt)
    t = replace_once(t, 'goTo(VIEWS[start] ? start : "Stadtkern", true)', 'goTo(VIEWS[start] ? start : "Gesamtstadt", true)')
    t = t.replace("VIEWS.Celsus", "VIEWS.Forum")

    # Materialarten aus Objekt- und Materialnamen (siehe KIND_OF)
    t = replace_regex_once(t, r"const TEX = \{.*?\};[^\n]*",
                           "const TEX = { marble: [2.2, 1], stone: [2.0, 1], brick: [1.0, 1], tile: [1.4, 1], plaster: [2.5, 0.95], paving: [2.2, 1], terrain: [7, 1], boden: [2.0, 1], granite: [2.0, 1] };   // [Kachelgröße in m, Stärke] (ambientCG, CC0)\n"
                           "const TINT = { stone: [1.10, 0.97, 0.96], marble: [0.93, 0.94, 0.92], granite: [0.74, 0.77, 0.73] };   // Farbfaktoren aus Fotoproben (Richtwerte)")
    t = replace_regex_once(t, r"function kindOf\(n\) \{.*?\n\}", KIND_OF)
    t = replace_once(t, "const kd = kindOf(n);",
                     'const kd = kindOf(n + " " + ((m.material && m.material.name) || ""));')
    t = replace_once(t, "if (kd && !/Wasser|Zypresse|Olive|Pinie/i.test(n)) applyTex(m, kd);",
                     "if (kd && TINT[kd]) m.color.setRGB(...TINT[kd]); if (kd && !/Wasser|Zypresse|Olive|Pinie/i.test(n)) applyTex(m, kd);")
    # Wasser: Tiber trägt MAT_TIBER_WATER
    t = t.replace("/Gelaende|Umland|Wasser/i", "/Gelaende|Umland|Wasser|WATER/i")
    t = t.replace("/gold|Wasser/i", "/gold|Wasser|WATER/i")
    t = t.replace("Ephesos", "Rom")

    # Licht wie in den Cycles-Standbildern (renderings/): tiefere Sonne, weniger Streulicht, geringere Belichtung
    t = replace_once(t, "toneMappingExposure = 1.05", "toneMappingExposure = 0.56")
    t = replace_once(t, "new THREE.HemisphereLight(0xcfe0ee, 0x8c8672, 0.8)", "new THREE.HemisphereLight(0xbcd3ea, 0x8a7a60, 0.42)")
    t = replace_once(t, "new THREE.DirectionalLight(0xfff1de, 2.3)", "new THREE.DirectionalLight(0xffe2ba, 3.1)")
    t = replace_once(t, "sun.shadow.normalBias = 0.8", "sun.shadow.normalBias = 0.25")
    t = replace_once(t, "degToRad(180), el = THREE.MathUtils.degToRad(70);   // Sonne fest: Mittag (12 Uhr), hoch im Süden", "degToRad(205), el = THREE.MathUtils.degToRad(40);   // Sonne fest: früher Nachmittag, 40° hoch (Bildwirkung, kein Datum)")

    # Kolosseum in der Detailfassung: eigener Ladecode, Kollisionskörper, Zuschauer nur in Sichtweite
    js = open(os.path.join(HERE, "kolosseum_viewer.js"), encoding="utf-8").read()
    t = replace_once(t, "// ---- Rundgang (Avatar", js + "\n// ---- Rundgang (Avatar")
    t = replace_once(t, "prepare(gltf.scene); setSun(); setup();", "prepare(gltf.scene); kolGround(); setSun(); setup();")
    t = replace_once(t, '$("bar").firstElementChild.style.width = "100%"; $("loader").hidden = true;', '$("bar").firstElementChild.style.width = "100%"; $("loader").hidden = true; loadKolosseum();')
    t = replace_once(t, "terr.includes(o) || !isVis(o)) return;", "terr.includes(o) || !isVis(o) || /^(Kolosseum_Detail|Velarium)$/.test(o.name) || (KOL.root && KOL.root.children.includes(o)) || o.parent === KOL.crowd) return;")
    t = replace_once(t, "solids.push(o); });\n}", "solids.push(o); });\n  solids.push(...KOL.proxies);\n}")
    t = replace_once(t, "stepFlight(now); if (walk.on)", "stepFlight(now); kolTick(); if (walk.on)")
    return t


def copy_textures():
    os.makedirs(os.path.join(VIEW, "tex"), exist_ok=True)
    for kind, mid in TEX_MAP.items():
        for src_key, dst_suffix in [("color", ""), ("normal", "_n"), ("rough", "_r")]:
            src = os.path.join(TEX_SRC, f"{mid}_{src_key}.jpg")
            if os.path.exists(src):
                shutil.copy(src, os.path.join(VIEW, "tex", f"tex_{kind}{dst_suffix}.jpg"))


def build_model():
    raw = open(GLB, "rb").read()
    return base64.b64encode(gzip.compress(raw, 9)).decode("ascii")


def main():
    html = build_html()
    with open(os.path.join(VIEW, "index.html"), "w", encoding="utf-8") as f:
        f.write('<meta charset="utf-8">\n' + html)
    with open(os.path.join(VIEW, "model.b64.txt"), "w", encoding="ascii") as f:
        f.write(build_model())
    with open(os.path.join(VIEW, "views.json"), "w", encoding="utf-8") as f:
        json.dump(views_json(), f, ensure_ascii=False, indent=1)
    copy_textures()
    print("Viewer gebaut:", os.path.join(VIEW, "index.html"))


if __name__ == "__main__":
    main()
