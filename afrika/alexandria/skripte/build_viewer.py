#!/usr/bin/env python3
"""Baut den Browser-Viewer für Alexandria aus viewer/index.template.html.

Erzeugt in viewer/:  index.html (eigenständige Seite), model.b64.txt (gzip + base64 des Stufe-B-glb),
views.json (Kameraansichten).

Die Seite lädt model.b64.txt und tex/ relativ zu sich selbst; sie ist ohne die Projektseite lauffähig.
Die Einbindung in die Projektseite (docs/alexandria/) erfolgt im gemeinsamen tools/build_site.py
und ist nicht Teil dieses Ordners.

Aufruf (aus dem Ordner alexandria/):   python3 skripte/build_viewer.py
"""
import base64
import gzip
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
VIEW = os.path.join(HERE, "..", "viewer")
GLB = os.path.join(HERE, "..", "modell", "alexandria_stufe_e.glb")
TEMPLATE = os.path.join(VIEW, "index.template.html")

# Ansichten in lokalen Metern (x Ost, y Nord, z Höhe). Umrechnung für glTF/three.js: (x, z, -y).
VIEWS_LOCAL = {
    "Gesamtstadt": ((-2800, -2600, 2000), (-600, 0, 0)),
    "Stadtkern": ((-600, -1000, 180), (-1100, -250, 8)),
    "Hafen": ((-350, 420, 55), (-1800, 1250, 45)),            # Kamera 01 aus der Projektdatei
    "Pharos": ((-2300, 700, 110), (-3180, 1520, 60)),
    "Heptastadion": ((-1700, -300, 60), (-2400, 600, 3)),
    "Koenigsviertel": ((-950, 980, 85), (-250, 450, 15)),      # Kamera 02
    "Serapeion": ((-1700, -1500, 120), (-2209, -2009, 25)),
    "Theater": ((-1350, -480, 28), (-1110, -390, 14)),         # Kamera 03
    "Kanobos": ((-1135, -523, 25), (-590, -272, 8)),          # Achse 65°15', Mitte (-409, -188)
    "Caesareum": ((-1300, 700, 45), (-1300, 560, 14)),          # mit Obelisken (21 m)
    "Timonium": ((-760, 1330, 30), (-850, 1411, 4)),
    "Gymnasion": ((-60, -100, 60), (-233, -211, 4)),
    "Paneion": ((90, -330, 55), (-123, -452, 20)),
    "SerapeionInnen": ((-2209, -1999, 26.0), (-2209, -1981, 27.5)),   # Kultbild (Tempel 27,5 × 24,6 m)
    "CaesareumInnen": ((-1300, 556, 6.5), (-1300, 543, 7.5)),
    "Museion": ((-60, 620, 45), (-150, 700, 4)),
    "KoenigsTheater": ((-520, 1000, 40), (-520, 1110, 5)),
    "Antirhodos": ((-420, 1380, 45), (-550, 1500, 4)),
    "Kibotos": ((-2340, -60, 60), (-2470, 60, 0)),
    "Lochias": ((120, 1480, 60), (250, 1650, 10)),
    "Poseidion": ((-800, 990, 30), (-860, 1060, 6)),
    "Emporion": ((-1480, 190, 50), (-1650, 270, 3)),
    "Schiffshaeuser": ((-1880, 220, 35), (-1960, 340, 2)),
    "Sema": ((-590, 110, 45), (-650, 180, 8)),
    "Dikasterion": ((-230, -120, 40), (-319, -25, 8)),
    "Hippodrom": ((2280, 640, 90), (2451, 843, 4)),
    "Nekropolis": ((-2850, -1380, 50), (-3046, -1512, 10)),
    "Mareotis": ((120, -1640, 50), (0, -1790, 2)),
    "Westtor": ((-2621, -1121, 40), (-2815, -1298, 10)),       # Mondtor am Westende der Straße
    "Osttor": ((1738, 890, 40), (1998, 921, 10)),              # Sonnentor / Kanobisches Tor
}


