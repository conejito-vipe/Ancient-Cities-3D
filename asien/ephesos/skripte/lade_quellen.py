"""Ephesos: real footprints from OpenStreetMap and real terrain from Copernicus DEM GLO-30.

Run: python3 -I lade_quellen.py <Copernicus_DSM_COG_10_N37_00_E027_00_DEM.tif> [file.osm]     (without the second argument the OSM API is asked)
Out: daten/osm/ephesos_osm.geojson   (c) OpenStreetMap contributors, ODbL 1.0
     daten/ephesos_dem_cop30_10m.asc  10 m grid, local metres, row 0 = north
     daten/ephesos_umland_200m.asc    200 m grid, +-15 km, for the horizon
Tile: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N37_00_E027_00_DEM/Copernicus_DSM_COG_10_N37_00_E027_00_DEM.tif
Copernicus DEM: (c) DLR e.V. 2010-2014, (c) Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the EU and ESA.
Origin as in the data set v5: 37.93905 N, 27.34085 E (library of Celsus)."""
import json, math, os, sys, urllib.request
import xml.etree.ElementTree as ET
import numpy as np
import rasterio
from scipy.ndimage import gaussian_filter, map_coordinates
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten"); LAT0, LON0 = 37.93905, 27.34085; KX, KY = math.cos(math.radians(LAT0)) * 111320, 110990
with rasterio.open(sys.argv[1]) as src: arr, inv = src.read(1).astype(float), ~src.transform
def grid(x0, x1, y0, y1, st, sig, f):
    xs, ys = np.arange(x0, x1 + 1, st), np.arange(y1, y0 - 1, -st); X, Y = np.meshgrid(xs, ys); c, r = inv * (LON0 + X / KX, LAT0 + Y / KY)
    Z = map_coordinates(gaussian_filter(arr, sig), [r - .5, c - .5], order=1, mode="nearest"); p = os.path.join(DATA, f)
    with open(p, "w") as h: h.write(f"ncols {len(xs)}\nnrows {len(ys)}\nxllcorner {x0}\nyllcorner {y0}\ncellsize {st}\nNODATA_value -9999\n"); np.savetxt(h, Z, fmt="%.1f")
    print(f, Z.shape, Z.min().round(1), Z.max().round(1))
grid(-1250, 2250, -1300, 1400, 10, .7, "ephesos_dem_cop30_10m.asc"); grid(-15000, 15000, -15000, 15000, 200, 2.0, "ephesos_umland_200m.asc")
URL = "https://api.openstreetmap.org/api/0.6/map?bbox=27.328,37.930,27.356,37.950"
root = ET.parse(sys.argv[2]).getroot() if len(sys.argv) > 2 else ET.fromstring(urllib.request.urlopen(URL, timeout=90).read())
KEEP = ("building", "barrier", "highway", "historic", "ruins", "natural", "name", "name:en", "material"); tags = lambda e: {t.get("k"): t.get("v") for t in e.findall("tag") if t.get("k") in KEEP}
N = {n.get("id"): (float(n.get("lon")), float(n.get("lat"))) for n in root.iter("node")}; WY = {w.get("id"): [N[x.get("ref")] for x in w.findall("nd") if x.get("ref") in N] for w in root.iter("way")}; F = []
for w in root.iter("way"):
    t, p = tags(w), WY[w.get("id")]
    if len(p) < 2 or not (t.get("historic") or t.get("ruins") or t.get("barrier") in ("wall", "retaining_wall") or t.get("building") in ("ruins", "triumphal_arch") or t.get("name") in ("Curetes Street", "Marble Street", "Arkadiane")): continue
    cl = p[0] == p[-1] and len(p) > 3; F.append({"type": "Feature", "properties": {"osm": "way/" + w.get("id"), **t}, "geometry": {"type": "Polygon", "coordinates": [p]} if cl else {"type": "LineString", "coordinates": p}})
for r in root.iter("relation"):
    t = tags(r); m = [(x.get("role"), WY.get(x.get("ref"))) for x in r.findall("member")]
    if t.get("historic") and t.get("building") and all(p for _, p in m): F.append({"type": "Feature", "properties": {"osm": "relation/" + r.get("id"), **t}, "geometry": {"type": "Polygon", "coordinates": [p for q in ("outer", "inner") for k, p in m if k == q]}})
os.makedirs(os.path.join(DATA, "osm"), exist_ok=True)
json.dump({"type": "FeatureCollection", "attribution": "(c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright", "retrieved": "2026-12-24", "features": F}, open(os.path.join(DATA, "osm", "ephesos_osm.geojson"), "w"), ensure_ascii=False, separators=(",", ":")); print(len(F), "features")
