# Milet: Stadtplan und Gelände

Koordinaten in Metern um den Nullpunkt 37,5303 N, 27,2783 E; x = Ost, y = Nord. Quellen-IDs siehe `quellen.csv`.

## Lage und Ausdehnung

Milet lag in der Kaiserzeit auf einer Halbinsel im Latmischen Golf (Q06-landschaft). Drei Erhebungen prägen das Bild:

- **Kaletepe** (Theaterhügel) bei x -160, y 65: rund 32 m, heutige Oberfläche mit Ruinen (Q05)
- **Humeitepe** im Nordosten bei x 480, y 590: rund 23 m (Q05)
- **Kalabaktepe** außerhalb der Mauer bei x -1145, y -1120: rund 55 m (Q05); seit hellenistischer Zeit außerhalb der Stadt (Q06-kalabaktepe)

Die Fläche innerhalb von Mauer und Küste beträgt rund 105 ha. Das ist aus Q01 und Q04 berechnet und hängt an der genäherten Küstenlinie (B).

## Straßenraster

Alle Achsen stehen in `strassen.csv`. Die Abstände sind aus Q03 gemessen (Mitte zu Mitte):

| Stadtteil | Drehung | Abstand quer | Abstand längs | Insula |
|---|---|---|---|---|
| Nord | 22° im Uhrzeigersinn | 30 bis 34 m, im Mittel 32,3 m | 51 bis 57 m, meist rund 54 m | 28,60 × 50,27 m (Q23, A) |
| Süd | 25° im Uhrzeigersinn | 35 bis 41 m, meist 39,7 m | 88 bis 103 m, im Mittel rund 97 m | rund 36 m breit (Q22 S. 177, A); Länge Lücke |

- Buchstaben (H bis Ü im Norden, C bis X im Süden) und Zahlen (3 bis 33) sind die Namen der Grabung. Die Insula „QR/17-18“ liegt also zwischen den Straßen Q, R, 17 und 18.
- Laut Weber sind die Insulae in vier Grundstücke geteilt (Q23, A).
- Das Südraster gilt erst seit den Messungen von 2001 als gesichert; ältere Pläne zeigen zu kurze Insulae (Q23).
- Theater und Faustinathermen weichen vom Raster ab (Q06-theater, Q06-faustinathermen).

## Straßenbreiten

Die Breite 4,5 m im Datensatz Q03 ist eine Schätzung der Bearbeiter. Gemessen sind:

| Straße | Breite | Quelle | Konfidenz |
|---|---|---|---|
| Prachtstraße, Hafentor bis Rathausplatz | 30 m; Gehsteige je 5,75 m; stark gewölbte Fahrbahn aus großen Marmorplatten, gedeckter Kanal in der Mitte | Q13 S. 7 f. | A |
| Straße vom Heiligen Tor zum Zentrum | 4,30 m, auf rund 1 km Länge verfolgt | Q10 S. 10 | A |
| Ost-West-Straße unter Alt-Balat | 4 m Fahrbahn, je 2 m Gehsteig | Q10 S. 10 | A |
| Südlich am Bouleuterion | 6 m (Q10 S. 10) oder rund 7,50 m (Q07) | Q10; Q07 | A |
| Westlich hinter dem Bouleuterion | 3,12 m, endet im Süden in fünf Stufen | Q07 | A |
| Westlich am Serapeion | 2,80 m Fahrbahn, 3,95 m mit Gehsteigen | Q22 S. 184 | A |
| Gasse zwischen Serapeion und Speicherbau | 2,30 m | Q22 | A |
| Durchgang Hafentor | 3,8 m | Q02 | A |
| Hafenkai vor der Hafenhalle | rund 11 m, Marmorplatten, leicht zum Wasser geneigt | Q10 S. 7 | A |

Pflaster: rechteckige Marmorplatten in den freigelegten Hauptstraßen (Q10 S. 10), Kalksteinplatten mit erhöhten Fußwegen östlich des Delphinions (Q08 S. 146). Die meisten Straßen der Südstadt waren wohl ungepflastert (Q21 S. 239, B).

Kanal unter der Ost-West-Straße: 1,50 m breit, 2,85 m tief, Einstiege etwa alle 10 m, Hausanschlüsse 0,60 × 0,60 m (Q10 S. 10; Dezimalstellen aus dem Scan gelesen).

## Mauern und Tore

Umrisse in `stadtmauer.csv`.

- **Südliche Quermauer:** rund 500 m, Türme alle 60 m (Q24-tixi, B). Im Plan sind die Turmräume rund 8 × 8 m groß.
- **Ostmauer:** rund 730 m vom Heiligen Tor zum Löwentor, im Zickzack, 4 bis 5 m stark (Q02, A).
- **Kaletepe:** rund 3,30 m stark. **Humeitepe:** mindestens 3,10 m stark (Q02, A).
- **Tore:** Heiliges Tor (Durchfahrt 3 m), Löwentor (3,13 m), Hafentor am Humeitepe (3 m).
- Höhe, Zinnen und Wehrgang: **Lücke**. Zustand der Mauer kurz vor 260: **Lücke**; die Erneuerung im 3. Jh. spricht für Schäden (Annahme D).

