#!/usr/bin/env python3
"""Extracts the ancient geometry of Pompeii from an OpenStreetMap extract (osm.xml, bbox 14.476,40.744,14.500,40.756)
into daten/osm_pompeji.json: wall lines, gardens, tombs, pools, city wall. (c) OpenStreetMap contributors, ODbL 1.0.
Usage: osm_mauern.py osm.xml"""
import json, math, os, sys, xml.etree.ElementTree as ET
LAT0, LON0 = 40.75, 14.4861; f = math.radians(LAT0)
KX = 111412.84 * math.cos(f) - 93.5 * math.cos(3 * f); KY = 111132.92 - 559.82 * math.cos(2 * f) + 1.175 * math.cos(4 * f)
r = ET.parse(sys.argv[1]).getroot()
N = {n.get("id"): (round((float(n.get("lon")) - LON0) * KX, 2), round((float(n.get("lat")) - LAT0) * KY, 2)) for n in r.findall("node")}
REL = {}
for w in r.findall("relation"):
    t = {x.get("k"): x.get("v") for x in w.findall("tag")}
    if t.get("historic") and t.get("building"):
        for m in w.findall("member"):
            if m.get("type") == "way": REL[m.get("ref")] = (m.get("role"), t.get("name", ""))
out = {k: [] for k in ("mauer", "flaeche", "garten", "grab", "ring", "bord", "weg")}
for w in r.findall("way"):
    t = {x.get("k"): x.get("v") for x in w.findall("tag")}; p = [N[n.get("ref")] for n in w.findall("nd") if n.get("ref") in N]; i = w.get("id")
    if len(p) < 2 or not any(-900 < x < 900 and -300 < y < 560 for x, y in p): continue
    d = dict(id=i, name=t.get("name", ""), p=p)
    if i == "395792282": out["ring"].append(d)
    elif t.get("barrier") == "wall" and t.get("name") != "Torre I" and not (min(x for x, y in p) < -130 and max(y for x, y in p) < -195 and len(p) > 15): out["mauer"].append(d)
    elif t.get("highway") in ("pedestrian", "footway", "steps", "path") and all(-430 < x < 860 and -245 < y < 475 for x, y in p): out["weg"].append(d)
    elif t.get("barrier") == "kerb": out["bord"].append(d)
    elif t.get("historic") == "tomb" or t.get("tomb"): out["grab"].append(d)
    elif t.get("leisure") == "garden" or i in REL and REL[i][0] == "inner": out["garten"].append(d)
    elif t.get("ruins") == "pool": out["garten"].append(d)
    elif (t.get("historic") and t.get("archaeological_site") != "regiones" and "Insula" not in t.get("name", "") and (t.get("building") or t.get("name")) or i in REL) and p[0] == p[-1]:
        d["name"] = d["name"] or REL.get(i, ("", ""))[1]; out["flaeche"].append(d)
o = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten", "osm_pompeji.json")
json.dump(dict(attribution="(c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright", abruf="2026-12-23", koordinaten="Meter, x = Ost, y = Nord, Nullpunkt 40.7500 N 14.4861 E", **out), open(o, "w"), ensure_ascii=False, separators=(",", ":"))
print({k: len(v) for k, v in out.items()}, os.path.getsize(o))
