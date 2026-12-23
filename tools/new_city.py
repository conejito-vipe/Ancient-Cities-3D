#!/usr/bin/env python3
"""Sets up the terrain base and viewer data of a city that has no model yet, and refreshes it on demand.

    python3 tools/new_city.py <slug> [<slug> ...]      # needs: pip install rasterio numpy

Reads   <continent>/<slug>/daten/standort.json   {"lat","lon","extent_m","step_m","source"}
Writes  <continent>/<slug>/daten/<slug>_dem_cop30.asc      ESRI ASCII grid, local metres, row 0 = north
        <continent>/<slug>/modell/<slug>_gelaende.glb      terrain mesh (x = east, y = up, z = -north)
        <continent>/<slug>/viewer/{model.b64.txt,views.json,config.json}
build_site.py turns viewer/config.json into a viewer made from the Ephesos template (coordinates, minimap,
walk mode, place list). Once a city has a building model, its own scripts replace model.b64.txt, views.json
and config.json; this script refuses to overwrite them then.

Terrain: Copernicus DEM GLO-30 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018, provided under
COPERNICUS by the European Union and ESA; all rights reserved. https://registry.opendata.aws/copernicus-dem/
It is a surface model of today: modern buildings, trees, silting and excavation are included."""
import base64, glob, gzip, json, math, os, struct, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{0}/{0}.tif"


def tile(lat, lon):
    return "Copernicus_DSM_COG_10_%s%02d_00_%s%03d_00_DEM" % ("N" if lat >= 0 else "S", abs(lat), "E" if lon >= 0 else "W", abs(lon))


def sample(LAT, LON):
    """Bilinear heights from every GLO-30 tile the area touches."""
    import rasterio
    from rasterio.windows import Window
    Z, used = np.full(LAT.shape, np.nan), []
    for la in range(math.floor(LAT.min()), math.floor(LAT.max()) + 1):
        for lo in range(math.floor(LON.min()), math.floor(LON.max()) + 1):
            m = (np.floor(LAT) == la) & (np.floor(LON) == lo)
            if not m.any():
                continue
            name = tile(la, lo)
            with rasterio.open(URL.format(name)) as src:
                inv = ~src.transform
                c = inv.a * LON[m] + inv.c - .5
                r = inv.e * LAT[m] + inv.f - .5
                r0, c0 = max(0, int(r.min()) - 1), max(0, int(c.min()) - 1)
                w = Window(c0, r0, min(src.width - c0, int(c.max()) + 3 - c0), min(src.height - r0, int(r.max()) + 3 - r0))
                a = src.read(1, window=w).astype(float)
            r, c = np.clip(r - r0, 0, a.shape[0] - 1.001), np.clip(c - c0, 0, a.shape[1] - 1.001)
            i, j = r.astype(int), c.astype(int)
            fr, fc = r - i, c - j
            Z[m] = a[i, j] * (1 - fr) * (1 - fc) + a[i, j + 1] * (1 - fr) * fc + a[i + 1, j] * fr * (1 - fc) + a[i + 1, j + 1] * fr * fc
            used.append(name)
    return Z, used


