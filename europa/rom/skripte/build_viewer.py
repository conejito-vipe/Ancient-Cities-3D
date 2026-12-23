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
import planum_e as PL
_DEM = PL.planiere(_DEM)   # dieselben Bauterrassen wie im Modell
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
    f, t, c, p, b, n = (PL.LEVEL[k] for k in ("Forum", "Trajansforum", "Circus", "Palatin", "Trajansthermen", "Pantheon"))
    return {
        "Gesamtstadt": ((-420, -1290, 560), (170, -120, 0)),
        "Forum": ((-72, 6, f + 9), (40, -6, f + 7)), "ForumOben": ((-190, -150, f + 85), (0, -10, f)),
        "Strasse": ((452, 283, hz(452, 283) + 2.2), (560, 304, hz(560, 304) + 6)),
        "Circus": ((-160, -690, c + 30), (120, -712, c + 4)), "CircusAussen": ((-330, -860, c + 26), (-150, -745, c + 10)),
        "Trajansforum": ((-91, 224, t + 12), (-91, 350, t + 13)), "Trajanssaeule": ((-91, 401, t + 2), (-91, 414, t + 21)),
        "Maerkte": ((-64, 250, t + 26), (5, 292, t + 6)),
        "BasilicaInnen": ((-137, 372, t + 3), (-80, 372, t + 9)),
        "Palatin": ((40, -590, p + 45), (182, -377, p + 6)), "PalatinInnen": ((129.3, -307, p + 3), (129.3, -333, p + 7)), "Stadion": ((258, -441, p + 9), (264, -360, p + 1)),
        "Titusbogen": ((296, -224, hz(296, -224) + 2.2), (264, -199, PL.LEVEL["Titusbogen"] + 7)),
        "Trajansthermen": ((760, -330, b + 105), (915, -40, b + 6)), "ThermenInnen": ((885, 30, b + 3), (925, 32, b + 13)),
        "Pantheon": ((-683, 794, n + 3), (-697, 722, n + 13)), "PantheonInnen": ((-696, 695, n + 3.2), (-696, 660, n + 17)),
        "Tiber": ((-560, -330, hz(-560, -330) + 22), (-650, -60, 6)),
        # Kolosseum, Detailfassung (kolosseum_viewer.js): Platzhöhe 18 m, Mitte 572/-255
        "Kolosseum": ((572 + 128, -255 - 122, 18 + 5), (572 + 8, -255 + 2, 18 + 19)),
        "KolosseumFassade": ((572 + 62, -255 - 96, 18 + 1.8), (572 + 34, -255 - 62, 18 + 17)),
        "KolosseumArena": ((572 - 71.5, -255 - 9, 18 + 33.2), (572 + 28, -255 + 6, 18 + 15)),
        "KolosseumSand": ((572 - 30, -255 + 3, 18 + 1.8), (572 + 20, -255 - 4, 18 + 14)),
    }


def to3(p):
    return [round(p[0], 2), round(p[2], 2), round(-p[1], 2)]


def views_json():
    return {k: {"p": to3(p), "t": to3(t)} for k, (p, t) in views_local().items()}


HIDE = {}
_N = [  # Gruppe, [Schlüssel, deutsch, englisch]
    ("Übersicht", "Overview", [("Gesamtstadt", "Gesamtstadt", "Whole city"), ("Strasse", "Straße im Wohnviertel", "Street in a quarter"), ("Tiber", "Tiber", "Tiber")]),
    ("Forum und Kaiserforen", "Forums", [("Forum", "Forum Romanum", "Roman Forum"), ("ForumOben", "Forum von oben", "Forum from above"), ("Titusbogen", "Titusbogen", "Arch of Titus"), ("Trajansforum", "Trajansforum", "Trajan's Forum"), ("BasilicaInnen", "Basilica Ulpia, innen", "Basilica Ulpia, interior"), ("Trajanssaeule", "Trajanssäule", "Trajan's Column"), ("Maerkte", "Trajansmärkte", "Trajan's Markets")]),
    ("Kolosseum", "Colosseum", [("Kolosseum", "Außenansicht", "Exterior"), ("KolosseumFassade", "Fassade", "Facade"), ("KolosseumArena", "Ränge", "Seating"), ("KolosseumSand", "In der Arena", "In the arena")]),
    ("Weitere Bauten", "More buildings", [("Pantheon", "Pantheon", "Pantheon"), ("PantheonInnen", "Pantheon, innen", "Pantheon, interior"), ("Circus", "Circus Maximus", "Circus Maximus"), ("CircusAussen", "Circus, Außenseite", "Circus, outside"), ("Palatin", "Kaiserpalast Palatin", "Imperial palace"), ("PalatinInnen", "Palast, Aula Regia", "Palace, Aula Regia"), ("Stadion", "Palast, Stadiongarten", "Palace, stadium garden"), ("Trajansthermen", "Trajansthermen", "Baths of Trajan"), ("ThermenInnen", "Thermen, Haupthalle", "Baths, main hall")]),
]
LIST = [[g, [[k, d] for k, d, _ in v]] for g, _, v in _N]
EN_LIST = {**{g: e for g, e, _ in _N}, **{k: e for _, _, v in _N for k, _, e in v}}

