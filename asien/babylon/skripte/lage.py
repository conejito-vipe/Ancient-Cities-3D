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
