# Athen: Eingabedaten

| Datei | Inhalt | Quelle | Status |
|---|---|---|---|
| `athen_alles_komplett_v5.json` | Datensatz v5: Bauwerke (Lage, Maße, Höhe, Azimut), Straßen, PBR-Materialien, Licht- und Kamera-Voreinstellungen | Projektdatensatz "Antikes Athen v5" (Nutzer, 05.12.2026) | Aufbereitungsdaten, keine Befunde. Maße und Datierungen offen (siehe Recherche-Auftrag) |

## Gelände: Copernicus DEM (GLO-30)

| Datei | Inhalt | Quelle | Status |
|---|---|---|---|
| `athen_dem_10m.asc` | Geländehöhe in m ü. NN, 10-m-Raster wie Datensatz (x −1000…1200, y −900…1000 m, 221 × 191) | Copernicus DEM GLO-30, Kachel N37 E023 (`https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N37_00_E023_00_DEM/Copernicus_DSM_COG_10_N37_00_E023_00_DEM.tif`), erzeugt mit `skripte/make_dem_athen.py` | Stufe B nutzt es. Quelldatei nicht im Repo. Die Recherche vom 05.12.2026 führte das DEM noch als „nicht gefunden“; die Kachel ist seit 17.12.2026 geprüft |

- Prüfsumme der Kachel (SHA256, Stand Download 17.12.2026): `c8b33e52681e6d15c4217472e9db7c54fab88f9ccf3b7d9ad177b611891e1d74`
- Lizenz: Copernicus DEM, frei nutzbar mit Namensnennung ("© DLR e.V. 2020–2025 and © Airbus Defence and Space GmbH 2020–2025, provided under COPERNICUS by the European Union and ESA; all rights reserved").
- Auflösung: 1 Bogensekunde (ca. 30 m), auf 10 m bilinear umgerechnet, mit 3×3-Medianfilter.
- Grenzen: Es ist ein **Oberflächenmodell** (DSM). Moderne Bebauung ist enthalten, am stärksten in der Unterstadt. Der Median-Filter mindert das, entfernt es aber nicht vollständig. Bauplätze der Bauwerke übernehmen die Höhe aus dem Datensatz (Parthenon: DEM 155,1 m gegenüber Datensatz 155 m).
- Stufe A nutzt weiter ihre eigene Näherung (`height` in `build_stufe_a.py`), unverändert.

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

Parthenon-Dach: Marmorziegel (Pentelischer Marmor), 8.957 Ziegel, 130 Antefixe. Quelle: Acropolis Museum, Seite „Parthenon antefix“ (theacropolismuseum.gr/en/parthenon-antefix), abgerufen 17.12.2026. Der Datensatz nennt Terrakotta als Alternative.

## Lizenzen

- Projektdatensatz: vom Nutzer bereitgestellt.
- Texturen: ambientCG, CC0 1.0 (siehe oben).
- DEM: Copernicus DEM, frei mit Namensnennung (siehe oben).

## Recherche-Punkte: Stand 17.12.2026

| Punkt | Entscheidung | Quelle / Konfidenz |
|---|---|---|
| Bouleuterion (spätes 5. Jh. v. Chr.) | Modelliert als `ATH_RW_Bouleuterion`: 22,5 × 17,5 m, Traufe 7 m, First 9,5 m, Westseite der Agora | Maße: Wikipedia „Bouleuterion“ (Konfidenz mittel). Lage: ToposText 37.975183 N, 23.721800 E (topostext.org/place/380237BBol). Höhe: Annahme |
| Tholos (c. 470 v. Chr.) | Modelliert als `ATH_RW_Tholos`: Radius 9 m, massiver Drum, Kegeldach aus Ziegeln. Keine Innensäulen (von Hadrian entfernt, 117–138 n. Chr.) | Durchmesser > 18 m, sechs Innensäulen, Entfernung unter Hadrian: greeceathensaegeaninfo.com (Konfidenz niedrig bis mittel). Lage: ToposText 37.974874 N, 23.721934 E (topostext.org/place/380237BTho). Höhe: Annahme |
| Hephaisteion-Dach | Marmorziegel | Dinsmoor 1976, S. 223 und 242 (Pentelischer und Parischer Marmor; Konfidenz hoch) |
| Parthenon-Dach | Marmorziegel, 8.957 Stück, 130 Antefixe | Acropolis Museum, Seite „Parthenon antefix“ (Konfidenz hoch) |
| Olympieion-Dach | Terrakotta (Datensatz). Nicht belegt | keine Quelle gefunden |
| Eridanos | Nicht modelliert. Der Bach lief in der Antike überwiegend überdeckt (Ziegeltunnel seit der Klassik, Monastiraki) | Wikipedia „Eridanos (Athens)“ (Konfidenz mittel) |
| Ilissos, Klepsydra-Quelle, Wasserleitungen | Nicht modelliert: keine belegte Lage | Recherche-Paket: NICHT GEFUNDEN |
| Macchia und Baumarten | Prozedural (Oliven, Zypressen, Macchia). Keine CC0-Modelle eingebunden. Feige und Pinie nicht gebaut | Typen: Recherche-Paket. Polyhaven-Katalog als Alternative, nicht übernommen |
| Pläne und Bilder (Arachne u. a.) | Nicht verwendet: Lizenz nicht bestätigt | `03_plaene_bilder/plaene_lizenzen.csv` |
| Sonnenstand | Äquinoktium-Werte der Recherche (Q005) statt der Datensatz-Voreinstellungen | Recherche 2026-12-05 |
| DEM-Unterstadt | 7×7-Median (ca. 70 m) unter 118 m, Akropolis-Fels unverändert | `make_dem_athen.py` |
| Stoa des Attalos | Lage nach ToposText 37.975003 N, 23.724200 E (topostext.org/place/380237BSAt), Längsachse Nord-Süd, Front nach Westen. Vorher relativ zur Agora-Mitte des Datensatzes, rund 115 m zu weit westlich | Kontrolle: Hephaisteion nach ToposText (37.9756 N, 23.7214 E) liegt 9 m neben dem Datensatz |
| Grundhöhen Unterstadt | Aus dem DEM (20-%-Quantil auf Grundfläche + 30 m Rand): Agora 59,1, Theater 90,8, Olympieion 77,8, Hephaisteion 62,5, Hadriansbibliothek 65,8, Stoa 63,2 m. Datensatz: 78, 115, 82, 88, 82 m. Akropolis bleibt beim Datensatz (passt zum DEM) | `ELEV_DEM` in `build_stufe_b.py` |
| Straßen | Auf das Gelände gelegt (alle 8 m, beide Ränder einzeln). Die z-Werte der Wegpunkte im Datensatz werden nicht mehr genutzt | `road()` in `build_stufe_b.py` |
