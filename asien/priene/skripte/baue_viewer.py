"""Priene: viewer data from modell/priene_stufe_e.glb: viewer/model.b64.txt, views.json, config.json.
Run after build_stufe_e.py, then `python3 tools/build_site.py` in the repository root. Camera points: x east, y north, z metres a.s.l."""
import base64, gzip, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, "..", "viewer")
glb = open(os.path.join(HERE, "..", "modell", "priene_stufe_e.glb"), "rb").read()
open(os.path.join(V, "model.b64.txt"), "w").write(base64.b64encode(gzip.compress(glb, 9, mtime=0)).decode())
VIEWS = {  # key: camera, target, German, English
    "Gesamtstadt": ((-60, -760, 330), (-25, -60, 90), "Gesamtstadt", "Whole city"),
    "Stadtkern": ((-150, -290, 190), (-45, -80, 85), "Stadtkern", "City centre"),
    "Teloneia": ((60, 640, 455), (-60, -100, 90), "Blick von der Akropolis", "View from the acropolis"),
    "Lagune": ((-640, -800, 78), (-60, -60, 72), "Stadt von der Lagune", "City from the lagoon"),
    "Athenatempel": ((-72, -86, 112), (-120, -48, 102), "Athenatempel", "Temple of Athena"),
    "Tempelfront": ((-74, -24, 106), (-112, -46, 102), "Tempelfront und Altar", "Temple front and altar"),
    "Athenahalle": ((-60, -108, 87), (-105, -66, 96), "Athenahalle und Terrasse", "Athena stoa and terrace"),
    "Agora": ((-50, -170, 104), (-18, -112, 82), "Agora", "Agora"),
    "HeiligeHalle": ((-40, -112, 86.2), (0, -84, 84.4), "Heilige Halle", "Sacred Stoa"),
    "Asklepios": ((52, -147, 86), (33, -130, 82), "Heiligtum des Asklepios oder Zeus", "Sanctuary of Asklepios or Zeus"),
    "Theater": ((-20, -12, 112), (8, 28, 97), "Theater", "Theatre"),
    "Proskenion": ((9, 33, 99), (5, 7, 94), "Bühnenhaus des Theaters", "Stage building"),
    "Buleuterion": ((10, -100, 100), (29, -64, 87), "Buleuterion", "Bouleuterion"),
    "Aegypter": ((140, -62, 104), (120, -26, 88), "Heiligtum der ägyptischen Götter", "Sanctuary of the Egyptian gods"),
    "Demeter": ((-104, 88, 147), (-146, 112, 131), "Demeterheiligtum", "Sanctuary of Demeter"),
    "Stadion": ((-6, -322, 62), (80, -262, 34), "Stadion", "Stadium"),
    "Gymnasion": ((-2, -334, 64), (-34, -290, 38), "Unteres Gymnasion", "Lower gymnasium"),
    "Westviertel": ((-345, -170, 118), (-245, -95, 60), "Westviertel", "Western quarter"),
    "Westtorstrasse": ((-222, -106.2, 67.4), (-190, -103.4, 67.3), "Westtorstraße", "West Gate Street"),
    "Haus33": ((-196, -9, 104), (-173, 18, 89), "Haus XXXIII", "House XXXIII"),
    "Westtor": ((-374, -112, 58), (-333, -104, 50), "Westtor", "West Gate"),
    "Osttor": ((272, 50, 66), (237, 28, 57), "Osttor", "East Gate"),
    "Quellentor": ((322, -186, 38), (290, -157, 27), "Quellentor", "Spring Gate"),
    "Akropolis": ((-470, 640, 420), (-290, 540, 368), "Akropolismauer", "Acropolis wall"),
    "TempelInnen": ((-118.6, -46.2, 101.2), (-131.6, -47, 100.6), "Athenatempel, Kultbild", "Temple of Athena, cult statue"),
    "HalleInnen": ((-52, -86.0, 84.9), (0, -82.6, 84.6), "Heilige Halle, innen", "Sacred Stoa, interior"),
    "BuleuterionInnen": ((23.5, -70.8, 88.0), (31.5, -60, 85), "Buleuterion, innen", "Bouleuterion, interior"),
    "HausInnen": ((-209.2, -114.8, 67.9), (-213.6, -109.6, 66.4), "Haus XXIV, Hauptraum", "House XXIV, main room"),
}
json.dump({k: dict(p=p, t=t, de=de, en=en) for k, (p, t, de, en) in VIEWS.items()}, open(os.path.join(V, "views.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
Q = '<a href="https://github.com/conejito-vipe/Ancient-Cities-3D/tree/main/asien/priene/daten">asien/priene/daten/</a>'
CFG = dict(views="views.json", start="Stadtkern", walk="Westtorstrasse", terrain="Gelaende", water=0.6,
    groups=[["Übersicht", "Overview", ["Gesamtstadt", "Stadtkern", "Teloneia", "Lagune"]],
            ["Athenaheiligtum", "Sanctuary of Athena", ["Athenatempel", "Tempelfront", "Athenahalle"]],
            ["Öffentliche Bauten", "Public buildings", ["Agora", "HeiligeHalle", "Asklepios", "Buleuterion", "Theater", "Proskenion", "Aegypter", "Demeter", "Stadion", "Gymnasion"]],
            ["Wohnen und Straßen", "Houses and streets", ["Westviertel", "Westtorstrasse", "Haus33"]],
            ["Mauer und Tore", "Wall and gates", ["Westtor", "Osttor", "Quellentor", "Akropolis"]],
            ["Innenräume", "Interiors", ["TempelInnen", "HalleInnen", "BuleuterionInnen", "HausInnen"]]],
    toggles=dict(tTrees=["Bäume und Büsche", "Trees and shrubs"], tHouses=["Wohnhäuser", "Houses"], tRoof=["Dächer", "Roofs"], tMauer=["Stadtmauer", "City wall"]),
    info=dict(de=["<b>Priene um 100 v. Chr., Rekonstruktion.</b> Das Westviertel war damals wohl weitgehend verlassen; es ist hier bewusst <b>bewohnt</b> dargestellt.",
                  "Grundrisse im Westen nach den Grabungsplänen von 1904. Häuser in nicht ausgegrabenen Blöcken, Dächer, Wandhöhen, Möbel, Pflanzen und Figuren sind Ergänzungen. Der Schalter „Dächer“ öffnet die Häuser.",
                  "Quellen und Annahmen: " + Q + " Gelände: © DLR e.V. 2010–2014 und © Airbus Defence and Space GmbH 2014–2018, bereitgestellt im Rahmen von COPERNICUS durch die Europäische Union und die ESA. Texturen: ambientCG (CC0)."],
              en=["<b>Priene around 100 BC, a reconstruction.</b> The western quarter was probably largely abandoned by then; it is deliberately shown <b>inhabited</b>.",
                  "Ground plans in the west follow the excavation plans of 1904. Houses in unexcavated blocks, roofs, wall heights, furniture, plants and figures are additions. The “Roofs” switch opens the houses.",
                  "Sources and assumptions: " + Q + " Terrain: © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA. Textures: ambientCG (CC0)."]))
json.dump(CFG, open(os.path.join(V, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(os.path.getsize(os.path.join(V, "model.b64.txt")) // 1000, "kB")
