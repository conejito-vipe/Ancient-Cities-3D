# Pompeii: supplementary data / Pompeji: Ergänzung

**English summary.** Output of a second, scheduled research run on 23 December 2026. The main package in the parent folder has priority; nothing there was changed. This folder only adds data that the main package does not contain. Source IDs start with E and are listed in `quellen.csv` here.

Diese Dateien stammen aus einem zweiten Recherchelauf, der ohne Absprache parallel lief. **Das Hauptpaket im übergeordneten Ordner gilt.** Hier steht nur, was dort fehlt oder abweicht. Die Quellenkürzel beginnen mit E, damit sie nicht mit Q01 bis Q43 verwechselt werden.

## Dateien

| Datei | Inhalt | Zusatz gegenüber dem Hauptpaket |
|---|---|---|
| `stadtplan_osm.geojson` | 596 antike Umrisse aus OpenStreetMap | frei nutzbare Geometrie für Stufe A |
| `insulae.csv` | 157 Insulae mit Maß, Azimut, Fläche und Bodenhöhe | im Hauptpaket nur eine Auswahl |
| `strassen_streuung_hoehen.csv` | 82 Straßen: Median und Streuung der Fahrbahn, tiefster und höchster Punkt | Streuung und Höhen neu |
| `raeume_26_bauten.csv` | 617 Raummaße aus 26 Bauten, ohne Funktion | 16 weitere Bauten |
| `brunnen_wassertuerme_masse.csv` | 42 Brunnen und 14 Türme mit Höhe und Straßenniveau | Höhen neu; acht Brunnen ohne Koordinate |
| `bauwerke_zusatz.csv` | 15 Bauten, die im Hauptpaket fehlen | neu |
| `quellen.csv` | Quellen E01 bis E40 | |
| `wikipedia_nachtrag.md` | Angaben aus zehn Wikipedia-Artikeln, bewertet für 60 n. Chr. | neu |

`stadtplan_osm.geojson` steht unter ODbL 1.0, © OpenStreetMap contributors (https://www.openstreetmap.org/copyright). Teils zeigen die Umrisse nur den sichtbaren Bestand.

## Neue Angaben

**Großes Theater** (E08 nach Sear, B)

| Teil | Maß |
|---|---|
| Cavea, Breite | 60 m |
| Orchestra | 20,9 m; mit Bisellium-Stufen innen 11,8 m |
| Bühne | 33,36 × 6,4 bis 7,15 m, 1,25 m hoch |
| Säulenfront der Bühne | rund 8,5 m hoch, zwei Geschosse |
| Mitteltür / Seitentüren | 2,25 m / 2,05 m breit |
| Sitzstufe | 0,38 × 0,72 m |
| Ränge | ima cavea 18 Reihen in 5 Keilen, summa cavea 5 Reihen in 7 Keilen |
| Plätze | 3.100 bis 3.850 |

Das füllt die Lücke „Höhe des Theaters“ zum Teil. Bei der Bühnenhöhe liegt der Wert zwischen den beiden Angaben im Hauptpaket (0,9 und 1,5 m).

**Wasserversorgung** (E06, B)

- Brunnenbecken: im Median 90 × 120 cm und 70 cm hoch. Das Hauptpaket nennt Umrisse von rund 2,0 × 1,7 m; vermutlich schließen sie die Wanddicke und den Sockel ein.
- 42 Brunnen: 35 normale, 3 ohne Becken, 4 Sonderformen.
- Wassertürme: erhaltene Höhe 0,8 bis 6,7 m, Grundfläche 0,75 × 0,75 bis 1,5 × 1,5 m.
- Castellum: Kuppel mit 5,8 m Durchmesser, Wasserspiegel +43,0 m.
- Caligulabogen: gut 7 m hoch.

**Macellum:** Wandhöhe im Bauforschungsmodell 6 m (E09, B).

**Bordsteine:** im Mittel über 30 cm hoch; 80 % der Straßen waren einspurig (E18, B).

**Mörtel:** Branntkalk trocken mit Puzzolan gemischt, belegt an einer Baustelle von 79 (E21, B).

**Straßenbelag:** gepflastert 75.500 m², ungepflastert 18.700 m², Stampfboden 3.500 m², Sarno-Kalkstein 600 m², unbekannt 61.800 m² (E25, B).

## Zusätzliche Widersprüche

| Thema | Angaben | Vorschlag |
|---|---|---|
| Forum 79 | Mau (E07): Kolonnade überwiegend zerstört, Jupitertempel Ruine. Dobbins und Ball (E10, B): Reparaturen weit fortgeschritten, Marmorverkleidung an allen Fassaden. | für das Modell ohne Belang: Entscheidung des Nutzers vom 23.12.2026, Forum unbeschädigt um 60 n. Chr. |
| Zahl der Brunnen | rund 40 (Führer), 42 (E06, E20), 35 Umrisse (GIS) | 42; das GIS zeigt 34 davon, Nr. 2 doppelt |
| Lageversatz PBMP zu OSM | Hauptpaket +0,8 m Ost, +4,4 m Nord (14 Bauten); hier +0,3 m Ost, +4,4 m Nord (74 Bauten) | Unterschied 0,5 m, unerheblich |
| Haus der geometrischen Mosaike | Führer 3.000 m², OSM-Umriss rund 1.860 m² | Führer |

## Messverfahren

- **Bauten, Insulae, Räume:** kleinstes umschließendes Rechteck. Der Füllgrad zeigt, wie rechteckig ein Raum ist.
- **Straßen:** Querschnitte alle 4 m entlang der Mittellinie; Median sowie 10. und 90. Perzentil.
- **Bodenhöhe je Insula:** Median der Höhenpunkte bis 8 m um den Umriss.
- **PBMP-Daten (E02, E04, E05, E25, E26):** ohne Lizenzangabe, daher nur Messwerte, keine Umrisse.

## Nicht abrufbar

- Colour in the Pompeiian cityscape, Kap. 23: https://benjamins.com/catalog/z.217.23fri (Verlagsseite, Zugang nicht geprüft). Vielleicht frei bei der FU Berlin: https://refubium.fu-berlin.de/handle/fub188/47337?show=full. Nutzen: Farben der Straßenfassaden.
- Exploring the Sanctuary of Venus and its Sacred Grove: https://cambridge.org/core/services/aop-cambridge-core/content/view/15D02E9936F852D331B51AD5A0923D08/S0068246200000817a.pdf/exploring_the_sanctuary_of_venus_and_its_sacred_grove_politics_cult_and_identity_in_roman_pompeii.pdf (nicht geprüft). Nutzen: Venusheiligtum.
- Observations on the Forum Colonnades: https://pompeii.iath.virginia.edu/ann-rpts/95/forcol.html (keine Verbindung). Nutzen: Forumskolonnade.
