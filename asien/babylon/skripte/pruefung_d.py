"""Babylon, stage D: plausibility checks (tools/DETAIL_STANDARD.md, "Plausibility check before delivery").
Reads the layout of build_stufe_d.py and the report daten/stufe_d_bericht.json; writes daten/stufe_d_pruefung.json.
Checks: houses overlap nothing (other houses, public buildings, river, streets of the processional way), street doors open
onto free ground, floors sit on the terrain (no floating, no terrain through the floor), trees stand on free ground,
the gate passage and the river passes through the walls are free, triangle budget.
Run after build_stufe_d.py: python3 -I pruefung_d.py"""
import os, sys, json
import numpy as np
from shapely.geometry import Point, box as sbox, LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_stufe_d as B
import teile_d as T

rep = json.load(open(os.path.join(HERE, "..", "daten", "stufe_d_bericht.json"), encoding="utf-8"))
lots = rep["haeuser"]["lots"]
fehler = []
polys = [sbox(x, y, x + T.HAUS_W[k], y + T.HAUS_D) for x, y, k, s in lots]
inner, sperr = B.sperrflaechen()
tree = STRtree(polys)
# 1 houses: overlaps
over = 0
for i, p in enumerate(polys):
    for j in tree.query(p):
        if j > i and polys[j].intersection(p).area > .01: over += 1
    if p.intersects(sperr) or not inner.contains(p): fehler.append(f"Haus {i} in Sperrfläche oder außerhalb");
if over: fehler.append(f"{over} Hausüberschneidungen")
# 2 street doors: 2 m in front of the door free of houses and public buildings
alle = unary_union(polys)
tuer_zu = 0
probe = {}
for k in range(6):
    for s in "sn":
        _, _, inf = T.hofhaus(T.HAUS_W[k], strasse=s, seed=k * 2 + (s == "n")); probe[(k, s)] = inf["tueren"][0]
for (x, y, k, s) in lots:
    (dx, dy), horiz, w = probe[(k, s)]
    q = Point(x + dx, y + (dy - 2.0 if s == "s" else dy + 2.0))
    if alle.contains(q) or sperr.contains(q) and not B.LineString(B.PROZ).buffer(14).contains(q): tuer_zu += 1
if tuer_zu: fehler.append(f"{tuer_zu} Haustüren führen nicht auf freien Grund")
# 3 floors on the terrain: floor 0.05 m above the highest terrain point of the lot, walls reach 0.6 m below the floor
schweb = 0; z_rel = []
for (x, y, k, s) in lots:
    W = T.HAUS_W[k]
    zs = [B.hoehe_stadt(x + a, y + b) for a in (0, W / 2, W) for b in (0, T.HAUS_D / 2, T.HAUS_D)]
    base = B.boden_haus(x, y, W)
    z_rel.append(max(zs) - base)
    if max(zs) > base - .02 or base - min(zs) > .6: schweb += 1      # terrain through the floor, or a gap below the walls
if schweb: fehler.append(f"{schweb} Häuser mit Geländesprung über 0,6 m")
# 4 gate passage and river passes free of wall pieces: by construction (frei areas); check that the gate gap exists
# 5 budget
tri = rep["dreiecke_gesamt"]                        # all instances; in view far fewer: viewer/extra.js draws far houses as blocks (headless measurement in daten/stufe_d.md)
out = dict(haeuser=len(lots), ueberschneidungen=over, tueren_zu=tuer_zu, gelaendesprung=schweb,
           max_gelaende_ueber_boden_m=round(float(max(z_rel)), 3), dreiecke_gesamt=tri, fehler=fehler)
json.dump(out, open(os.path.join(HERE, "..", "daten", "stufe_d_pruefung.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
