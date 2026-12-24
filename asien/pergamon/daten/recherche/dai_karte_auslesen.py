"""Rechnet die Vektordaten "Pergamon Digital Map 2 (2025)" in die Projektkoordinaten um.

Daten (CC BY 4.0, Quelle Q01): https://doi.org/10.34780/fkop9jry (ZIP, 73 MB), nicht im Repo.
Aufruf: python3 dai_karte_auslesen.py <Ordner Part_2_GIS_Data> <Zielordner> [pergamon_dem_cop30.asc]
Schreibt linien.geojson, flaechen.geojson und hoehenlinien.geojson mit x = Ost, y = Nord in Metern.
Die Höhenlinien haben im Original keine Höhe. Mit dem DEM bekommen die 10-m-Linien hier eine:
Median des DEM entlang der Linie + 1,9 m, gerundet auf 10 m. Die 1-, 2- und 5-m-Linien bleiben ohne Wert.
Braucht: geopandas, pyogrio, shapely, numpy.
"""
import json, math, sys
import geopandas as gpd, numpy as np, shapely

LAT, LON = 39.1325, 27.1842
KX, KY = 111320 * math.cos(math.radians(LAT)), 110574
src, dst = sys.argv[1], sys.argv[2]
dem = np.loadtxt(sys.argv[3], skiprows=6) if len(sys.argv) > 3 else None


def height(xy):
    """Bilinear im 15-m-Raster, Ausdehnung +-1500 m; ausserhalb verworfen."""
    xy = xy[(abs(xy) < 1490).all(1)]
    if dem is None or len(xy) < 60:
        return None
    r, c = (1500 - xy[:, 1]) / 15, (xy[:, 0] + 1500) / 15
    i, j = r.astype(int), c.astype(int)
    a, b = r - i, c - j
    z = dem[i, j] * (1 - a) * (1 - b) + dem[i + 1, j] * a * (1 - b) + dem[i, j + 1] * (1 - a) * b + dem[i + 1, j + 1] * a * b
    return float(np.median(z))


for part, out in (("04_lines", "linien"), ("05_polygons", "flaechen"), ("07_contour_lines", "hoehenlinien")):
    name = "pergamon_digital_map_2_2025_" + part
    g = gpd.read_file(f"{src}/{name}.gpkg", layer=name, on_invalid="ignore").to_crs(4326)
    feats = []
    for layer, geom in zip(g["layer"], g.geometry):
        if geom is None:
            continue
        geom = shapely.transform(shapely.force_2d(geom), lambda c: np.c_[(c[:, 0] - LON) * KX, (c[:, 1] - LAT) * KY].round(2))
        props = {"layer": layer}
        if layer.endswith("10m"):
            z = height(shapely.get_coordinates(geom))
            if z is not None:
                props["z_m"] = round((z + 1.9) / 10) * 10
        feats.append({"type": "Feature", "properties": props, "geometry": shapely.geometry.mapping(geom)})
    json.dump({"type": "FeatureCollection", "features": feats}, open(f"{dst}/{out}.geojson", "w"))
    print(out, len(feats), sum("z_m" in f["properties"] for f in feats), "mit Höhe")
