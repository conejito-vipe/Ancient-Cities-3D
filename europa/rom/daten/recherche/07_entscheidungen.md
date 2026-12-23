# 07 Entscheidungen (17.12.2026) und Umsetzung

Entscheidungen des Nutzers:
1. Zeitschnitt: nur Bauwerke, die 100–150 n. Chr. existierten.
2. Gelände: antike Höhen (nicht die heutige Oberfläche).
3. Maßkonflikte: Quellen sind maßgeblich.
4. Lichtstimmungen: wie vorgeschlagen (Stimmung beibehalten, Datum weglassen).

Umsetzung:
- Maxentiusbasilika entfernt. ROM_08 jetzt Trajansthermen (Einweihung 109 n. Chr.), Lage 41,89187 N, 12,49628 E.
- Titusbogen: Höhe 15,4 m, Breite 13,5 m. Länge nicht belegt.
- Kolosseum: Höhe 48 m, Arena 87 × 55 m.
- Pantheon-Oculus 9,1 m.
- Trajansforum-Hof 120 × 91 m (Quelle Carandini 2017).
- Circus Maximus: Breite 150 m (Humphrey 1986, späterer Quellenabschnitt). Die Einleitung der Quelle nennt 118 m.
- Lichtstimmungen: Sonnenwinkel aus der JSON beibehalten, Datum nicht angeben.

Gelände (antike Höhen):
- Ein echtes antikes Geländemodell gibt es in den Quellen nicht.
- Versuch 1: Filter über die heutige Oberfläche. Ergebnis unbrauchbar (Tiber 14 m, Pantheon 34 m). Verworfen.
- Versuch 2 (verwendet): Interpolation zwischen Stützpunkten. Nur der Palatin (51,20 m) ist quellenbelegt. Die übrigen Stützpunkte stammen aus dem Datensatz und sind ungeprüft.
- Datei: europa/rom/daten/rom_dem_antik_stuetzpunkte_10m.asc. Skript: europa/rom/skripte/dem_antik_stuetzpunkte.py.
- Fehlt: Tiber-Niveau, Forum-Niveau und die Höhe der Trajansthermen (Modellwert 9 m, ungeprüft).

Offen:
- Höhe der Trajansthermen (nicht belegt).
- Länge des Titusbogens (nicht belegt).
- Velarium-Masten des Kolosseums (240, nicht belegt).
- Materialfarben (Richtwerte, nicht belegt).
- Pantheon-Portikus (33,4 × 15,8 m, nicht belegt).

Datensatz: europa/rom/daten/rom_daten_v6.json (v5 bleibt unverändert).
