"""Machu Picchu, stage F: viewer data. Writes viewer/model.b64.txt, views.json and config.json; the page itself is made by tools/build_site.py.
Run after erzeuge_texturen_f.py and build_stufe_f.py. Camera points: x east, y north, z = elevation - 2020 m."""
import base64, gzip, json, os
H = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(H, "..", "viewer")
glb = open(os.path.join(H, "..", "modell", "machu_picchu_stufe_f.glb"), "rb").read()
open(os.path.join(V, "model.b64.txt"), "w").write(base64.b64encode(gzip.compress(glb, 9, mtime=0)).decode())
INNEN = json.load(open(os.path.join(V, "szene.json"))).get("innen", {})
VIEWS = {  # key: camera, target, German, English
    "klassisch": ((22, -262, 482), (-45, 120, 408), "Klassischer Blick", "Classic view"),
    "gesamt": ((330, -330, 640), (0, -10, 410), "Gesamte Stadt", "Whole city"),
    "huayna": ((-40, -20, 432), (-130, 420, 470), "Blick zum Huayna Picchu", "View to Huayna Picchu"),
    "hauptplatz": ((-22, -8, 421.5), (-58, 90, 416), "Hauptplatz", "Main plaza"),
    "heiligerplatz": ((-37.5, -80, 431), (-40.5, -54, 422.5), "Haupttempel und Heiliger Platz", "Principal Temple and Sacred Plaza"),
    "dreifenster": ((-8, -46, 419), (-28, -59, 422.5), "Tempel der Drei Fenster", "Temple of the Three Windows"),
    "intihuatana": ((-66, -20, 434), (-74, 3, 425), "Intihuatana", "Intihuatana"),
    "sonnentempel": ((56, -92, 426), (26, -110, 419), "Sonnentempel", "Sun Temple"),
    "kondor": ((66, -49, 407), (50, -54, 399.5), "Kondortempel", "Temple of the Condor"),
    "portale": ((-46, 24, 424), (-10, 44, 418), "Drei-Portale-Palast", "Palace of the Three Doorways"),
    "felsen": ((-98, 138, 420.5), (-84.5, 152.5, 417.5), "Heiliger Felsen", "Sacred Rock"),
    "wohnviertel": ((72, 18, 423), (15, 45, 412), "Wohnviertel im Osten", "Eastern residential quarter"),
    "suedviertel": ((-30, -196, 447), (10, -140, 428), "Stadttor und Südviertel", "City gate and southern quarter"),
    "felder": ((84, -176, 428), (122, -128, 408), "Maisterrassen", "Maize terraces"),
    **{k: tuple(map(tuple, v[:2])) + tuple(v[2:]) for k, v in INNEN.items()},
}
json.dump({k: dict(p=p, t=t, de=de, en=en) for k, (p, t, de, en) in VIEWS.items()}, open(os.path.join(V, "views.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
Q = '<a href="https://github.com/conejito-vipe/Ancient-Cities-3D/tree/main/suedamerika/machu-picchu/daten">suedamerika/machu-picchu/daten/</a>'
COP = "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30."
CFG = dict(views="views.json", extra="extra.js", start="klassisch", walk="hauptplatz", terrain="Gelaende", water=-158,
    groups=[["Übersicht", "Overview", ["klassisch", "gesamt", "huayna"]],
            ["Heiligtümer", "Sanctuaries", ["heiligerplatz", "dreifenster", "intihuatana", "sonnentempel", "kondor", "felsen"]],
            ["Stadt und Felder", "Town and fields", ["hauptplatz", "portale", "wohnviertel", "suedviertel", "felder"]],
            ["Innenräume", "Interiors", list(INNEN)]],
    toggles=dict(tTrees=["Pflanzen", "Plants"], tHouses=["Häuser", "Houses"], tRoof=["Dächer", "Roofs"]),
    info=dict(de=["<b>Machu Picchu um 1500, Rekonstruktion (Stufe F).</b> Lageplan: Ruinen, Terrassenmauern, Treppen und Wege © OpenStreetMap-Mitwirkende (ODbL), openstreetmap.org/copyright. Keine Bauaufnahme.",
                  "Belegt sind Lage und Grundrisse, die Beschreibung der Heiligtümer, Kleidung und Gefäßformen. Annahmen sind Wandhöhen, Dächer, Türen und Hausrat, Lage der Felder, Menschen und Lamas. Der Schalter „Dächer“ öffnet die Häuser.",
                  "Quellen und Annahmen: " + Q + ". Gelände: " + COP + " Texturen: ambientCG (CC0) und eigene."],
              en=["<b>Machu Picchu around 1500, a reconstruction (stage F).</b> Layout: ruins, terrace walls, stairs and paths © OpenStreetMap contributors (ODbL), openstreetmap.org/copyright. Not a survey.",
                  "Sourced: positions and footprints, the description of the sanctuaries, dress and vessel shapes. Assumed: wall heights, roofs, doors and household goods, position of the fields, people and llamas. The “Roofs” switch opens the houses.",
                  "Sources and assumptions: " + Q + ". Terrain: " + COP + " Textures: ambientCG (CC0) and own."]))
json.dump(CFG, open(os.path.join(V, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(os.path.getsize(os.path.join(V, "model.b64.txt")) // 1000, "kB")
