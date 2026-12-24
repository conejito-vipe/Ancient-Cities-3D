#!/usr/bin/env python3
"""Misst die antiken Bauten von Olympia aus OpenStreetMap aus und schreibt bauwerke_plan.csv.

Quelle Q01: OpenStreetMap-Auszug (ODbL 1.0, (c) OpenStreetMap-Mitwirkende).
Koordinaten: echte Meter um 37.6383 N, 21.6300 E (mittabstandstreu), x = Ost, y = Nord.
Laenge und Breite: kleinstes umschliessendes Rechteck. Achse: Azimut der Laengsseite, 0 bis 180 Grad.
Aufruf: pip install shapely pyproj; python3 osm_auslesen.py [osm.xml]
"""
import csv, math, os, sys, urllib.request
import xml.etree.ElementTree as ET
import pyproj
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import linemerge, polygonize

HERE = os.path.dirname(os.path.abspath(__file__))
LAT0, LON0 = 37.6383, 21.6300
OSM = "https://api.openstreetmap.org/api/0.6/map?bbox=21.615,37.628,21.645,37.648"
if len(sys.argv) > 1:
    pfad = sys.argv[1]
else:
    pfad = "/tmp/olympia_osm.xml"
    req = urllib.request.Request(OSM, headers={"User-Agent": "AncientCities3D-research/1.0"})
    open(pfad, "wb").write(urllib.request.urlopen(req, timeout=120).read())
T = pyproj.Transformer.from_crs(4326, pyproj.CRS.from_proj4(
    f"+proj=aeqd +lat_0={LAT0} +lon_0={LON0} +ellps=WGS84"), always_xy=True)

asc = open(os.path.join(HERE, "..", "olympia_dem_cop30.asc")).read().split("\n")
kopf = dict(z.split() for z in asc[:6])
Z = [[float(v) for v in z.split()] for z in asc[6:] if z.strip()]


def dem(x, y):
    c, x0, y0 = float(kopf["cellsize"]), float(kopf["xllcorner"]), float(kopf["yllcorner"])
    i = round((x - x0) / c); j = round((y - y0) / c)
    if 0 <= i < len(Z[0]) and 0 <= j < len(Z):
        return Z[len(Z) - 1 - j][i]
    return None


r = ET.parse(pfad).getroot()
nd = {n.get("id"): T.transform(float(n.get("lon")), float(n.get("lat"))) for n in r.iter("node")}
tags = lambda e: {x.get("k"): x.get("v") for x in e.findall("tag")}
wege = {w.get("id"): [nd[n.get("ref")] for n in w.findall("nd") if n.get("ref") in nd] for w in r.iter("way")}


def rechteck(g):
    q = list(g.minimum_rotated_rectangle.exterior.coords)
    s = sorted(((math.dist(q[i], q[i + 1]), q[i], q[i + 1]) for i in range(2)), key=lambda t: -t[0])
    l, a, b = s[0]
    return l, s[1][0], math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 180


aus = []
for e in r:
    t = tags(e)
    if e.tag not in ("node", "way", "relation") or not ("historic" in t or "ruins" in t):
        continue
    typ, i = e.tag, e.get("id")
    name = t.get("name:de") or t.get("name:en") or t.get("name") or ""
    if typ == "node":
        g = Point(nd[i])
    elif typ == "way":
        p = wege[i]
        g = Polygon(p) if len(p) > 3 and p[0] == p[-1] else LineString(p) if len(p) > 1 else None
    else:
        ls = [LineString(wege[m.get("ref")]) for m in e.findall("member")
              if m.get("type") == "way" and m.get("role") != "inner" and len(wege.get(m.get("ref"), [])) > 1]
        po = list(polygonize(ls))
        g = max(po, key=lambda q: q.area) if po else None
    if g is None or g.is_empty:
        print("ohne Geometrie:", typ, i, name); continue
    l = b = az = fl = ""
    if g.geom_type == "Polygon":
        l, b, az = rechteck(g); fl = round(g.area, 1)
    elif g.geom_type == "LineString":
        l, b = g.length, ""; q = g.coords; az = math.degrees(math.atan2(q[-1][0]-q[0][0], q[-1][1]-q[0][1])) % 180
    c = g.centroid
    lon, lat = T.transform(c.x, c.y, direction="INVERSE")
    h = dem(c.x, c.y)
    f = lambda v: round(v, 1) if v != "" else ""
    aus.append([f"{typ}/{i}", name, t.get("name:en") or t.get("name") or "", round(lat, 6), round(lon, 6), f(c.x), f(c.y), f(l), f(b), f(az),
                fl, g.geom_type, h])
aus.sort(key=lambda z: z[1])
with open(os.path.join(HERE, "bauwerke_plan.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow("osm_id,name,name_osm_en_el,lat,lon,x_m,y_m,laenge_plan_m,breite_plan_m,achse_azimut_grad,flaeche_m2,geometrie,hoehe_heute_dem_m".split(","))
    w.writerows(aus)
print(len(aus), "Eintraege")
