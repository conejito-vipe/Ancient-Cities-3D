#!/usr/bin/env python3
"""Reads OpenStreetMap extracts (.osm, API 0.6) and measures outlines for Thebes.

Usage: python3 osm_auslesen.py <folder with .osm files> <output folder>
Writes plan_umrisse.csv, graeber.csv and strassen_wasser.csv.
Data: (c) OpenStreetMap contributors, ODbL 1.0.
Extracts used (min lon, min lat, max lon, max lat), fetched 2026-12-25 from
https://www.openstreetmap.org/api/0.6/map?bbox=...:
  32.650,25.712,32.668,25.725  32.634,25.695,32.650,25.712  32.650,25.700,32.665,25.712
  32.595,25.710,32.625,25.725  32.595,25.722,32.620,25.735  32.625,25.725,32.640,25.742
  32.592,25.700,32.616,25.713  32.592,25.735,32.612,25.746
Origin from standort.json. Lengths are measured in true metres (xy); the columns x_m and y_m use the slightly
different factors of tools/new_city.py (terrain), so that buildings and terrain fit together.
"""
import csv, glob, math, os, re, sys
import xml.etree.ElementTree as ET

LAT0, LON0 = 25.7206, 32.6264
P = math.radians(LAT0)
MLAT = 111132.92 - 559.82 * math.cos(2 * P) + 1.175 * math.cos(4 * P)
MLON = 111412.84 * math.cos(P) - 93.5 * math.cos(3 * P)


def xy(lat, lon):
    return (lon - LON0) * MLON, (lat - LAT0) * MLAT


def latlon(x, y):
    return LAT0 + y / MLAT, LON0 + x / MLON


def gelaende(lat, lon):
    """Coordinates in the terrain system of tools/new_city.py."""
    return (lon - LON0) * 111320.0 * math.cos(math.radians(LAT0)), (lat - LAT0) * 110574.0


def load(folder):
    n, w, r = {}, {}, {}
    for f in sorted(glob.glob(os.path.join(folder, "*.osm"))):
        for e in ET.parse(f).getroot():
            t = {x.get("k"): x.get("v") for x in e.findall("tag")}
            if e.tag == "node":
                n[e.get("id")] = (float(e.get("lat")), float(e.get("lon")), t)
            elif e.tag == "way":
                w[e.get("id")] = ([x.get("ref") for x in e.findall("nd")], t)
            elif e.tag == "relation":
                r[e.get("id")] = ([(m.get("type"), m.get("ref"), m.get("role")) for m in e.findall("member")], t)
    return n, w, r


