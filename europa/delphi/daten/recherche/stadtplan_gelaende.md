# Delphi: Lageplan und Gelände

Quellen-IDs siehe [`quellen.csv`](quellen.csv). Bauten: [`bauwerke.csv`](bauwerke.csv).

## Anlage

Delphi liegt auf Terrassen an einem steilen Südhang. Im Norden stehen die Felswände der Phädriaden, 200 bis 300 m hoch (Q17 S. 39, B), im Süden fällt der Hang zum Pleistos ab. Es gibt kein Straßenraster.

| Zone | Mitte (x / y) | Inhalt |
|---|---|---|
| Apollonheiligtum | 0 / 0 | Tempel, Schatzhäuser, Hallen, Theater |
| Stadion | − 300 / 35 | oberhalb, im Nordwesten |
| Kastalia | 349 / 80 | Schlucht zwischen den Felswänden |
| Gymnasion | 400 / − 95 | zwei Terrassen |
| Athena Pronaia (Marmaria) | 590 / − 240 | Tholos, Tempel, Schatzhäuser |
| Stadt | rings um das Heiligtum, später vor allem westlich | Häuser, Agora, Thermen |

Das Apollonheiligtum misst rund 190 m (Ost) mal 125 bis 135 m (Süd) und steigt um rund 50 m an (Q17 S. 51 bis 53, B). Die Terrasse der Pronaia ist knapp 150 m lang und höchstens 50 m breit (Q07b, Einleitung, A).

## Beste Pläne

| Plan | Maßstab | Lizenz | Nutzen |
|---|---|---|---|
| Restituierter Plan Apollonheiligtum (Q03) | Leiste 100 m, 0,19 m je Bildpunkt | CC BY-SA 3.0, GFDL | beste Grundlage für Bauten innerhalb der Mauer |
| Plan Delphi full.svg (Q02) | keine Leiste; Bezirke ungleich skaliert | CC BY-SA 4.0 | Gymnasion, Pronaia, Mauerzüge |
| Bezirksplan Apollon (Q52) | Leiste 50 m, 0,07 m je Bildpunkt | CC BY-SA 4.0 | Mauerdicken, Säulen, Treppen, Terrassenmauern |
| Bezirksplan Pronaia (Q53) | Leiste 50 m, 0,05 m je Bildpunkt | CC BY-SA 4.0 | beste Grundlage für die Pronaia |
| OpenStreetMap (Q01) | Koordinaten | ODbL 1.0 | Lage und Richtung |
| Atlas Hansen/Algreen-Ussing 1975 (nach Q06) | groß | nicht frei | Referenzwerk, siehe `offene_downloads.md` |

**Genauigkeit:** Q03 passt mit 1,4 m mittlerem Abstand (höchstens 2,9 m) auf zehn OSM-Bauten. Der eingepasste Maßstab (0,1916 m je Bildpunkt) stimmt mit der Leiste überein. Q52: Mittel 1,2 m, höchstens 2,4 m, Maßstab stimmt auf 0,3 % mit der Leiste. Q53: Mittel 0,6 m, höchstens 0,8 m; die Einpassung ist 3 % größer als die Leiste, Maße deshalb aus Q07b nehmen. Q02: Apollonbezirk 1,6 m, Pronaia 0,6 m. Achtung: In Q02 haben die Bezirke verschiedene Maßstäbe (0,55, 0,62 und 0,64 m je Bildpunkt); er darf nicht als Ganzes übernommen werden. Das Gymnasion ist über die Länge des Xystos und das Rundbecken eingepasst (C).

**Lizenzfolge:** Wer Umrisse aus Q02, Q03, Q52 oder Q53 nachzeichnet und veröffentlicht, muss die Urheber nennen; CC BY-SA kann für die abgeleitete Zeichnung gelten. Vor der Veröffentlichung prüfen.

**Richtung des Tempels:** 49,1 Grad in OSM, 48 bis 49 Grad in den Plänen; Courby nennt 55 Grad gegen Nord (Q04 S. 4). Empfehlung: OSM.

## Mauern und Tore

| Teil | Angabe | Quelle | Konfidenz |
|---|---|---|---|
| Umfassungsmauer Apollon | teils vieleckige, teils rechteckige Blöcke; Südmauer besonders sorgfältig | Q17 S. 51 | B |
| Tore | Haupttor im Südosten mit fünf Stufen und zwei Wasserbecken; vier weitere im Osten, vier im Westen | Q17 S. 51 bis 53 | B |
| Polygonalmauer der Tempelterrasse | Süden 83 m, Osten 20,43 m, Westen 12,20 m; darüber Lagen aus Poros, Abdeckung aus Kalkstein | Q17 S. 45; Q04 S. 156 bis 165 | A und B |
| Umfassungsmauer Pronaia | Süden 146,65 m, Osten 22,80 m; Osttor 2,68 m breit | Q07b, Topographie | A |
| Terrassenmauer Gymnasion | fast 250 m lang, bis 5,34 m hoch erhalten, vierzehn Lagen | Q08 S. 25 bis 30 | A |
| Stadtmauer | nicht gesucht und nicht gefunden | | Lücke |

