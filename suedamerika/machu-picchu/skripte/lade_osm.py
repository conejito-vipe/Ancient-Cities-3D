"""Ruins, retaining walls, stairs and paths of Machu Picchu from OpenStreetMap.

Run: python3 -I lade_osm.py [file.osm]      without argument the extract is fetched from the OSM API
Out: daten/osm/machu_picchu_osm.geojson      (WGS84; Open Database License 1.0, (c) OpenStreetMap contributors)
"""
import json, os, sys, urllib.request
import xml.etree.ElementTree as ET

URL = "https://api.openstreetmap.org/api/0.6/map?bbox=-72.5480,-13.1665,-72.5425,-13.1595"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten", "osm")
os.makedirs(OUT, exist_ok=True)
root = ET.parse(sys.argv[1]).getroot() if len(sys.argv) > 1 else ET.fromstring(urllib.request.urlopen(URL, timeout=90).read())
KEEP = ("building", "barrier", "highway", "historic", "natural", "landuse", "waterway", "name")
nodes = {n.get("id"): (float(n.get("lon")), float(n.get("lat"))) for n in root.iter("node")}
tags = lambda e: {t.get("k"): t.get("v") for t in e.findall("tag") if t.get("k") in KEEP}
feats = []
for n in root.iter("node"):
    t = tags(n)
    if "name" in t:
        feats.append({"type": "Feature", "properties": {"osm": "node/" + n.get("id"), **t}, "geometry": {"type": "Point", "coordinates": nodes[n.get("id")]}})
for w in root.iter("way"):
    t = tags(w)
    p = [nodes[x.get("ref")] for x in w.findall("nd") if x.get("ref") in nodes]
    if not t or len(p) < 2:
        continue
    closed = p[0] == p[-1] and len(p) > 3
    feats.append({"type": "Feature", "properties": {"osm": "way/" + w.get("id"), **t},
                  "geometry": {"type": "Polygon", "coordinates": [p]} if closed else {"type": "LineString", "coordinates": p}})
json.dump({"type": "FeatureCollection", "attribution": "(c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright",
           "retrieved": "2026-12-23", "features": feats}, open(os.path.join(OUT, "machu_picchu_osm.geojson"), "w"), ensure_ascii=False, separators=(",", ":"))
print(len(feats), "features")
