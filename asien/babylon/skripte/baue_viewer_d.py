"""Babylon, stage D: viewer data from modell/babylon_stufe_d.glb: viewer/model.b64.txt, views.json, config.json
(page built by tools/build_site.py from the Ephesos template, like Priene). Run after build_stufe_d.py.
Camera points: world frame of stage D (x east, y north, z metres; origin at the Ishtar Gate), given here in the city frame."""
import base64, gzip, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, "..", "viewer")
sys.path.insert(0, HERE)
import build_stufe_d as B
import teile_d as T

glb = open(os.path.join(HERE, "..", "modell", "babylon_stufe_d.glb"), "rb").read()
open(os.path.join(V, "model.b64.txt"), "w").write(base64.b64encode(gzip.compress(glb, 9, mtime=0)).decode())


def w(xp, yp, z):
    x, y = B.welt(xp, yp); return (round(x, 1), round(y, 1), round(z, 1))


def boden(xp, yp, dz=1.7):
    return w(xp, yp, B.hoehe_stadt(xp, yp) + dz)


# a house for the interior view: first large lot in the report
rep = json.load(open(os.path.join(HERE, "..", "daten", "stufe_d_bericht.json"), encoding="utf-8"))
lot = next(l for l in rep["haeuser"]["lots"] if l[2] >= 3 and l[0] > 100)
hx, hy, hk, hs = lot
_, _, inf = T.hofhaus(T.HAUS_W[hk], strasse=hs, seed=hk * 2 + (hs == "n"))
c0, c1, c2, c3 = inf["haupt"]; h0, h1, h2, h3 = inf["hof"]
zh = min(B.hoehe_stadt(hx, hy), B.hoehe_stadt(hx + T.HAUS_W[hk], hy + T.HAUS_D)) + .05
x0, y0, x1, y1 = B.SUEDBURG
ex, ey = B.ESAGILA; cx, cy = B.ETEMEN
top = B.Z0 - .5 + sum([28.2, 9.5, 8.8, 8.8, 8.8, 8.1])

