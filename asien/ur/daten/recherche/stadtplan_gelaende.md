# Ur: Stadtplan und Gelände

Stand 25.12.2026. Quellen-IDs in [`quellen.csv`](quellen.csv). Konfidenz A bis D wie im Auftrag.

## Beste Pläne

| Plan | Inhalt | Maßstab | Rechte |
|---|---|---|---|
| Q03 Taf. 116 | ganze Stadt in der Larsa-Zeit, 25-m-Raster | Leiste 400 m, rund 4 % zu klein (siehe unten) | nicht frei, nicht im Repo |
| Q03 Taf. 117 | Heiliger Bezirk in der Larsa-Zeit mit Höhen | Leiste 100 m, passt auf rund 1 % | wie oben |
| Q03 Taf. 118 bis 120 | Giparku, Enki-Tempel mit Schnitten | Taf. 118 ohne Leiste, 120 mit | wie oben |
| Q03 Taf. 122, 124 | Wohnviertel EM und AH mit jedem Raum | Leisten 10 m und 50 m | wie oben |
| Q04 Taf. 60 | Höhenlinien des Hügels, 1 m | Leiste 400 m | wie oben |
| Q02 Taf. 70, 79 bis 86 | Terrasse, Zikkurat mit Rekonstruktion | Leisten | wie oben |

**Achtung bei Taf. 116 und 117.** Sie zeigen auch Bauten, die es um 1800 v. Chr. noch nicht gab: Kassitenfort, Palast der Bēl-šalṭi-Nannar und die dünn oder gepunktet gezeichnete große Temenosmauer Nebukadnezars.

## Einpassung

`plan_umrechnen.py` rechnet Ablesungen in lokale Meter um. Passpunkte sind Ruinen im Satellitenbild (Q20) und OSM-Umrisse (Q01).

| Tafel | Maßstab | Drehung | größter Restfehler |
|---|---|---|---|
| 116 | 0,683 m je Pixel | 0,1° | 5,1 m |
| 117 | 0,378 m je Pixel | 32,6° | 3,0 m |
| 124 (AH) | 0,095 m je Pixel | -5,2° | 0,6 m (nur drei Punkte) |

Am Stadtrand, weit weg von den Passpunkten, sind 10 bis 15 m Fehler möglich (Schätzung). Zur Kontrolle: Der eingepasste Westhafen liegt genau auf einer hellen Senke im Satellitenbild.

## Umriss und Größe

- Ummauerte Stadt: Oval, längere Achse Nord-Süd, rund 1200 × 800 m (Q04 S. 61, A). Nachgemessen: 1272 × 832 m, rund 70 ha innerhalb des Rampenfußes, Umfang rund 3,3 km (B).
- Q08 nennt rund 50 ha innerhalb der Mauer. Die Bezugslinie ist dort wohl die Krone, nicht der Fuß (Annahme, D).
- Mit Vorstädten in der Isin-Larsa-Zeit mindestens 140 ha (Q08, B, nur aus einer Zusammenfassung). Woolleys „ein Sechstel der Stadt“ und eine Viertelmillion Einwohner (Q03 S. 10) gelten als viel zu hoch.
- Einwohner in den Mauern nach Woolley rund 34.000 bei 4.250 Häusern (Q03 S. 10). Für das Modell zählt die Dichte: 53 Häuser auf knapp 7.000 m².

## Mauer, Tore, Häfen

- **Rampe** aus Lehmziegeln, Fuß 17 bis 29 m breit, einst rund 10 m hoch, Böschung rund 45° im Nordosten. Sie ist zugleich Ufermauer (Q04 S. 61 bis 65, A).
- **Oben** liefen um 1800 Häuser mit blinden Rückwänden als Brustwehr, im Westen 10 bis 16 m hinter der Kante (Q04 S. 62, A). Ob Warad-Sîn darüber eine echte Mauer baute, ist offen (Q03 S. 4).
- **Tore:** keines gefunden. Van De Mieroop nimmt ein einziges Landtor mit Brücke im Osten an (Q07 S. 123, B). Schmale Gassen führen auf die Rampe, vielleicht zu Fähren (Q04 S. 62).
- **Westhafen:** Becken rund 105 × 105 m, Einfahrt 9 m (Q04 S. 63, A).
- **Nordhafen:** größer und unregelmäßig, rund 2,7 ha, Einfahrt rund 20 m, Molen aus Schlamm rund 30 m breit (Q04, B).

