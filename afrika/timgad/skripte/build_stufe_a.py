#!/usr/bin/env python3
"""Timgad about AD 215, stage A: writes modell/timgad_stufe_a.glb, viewer/model.b64.txt and the statue list in viewer/extra.js.
Needs numpy, scipy, shapely, mapbox_earcut. Run: python3 build_stufe_a.py"""
import base64, gzip, json, math, os, random, sys, time
import numpy as np
import shapely
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
import gelaende as G, bauten as B, haeuser as H
from gelaende import P, CF, cf, AZ, ground, g1, gz
from kit import Kit, Frame, polys
from teile import BLAU
t0 = time.time(); log = lambda *a: print(f"{time.time() - t0:5.0f}s", *a, flush=True)
HERE = os.path.dirname(os.path.abspath(__file__)); K = Kit(); B.ebenen()
import pflanzen; pflanzen.formen(K)
for f in (B.forum, B.theater, B.tempel_theater, B.tore, B.kapitol, B.maerkte, B.thermen, B.brunnen, B.unsicher, H.stadt, H.portiken, B.spaeter): f(K); log(f.__name__)
QL = B.quellheiligtum(K)
# ---------- streets
import strassen; S, info = strassen.bauen(K, H.BLOCKS); log("streets")
pflanzen.setzen(K, S, H.BLOCKS, QL); log("plants")
import boden; boden.bauen(K, S, H.BLOCKS); log("terrain")
OUT = os.path.join(HERE, "..", "modell", "timgad_stufe_a.glb"); os.makedirs(os.path.dirname(OUT), exist_ok=True)
import pruefung; pruefung.pruefe(K, H.BLOCKS, S)
K.export(OUT); z = gzip.compress(K.packed, 9, mtime=0); open(os.path.join(HERE, "..", "viewer", "model.b64.txt"), "wb").write(base64.b64encode(z)); log(f"viewer payload {len(z) * 4 / 3 / 1e6:.1f} MB")
import re
p = os.path.join(HERE, "..", "viewer", "extra.js"); s = open(p, encoding="utf-8").read(); open(p, "w", encoding="utf-8").write(re.sub(r"/\*FIG\*/.*?/\*FIG\*/", lambda m: "/*FIG*/" + json.dumps(B.INST, separators=(",", ":")) + "/*FIG*/", s, flags=re.S))
