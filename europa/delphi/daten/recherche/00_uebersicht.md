# Delphi: Recherche für das 3D-Modell, Übersicht

Stand: 24.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde, B Fachliteratur oder Museum, C Wikipedia oder Reiseseite, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv). Koordinaten in Metern um 38,4823 N, 22,5013 E (x = Ost, y = Nord).

## Zeitschnitt (Vorschlag, Entscheidung beim Nutzer)

**Empfehlung: um 170 n. Chr.** Gründe:

- Pausanias beschreibt in dieser Zeit den Weg durch das Heiligtum mit den Weihgeschenken der Reihe nach (Q18). Damit lassen sich viele Statuen einem Platz zuordnen.
- Fast alle Bauten sind gleichzeitig zu sehen: Tempel, Schatzhäuser, Hallen, Theater nach dem Umbau, Stadion mit Steinsitzen und Bogentor, Felsbrunnen der Kastalia, Pfeiler der Könige und der Römer.
- Der Zeitschnitt passt zum Vorschlag für Olympia (174 n. Chr.).

**Was dabei wegfällt:** die Tholos und der Tuffsteintempel in heilem Zustand. Pausanias sah in der Pronaia einen Bau „in Ruinen“ (Q18, 10,8,6; Q07 bezieht das auf die Tholos). Auch der goldene Dreifuß von Plataiai fehlt.

**Alternative: um 150 v. Chr.** Theater gerade erneuert, Stoa Attalos I., Pfeiler des Aemilius Paullus und des Prusias stehen. Es fehlen dann: Steinsitze und Bogentor im Stadion, römische Agora, Thermen, Felsbrunnen; der Zustand des Tholosdachs ist unklar. Für eine heile Tholos wäre die Zeit um 330 v. Chr. nötig, dann ohne Hallen der Könige, Pfeiler und römische Bauten.

In [`bauwerke.csv`](bauwerke.csv) steht je Bau, ob er um 170 n. Chr. (`um_170`) und um 150 v. Chr. (`um_150_v`) zu sehen ist.

## Dateien

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 46 Bauten mit Lage, Maßen, Säulen, Dach, Datierung, Quelle, Konfidenz |
| [`raeume_masse.csv`](raeume_masse.csv) | Innenräume mit Maßen |
| [`ausstattung_orte.csv`](ausstattung_orte.csv) | 27 Denkmäler, Statuen und Pfeiler |
| [`hoehenpunkte.csv`](hoehenpunkte.csv) | antike Bodenhöhen und Vergleich mit dem Geländemodell |
| [`bauwerke_plan.csv`](bauwerke_plan.csv) | 121 Umrisse und Punkte aus OpenStreetMap (ODbL) |
| [`lage_plan.csv`](lage_plan.csv) | 26 Umrisse und Mauerzüge aus dem Gesamtplan (CC BY-SA 4.0) |
| [`lage_restitution.csv`](lage_restitution.csv) | 44 Umrisse aus dem restituierten Plan der Ausgräber (CC BY-SA 3.0) |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Anlage, Pläne, Wege, Mauern, Wasser, Höhen |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Innenräume, Häuser |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Farben, Texturen, Pflanzen, Licht, Rekonstruktionen |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer selbst laden müsste |
| [`osm_auslesen.py`](osm_auslesen.py), [`plan_umrechnen.py`](plan_umrechnen.py) | erzeugen die drei Lagetabellen |

## Wichtigste Funde

1. **Ein restituierter Plan der Ausgräber unter freier Lizenz** ([Bommelaer/Laroche, EFA](https://commons.wikimedia.org/wiki/File:Sanct_Apollon_plan_restitu%C3%A9.JPG), CC BY-SA 3.0), mit Maßstab und Nummern. Er passt im Mittel auf 1,4 m zu OpenStreetMap.
2. **Acht Bände der Grabungspublikation sind im Internet Archive frei lesbar** (Q04, Q05, Q07b bis Q12). Sie liefern Säulen, Jochweiten und Wände von Tempel, Tholos, Gymnasion und mehreren Schatzhäusern auf den Zentimeter.
3. **Antike Höhen sind bekannt:** Die Euthynterie (oberste Fundamentlage) des Apollontempels liegt auf 572,8 m (Q06). Lesche, Polygonalmauer und Terrasse sind darauf bezogen vermessen.
4. **Das Geländemodell im Repo liegt am Tempel rund 7 m, an der Lesche rund 13 m zu hoch.** Es glättet die Terrassen weg und taugt nur für die Umgebung.

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Apollontempel | 60,32 × 23,82 m an der Euthynterie; 6 × 15 Säulen, 10,59 m hoch | Q04 S. 4, 14, 17 | A |
| Altar der Chier | 8,56 × 5,09 m, 13,50 m vor dem Tempel | Q04 S. 119 | A |
| Tholos | 13,50 m Durchmesser; 20 Säulen, 5,93 m hoch | Q40; Q07b | A |
| Schatzhaus der Athener | 9,84 × 6,78 m, 7,59 m hoch | Q05 S. 7 | A |
| Theater | Außenradius rund 36 m, 35 Reihen, 15,11 m Höhenunterschied | Q22, Q25 | B |
| Stadion | Laufstrecke 177,55 m, Bahn 25,25 bis 28,50 m breit | Q08, Q23 | A |
| Xystos | 185,98 × 9,05 m | Q08 S. 50; Q36 | A |

## Größte Lücken

1. **Stoa Attalos I., Westhalle und Nische des Krateros:** nur Grundrisse, keine Höhen und Säulen.
2. **Gesamthöhen:** nur beim Schatzhaus der Athener, Siphnos und Massalia belegt.
3. **Stadt:** Häuser vor der Spätantike fast unbekannt; keine Grundrisse, keine Straßen.
4. **Adyton:** Lage und Form umstritten, der Boden fehlt.
5. **Absolute Höhen** von Stadion, Gymnasion und Pronaia.
6. **Pflanzen:** keine Pollendaten aus Delphi gefunden.

## Vorschlag für die ersten Modellstufen (nicht umgesetzt)

- Stufe A: eigenes Terrassengelände nach den Höhenpunkten, Umfassungsmauern, Heilige Straße, alle Bauten als Volumen, Felswände der Phädriaden.
- Stufe B: Tempel mit Altar, Schatzhäuser von Athen, Siphnos und Massalia, Halle der Athener, Theater, Tholos, Naxiersäule im Detail.
- Stufe C: Stadion, Gymnasion, Kastalia, Lesche, übrige Schatzhäuser, Statuen entlang der Heiligen Straße.

Fortschritt Delphi: Rechercheauftrag bearbeitet, Lücken benannt (rund 85 %, der Rest hängt an neuerer Fachliteratur, eigene Schätzung).