def to3(p):
    return [round(p[0], 2), round(p[2], 2), round(-p[1], 2)]


def views_json():
    return {k: {"p": to3(p), "t": to3(t)} for k, (p, t) in VIEWS_LOCAL.items()}


LIST = [
    ["Übersicht", [["Gesamtstadt", "Gesamtstadt"], ["Stadtkern", "Stadtkern"], ["Hafen", "Hafen und Pharos-Blick"]]],
    ["Monumente", [["Pharos", "Pharos-Leuchtturm"], ["Koenigsviertel", "Königsviertel"], ["Serapeion", "Serapeion"],
                   ["Theater", "Theater Kom el-Dikka (spätantik)"], ["Kanobos", "Kanobos-Straße"],
                   ["Caesareum", "Caesareum und Obelisken"], ["Gymnasion", "Gymnasion"], ["Paneion", "Paneion"],
                   ["Lochias", "Lochias und Königspalast"], ["Sema", "Sema (Grab Alexanders)"], ["Dikasterion", "Gerichtshof"],
                   ["Hippodrom", "Hippodrom"], ["Museion", "Museion"], ["KoenigsTheater", "Theater am Königshafen"]]],
    ["Innenräume", [["SerapeionInnen", "Serapeion, Kultbild"], ["CaesareumInnen", "Caesareum, Cella"]]],
    ["Hafen und Handel", [["Poseidion", "Poseidion"], ["Emporion", "Emporion und Lagerhäuser"], ["Schiffshaeuser", "Schiffshäuser"],
                          ["Mareotis", "Hafen am Mareotis-See"], ["Antirhodos", "Insel Antirhodos"], ["Kibotos", "Kibotos-Hafen"]]],
    ["Weitere Bauten", [["Heptastadion", "Heptastadion"], ["Timonium", "Timonium"], ["Nekropolis", "Nekropolis"], ["Westtor", "Mondtor (Westen)"], ["Osttor", "Sonnentor (Osten)"]]],
]

EN_LIST = {
    "Übersicht": "Overview", "Monumente": "Monuments", "Weitere Bauten": "More buildings",
    "Gesamtstadt": "Whole city", "Stadtkern": "City centre", "Hafen": "Harbour and Pharos view",
    "Pharos": "Pharos lighthouse", "Koenigsviertel": "Royal quarter", "Serapeion": "Serapeion",
    "Theater": "Theatre of Kom el-Dikka (late antique)", "Kanobos": "Canopic Street", "Heptastadion": "Heptastadion",
    "Westtor": "Gate of the Moon (west)", "Caesareum": "Caesareum and obelisks", "Gymnasion": "Gymnasium", "Paneion": "Paneion (hill of Pan)", "Timonium": "Timonium", "Innenräume": "Interiors", "Hafen und Handel": "Harbour and trade",
    "SerapeionInnen": "Serapeion, cult statue", "CaesareumInnen": "Caesareum, cella", "Lochias": "Lochias and royal palace",
    "Poseidion": "Poseidion", "Emporion": "Emporion and warehouses", "Schiffshaeuser": "Ship-sheds", "Sema": "Sema (tomb of Alexander)",
    "Dikasterion": "Court of justice", "Hippodrom": "Hippodrome", "Nekropolis": "Necropolis", "Mareotis": "Harbour on Lake Mareotis", "Museion": "Museion", "KoenigsTheater": "Theatre by the royal harbour", "Antirhodos": "Antirhodos island", "Kibotos": "Kibotos harbour", "Osttor": "Gate of the Sun (east)",
}

