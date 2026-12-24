# Olympia: Recherche für das 3D-Modell, Übersicht

Stand: 24.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde, B Fachliteratur oder Museum, C Wikipedia oder Reiseseite, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv). Koordinaten in Metern um 37,6383 N, 21,6300 E (x = Ost, y = Nord).

## Zeitschnitt (Vorschlag, Entscheidung beim Nutzer)

**Empfehlung: um 174 n. Chr.** Gründe:

- In diesem Jahr schrieb Pausanias seine Beschreibung von Olympia (Q03 S. 134). Sie nennt Standorte von Altären, Statuen und Bauten; keine andere Zeit ist so genau beschrieben.
- Fast alles ist gleichzeitig zu sehen: die drei Tempel, Schatzhäuser, Philippeion, Echohalle, Palästra, Gymnasion, Leonidaion mit Wassergarten und das neue Nymphäum (154 bis 161 n. Chr., Q03 S. 139, Q04 S. 299).
- Die spätantike Festungsmauer, für die viele Bauten abgebrochen wurden, steht noch nicht (3. Jh. n. Chr., Q07, Q10).

**Was dabei wegfällt:** das griechische Schwimmbad (überbaut), der griechische Südostbau (vom Haus des Nero ersetzt), die engere griechische Altis und die noch fast leere Umgebung.

**Alternative: um 330 v. Chr.**, kurz nach Fertigstellung von Philippeion und Leonidaion. Vorteil: rein griechisches Bild, weniger unsichere Bauten. Es fehlen dann Palästra, Gymnasion, Südhalle, Stadiongewölbe, Nymphäum und alle Thermen; die Echohalle ist eine Baustelle. Beide Stände sind je Bau markiert (Spalten `um_174`, `um_330_v`; „offen“ heißt: Datierung nicht belegt).

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 57 Bauten mit Koordinaten, Achse, Maßen, Säulen, Dach, Bauzeit, Quelle und Konfidenz |
| [`raeume_masse.csv`](raeume_masse.csv) | Raummaße zu 14 Bauten |
| [`ausstattung_orte.csv`](ausstattung_orte.csv) | 16 Statuen, Altäre und Denkmäler mit Lage |
| [`bauwerke_plan.csv`](bauwerke_plan.csv) | 73 Messwerte aus OpenStreetMap (ODbL 1.0) |
| [`lage_plan.csv`](lage_plan.csv) | 43 Messwerte aus dem gemeinfreien Lageplan |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Plan, Mauern, Wege, Wasser, antike Höhen, See, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Innenräume, Gästehäuser, Zelte |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Farben, Texturen, Statuen, Pflanzen, Licht, Rekonstruktionen |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer selbst laden müsste |
| [`osm_auslesen.py`](osm_auslesen.py), [`plan_auslesen.py`](plan_auslesen.py) | erzeugen die beiden Messwert-Tabellen |

## Wichtigste Funde

1. **Die Grabungspublikation von 1892 ist gemeinfrei und voll lesbar** ([Olympia, Textband II](https://archive.org/details/bub_gb_YpZZAAAAYAAJ)). Sie liefert Jochweiten, Säulenhöhen, Wanddicken und Farben fast aller Großbauten auf den Zentimeter.
2. **Ein gemeinfreier Lageplan mit Innenmauern** ([Plan Olympia sanctuary](https://commons.wikimedia.org/wiki/File:Plan_Olympia_sanctuary-en.svg)). Er darf direkt nachgezeichnet werden. Seine Nordrichtung weicht rund 3,5 Grad von OpenStreetMap ab.
3. **Antike Höhen sind bekannt:** Die Grabung bezog alles auf die Oberkante des Zeustempels (Q03 S. 170).
4. **Olympia lag an einem See** (Q18, Q19). Bohrungen belegen ihn bis mindestens ins 6. Jh. n. Chr.; südlich des Heiligtums lag ein Becken von mindestens 100 × 80 m, vielleicht ein Hafen. Das Bild der trockenen Flussebene stimmt für die Antike nicht.

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Zeustempel, Stylobat | 64,12 × 27,68 m; Säulen 6 × 13, 10,43 m hoch | Q03 S. 4, 6, 19 | A |
| Heraion | 50,01 × 18,75 m; 6 × 16 Säulen, 5,22 m hoch | Q04 S. 209; Q03 S. 19 | A und B |
| Leonidaion | 80,18 × 74,00 m; ionische Säulen rund 5,55 m | Q03 S. 84, 86 | A |
| Palästra | 66,75 × 66,35 m; Hof 41 m | Q03 S. 114 | A |
| Stadion, Laufstrecke | 192,27 m; Bahn 212,67 m lang | Q03 S. 19, 63 | A |
| Nymphäum | Halbkuppel 16,62 m; Becken 21,90 m | Q03 S. 134, 135 | A |
| Verschüttung nach der Antike | 4 bis 6 m | Q21; Q03 S. 83 (5,75 m am Leonidaion) | A und B |

## Größte Lücken

1. **Gesamthöhen:** nur Zeustempel und Leonidaion sind gut herleitbar, sonst fehlen meist Gebälk und Dach.
2. **Römische Bauten im Westen, Süden und Osten** (Gästehäuser, vier Thermen, Südwestbau, Oktogon): kaum Maße, keine Datierung gefunden. Ob sie 174 standen, ist offen.
3. **Hippodrom:** Länge zwischen 710 und 1.052 m, Lage nur aus Messbildern vermutet.
4. **Seeufer:** Lage im Aufsatz abgebildet, hier nicht ausgemessen; Wasserstand um 174 unbekannt.
5. **Statuen:** Pausanias nennt Hunderte; hier sind 16 Denkmäler verortet.
6. **Pflanzen:** keine Pollendaten gelesen; nur antike Nennungen.

## Vorschlag für die ersten Modellstufen (nicht umgesetzt)

- Stufe A: antikes Gelände mit den Höhen aus Q03, See, Altismauern, alle Bauten als Volumen, Stadion mit Wällen.
- Stufe B: Zeustempel mit Kultbild, Heraion, Philippeion, Nymphäum, Echohalle, Palästra, Leonidaion im Detail.
- Stufe C: Schatzhäuser, Werkstatt des Phidias, Theokoleon, Prytaneion, Statuenwald, Zeltlager.

Fortschritt Olympia: Rechercheauftrag bearbeitet, Lücken benannt (rund 85 %, der Rest hängt an neuerer Fachliteratur); Gesamtprojekt rund 15 % (eigene Schätzung).
