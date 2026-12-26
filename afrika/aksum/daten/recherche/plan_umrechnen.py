#!/usr/bin/env python3
"""Fits two published plans of Aksum to local metres (origin of daten/standort.json, x = east, y = north).

DAE city map 1907 (Q06, plate 27 by Th. von Luepke; rights not verified, only measurements used): pixels of image 0046 of
https://archive.org/details/alteredenkmalern00kren_0 (5354 x 3772 px).
Stelae Park plan (Q04, fig. 20): pixels of PDF page 45 rendered so that the page is 1373 x 2000 px.
Usage: python3 plan_umrechnen.py            prints scale, rotation, residuals and the converted points"""
import numpy as np

LAT0, LON0 = 14.1208, 38.7278
KX, KY = 111320 * np.cos(np.radians(LAT0)), 110574


def fit(src, dst):
    s, d = np.array(src, float) * [1, -1], np.array(dst, float)
    A = np.array([r for x, y in s for r in ([x, -y, 1, 0], [y, x, 0, 1])])
    p = np.linalg.lstsq(A, d.ravel(), rcond=None)[0]

    def f(q):
        x, y = q[0], -q[1]
        return np.array([p[0] * x - p[1] * y + p[2], p[1] * x + p[0] * y + p[3]])
    res = [round(float(np.linalg.norm(f(a) - b)), 1) for a, b in zip(src, d)]
    print("m/px %.4f  rotation %.2f deg  residuals m %s" % (np.hypot(p[0], p[1]), np.degrees(np.arctan2(p[1], p[0])), res))
    return f


# cathedral, stela 3, church Enda Jesus, Mai Shum (shape of 1906), stela 2, foot of stela 1
DAE = ([(2877, 2090), (2928, 1622), (3015, 1440), (3312, 1305), (2897, 1653), (2857, 1668)],
       [(-924, 962), (-903, 1238), (-856, 1379), (-691, 1445), (-926, 1225), (-957, 1217)])
# foot of stela 1, stela 3, stela 2, Nefas Mawcha capstone
PARK = ([(596, 1040), (598, 661), (590, 822), (833, 960)],
        [(-957, 1217), (-903, 1238), (-926, 1225), (-931, 1191)])
# The left half of the double page is shifted by the book fold. Correction from the open plots of
# Ta'akha Maryam, Enda Mika'el and Enda Sem'on on the satellite image; about +-30 m.
LEFT = np.array([-70, -25])
POINTS_LEFT = {"Enda Mika'el": (2157, 2260), "Ta'akha Maryam": (1924, 2860), "Enda Sem'on": (1770, 2415),
               "A": (1951, 2692), "B": (1860, 2375), "C": (1977, 2365), "D": (1528, 1892),
               "Statue base": (1897, 2532), "Ruin mound": (1927, 2580), "E": (1437, 1482), "F": (1318, 1420)}
POINTS_RIGHT = {"Royal throne": (2713, 2015), "Judges' thrones": (2693, 1997), "Stela 4": (3047, 1508),
                "Stela 5": (3190, 1400), "Stela 6": (3124, 1334), "Rock stairs": (3320, 1725),
                "Ezana Stone": (3705, 3068), "SE stelae": (4042, 2998)}
POINTS_PARK = {"False Door": (400, 1486), "Mausoleum": (624, 1120), "Brick Arches": (640, 477), "Terrace W": (690, 1120),
               "Terrace corner": (690, 518), "Terrace N": (580, 520), "Terrace E": (553, 205)}


def show(name, v):
    print("%-16s x %6.0f  y %6.0f  lat %.5f  lon %.5f" % (name, v[0], v[1], LAT0 + v[1] / KY, LON0 + v[0] / KX))


if __name__ == "__main__":
    f = fit(*DAE)
    for k, v in POINTS_LEFT.items():
        show(k, f(v) + LEFT)
    for k, v in POINTS_RIGHT.items():
        show(k, f(v))
    g = fit(*PARK)
    for k, v in POINTS_PARK.items():
        show(k, g(v))