## Wege

- **Heilige Straße:** vom Südosttor nach Westen, am Schatzhaus der Thebaner Kehre nach Nordosten, unter der Polygonalmauer entlang, dann nach Norden zum Altar (Q17 S. 53, B). Der Verlauf ist in OSM als Linie gezeichnet (`way/145690072`, `1408214993`, `1408214744`, `874445300`).
- **Pflaster:** bunte Mischung aus Brekzie, Kalkstein und Marmor, wiederverwendete Blöcke. Q17 S. 53 datiert es in die Kaiserzeit (Domitian bis Antonine), Q13 S. 685 setzt ein neues Pflaster in frühchristliche Zeit. Um 150 v. Chr. unbekannt.
- **Breite der Straße:** nicht belegt gefunden; in den Plänen Q03 und Q52 rund 4 bis 6 m (Ablesung, C). Grobe Mittellinie in `lage_bezirksplaene.csv`.
- **Querwege** führen von Tor zu Tor durch das Heiligtum (Q17 S. 51, B).
- **Zufahrt von Westen:** Steintransportweg vom Steinbruch St. Elias mit Radspuren, letzter Teil auf 565 bis 573 m (Q06, A).

## Wasser

| Element | Angabe | Quelle | Konfidenz |
|---|---|---|---|
| Kastalia | zwei Brunnen, rund 50 m auseinander, siehe `bauwerke.csv` D34 und D35 | Q39 | A |
| Kassotis | Quelle beim Tempel, Zugang durch eine kleine Mauer (Pausanias 10,24,7) | Q18 | A |
| Brunnen der Musen (Nr. 332) | Südseite der Tempelterrasse; Treppe mit zwölf erhaltenen Stufen, Auslauf 0,40 m über dem Pflaster | Q14 | B |
| Kerna | Brunnen beim Stadion, zwei Becken | Q14 | B |
| Leitung zum Gymnasion | offene Rinne aus Tuff von der Kastalia zum Becken; Breite nicht sicher gelesen | Q08 | A |
| Pleistos | im Tal, rund 3 Stadien unter dem Gymnasion (Pausanias 10,8,8) | Q18 | A |
| Mornos-Kanal | in OSM vorhanden, modern; nicht zeigen | Q01 | B |

## Antike Höhen

Bezug ist die Euthynterie des Apollontempels an der Ostseite: **572,8 m ü. M.** (Q06 S. 258, A). Alle Werte stehen in [`hoehenpunkte.csv`](hoehenpunkte.csv).

| Ort | Höhe | Quelle | Konfidenz |
|---|---|---|---|
| Lesche der Knidier | 595,5 m | Q11 S. 125 | A |
| Theater, Orchestra | rund 584 m | Q22 | B |
| Tempelvorplatz | rund 572,8 m | Schluss aus Q04 S. 121 | D |
| Terrasse der Polygonalmauer | rund 570,1 m | Q04 S. 165 | A |
| Krone des Polygonteils | rund 567,3 m | Q04 S. 165 | A |

## Unterschiede zu heute

- **Copernicus-Gelände:** am Tempel 579,8 statt 572,8 m, an der Lesche 608,3 statt 595,5 m. Das Raster von 30 m glättet die Stufen; die Abweichung wächst nach oben.
- Das Dorf Kastri stand bis zur Grabung (ab 1892) auf dem Heiligtum; der heutige Zustand ist freigelegt.
- Felsstürze und Schlammströme haben das Gelände immer wieder verändert, zuletzt 1905 (Tuffsteintempel), 1980 und 2006 (Q14, B).
- Moderne Straße, Museum, Hotels und Kanal weglassen.
- Eine Küste gibt es im Ausschnitt nicht; der Hafen Kirrha liegt außerhalb.

## Prüfung von `standort.json` (nur Vorschlag, nichts geändert)

- **Nullpunkt:** passt, 12 m östlich der Tempelmitte.
- **Ausdehnung:** `extent_m` 1.500 reicht. Alle Bauten liegen innerhalb von 700 m.
- **Rasterweite:** 15 m (aus 30-m-Daten) ist für die Terrassen unbrauchbar. Vorschlag: im Kern (rund 250 m um den Tempel, dazu Gymnasion, Pronaia, Stadion) ein eigenes Gelände mit 1 m nach den Höhenpunkten und Mauerlinien bauen und außen an Copernicus anschließen.
- **Felswände:** Die Phädriaden sind im 30-m-Raster zu flach; sie brauchen eigene Geometrie. OSM enthält Linien `natural=cliff`.
