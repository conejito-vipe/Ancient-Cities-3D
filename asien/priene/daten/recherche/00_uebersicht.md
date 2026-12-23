# Priene: Recherche für das 3D-Modell, Übersicht

Stand: 23.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation, Bauaufnahme oder Behörde; B Fachliteratur, Museum oder Ablesung aus dem Grabungsplan; C Wikipedia, OSM, Reiseseite; D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt

**Entschieden (Nutzer, 23.12.2026): um 100 v. Chr.**, späthellenistischer Ausbau.

Der Grund für die Wahl: Zwei gut belegte Zustände schließen sich zeitlich aus.

| | um 145 v. Chr. | um 100 v. Chr. (gewählt) |
|---|---|---|
| Wohnviertel im Westen | bewohnt und intakt | nach Zerstörung um 140/130 v. Chr. weitgehend nicht wieder aufgebaut (Q10, Q23) |
| Agora | alte Nordhalle, Säulenfronten im Süden vermutlich noch im Bau | Heilige Halle, alle Säulenhallen, Marktbogen (Q02) |
| Athenaheiligtum | Tempel im Bau, freier Blick nach Süden | Tempel weiter im Bau, Terrasse und Südhalle (Q03) |
| Stadion, unteres Gymnasion, Tempel im Asklepieion | fehlen | vorhanden (Q02, Q03) |

- Für 100 v. Chr. spricht: Hier liegen die genauesten Maße vor, und das Haus XXXIII ist als Peristylhaus belegt.
- **Bewusste Abweichung (D):** Das Westviertel wird trotzdem bewohnt gezeigt und im Viewer gekennzeichnet; so war der Vorschlag, dem der Nutzer gefolgt ist. Eine Ruinenzone um 100 v. Chr. wäre genauer, zeigt aber die berühmten Prostashäuser nicht.
- Für das Modell gilt die Spalte `um_100_v_chr` in `bauwerke.csv`. Die Angaben zu 145 v. Chr. bleiben als Beleg stehen.
- Es fehlt das Propylon des Athenaheiligtums (3. Viertel 1. Jh. v. Chr., Q03), und die Westseite des Tempels ist unfertig: Zur Zeit der Hallenphase I war nur die Ostseite der Ringhalle fertig (Q03), die Vollendung fällt in die Zeit des Augustus.

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 42 Bauten mit Lage, Ausrichtung, Maßen, Säulen, Dach, Bauzeit und Zustand in beiden Zeitschnitten |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Raster, Straßen, Mauer, Höhen, Küste, Prüfung von `standort.json` |
| [`strassen.csv`](strassen.csv) | 21 Straßen mit Achse in Modellkoordinaten und Breite |
| [`stadtmauer.csv`](stadtmauer.csv) | Verlauf von Stadt- und Akropolismauer, Türme, Tore |
| [`hoehenpunkte.csv`](hoehenpunkte.csv) | 65 vermessene Höhen von 1904 mit Vergleich zum Copernicus-Gelände |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md), [`raeume_masse.csv`](raeume_masse.csv) | Haustypen, Innenräume, Raummaße |
| [`raeume_haeuser.csv`](raeume_haeuser.csv) | 306 Räume der Wohnviertel mit Lage und Maßen, aus den Tafeln XXI und XXII gemessen |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Farben, Texturen, Denkmäler, Pflanzen, Licht, 3D-Modelle |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer selbst laden müsste |

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Fläche der Unterstadt innerhalb der Mauer | rund 30 ha (eigene Messung) | Q01 Plan | B |
| Fläche mit Akropolis | rund 40 ha (eigene Messung); Literatur 37 ha | Q01 Plan / Q06 | B |
| Mauerring | rund 2.500 m, davon rund 600 m Akropolis; 16 + 10 Türme, drei Stadttore | Q01 S. 37–43 | A |
| Insula | 47,12 × 35,33 m (160 × 120 Fuß zu 29,44 cm) | Q03 S. 185 | A |
| Wohninsulae, Häuser | etwa 80 Insulae, etwa 400 Häuser (Schätzung) | Q01 S. 51 | A |
| Einwohner | rund 4.000 (Q01) bis 5.000 (Q09) | Q01, Q09 | A |
| Höhen | Quellentor 22,8 m, Agora 80 m, Tempel 96,75 m, Akropolis 350–380 m | Q01 | A |

## Wichtigste Lücken

1. Neue Maße des Athenatempels (Koenigs 2016, Buch): Säulenhöhe bekannt, First nur aus der Giebelneigung gerechnet.
2. Aussehen der Obergeschosse der Häuser; ihre Verbreitung ist unklar.
3. Höhe der Stadtmauer (erhalten 8 m) sowie Wehrgang und Zinnen.
4. Verlauf der Lagune oder Küste unter der Stadt als Linie.
5. Dach des Buleuterion.

## Vorschlag für die Modellstufen (nicht umgesetzt)

- **Stufe A:** Gelände aus den Höhenpunkten von 1904, Mauer, Straßenraster, Insulae und Bauten als Volumen.
- **Stufe B:** Athenaheiligtum, Agora, Buleuterion und Theater im Detail.
- **Stufe C:** Häuser nach `raeume_haeuser.csv`, Haus XXXIII mit Innenräumen.

Fortschritt Priene: Alle zehn Punkte des Rechercheauftrags sind bearbeitet, Lücken sind benannt. Rechercheauftrag 95 % (eigene Schätzung), Gesamtprojekt rund 16 % (eigene Schätzung).
