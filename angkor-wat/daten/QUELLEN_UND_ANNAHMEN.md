# Angkor Wat: Quellen, Annahmen und Datenprobleme (Stufe A)

## Quelle
- `angkor_wat_daten_v5.json` (Projektdatensatz v5, Angaben zu Gebäuden, Achsen, Materialien, Kameras, Licht).
- Keine geprüften Baupläne vorhanden. Die Maße sind nicht unabhängig belegt (siehe Rechercheauftrag).

## Datenprobleme (vor Verwendung geprüft)
1. **Gelände:** Das synthetische DEM hat etwa 70 m Relief, das reale Gelände ist sehr flach. Stufe A nutzt ein **ebenes Gelände auf 65 m ü. NN**. Das DEM wird nicht verwendet.
2. **Höhe des Zentralturms:** AW_01 hat Elevation 78 m und Höhe 65 m, ergibt 143 m. Der Datei-Gipfel liegt bei 130 m. Im Modell gilt 143 m, Abweichung offen.
3. **Phnom Bakheng (132 m ü. NN):** nicht belegt, nicht im Modell.
4. **Ausrichtung AW_06 (Umfassung):** Datei az 0, Modell az 90 (Länge 1.025 m Ost-West).
5. **Ausrichtung AW_03 (Westgopura):** Datei az 270, lange Seite 230 m quer zur Achse, Modell N-S.
6. **Damm:** Datei startet bei x = -303 m innerhalb des Grabens. Modell verlängert den Damm bis zur äußeren Grabenkante (x = -912 m) und lässt ihn als Damm durch das Wasser laufen.
7. **Versionen:** Datei v5, Notizen v4, Projekt v3. Uneinheitlich.
8. **Titel:** „Stadtmodell" und „Innen-/Detailmaße", enthalten sind jedoch nur Außenmaße einer Tempelanlage.

## Annahmen im Modell (nicht aus der Datei)
- Grabenbreite 195 m (Datei: 190–200 m).
- Oberterrasse AW_01: 13 m über Gelände, Turmhöhe 65 m über Terrasse. Ecktürme 10 m breit, 40 m hoch.
- Galerie AW_02: Ring mit 18 m Wanddicke, vier Ecktürme 14 m breit, 6 m über Galeriehöhe.
- Westgopura: 12 m Mittelöffnung, Sturz, drei Türme über dem Tor. Ostgopura vereinfacht als Volumen.
- Bibliotheken AW_05: zwei Pavillons 20 x 14 m auf 1 m hoher Plattform.
- Umfassung AW_06: 6 m Wanddicke. Die zwei Wasserbecken im Westen fehlen (keine Maße in der Datei).
- Bäume: 320 Kugel-Platzhalter außerhalb des Grabens, nur Kulisse.
- Licht: Sonne 48° Höhe, 115° Azimut, ca. 5300 K (aus der Datei).

## Nicht in Stufe A
Treppen (70°), Reliefs, Naga-Balustraden, Dvarapalas, Apsara-Nischen, PBR-Texturen (nur Grundfarben), Viewer.

## German summary (Kurz)
Stufe A: ebenes Gelände auf 65 m (das DEM der Datei ist nicht realistisch), Graben, Umfassung, Galerie, Zentralheiligtum, zwei Gopuras, Damm, Bibliotheken, Platzhalter-Bäume. Annahmen oben. Offen: Höhe des Zentralturms (143 vs. 130 m), Gelände, echte Pläne.
