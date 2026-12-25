# Chang'an: Stadtplan und Gelände

Quellen-IDs in [`quellen.csv`](quellen.csv). Lokale Koordinaten in Metern vom Nullpunkt in `standort.json` (x Ost, y Nord).

## Verwendete Pläne

| Plan | Maßstab | Nutzung |
|---|---|---|
| Q01 S. 5, Abb. 2: ganze Stadt mit Toren, Straßen, Palästen | Balken 2 km | eingepasst, Umrisse in `plan_umrisse.csv` |
| Q01 S. 6, Abb. 3: Palast Gui mit Höhenpunkten | Balken 500 m | Höhen, siehe unten |
| Q01 S. 7, Abb. 4: Lage der Bauten 1 bis 7 | Balken 300 m | Lage der Gui-Bauten |
| Q01 S. 38 bis 39, 74 bis 75, 125, 156 bis 157 | 10 bis 20 m | Grundrisse der Bauten 2, 3 und 4 |

Eine freie Lizenz ist nicht angegeben. Deshalb liegt kein Plan im Repo, nur Messwerte und Links. Für das Modell reicht Abb. 2 für den Stadtumriss; die Grundrisse der Bauten 2 bis 4 sollten beim Modellieren direkt am PDF abgelesen werden.

## Mauer und Tore

- Der Umriss ist unregelmäßig. Ost- und Westmauer sind gerade, Nord- und Südmauer mehrfach geknickt (Q03). Im Süden springt die Stadt beim Anmen rund 250 m vor.
- Aufbau: Stampflehm in Lagen, dazwischen quer gelegte Hölzer, keine Ziegelverkleidung (Q04).
- Torbreite: Bachengmen und Xi'anmen 3 × 8 m Durchfahrt und 2 × 14 m Pfeiler, zusammen 52 m. Die übrigen Tore 3 × 8 m und 2 × 4 m, zusammen 32 m (Q03).
- Nur an den drei Osttoren springen außen Erdmauern vor (Q03).
- Innen lag bei Bachengmen, Zhichengmen und Xi'anmen je eine Rampe auf die Mauer, mit Wachräumen (Q03).
- Entwässerung unter Zhichengmen und Xi'anmen in gewölbten Ziegelkanälen (Q03).
- Graben: 8 m breit, 3 m tief (Q08).

## Straßen

Acht Hauptstraßen teilen die Stadt in elf Bezirke (Q05, Q07). Maße in [`strassen.csv`](strassen.csv). Vier Tore liegen direkt vor einem Palast und haben keine Stadtstraße (Q05): nach dem Plan Bachengmen, Fu'angmen, Xi'anmen und Zhangchengmen.

Vorschlag für das Modell: Zhichengmen-Straße 61,4 m, die anderen 45 m. Drei Bahnen, die mittlere 20 m breit und gewalzter Lehm.

## Bezirke

| Bezirk | Belegung |
|---|---|
| Südwesten | Palast Weiyang |
| Südosten | Palast Changle, dazwischen das Zeughaus |
| Westen | Palast Gui; nördlich davon Märkte und Werkstätten |
| Mitte | Nordpalast; Häuser des Adels nördlich von Weiyang (Q05) |
| Norden der Changle-Seite | Palast Mingguang, noch nicht gefunden (Q07) |
| Nordosten | Wohnviertel der Bevölkerung (Q05, Q07) |
| Außerhalb im Westen | Palast Jianzhang |
| Außerhalb im Süden | Ritualbauten, rund 1 km vor den Toren (Q18) |
| Außerhalb im Osten | vor allem Gräber, keine Vorstadt (Q03) |

## Gewässer

- **Teich Cang** im Südwesten von Weiyang: 39 ha mit Insel (Q03). Der Plan in Q01 zeichnet ihn nur halb so groß. Lage aus dem Plan, Größe aus Q03 nehmen.
- **Kanal:** Der Plan zeigt einen Lauf vom Zhangchengmen durch den Teich, westlich an der Vorderhalle vorbei nach Norden bis zur Hengmen-Straße (`kanal_weiyang` in `plan_umrisse.csv`). Breite nicht gefunden.
- **Wei-Fluss:** Die Brücken stehen rund 1200 m nördlich des Chuchengmen (Q03) und 750 m vor dem Luochengmen (Q16). Der heutige Süddamm liegt noch rund 3000 bis 3500 m weiter nördlich (Q16). Der Fluss lief also viel näher an der Stadt. Die Brücke 1 ist rund 880 m lang (Q16). Als Annahme (D): Flussbett rund 880 m breit, Mitte auf Höhe der Brücke, Verlauf ungefähr parallel zur schrägen Nordmauer.
- **Kunming-See:** südwestlich der Stadt, rund 16,6 km² (Q06), außerhalb des Modells.

## Höhen

- Der Süden liegt auf dem Longshou-Rücken, 390 bis 400 m; Südmauer an der 390-m-Linie, Nordmauer an der 380-m-Linie; Vorderhalle 412 m (Q03).
- Das heutige Höhenmodell (Q30) passt dazu:

| Stelle | Höhe heute, m ü. M. |
|---|---|
| Umgebung nördlich der Vorderhalle | 391 (Median) |
| Terrasse, Südteil | 396 bis 398 |
| Terrasse, Nordkuppe | bis 408 |
| Fläche des Palasts Gui | 385 (Median) |
| Nordosten der Stadt | 382 (Median) |
| Wei-Fluss | rund 368 |

- Vergleich: Höhenpunkte im Grabungsplan des Palasts Gui 382,1 bis 385,6 m (Q01 S. 6). Copernicus liegt dort rund 1 bis 2 m höher, weil es Bäume und Häuser enthält.
- **Han-Boden:** im Palast Gui flach unter dem Acker. Die Palastmauer beginnt 0,5 bis 0,8 m unter der heutigen Fläche (Q01 S. 5), der Han-Boden bei Bau 6 bei 0,94 m (Q01 S. 31), bei Bau 2 bei rund 0,5 m (Q01 S. 73). Vorschlag: heutiges Gelände glätten und im Palast Gui um rund 0,5 bis 1 m absenken. Für die anderen Bezirke ist das eine Annahme (D).
- Zu entfernen: heutige Dörfer, der verbreiterte Wassergraben, Bahn- und Straßendämme.

## Prüfung von `standort.json`

Der Nullpunkt 34.3083, 108.8583 liegt im Norden des Palasts Weiyang, rund 750 m nördlich der Mitte der Vorderhalle. Die Stadtmitte liegt 1,9 km östlich und 1,7 km nördlich davon. Mit 3000 m Reichweite fehlen der Osten und der Norden der Stadt.

**Vorschlag (nur notiert, nicht geändert):**

| | jetzt | Vorschlag |
|---|---|---|
| lat, lon | 34.3083, 108.8583 | 34.3234, 108.8788 |
| extent_m | 3000 | 4500 |

Damit sind die ganze Mauer, der Palast Jianzhang und die Wei-Brücke enthalten. Für die Ritualbauten im Süden wären rund 5500 m nötig.

Alternative: Nullpunkt behalten und zuerst nur den Südwesten bauen (Weiyang, Palast Gui, Zeughaus). Dafür reicht die jetzige Ausdehnung. Wird der Nullpunkt verlegt, müssen `x_m` und `y_m` in den Tabellen neu berechnet werden; `lat` und `lon` bleiben gültig.
