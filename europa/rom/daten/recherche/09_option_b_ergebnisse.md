# 09 Ergebnisse Option B (17.12.2026)

Nutzerentscheidung: Option B für alle vier offenen Punkte.

## 1. Höhe Trajansthermen
- Keine Gesamthöhe belegt.
- Teilhöhen: Saalwände der Mosaikhalle ca. 12 m (Schich 2009, Scheda Storica Sovrintendenza); Hauptbogen des "Città dipinta"-Gebäudes fast 15 m; Kuppel der Bibliothek-Exedra noch bis 4 m erhalten (Ancient Rome Live).
- Maße laut Quelle: 340 m Breite und 330 m Tiefe (Ancient Rome Live), Übereinstimmung mit Wikipedia 330 × 340 m.
- Konflikt: Schich 2009 und Turismo Roma nennen ca. 60.000 m² für den Gesamtkomplex. Das passt nicht zu 330 × 340 m (ca. 112.000 m²). Entscheidung vom 17.12. bleibt, Konflikt dokumentiert.
- Status im Datensatz: height_m = null (offen).

## 2. Forum-Niveau
- Augusteisches Travertin-Pflaster: 14 m ü. NN, vor den Rostra des Augustus (Platner/Ashby 1929 via ancientromelive.org).
- Vorher 12,6 m (Caesar-Zeit), 11,8–11,9 m (Sulla-Zeit).
- Datensatz: ROM_03 elevation_m von 15 auf 14 m; Forum-Stützpunkt 14 m (quelle).

## 3. Materialfarben (Foto-Messung)
- Quelle: Kolosseum-Foto (Wikipedia, Colosseo 2020, CC BY-SA, nur zur Messung genutzt, nicht im Paket).
- Median aus vier Stellen: #C29475 (warm, Abendlicht). Mit Grauwert-Korrektur: #B5957D.
- Aufnahme ist warm beleuchtet. Der Farbwert ist deshalb nicht als Materialfarbe übernehmbar.
- JSON-Richtwert MAT_TRAVERTINE_ROMAN: #DDD2BE. Bleibt Richtwert (niedrig). Foto-Messung dokumentiert, nicht übernommen.
- Nur ein Material, nur ein Foto. Ziegel, Marmor und Basalt nicht gemessen.

## 4. Stützpunkte einzeln
| Punkt | JSON | Ergebnis | Quelle | Status |
|---|---|---|---|---|
| Palatin | 51 | 51,20 | Platner/Ashby | quelle |
| Kapitol | 48 | 45,5 (abgeleitet: 39 m über dem mittleren Tiber + 6,5 m) | Platner/Ashby via ancientromelive | abgeleitet |
| Forum | 15 | 14 | Platner/Ashby | quelle |
| Pantheon | 15 | 10–15 (Campus Martius) | Platner/Ashby | quelle-bereich |
| Tiber | 6–8 | 6–8, verwendet 7 | Cambridge/PMC und Platner | quelle-bereich |
| Circus Maximus | 12 | Gleise 6 m unter heutiger Oberfläche, Höhe ü. NN nicht belegt | Platner/Ashby | unbelegt |
| Titusbogen, Trajansforum | 18, 22 | nicht belegt | – | json |

## Weitere Befunde
- Circus Maximus Breite: Dionysius (ca. 7 v. Chr.) gibt 621 × 118 m. Diese Angabe übernehme ich statt 150 m. Humphrey 1986 bleibt als Alternative dokumentiert.
- Campus Martius liegt 3–8 m über dem Tiber (Platner/Ashby).

## Nachtrag 17.12.2026 (Höhen Thermen und Circus)
- Trajansthermen, Gesamthöhe: Wikipedia („Baths of Trajan“, en) nennt nur die Grundfläche 330 × 340 m, keine Höhe für Wände, Gewölbe oder Kuppel. Bleibt unbelegt; Modell bei 12 m als `_RW`.
- Circus Maximus, Höhe: ancientromelive.org („Circus Maximus“) nennt Sitzreihen bis 28 m Höhe, drei Seiten mit Steinsitzen. Modell (Wandhöhe 28 m, Basis 5 m, Oberkante 33 m) stimmt damit überein. Die Quelle gibt keine Außenwandhöhe.
- Circus Maximus, Länge und Breite (Quellen widersprechen sich): Dionysius 621 × 118 m (Modell); ancientromelive nennt 545 × 80 m (Key Info) und 568 m Arenalänge (Platner/Ashby, Endzustand), Breite 150 m (Platner/Ashby, Tal vor dem Bau). Modell bleibt bei Dionysius.

## Nachtrag 17.12.2026 (offene Punkte, zweite Runde)
- Titusbogen: Wikipedia („Arch of Titus“) bestätigt 15,4 m Höhe, 13,5 m Breite, 4,75 m Tiefe; Bogen innen 8,3 m hoch, 5,36 m breit. Modell stimmt. Belegt.
- Trajanssäule: Wikipedia („Trajan's Forum“) nennt 38 m (inkl. Sockel). Modell stimmt. Belegt.
- Trajansforum, Platz: Wikipedia nennt 300 × 185 m für die Piazza (gesamte Anlage) und ca. 91 × 120 m für den offenen Platz. Modell nutzt 300 × 185 m. Belegt.
- Trajansforum, Basilica Ulpia und Säulenhallen: keine Höhe in der Quelle. Modell (Basilika 20 m, Hallen 12 m) bleibt Richtwert `_RW`.
- Trajansthermen, Gesamthöhe und Innenräume: keine Angabe in der Quelle. Richtwert `_RW`.
- Materialfarben: keine weitere Quelle. Richtwerte bleiben (Kolosseum-Foto als einzige Farbprobe).
