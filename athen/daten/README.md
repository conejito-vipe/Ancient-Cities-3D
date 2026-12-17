# Athen: Eingabedaten

| Datei | Inhalt | Quelle | Status |
|---|---|---|---|
| `athen_alles_komplett_v5.json` | Datensatz v5: Bauwerke (Lage, Maße, Höhe, Azimut), Straßen, PBR-Materialien, Licht- und Kamera-Voreinstellungen | Projektdatensatz "Antikes Athen v5" (Nutzer, 05.12.2026) | Aufbereitungsdaten, keine Befunde. Maße und Datierungen offen (siehe Recherche-Auftrag) |

## Gelände: Näherung, kein DEM

Die im Datensatz genannten 10-m-Höhendaten (`athen_antike_3d_komplett_10m.asc`) liegen nicht vor. Stufe A nutzt deshalb eine **Näherung** aus den Höhenpunkten des Datensatzes (Akropolis 156 m, Areopag 115 m, Pnyx 147 m, Agora-Niveau 78 m) mit einem Plateau-Modell. Das ist keine Vermessung.

Offen: freies, lizenzierbares DEM (z. B. Copernicus) beschaffen und in `skripte/build_stufe_a.py` (Funktion `height`) ersetzen.

## Lizenzen

- Projektdatensatz: vom Nutzer bereitgestellt.
- Texturen: noch nicht eingebunden (Stufe A nutzt nur die Materialfarben und Rauheitswerte aus dem Datensatz).
