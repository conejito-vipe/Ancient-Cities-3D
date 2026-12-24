#!/usr/bin/env python3
"""Liest die Karte "Map of Miletus" (DAI-Geoserver, Q01/Q03/Q04) und schreibt
raeume_masse_plan.csv, strassen.csv, stadtmauer.csv und kueste_kaiserzeit.csv.

Die Vektordaten werden zur Laufzeit geladen und nicht im Repo abgelegt.
Lizenz der Karte: CC BY-NC-SA 4.0, Miletgrabung (miletgrabung@uni-hamburg.de).
Koordinaten: echte Meter um 37.5303 N, 27.2783 E (mittabstandstreu), x = Ost, y = Nord.
Aufruf: pip install shapely pyproj; python3 karte_auslesen.py
"""
import csv, json, math, os, statistics, urllib.request
import pyproj
from shapely.geometry import Polygon, box, shape
from shapely import transform

LAT0, LON0 = 37.5303, 27.2783
HERE = os.path.dirname(os.path.abspath(__file__))
URL = ("https://geoserver.dainst.org/geoserver/ows?service=WFS&version=2.0.0&request=GetFeature"
       "&typeNames=geonode:{}&outputFormat=application/json&srsName=EPSG:4326")
T = pyproj.Transformer.from_crs(4326, pyproj.CRS.from_proj4(
    f"+proj=aeqd +lat_0={LAT0} +lon_0={LON0} +ellps=WGS84"), always_xy=True)


def load(name):
    with urllib.request.urlopen(URL.format(name), timeout=120) as r:
        feats = json.load(r)["features"]
    out = []
    for f in feats:
        g = transform(shape(f["geometry"]), lambda c: list(zip(*T.transform(c[:, 0], c[:, 1]))))
        out.append((f["properties"], g if g.is_valid else g.buffer(0)))
    return out


def rect(g):
    """Laenge, Breite, Azimut der Laengsachse, Mitte des kleinsten umschliessenden Rechtecks."""
    m = g.minimum_rotated_rectangle
    c = list(m.exterior.coords)
    e = sorted(((math.dist(c[i], c[i + 1]),
                 math.degrees(math.atan2(c[i + 1][0] - c[i][0], c[i + 1][1] - c[i][1])) % 180)
                for i in range(2)), reverse=True)
    return e[0][0], e[1][0], e[0][1], m.centroid.x, m.centroid.y


def geo(x, y):
    lon, lat = T.transform(x, y, direction="INVERSE")
    return f"{lat:.6f}", f"{lon:.6f}"


def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
    print(name, len(rows))


def polys(g):
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]


def main():
    imp = load("Map_of_Miletus_08_Kaiserzeitlich30")
    hel = load("Map_of_Miletus_v2_07_Hellenistisch")
    todo, seen = [], set()
    for layer, feats in (("kaiserzeitlich", imp), ("hellenistisch", hel)):
        for p, g in feats:
            n = p.get("identifier") or p.get("identfr")
            if n not in seen:
                seen.add(n)
                todo.append((layer, n, g))
    rows = []
    for layer, n, g in todo:
        if "auer" in n and "Quer" in n or n.startswith("Stadtmauer") or n == "Hafenmauer":
            continue
        for q in polys(g):
            for ring in q.interiors:
                r = Polygon(ring)
                if r.area < 6:
                    continue
                l, b, az, x, y = rect(r)
                if b < 1.4 or r.area / (l * b) < 0.75:   # keine Sitzstufen, nur annaehernd rechteckige Raeume
                    continue
                rows.append([n, layer, f"{l:.1f}", f"{b:.1f}", f"{r.area:.0f}", f"{az:.0f}",
                             f"{x:.1f}", f"{y:.1f}", "Q01", "A"])
    rows.sort(key=lambda r: (r[0], -float(r[4])))
    write("raeume_masse_plan.csv", ["bauwerk", "schicht", "laenge_m", "breite_m", "flaeche_m2", "achse_azimut_grad",
                                    "x_m", "y_m", "quelle", "konfidenz"], rows)

    grid = json.load(urllib.request.urlopen(URL.format("Miletus_Streetgrid"), timeout=120))["features"]
    rows = []
    for f in grid:
        p = f["properties"]
        c = [T.transform(*q[:2]) for l in f["geometry"]["coordinates"] for q in l]
        a, b = c[0], c[-1]
        az = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 180
        rows.append([p["citypart"], p["Orientation"], p["Label"], *(f"{v:.1f}" for v in (*a, *b)),
                     f"{math.dist(a, b):.0f}", f"{az:.1f}", p["Width_Est"], "Q03", "A Lage, D Breite"])
    write("strassen.csv", ["stadtteil", "richtung", "name", "x1_m", "y1_m", "x2_m", "y2_m", "laenge_m",
                           "azimut_grad", "breite_geschaetzt_m", "quelle", "konfidenz"], rows)

    rows, done = [], set()
    for p, g in imp + hel:
        n = p.get("identifier") or p.get("identfr")
        if not (n.startswith("Stadtmauer") or n in ("Hafenmauer", "Löwentor", "Jüngeres heiliges Tor",
                                                    "Älteres heiliges Tor")) or n in done or "erste Anlage" in n:
            continue
        done.add(n)
        for i, q in enumerate(polys(g), 1):
            if q.area < 5:
                continue
            for k, (x, y) in enumerate(q.simplify(1.0).exterior.coords[:-1], 1):
                rows.append([n, i, k, f"{x:.1f}", f"{y:.1f}", *geo(x, y), "Q01", "A"])
    write("stadtmauer.csv", ["mauerzug", "teil", "punkt_nr", "x_m", "y_m", "lat", "lon", "quelle", "konfidenz"], rows)

    sea = load("Miletus_Coastline_Imperial")[0][1]          # Flaeche = Meer
    frame = box(-1500, -1500, 1500, 1375)            # die Karte endet bei y = 1377
    land = frame.difference(sea)
    rows = []
    for i, q in enumerate(sorted(polys(land), key=lambda q: -q.area), 1):
        if q.area < 500:
            continue
        for k, (x, y) in enumerate(q.simplify(3.0).exterior.coords[:-1], 1):
            rand = abs(x) > 1499 or y < -1499 or y > 1374
            rows.append([i, k, f"{x:.0f}", f"{y:.0f}", *geo(x, y), "Ausschnittrand" if rand else "Küste", "Q04", "B"])
    write("kueste_kaiserzeit.csv", ["landflaeche", "punkt_nr", "x_m", "y_m", "lat", "lon", "art", "quelle", "konfidenz"],
          rows)


if __name__ == "__main__":
    main()
