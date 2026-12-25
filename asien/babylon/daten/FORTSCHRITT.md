# Babylon – Fortschritt (Stand 25.12.2026)

Etwa 99 % des geplanten Umfangs (Innenbebauung außer den Hauptbauten nicht modelliert).

## Fertig
- Stufe A (Massing), Stufe B (Details, Texturen, Ischtar-Tor), Stufe C (Prozessionsstraße, Fotoreliefs, Stadtmauer nach Koldewey, Wandvorlagen, Ziegelverband in den Renderings).
- Viewer per Opt-in unter `docs/babylon/viewer/`, mit Rücklink „← Übersicht“; Telefon-Format im Headless-Test ohne Fehler.
- Quellen und Annahmen: `daten/QUELLEN_UND_ANNAHMEN.md`; Bildlizenzen: `daten/relieffotos/LIZENZ.md`.

- Südburg innerhalb der Stadtmauer südwestlich des Tors, Euphrat 60 m nach Westen (Entscheidung des Nutzers), Wasserfläche Nord-Süd korrigiert.
- Stufen A, B und C nutzen dieselben Lagen (`skripte/lage.py`).
- Löwenstraße nördlich des Tors nach Koldewey (Kap. V) mit Kalkstein- und Brekziepflaster; Etemenanki mit Stufenmaßen nach Pedersén (2024); Stadtmauer 1.700 × 2.700 m nach Pedersén (2021), Gelände vergrößert.

- Stufe D (Detailgrad): Lagen nach OpenStreetMap, ganze Innenstadt mit rund 2.000 Hofhäusern, Südburg-Höfe, Etemenanki-Bezirk, Esagila, Brücke, Palmen; neuer Viewer (`viewer/config.json`). Prüfung ohne Befund.

- Stufe D abgeschlossen: Figuren in neubabylonischer Tracht (`tools/figures/babylon.py`, rund 990 Stehende und 90 Gehende, Orte in `viewer/szene.json`), Detailstufen im Viewer (`viewer/extra.js`): 0,13–0,51 Mio. Dreiecke im Blick statt 2,8 Mio.

## Offen
- Test auf einem echten Telefon (nur durch den Nutzer möglich).
