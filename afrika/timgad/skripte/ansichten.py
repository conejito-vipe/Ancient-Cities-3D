#!/usr/bin/env python3
"""Camera presets of the viewer: eye and target as local x, y, height above ground (or absolute with 'a')."""
import json, os
import bauten as B
from gelaende import g1, P
B.ebenen()
V_ = [('Festung', (60, -640, 75), (-50, -520, 0), 'Byzantinische Festung, 539 (Schalter „Spätere Bauten“)', 'Byzantine fort, 539 (switch “Later buildings”)')]
V = [("Gesamt", (-330, -560, 330), (10, 60, 0), "Gesamte Stadt", "Whole city"), ("Norden", (150, 560, 120), (10, 150, 0), "Von Norden", "From the north"), ("Osten", (460, 60, 110), (120, 80, 0), "Von Osten", "From the east"), ("Raster", (20, 100, 420), (20.5, 101, 0), "Raster von oben", "Grid from above"),
 ("Bogen", (-168, 101, 9), (-122, 94, 5), "Trajansbogen", "Arch of Trajan"), ("BogenAuge", (-88, 98, 1.9), (-100, 97, 1.7), "Decumanus und Bogen", "Decumanus and arch"), ("Decumanus", (-58, 101.2, 1.9), (-46, 102.2, 1.75), "Decumanus nach Osten", "Decumanus, looking east"), ("Cardo", (7.6, 240, 2.0), (8.6, 228, 1.0), "Cardo Nord zum Forum", "Northern cardo towards the forum"),
 ("Forum", (62, 20, 32), (12, 72, 0), "Forum", "Forum"), ("ForumAuge", (20, 62, 2.0), (10, 70, 2.1), "Forum auf Augenhöhe", "Forum at eye level"), ("Theater", (112, 40, 34), (30, 0, 0), "Theater", "Theatre"), ("Buehne", (54, -4, 5.5), (26, 1.4, 2.), "Blick zur Bühne", "View to the stage"),
 ("Markt", (-140, 12, 30), (-162, 52, 0), "Markt des Sertius", "Market of Sertius"), ("Genius", (-150, 84, 20), (-163, 124, 2), "Tempel des Genius der Kolonie", "Temple of the Genius of the colony"), ("Kapitol", (-108, -20, 38), (-204, -78, 5), "Kapitol", "Capitol"), ("KapitolAuge", (-166, -62, 2.4), (-176, -66, 2.3), "Kapitolstempel vom Hof", "Capitoline temple from the court"),
 ("Nordthermen", (10, 420, 45), (-70, 352, 3), "Große Nordthermen", "Great North Baths"), ("Suedthermen", (60, -190, 42), (-12, -122, 2), "Große Südthermen", "Great South Baths"), ("Sertius", (-60, -150, 40), (-80, -84, 0), "Haus des Sertius", "House of Sertius"), ("Haeuser", (-20, 262, 34), (-62, 190, 0), "Wohninsulae im Nordwesten", "House blocks in the north-west"),
 ("Quell", (10, -400, 60), (-82, -478, 0), "Quellheiligtum Aqua Septimiana Felix", "Water sanctuary Aqua Septimiana Felix"), ("QuellAuge", (-85, -470, 2.0), (-84, -482, 1.9), "Heiliges Becken und Tempel", "Sacred pool and temples"), ("Lambaesis", (-447, 279, 2.0), (-440, 270, 1.8), "Tor nach Lambaesis", "Lambaesis gate"), ("Westen", (-470, -20, 90), (-250, 60, 0), "Westviertel", "Western quarter")]
out = {k: dict(p=[p[0], p[1], round(g1(p[0], p[1]) + p[2], 1)], t=[t[0], t[1], round(g1(t[0], t[1]) + t[2], 1)], de=de, en=en) for k, p, t, de, en in V + V_}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "viewer", "views.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
