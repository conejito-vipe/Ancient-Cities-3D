"""Gemeinsame Lagekorrekturen für Babylon (Stufe A, C und Gelände).

Euphrat und Brücke liegen 60 m westlich der Datensatz-Position (-563.1), damit die Südburg
(280 m Nord-Süd x 190 m Ost-West laut Datensatz) innerhalb der Stadtmauer zwischen Fluss und Ischtar-Tor Platz hat.
Historisch lag die Südburg südwestlich des Ischtar-Tors direkt am Euphrat (Koldewey 1914, Kap. VI).
Entscheidung des Nutzers vom 17.12.2026. Alle Werte sind Annahmen ohne Vermessung.
"""
RIVER_DATENSATZ_X = -563.1
RIVER_SHIFT = -60.0
RIVER_X = RIVER_DATENSATZ_X + RIVER_SHIFT      # -623.1
BRIDGE_X = RIVER_X
# Südburg: Nordseite 3,5 m vor der Innenseite der Hauptmauer (y = 608.5), Ostseite westlich des Ischtar-Tors
SUEDBURG_XY = (-435.0, 465.0)   # Ausdehnung x -530..-340, y 325..605

# Innenstadt nach Pedersén, Babylon: The Great City (2021), S. 41: ganze Stadt 1.700 x 2.700 m (Nord-Süd x Ost-West),
# Ost-Babylon 1.700 x 1.500 m; der Euphrat teilt die Stadt (S. 19). Nordseite durch das Ischtar-Tor (y = 615,
# Koldewey 1914, Kap. VI). Ostteil 1.500 m ab Flussmitte, Westteil 1.200 m (ANNAHME: Teilung an der Flussmitte).
WALL_NS = 1700.0
WALL_EW = 2700.0
WALL_OST = 1500.0
WALL_NORD_Y = 615.0
CITY_WALL_CENTER = (RIVER_X + WALL_OST - WALL_EW / 2, WALL_NORD_Y - WALL_NS / 2)   # (-473.1, -235.0)

# Geländeraster (synthetisch, 10 m): x -2100 bis 1100, y -1300 bis 1000 (Norden oben)
STEP = 10.0
X0 = -2100.0
Y1 = 1000.0
NX = 321
NY = 231