VIEWS = {  # key: camera, target, German, English
    "Gesamtstadt": (w(1700, -2900, 1500), w(-250, -800, 20), "Gesamtstadt", "Whole city"),
    "Stadtkern": (w(350, 250, 300), w(-250, -520, 30), "Stadtkern von Nordosten", "City centre from the north-east"),
    "Euphrat": (w(-1150, -420, 130), w(-640, -900, 25), "Euphrat und Westteil", "Euphrates and the western part"),
    "Ischtartor": (w(12, -85, 33), w(0, 0, 36), "Ischtar-Tor von der Stadt", "Ishtar Gate from the city"),
    "Loewenstrasse": (boden(0, 192, 1.7), w(0, 20, 30), "Löwenstraße nördlich des Tors", "Lion street north of the gate"),
    "Prozession": (boden(-6, -70), w(0, -10, 27), "Prozessionsstraße an der Südburg", "Processional way at the South Palace"),
    "Suedburg": (w(110, -400, 130), w(-170, -140, 20), "Südburg", "South Palace"),
    "Thronsaal": (boden(-150, -72), w(-155, -125, 33), "Haupthof und Thronsaal", "Main court and throne room"),
    "Ninmah": (w(115, -30, 42), w(51, -66, 30), "Tempel der Ninmach", "Temple of Ninmah"),
    "Etemenanki": (w(-110, -1060, 150), w(cx, cy, 50), "Etemenanki", "Etemenanki"),
    "Hochtempel": (w(cx + 10, cy - 70, top + 12), w(cx, cy, top + 9), "Hochtempel auf der Etemenanki", "High temple on the Etemenanki"),
    "Bezirk": (boden(-100, -747), w(-143, -747, 31), "Osttor des Etemenanki-Bezirks", "East gate of the Etemenanki precinct"),
    "Esagila": (w(-190, -1210, 95), w(ex, ey, 20), "Esagila", "Esagila"),
    "Bruecke": (w(-560, -1070, 42), w(B.river_x(B.BRUECKE_Y), B.BRUECKE_Y, 25), "Euphratbrücke", "Euphrates bridge"),
    "Wohnviertel": (w(460, -430, 90), w(560, -620, 25), "Wohnviertel im Osten", "Eastern residential quarter"),
    "Gasse": (boden(200, -80), boden(270, -80, 1.6), "Gasse zwischen Hofhäusern", "Lane between courtyard houses"),
    "Stadtmauer": (w(1260, -820, 42), w(1120, -820, 30), "Stadtmauer im Osten", "City wall in the east"),
    "HausInnen": (w(hx + (h0 + h2) / 2, hy + (h1 + h3) / 2, zh + 1.6), w(hx + (c0 + c2) / 2, hy + (c1 + c3) / 2, zh + 1.5), "Hofhaus, Hof und Hauptraum", "Courtyard house, court and principal room"),
}
json.dump({k: dict(p=p, t=t, de=de, en=en) for k, (p, t, de, en) in VIEWS.items()}, open(os.path.join(V, "views.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
Q = '<a href="https://github.com/conejito-vipe/Ancient-Cities-3D/tree/main/asien/babylon/daten">asien/babylon/daten/</a>'
CFG = dict(views="views.json", extra="extra.js", start="Stadtkern", walk="Prozession", terrain="Gelaende", water=B.WATER_Z,
    groups=[["Übersicht", "Overview", ["Gesamtstadt", "Stadtkern", "Euphrat"]],
            ["Tor und Palast", "Gate and palace", ["Ischtartor", "Loewenstrasse", "Prozession", "Suedburg", "Thronsaal", "Ninmah"]],
            ["Tempel", "Temples", ["Etemenanki", "Hochtempel", "Bezirk", "Esagila"]],
            ["Wohnen und Straßen", "Houses and streets", ["Wohnviertel", "Gasse", "HausInnen"]],
            ["Mauer und Fluss", "Wall and river", ["Stadtmauer", "Bruecke"]]],
    toggles=dict(tTrees=["Palmen und Bäume", "Palms and trees"], tHouses=["Wohnhäuser", "Houses"], tRoof=["Dächer", "Roofs"], tMauer=["Stadtmauer", "City wall"]),
    info=dict(de=["<b>Babylon unter Nebukadnezar II., um 575 v. Chr., Rekonstruktion.</b> Lagen der Hauptbauten nach OpenStreetMap, Maße nach Koldewey (1914) und Pedersén (2021, 2024).",
                  "Die Wohnhäuser sind Hofhäuser nach dem Merkes-Typ und über die ganze Innenstadt verteilt; Straßenraster, Gärten, Lauf des Euphrat, Höhen, Möbel und Pflanzen sind Annahmen. Der Schalter „Dächer“ öffnet die Häuser.",
                  "Quellen und Annahmen: " + Q + " Lagen: © OpenStreetMap-Mitwirkende (ODbL). Texturen: ambientCG (CC0) und eigene. Relieffotos (Pergamonmuseum) von Wikimedia Commons: Löwe von Mary Harrsch (CC BY 2.0), Stier und Mušḫuššu von Osama Shukir Muhammed Amin (CC BY-SA 4.0)."],
              en=["<b>Babylon under Nebuchadnezzar II, around 575 BC, a reconstruction.</b> Positions of the main buildings from OpenStreetMap, measurements after Koldewey (1914) and Pedersén (2021, 2024).",
                  "The houses are courtyard houses of the Merkes type spread over the whole inner city; street grid, gardens, course of the Euphrates, heights, furniture and plants are assumptions. The “Roofs” switch opens the houses.",
                  "Sources and assumptions: " + Q + " Positions: © OpenStreetMap contributors (ODbL). Textures: ambientCG (CC0) and own. Relief photos (Pergamon Museum) from Wikimedia Commons: lion by Mary Harrsch (CC BY 2.0), aurochs and mušḫuššu by Osama Shukir Muhammed Amin (CC BY-SA 4.0)."]))
json.dump(CFG, open(os.path.join(V, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(os.path.getsize(os.path.join(V, "model.b64.txt")) // 1000, "kB")