INFO_DE = [
    "<b>Rekonstruktion, keine Vermessung.</b> Belegt sind die Hauptmaße der Großbauten (u. a. Platner &amp; Ashby 1929, Wikipedia). Grundrisse im Inneren, viele Höhen, Farben, Statuen und alle Wohnhäuser sind Annahmen.",
    "Wohnviertel, Nebenstraßen, Bäume, Tiberlauf außerhalb des Datensatzes und die Berge am Horizont zeigen den Charakter der Stadt, nicht belegte Einzelbauten. Das Gelände ist unter den Großbauten eingeebnet.",
    "Quellen und Annahmen: <a href='https://github.com/conejito-vipe/Ancient-Cities-3D/blob/main/europa/rom/daten/stufe_e.md' target='_blank' rel='noopener'>Stufe E</a>, <a href='https://github.com/conejito-vipe/Ancient-Cities-3D/blob/main/europa/rom/daten/kolosseum_detail.md' target='_blank' rel='noopener'>Kolosseum</a>. Texturen: ambientCG (CC0).",
]
INFO_EN = [
    "<b>Reconstruction, not a survey.</b> The main sizes of the large buildings are sourced (Platner &amp; Ashby 1929, Wikipedia and others). Interior layouts, many heights, colours, statues and all dwellings are assumptions.",
    "Dwellings, side streets, trees, the Tiber outside the data set and the hills on the horizon show the character of the city, not documented single buildings. The ground is levelled under the large buildings.",
    "Sources and assumptions: <a href='https://github.com/conejito-vipe/Ancient-Cities-3D/blob/main/europa/rom/daten/stufe_e.md' target='_blank' rel='noopener'>stage E</a>, <a href='https://github.com/conejito-vipe/Ancient-Cities-3D/blob/main/europa/rom/daten/kolosseum_detail.md' target='_blank' rel='noopener'>Colosseum</a>. Textures: ambientCG (CC0).",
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
    t = replace_once(t, "4270104", str(os.path.getsize(os.path.join(VIEW, "model.b64.txt"))))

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
    t = replace_once(t, "controls.maxPolarAngle = Math.PI / 2 - 0.02", "controls.maxPolarAngle = Math.PI * 0.92")   # looking up at vaults and facades; keepAbove() guards the ground
    t = replace_once(t, "toneMappingExposure = 1.05", "toneMappingExposure = 0.56")
    t = replace_once(t, "new THREE.HemisphereLight(0xcfe0ee, 0x8c8672, 0.8)", "new THREE.HemisphereLight(0xbcd3ea, 0x8a7a60, 0.42)")
    t = replace_once(t, "new THREE.DirectionalLight(0xfff1de, 2.3)", "new THREE.DirectionalLight(0xffe2ba, 3.1)")
    t = replace_once(t, "sun.shadow.normalBias = 0.8", "sun.shadow.normalBias = 0.25")
    t = replace_once(t, "degToRad(180), el = THREE.MathUtils.degToRad(70);   // Sonne fest: Mittag (12 Uhr), hoch im Süden", "degToRad(205), el = THREE.MathUtils.degToRad(40);   // Sonne fest: früher Nachmittag, 40° hoch (Bildwirkung, kein Datum)")

    # Kolosseum in der Detailfassung: eigener Ladecode, Kollisionskörper, Zuschauer nur in Sichtweite
    js = open(os.path.join(HERE, "kolosseum_viewer.js"), encoding="utf-8").read() + "\n" + open(os.path.join(HERE, "..", "..", "..", "tools", "detail_viewer.js"), encoding="utf-8").read()
    t = replace_once(t, "// ---- Rundgang (Avatar", js + "\n// ---- Rundgang (Avatar")
    t = replace_once(t, "prepare(gltf.scene); setSun(); setup();", "buildDetail(gltf.scene); setSun(); setup(); detailTick(true);")
    t = replace_once(t, '$("bar").firstElementChild.style.width = "100%"; $("loader").hidden = true;', '$("bar").firstElementChild.style.width = "100%"; $("loader").hidden = true; loadKolosseum();')
    t = replace_once(t, "terr.includes(o) || !isVis(o)) return;", "terr.includes(o) || !isVis(o) || /^(Kolosseum_Detail|Velarium)$/.test(o.name) || (KOL.root && KOL.root.children.includes(o)) || o.parent === KOL.crowd || o.userData.detail) return;")
    t = replace_once(t, "solids.push(o); });\n}", "solids.push(o); });\n  solids.push(...KOL.proxies, ...DET.solids);\n}")
    t = replace_once(t, "stepFlight(now); if (walk.on)", "stepFlight(now); kolTick(); detailTick(); if (walk.on)")
    return t


def main():
    html = build_html()
    with open(os.path.join(VIEW, "index.html"), "w", encoding="utf-8") as f:
        f.write('<meta charset="utf-8">\n' + html)
    with open(os.path.join(VIEW, "views.json"), "w", encoding="utf-8") as f:
        json.dump(views_json(), f, ensure_ascii=False, indent=1)
    print("Viewer gebaut:", os.path.join(VIEW, "index.html"))


if __name__ == "__main__":
    main()
