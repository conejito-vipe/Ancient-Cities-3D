# Athen: Eingabedaten

| Datei | Inhalt | Quelle | Status |
|---|---|---|---|
| `athen_alles_komplett_v5.json` | Datensatz v5: Bauwerke (Lage, Maße, Höhe, Azimut), Straßen, PBR-Materialien, Licht- und Kamera-Voreinstellungen | Projektdatensatz "Antikes Athen v5" (Nutzer, 05.12.2026) | Aufbereitungsdaten, keine Befunde. Maße und Datierungen offen (siehe Recherche-Auftrag) |

## Gelände: Näherung, kein DEM

Die im Datensatz genannten 10-m-Höhendaten (`athen_antike_3d_komplett_10m.asc`) liegen nicht vor. Stufe A nutzt deshalb eine **Näherung** aus den Höhenpunkten des Datensatzes (Akropolis 156 m, Areopag 115 m, Pnyx 147 m, Agora-Niveau 78 m) mit einem Plateau-Modell. Das ist keine Vermessung.

Offen: freies, lizenzierbares DEM (z. B. Copernicus) beschaffen und in `skripte/build_stufe_a.py` (Funktion `height`) ersetzen.

## Texturen (Stufe B)

Quelle: ambientCG (CC0 1.0), 1K-JPG, auf 512 px reduziert, in `texturen/`.

| Datei-Set | ambientCG-ID | Verwendung |
|---|---|---|
| `marble_*` | Marble021 | Marmor (Parthenon, Propyläen, Erechtheion, Olympieion, Hadriansbibliothek, Theater) |
| `rock_light_*` | Rock020 | Kalkstein (Agora-Randbauten, Skene, Akropolis-Fels) |
| `rock_dark_*` | Rock058 | Eleusinischer Kalkstein (Propyläen-Sockel) |
| `ground_*` | Ground110 | Gelände außerhalb des Felses |
| `tiles_*` | RoofingTiles013A | nicht verwendet; Dächer nutzen die Terrakottafarbe aus dem Datensatz |
| `gravel_*` | Gravel023 | Panathenäische Straße, Agora-Platz |
| `plaster_*` | Plaster004 | Putz (Rückwand der Stoa) |

Keine Textur ist eine Befundfotografie; sie stehen für den Materialcharakter.

## Farben aus dem Datensatz

Polychromie (Ägyptisch Blau, Zinnober, Dachterrakotta) übernimmt die Hex-Werte aus dem Datensatz. Holz-, Olivenlaub-, Zypressen- und Macchia-Farben sind eigene Annahmen.

## Lizenzen

- Projektdatensatz: vom Nutzer bereitgestellt.
- Texturen: noch nicht eingebunden (Stufe A nutzt nur die Materialfarben und Rauheitswerte aus dem Datensatz).