Um 245 noch nicht vorhanden: Notmauer des 3. Jh., justinianische Mauer von 538, Synagoge (4. Jh.), alle Kirchen.

## Häfen und Wasser

- **Löwenhafen:** tiefe Bucht zwischen Kaletepe und Humeitepe, mit zwei Marmorlöwen an der Einfahrt. Die Mündung ließ sich mit einer Kette zwischen zwei Molen sperren (Q14 S. 101, B).
- **Theaterhafen:** westlich vor dem Theater. Bohrungen ergaben nichts Älteres als die Kaiserzeit; er wurde wohl im 1. oder 2. Jh. n. Chr. ausgebaggert (Q15, B).
- **Osthafen:** am Humeitepe, mit Stadtmauer, Tor und Thermen (Q06-humeitepe, A). Q15 (2003) nennt ihn noch eine Möglichkeit.
- Ein vierter Hafen lag wohl nahe dem Athenatempel (Q15, B).
- **Aquädukt:** Bogen am Nymphäum 7 m über dem Gehweg (Q02, A).

Die Küstenlinie der Kaiserzeit steht in `kueste_kaiserzeit.csv` (133 Küstenpunkte, auf 3 m vereinfacht). Die Bearbeiter nennen sie selbst eine Näherung.

## Gelände

Drei Grundlagen im Vergleich:

| Ort | Q05 (2 m, antike Küste) | Copernicus im Repo |
|---|---|---|
| Nullpunkt | 4,0 | 4,4 |
| Bouleuterion | 2,9 | 2,7 |
| Delphinion | 2,4 | 0,8 |
| Prachtstraße, Mitte | 3,4 | 1,6 |
| Kaletepe | 23,2 | 23,9 |
| Humeitepe | 15,9 | 16,8 |
| Löwenhafen | -10 (Meer, gesetzt) | 2,8 |
| Theaterhafen | -10 (Meer, gesetzt) | 4,4 |

- **Empfehlung:** Q05 als Gelände nehmen. Das Copernicus-Raster zeigt heutiges Land, wo in der Antike Wasser war.
- Der Wert -10 m im Meer ist kein Messwert. Am Rand des Löwenhafens fällt Q05 zu früh ab: Die Hafenhalle läge sonst bei -1,7 m. Kai und Halle brauchen eine eigene Höhe (Annahme D, rund 1,5 m).
- Belegte alte Höhen über heutigem Meer: Schichten am Markttor bis 0,97 m (Q14 S. 106, B); Böden der Südstadtthermen 3,0 und 3,5 m (Q20 S. 190 bis 192, A). Q05 zeigt dort 2,7 und 4,7 m.
- Um den Westmarkt ist das Gelände verschüttet: Die Thermen dort stecken rund 3 m tief im Boden (Q06-thermen-am-westmarkt, A).
- **Meeresspiegel um 245:** kein Zahlenwert gefunden. Q15 beschreibt eine Senkung des Mäandergrabens von 0,7 m je 1.000 Jahre. Vorschlag: Wasser bei 0 m lassen (Annahme D).
- Zentrum und Südmarkt stehen auf Auffüllung des 6. Jh. v. Chr. über flachem Meeresboden (Q14 S. 102 bis 107). Das erklärt die Neigung des Markttors um 0,25 m.

## Prüfung von `standort.json` (nur Vorschlag, nichts geändert)

- **Nullpunkt:** liegt am Dionysosheiligtum, rund 130 m nordwestlich des Nordmarkts, also im Stadtzentrum. Er passt.
- **Ausdehnung 1.500 m:** Alle Bauten innerhalb der Mauer liegen im Bereich x -890 bis 590, y -880 bis 680. Der Kalabaktepe liegt noch knapp im Raster. Der Zeytintepe mit dem Aphroditeheiligtum liegt außerhalb.
- **Vorschlag:** Ausdehnung beibehalten, das Raster aber durch Q05 ersetzen, falls die Lizenz (nicht kommerziell) für das Projekt passt. Q05 deckt x -2.900 bis 1.530 und y -1.920 bis 1.380 ab; der Rand im Norden müsste als Meer ergänzt werden.
- **Maßstab:** `tools/new_city.py` rechnet mit 110.574 m je Breitengrad. Bei Milet sind es rund 110.990 m. Nord-Süd-Strecken im Raster sind dadurch 0,4 % zu kurz, das sind 3 m am Südrand der Stadt. Die Tabellen hier nutzen echte Meter.

## Beste Pläne

| Plan | Maßstab | Lizenz | Quelle |
|---|---|---|---|
| Map of Miletus, Vektordaten nach Epochen | Vektor | CC BY-NC-SA 4.0 | Q01 |
| B. F. Weber, Stadtplan, georeferenziert | Raster | Rückfrage bei der Grabung nötig | Q31 |
| W. Bendt, Topographische Karte, Milet II 4 (1968) | 1 : 2.000 | geschützt, nur gedruckt | genannt in [Karten der Grabung](https://www.miletgrabung.uni-hamburg.de/material/karten.html) |
| A. von Gerkan, Stadtplan 1935 | gedruckt | geschützt | Q23 |