def glb(path, x, y, Z):
    n, m = Z.shape
    X, Y = np.meshgrid(x, y)
    pos = np.stack([X, Z, -Y], -1).astype("<f4").reshape(-1, 3)
    gy, gx = np.gradient(Z, y, x)
    N = np.stack([-gx, np.ones_like(Z), gy], -1)
    N = (np.round(N / np.linalg.norm(N, axis=-1, keepdims=True) * 100) / 100).astype("<f4").reshape(-1, 3)
    k = np.arange(n * m).reshape(n, m)
    a, b, c, d = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, :-1].ravel(), k[1:, 1:].ravel()
    idx = np.stack([a, c, b, b, c, d], -1).astype("<u4").ravel()
    parts = [pos.tobytes(), N.tobytes(), idx.tobytes()]
    off = [0, len(parts[0]), len(parts[0]) + len(parts[1])]
    js = {"asset": {"version": "2.0", "generator": "tools/new_city.py", "copyright": "Terrain: Copernicus DEM GLO-30, (c) DLR e.V. / Airbus, provided by EU and ESA"},
          "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "Gelaende"}],
          "meshes": [{"name": "Gelaende", "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2, "material": 0}]}],
          "materials": [{"name": "Gelaende", "pbrMetallicRoughness": {"baseColorFactor": [.62, .58, .42, 1], "metallicFactor": 0, "roughnessFactor": 1}}],
          "bufferViews": [{"buffer": 0, "byteOffset": off[i], "byteLength": len(p), "target": (34962, 34962, 34963)[i]} for i, p in enumerate(parts)],
          "accessors": [{"bufferView": 0, "componentType": 5126, "count": len(pos), "type": "VEC3", "min": pos.min(0).tolist(), "max": pos.max(0).tolist()},
                        {"bufferView": 1, "componentType": 5126, "count": len(N), "type": "VEC3"},
                        {"bufferView": 2, "componentType": 5125, "count": len(idx), "type": "SCALAR"}],
          "buffers": [{"byteLength": sum(map(len, parts))}]}
    j = json.dumps(js, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    body = b"".join(parts)
    data = struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(body)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(body), b"BIN\0") + body
    open(path, "wb").write(data)
    return data


def build(slug):
    d = glob.glob(os.path.join(ROOT, "*", slug))
    d = next(x for x in d if os.path.basename(os.path.dirname(x)) != "docs")
    cfg_path = os.path.join(d, "viewer", "config.json")
    if glob.glob(os.path.join(d, "modell", "*_stufe_*.glb")) or (os.path.exists(cfg_path) and not json.load(open(cfg_path, encoding="utf-8")).get("terrain_only")):
        sys.exit(slug + ": has its own model or viewer data; not overwritten")
    s = json.load(open(os.path.join(d, "daten", "standort.json"), encoding="utf-8"))
    E, st = float(s["extent_m"]), float(s["step_m"])
    x = np.arange(-E, E + st / 2, st)
    y = x[::-1]
    X, Y = np.meshgrid(x, y)
    Z, used = sample(s["lat"] + Y / 110574.0, s["lon"] + X / (111320.0 * math.cos(math.radians(s["lat"]))))
    if np.isnan(Z).any():
        sys.exit(slug + ": gaps in the terrain")
    Z = np.round(Z, 1)
    with open(os.path.join(d, "daten", slug + "_dem_cop30.asc"), "w") as f:
        f.write(f"ncols {len(x)}\nnrows {len(y)}\nxllcorner {-E}\nyllcorner {-E}\ncellsize {st}\nNODATA_value -9999\n")
        np.savetxt(f, Z, fmt="%.1f")
    raw = glb(os.path.join(d, "modell", slug + "_gelaende.glb"), x, y, Z)
    v = os.path.join(d, "viewer")
    open(os.path.join(v, "model.b64.txt"), "w").write(base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode())
    h = lambda px, py: float(Z[int(round((E - py) / st)), int(round((px + E) / st))])
    c = h(0, 0)
    def cam(px, py, up, tx=0, ty=0):                        # never inside a slope: stay above ground on the way
        t = h(tx, ty)
        top = max(h(tx + (px - tx) * k / 20, ty + (py - ty) * k / 20) for k in range(21))
        return {"p": [round(px, 1), round(py, 1), round(max(t + up, top + up * .35), 1)], "t": [tx, ty, round(t, 1)]}
    r = E * .55
    views = {"Gesamt": dict(cam(-E * .75, -E * .9, E * .75), de="Gesamtes Gebiet", en="Whole area"),
             "Zentrum": dict(cam(-150, -330, 170), de="Zentrum der Fundstätte", en="Centre of the site"),
             "Norden": dict(cam(0, r, E * .3), de="Blick von Norden", en="From the north"),
             "Osten": dict(cam(r, 0, E * .3), de="Blick von Osten", en="From the east"),
             "Sueden": dict(cam(0, -r, E * .3), de="Blick von Süden", en="From the south"),
             "Westen": dict(cam(-r, 0, E * .3), de="Blick von Westen", en="From the west")}
    json.dump(views, open(os.path.join(v, "views.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    coast = float(Z.min()) <= .5                             # sea or lagoon in the area
    cfg = {"terrain_only": True, "views": "views.json", "start": "Gesamt", "walk": "Zentrum", "terrain": "Gelaende", "terrain_tex": True,
           "water": .3 if coast else -1000,
           "groups": [["Übersicht", "Overview", ["Gesamt", "Zentrum"]], ["Himmelsrichtungen", "Directions", ["Norden", "Osten", "Sueden", "Westen"]]],
           "info": {"de": ["<b>Nur Gelände, noch keine Bauten.</b> Die Bauwerke folgen nach der Quellenrecherche.",
                           f"Gelände: Copernicus-DEM GLO-30 (30 m, heutige Oberfläche mit moderner Bebauung und Bewuchs), {2 * E / 1000:g} × {2 * E / 1000:g} km. Nullpunkt der Koordinaten: {s['lat']:.4f}°, {s['lon']:.4f}°.",
                           "© DLR e.V. 2010–2014 und © Airbus Defence and Space GmbH 2014–2018, bereitgestellt im Rahmen von COPERNICUS durch die Europäische Union und die ESA. <a href=\"../#sources\">Quellenübersicht</a>."],
                    "en": ["<b>Terrain only, no buildings yet.</b> The structures follow after the source research.",
                           f"Terrain: Copernicus DEM GLO-30 (30 m, present-day surface with modern buildings and vegetation), {2 * E / 1000:g} × {2 * E / 1000:g} km. Origin of the coordinates: {s['lat']:.4f}°, {s['lon']:.4f}°.",
                           "© DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA. <a href=\"../#sources\">Source overview</a>."]}}
    json.dump(cfg, open(cfg_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{slug:16s} {len(x)}x{len(y)} {Z.min():.1f}..{Z.max():.1f} m  centre {c:.1f}  payload {os.path.getsize(os.path.join(v, 'model.b64.txt')) // 1024} KB  {' '.join(used)}", flush=True)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        build(a)