Alle Linien stehen mit Koordinaten in [`stadtmauer_haefen.csv`](stadtmauer_haefen.csv), Gebäudeecken in [`plan_umrisse.csv`](plan_umrisse.csv).

## Straßen und Viertel

- Kein Raster. Enge, gewundene, ungepflasterte Gassen; Hausecken abgerundet; große Blöcke mit Sackgassen (Q03 S. 15 f., A).
- Breiten am Plan 1,3 bis 3 m, siehe [`strassen.csv`](strassen.csv). Q07 nennt 2,5 bis 3 m.
- Keine Karren in den Wohnvierteln, Esel und Träger (Q03 S. 16, A).
- Breitere Hauptstraßen zum Heiligen Bezirk vermutet Woolley, gefunden hat er keine (D).
- Viertel: Heiliger Bezirk im Nordwesten, EM südlich davon (Tempelleute), AH im Osten (Kaufleute), Häuser auf der ganzen Rampe, Handwerk in Diqdiqqah rund 1,7 km östlich der Zikkurat.
- Um 1800 war der Heilige Bezirk nicht klar von der Stadt getrennt; Häuser standen direkt daran (Q07 S. 125, B).

## Wasser

- Der **Euphrat** floss an der Südwestseite, ein **Kanal** umfasste die Stadt im Nordosten (Q04 S. 61, A). Breiten sind nicht belegt.
- Ein **Stadtkanal** verlief vermutlich vom Nordhafen nach Südosten und dann nach Südwesten (Q04 S. 64, B). Das Tal ist im Satellitenbild und im Gelände sichtbar.
- **Küste:** Q16 setzt Ur für 2500 v. Chr. nahe an die Euphratmündung; Q08 vermutet eine Lage oberhalb der Marschen und einen großen Hafen. Eine Entfernung zur Küste um 1800 nennt keine gelesene Quelle. Für das Modell reicht: flache Ebene, Bewässerungsfelder, Palmgärten, im Süden und Osten Schilfmarsch (D).

## Höhen

Woolleys Höhen sind Meter über dem Meer; die Ebene liegt bei 4,00 m (Q05, Q06, A). Das Copernicus-Raster zeigt dort 4 bis 5 m. **Beide Systeme lassen sich also direkt vergleichen.** Werte in [`hoehenpunkte.csv`](hoehenpunkte.csv).

| Ort | Boden um 1800 | heute (Raster) |
|---|---|---|
| Terrasse der Zikkurat | 14,90 m | 23 m, weil das Raster den Turm enthält |
| Giparku | 14,60 bis 15,10 m | 16,4 m |
| E-hursag | 14,50 m | 15,1 m |
| AH-Viertel | nicht belegt | rund 17 m |
| Ebene | nicht belegt, heute 4 m; antiker Boden durch Ablagerung wohl tiefer (D) | 4 bis 5 m |

**Für das Modell:** Das Raster nur als Grundlage nehmen, die Zikkurat herausrechnen, Heiligen Bezirk auf 13,60 bis 15,10 m einebnen, Rampe rundum aufbauen, Erosionsrinnen schließen, Häfen und Kanal eintiefen.

## Prüfung von `standort.json`

- Nullpunkt 30.9617, 46.1051 liegt am E-hursag, nahe der Mitte. Passt.
- `extent_m` 1500 ergibt laut Raster 3000 × 3000 m. Die Stadt braucht von -420 bis 412 m Ost-West und von -674 bis 598 m Nord-Süd. **Reicht**, auch für Fluss, Kanal und die Ostvorstadt.
- Diqdiqqah liegt knapp außerhalb. Vorschlag: so lassen. Nur wer die Handwerkervorstadt zeigen will, braucht `extent_m` 2500.
- Vorschlag für `city.json` (nicht geändert): Zeitraum „Isin-Larsa-Zeit, um 1800 v. Chr.“ statt Ur III, sofern der Nutzer zustimmt.
