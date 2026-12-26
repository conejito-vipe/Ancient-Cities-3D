# Tikal: Recherche für das 3D-Modell, Übersicht

Stand: 26.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation, Bauaufnahme oder Behörde; B Fachliteratur oder an Plan und Karte gemessen; C Wikipedia, Webseite, grobe Messung; D Annahme. Die Quellen Q01 bis Q33 stehen mit Link in [`quellen.csv`](quellen.csv).

Der Auftrag lief als geplante Aufgabe ohne Rückfragen. Entscheidungen, die der Nutzer trifft, stehen hier als Vorschlag.

## Zeitschnitt

**Vorschlag: um 810 n. Chr.**

- Alle sechs großen Tempel stehen. Tempel III kommt als letzter um 810 dazu (Stela 24, Q12).
- Alle Zwillingspyramiden der Spätzeit stehen, auch Komplex R von 790 (Q15).
- Alle Dämme, die Ostplaza mit Markt und Ballspielplatz und die Plaza der Sieben Tempel sind fertig.
- 95,5 % der kartierten Häuser waren in der späten Spätklassik (rund 800 bis 900) bewohnt (Q25).
- Die besten Pläne zeigen genau diesen Endzustand: Tafel 6l in Q03 und die Stadtkarte Q01.
- Auch das Museumsmodell in Philadelphia zeigt Tikal um 800 (Q27).

**Alternative: um 750 n. Chr.** Tempel IV ist neu, die Stadt auf dem Höhepunkt ihrer Macht. Es fehlen dann Tempel III und die Komplexe Q und R. Diese Fassung entsteht aus dem Modell von 810, wenn man diese Bauten ausblendet.

**Nicht verwenden:** Stela 11 mit Altar 11 (869, Q06). Tempel 33 (5D-33) steht heute nur als niedriger älterer Bau, weil der Oberbau 1965 abgetragen wurde. Um 810 war er rund 33 m hoch (Q03).

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 100 Bauten mit Lage, Maßen, Richtung, Bauzeit, Quelle, Konfidenz |
| [`bauten_karte1961.csv`](bauten_karte1961.csv) | 2.035 Umrisse der ganzen Stadt (4 × 4 km) als Rechtecke |
| [`bebauungsdichte.csv`](bebauungsdichte.csv) | Bebauung je 500-m-Quadrat, 64 Quadrate |
| [`hoehenpunkte.csv`](hoehenpunkte.csv) | 57 vermessene Bodenhöhen, verglichen mit dem Copernicus-Modell |
| [`stelen_altaere.csv`](stelen_altaere.csv) | 85 Einträge: Stelen und Altäre mit Standort |
| [`raeume_masse.csv`](raeume_masse.csv) | 30 Einträge zu Innenräumen |
| [`strassen.csv`](strassen.csv), [`wasserspeicher.csv`](wasserspeicher.csv) | 5 Dämme, 13 Wasserspeicher |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Karte, Koordinaten, Gelände, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Tempel, Paläste, Häuser, Dichte |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Putz, Farben, Texturen, Pflanzen, Licht, 3D-Daten |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien für den Nutzer |

## Kerndaten

| Angabe | Wert | Quelle | Konf. |
|---|---|---|---|
| Kartierte Stadt | 16 km², davon 9 km² genau vermessen | Q01 | A |
| Stadtgebiet nach Hausdichte | rund 120 km², 112 Bauten je km² | Q18 | A |
| Einwohner | 10.000 bis 11.000 auf 16 km² als Minimum (1965); 45.000 im Gesamtgebiet (2014) | Q25; Q14 | A |
| Tempel I | 43,0 m über der Plaza | Q03, gemessen | A |
| Tempel II | 39,1 m | Q03 | A |
| Tempel III | 54,2 m | Q07 | B |
| Tempel IV | 64,6 m ab Sockel, 70 m mit Sockel | Q12; Q09 | B |
| Tempel V | 51 m | Q11 | A |
| Große Pyramide, Mundo Perdido | 30,7 m; 72 × 67,5 m | Q22 | A |
| Große Plaza | rund 64 m zwischen den Tempeltreppen, 64 m von der Terrasse zur Zentralakropolis | Q03 Fig. 6l, gemessen | A |
| Richtung der meisten Bauten | 6 bis 10° östlich von Nord | Q01; Q08 | A |

**Wichtig:** Die verbreiteten Höhen 47 m (Tempel I) und 57 m (Tempel V) gehen auf Schätzungen von 1904 zurück (Q07: 47,2 und 57,3 m). Die späteren Bauaufnahmen kommen auf 43 und 51 bis 53 m.

**Probe:** Die Karte von 1961 passt mit zwölf Bauten auf OpenStreetMap. Die freie Einpassung ergibt eine Drehung von 6,07°; der Bericht nennt 5° 59′. Der Maßstab weicht um 0,4 % ab. Restfehler: im Mittel rund 5 m, höchstens rund 14 m (Umriss von Tempel II und IV in OSM). Zwei gemessene Sichtlinien stimmen ebenfalls: Tempel IV nach Tempel I 104,3° statt 104° 14′, Tempel I nach Tempel III 270,2° statt 269° 54′ (Q08).

## Größte Lücken

1. **Höhen vieler Bauten:** kleine Tempel der Nordakropolis, Zwillingspyramiden, Paläste.
2. **Raumpläne der Zentralakropolis.** Der Grabungsband (Tikal Report 15) wurde nicht gefunden.
3. **Tempel III, IV und VI im Detail:** Der Band Tikal Report 23B ist nicht frei.
4. **Farben der Fassaden:** nur wenige Spuren belegt.
5. **Gelände:** Das Copernicus-Modell zeigt Baumkronen. Die 1-m-Höhenlinien aus Q01 müssen vor dem Bauen nachgezeichnet werden.

Fortschritt der Recherche: rund 85 %.