INFO_DE = [
    "<b>Rekonstruktion nach Maßangaben aus der Projektdatei</b>, kein Bauplan. Monumente sind als Blöcke mit Details modelliert; Wohnhäuser und Palmen sind schematische Platzhalter.",
    "Das Gelände basiert auf Copernicus GLO-30 (30 m, geglättet, Monumente auf Maßhöhe gesetzt). Die Kanobos-Straße ist 5,3 km lang (Strabon: 30 Stadien) mit der Achse 65° (Ferro & Magli 2012). Die Stadtmauer steht an den Straßenenden mit Sonnen- und Mondtor; Verlauf und Länge (Strabon: 7–8 Stadien) sind Annahmen. Das Theater Kom el-Dikka ist spätantik und liegt außerhalb des Zeitfensters. Die 24 Bauten folgen Strabon 17.1.6–10; belegt sind u. a. Obelisken (21 m), Timonium-Esplanade (50 × 22 m) und Gymnasion-Portiken (über 1 Stadion), die Lage ist meist geschätzt. Serapeion, Caesareum und das Speisehaus des Museion sind innen begehbar (Kultbilder schematisch). Texturen: CC0 von ambientCG.",
    "Quellen: Projektdatensatz v5 (Lizenzen dort meist unbestätigt). Offene Punkte: afrika/alexandria/daten/korrekturen.md.",
]
INFO_EN = [
    "<b>Reconstruction from the measurements in the project file</b>, not a building plan. Monuments are modelled as blocks with details; houses and palms are schematic placeholders.",
    "The terrain is based on Copernicus GLO-30 (30 m, smoothed, monuments set to measured heights). The Canopic Street is 5.3 km long (Strabo: 30 stadia) on a 65° axis (Ferro & Magli 2012). The city wall stands at the street ends with the Gates of the Sun and Moon; its course and length (Strabo: 7–8 stadia) are assumptions. The Kom el-Dikka theatre is late antique and lies outside the time window. The 24 structures follow Strabo 17.1.6–10; sourced are e.g. the obelisks (21 m), the Timonium esplanade (50 × 22 m) and the Gymnasium porticoes (over one stadium); most positions are estimated. The Serapeion, the Caesareum and the Museion dining hall can be entered (cult statues schematic). Textures: CC0 from ambientCG.",
    "Sources: project dataset v5 (licences mostly unconfirmed there). Open points: afrika/alexandria/daten/korrekturen.md.",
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


def build_html():
    t = open(TEMPLATE, encoding="utf-8").read()

    t = replace_regex_once(t, r'<meta name="claude:search"[^>]*>',
                           '<meta name="claude:search" content="Interaktiver 3D-Viewer des antiken Alexandria (ptolemäisch und römisch). Gelände, Pharos, Heptastadion, Königsviertel, Serapeion und Kanobos-Straße.">')
    t = replace_once(t, "<title>Ephesos 3D</title>", "<title>Alexandria 3D</title>")
    t = replace_once(t, "<h1>Ephesos</h1>", "<h1>Alexandria</h1>")
    t = replace_once(t, "<h2>Ephesos</h2>", "<h2>Alexandria</h2>")
    t = replace_regex_once(t, r"const VIEWS = __VIEWS__;", "const VIEWS = " + json.dumps(views_json(), ensure_ascii=False) + ";")
    t = replace_regex_once(t, r"const LIST = \[.*?\n\];", "const LIST = " + json.dumps(LIST, ensure_ascii=False) + ";")
    t = replace_regex_once(t, r"const HIDE = \{.*?\};", "const HIDE = {};")
    t = replace_regex_once(t, r"const EN_LIST = \{.*?\};", "const EN_LIST = " + json.dumps(EN_LIST, ensure_ascii=False) + ";")

    # Texte (de zuerst, dann en)
    t = replace_nth_lines(t, "info1:", [INFO_DE[0], INFO_EN[0]])
    t = replace_nth_lines(t, "info2:", [INFO_DE[1], INFO_EN[1]])
    t = replace_nth_lines(t, "info3:", [INFO_DE[2], INFO_EN[2]])
    t = t.replace('sub: "Römische Kaiserzeit, ca. 130–160 n. Chr."', 'sub: "Ptolemäisch und römisch, 3. Jh. v. Chr. – 2. Jh. n. Chr."')
    t = t.replace('sub: "Roman Imperial period, c. AD 130–160"', 'sub: "Ptolemaic and Roman, 3rd c. BC – 2nd c. AD"')
    t = t.replace("3D-Modell der Stadt Ephesos", "3D-Modell der Stadt Alexandria")
    t = t.replace("3D model of the city of Ephesos", "3D model of the city of Alexandria")

    # Startansicht und Rundgang-Startpunkt
    t = replace_once(t, 'goTo(VIEWS[start] ? start : "Stadtkern", true)', 'goTo(VIEWS[start] ? start : "Gesamtstadt", true)')
    t = t.replace("VIEWS.Celsus", "VIEWS.Kanobos")

    # Materialarten aus den Materialnamen (siehe skripte/build_stufe_b.py)
    t = replace_regex_once(t, r"const TEX = \{.*?\};[^\n]*",
                           "const TEX = { marble: [2.5, 1], stone: [2.0, 1], granite: [1.5, 1], brick: [1.5, 1], tile: [1.5, 1], plaster: [2.5, 0.95], paving: [2.0, 1], terrain: [6, 1], boden: [2.0, 1] };   // [Kachelgröße in m, Stärke]")
    t = replace_regex_once(t, r"function kindOf\(n\) \{.*?\n\}", """function kindOf(n) {
  if (/^boden_|mosaik/i.test(n)) return "boden";
  if (/Gelaende|Umland/i.test(n)) return "terrain"; if (/Strasse|paving|pflaster/i.test(n)) return "paving";
  if (/terra|tile|dach/i.test(n)) return "tile"; if (/brick|lehm/i.test(n)) return "brick";
  if (/plaster|putz/i.test(n)) return "plaster"; if (/marble|blue|marmor/i.test(n)) return "marble";
  if (/granit/i.test(n)) return "granite"; if (/stone|kalkstein|^Mat_/i.test(n)) return "stone"; return null;
}""")

    t = t.replace('tMauer: "Stadtmauer (angenommen)"', 'tMauer: "Stadtmauer (angenommen)"')

    # Verbleibende Ephesos-Bezeichnungen (Titel, Kommentare, Ortsnamen) auf Alexandria umstellen
    t = t.replace("Ephesos", "Alexandria")
    return t


def build_model():
    raw = open(GLB, "rb").read()
    gz = gzip.compress(raw, 9)
    return base64.b64encode(gz).decode("ascii")


def main():
    t = build_html()
    # Rücklink zur Übersicht (Projektregel), wie im Babylon-Viewer
    t = t.replace('<div id="title" class="panel"><div class="trow"><div><h1>',
                  '<div id="title" class="panel"><div class="trow"><a id="bBack" href="../../" title="Overview / Übersicht" '
                  'aria-label="Overview / Übersicht">← Übersicht</a><div><h1>', 1)
    assert 'id="bBack"' in t
    t = t.replace("#title .trow{display:flex;", "#bBack{flex:none;display:inline-flex;align-items:center;gap:6px;height:32px;padding:0 12px;"
                  "border-radius:16px;border:1.5px solid var(--muted);color:var(--fg);text-decoration:none;font:600 14px/1 Inter,sans-serif;"
                  "white-space:nowrap}\n#bBack:hover{color:var(--accent);border-color:var(--accent)}\n#title .trow{display:flex;", 1)
    assert "#bBack{" in t
    with open(os.path.join(VIEW, "index.html"), "w", encoding="utf-8") as f:
        f.write('<meta charset="utf-8">\n' + t)
    with open(os.path.join(VIEW, "model.b64.txt"), "w", encoding="ascii") as f:
        f.write(build_model())
    with open(os.path.join(VIEW, "views.json"), "w", encoding="utf-8") as f:
        json.dump(views_json(), f, ensure_ascii=False, indent=1)
    print("Viewer gebaut:", os.path.join(VIEW, "index.html"))


if __name__ == "__main__":
    main()