def rect(points):
    """Smallest enclosing rectangle: length, width, azimuth of the long side, centre."""
    pts = sorted(set(points))

    def half(ps):
        o = []
        for q in ps:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (q[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (q[0] - o[-2][0]) <= 0:
                o.pop()
            o.append(q)
        return o

    h = half(pts)[:-1] + half(pts[::-1])[:-1]
    best = None
    for i in range(len(h)):
        a = math.atan2(h[(i + 1) % len(h)][1] - h[i][1], h[(i + 1) % len(h)][0] - h[i][0])
        c, s = math.cos(a), math.sin(a)
        u = [x * c + y * s for x, y in h]
        v = [-x * s + y * c for x, y in h]
        l, b = max(u) - min(u), max(v) - min(v)
        if best is None or l * b < best[0]:
            um, vm = (max(u) + min(u)) / 2, (max(v) + min(v)) / 2
            az = (90 - math.degrees(a)) % 180
            if b > l:
                l, b, az = b, l, (az + 90) % 180
            best = (l * b, l, b, az, um * c - vm * s, um * s + vm * c)
    return best[1:]


class Osm:
    def __init__(self, folder):
        self.n, self.w, self.r = load(folder)

    def points(self, ref):
        if ref[0] == "n":
            return [xy(*self.n[ref[1:]][:2])]
        if ref[0] == "w":
            return [xy(*self.n[i][:2]) for i in self.w[ref[1:]][0] if i in self.n]
        return [p for ty, i, ro in self.r[ref[1:]][0] if ty == "way" and i in self.w for p in self.points("w" + i)]


OUTLINES = ["r17353158", "r17353159", "r17353160", "r17353161", "r17353162", "r17353163", "r17353164", "r17353165",
            "r17353166", "r17353167", "r17243177", "w115784218", "w115784205", "w325559835", "w1263302544",
            "w115784209", "w115784211", "w115784225", "w115784202", "w90442809", "w1263302545", "w115784207",
            "w1066243557", "w476617317", "w118155669", "w90442808", "w115784217", "w115784221", "w26083110",
            "w1264833277", "r16787597", "w1257770859", "w1228860947", "w89828345", "w1531658573", "w89828305",
            "w89828325", "w115780908", "w115780911", "w1079542368", "w1237894069", "w90370244", "w89828347"]


def main():
    o = Osm(sys.argv[1])
    out = sys.argv[2]
    with open(os.path.join(out, "plan_umrisse.csv"), "w", newline="") as f:
        c = csv.writer(f, lineterminator="\n")
        c.writerow(["osm_id", "name", "teil", "punkt", "lat", "lon", "x_m", "y_m", "quelle", "konfidenz"])
        for ref in OUTLINES:
            parts = [ref] if ref[0] == "w" else ["w" + i for ty, i, ro in o.r[ref[1:]][0] if ty == "way" and i in o.w]
            name = (o.w if ref[0] == "w" else o.r)[ref[1:]][1]
            name = name.get("name:en") or name.get("name") or ""
            if ref == "r16787597":
                name = "Luxor Temple (building outline in parts)"
            for k, part in enumerate(parts, 1):
                for j, (x, y) in enumerate(o.points(part), 1):
                    la, lo = latlon(x, y)
                    x, y = gelaende(la, lo)
                    c.writerow([ref, name, k, j, "%.6f" % la, "%.6f" % lo, "%.1f" % x, "%.1f" % y, "Q01", "C"])
    late = re.compile(r"Ram\w+ (IV|V|VI|VII|IX|X|XI)\b|KV-?19\b")  # KV19: prince Mentuherkhepeshef, OSM node name
    seen = {}
    for kind, d in (("w", o.w), ("n", o.n)):
        for i, e in d.items():
            t = e[-1]
            name = t.get("name:en") or t.get("name") or ""
            m = re.search(r"\b(KV|WV|TT|T)[- ]?(\d+[A-Z]?)\b", name)
            if not m or not (t.get("historic") or t.get("building")):
                continue
            key = ("TT" if m[1] in ("TT", "T") else m[1]) + m[2]
            pts = o.points(kind + i)
            size = rect(pts) if len(pts) > 3 else None
            x, y = (size[3], size[4]) if size else pts[0]
            if key in seen:
                if seen[key][1] == "" or late.search(name):
                    seen[key][1] = seen[key][1] or name
                if len(name) > len(seen[key][1]):
                    seen[key][1] = name
                continue
            seen[key] = [key, name, x, y, size, kind + i]
    with open(os.path.join(out, "graeber.csv"), "w", newline="") as f:
        c = csv.writer(f, lineterminator="\n")
        c.writerow(["grab", "name_osm", "lat", "lon", "x_m", "y_m", "umriss_laenge_m", "umriss_breite_m", "umriss_azimut_grad",
                    "um_1155_vorhanden", "osm_id", "quelle", "konfidenz"])
        for key in sorted(seen, key=lambda k: (re.match(r"[A-Z]+", k)[0], int(re.search(r"\d+", k)[0]))):
            _, name, x, y, size, ref = seen[key]
            la, lo = latlon(x, y)
            x, y = gelaende(la, lo)
            state = "nein (nach Ramses III.)" if late.search(name) else ("ja" if key[0] in "KW" and re.search(r"[a-z]{3}", name) else "zu prüfen")
            c.writerow([key, name, "%.6f" % la, "%.6f" % lo, "%.0f" % x, "%.0f" % y] +
                       (["%.1f" % size[0], "%.1f" % size[1], "%.0f" % size[2]] if size else ["", "", ""]) + [state, ref, "Q01", "C"])
    lines = [("Sphinxallee Luxor–Karnak, Mittellinie", "w90384477", "heutige Allee aus der 30. Dynastie; der Weg des Neuen Reichs lag wohl rund 100 m weiter östlich (Q34)"),
             ("Nil, heutige Mittellinie", "w1435709751", "heute; um 1155 v. Chr. anderer Verlauf"),
             ("Umfassungsmauer Karnak heute, Ost und Nord", "w115784217", "Nektanebos I.; um 1155 nicht vorhanden"),
             ("Umfassungsmauer Karnak heute, Südwest", "w115784221", "Nektanebos I.; um 1155 nicht vorhanden"),
             ("Umfassung Mut-Bezirk heute", "w118155669", "Spätzeit; um 1155 kleiner")]
    with open(os.path.join(out, "strassen_wasser.csv"), "w", newline="") as f:
        c = csv.writer(f, lineterminator="\n")
        c.writerow(["zug", "punkt", "lat", "lon", "x_m", "y_m", "quelle", "konfidenz", "bemerkung"])
        for name, ref, note in lines:
            for j, (x, y) in enumerate(o.points(ref), 1):
                la, lo = latlon(x, y)
                x, y = gelaende(la, lo)
                c.writerow([name, j, "%.6f" % la, "%.6f" % lo, "%.0f" % x, "%.0f" % y, "Q01", "C", note])


if __name__ == "__main__":
    main()
