# Troja: Recherche für das 3D-Modell, Übersicht

Stand: 24.12.2026. Nur Recherche, noch kein Modell. Konfidenz: A Grabungspublikation oder Behörde, B Fachliteratur oder Museum, C Wikipedia oder Reiseseite, D Annahme. Quellen-IDs (Q01 …) stehen in [`quellen.csv`](quellen.csv).

## Zeitschnitt (Vorschlag, Entscheidung beim Nutzer)

**Empfehlung: um 1300 v. Chr., Ende von Troja VI Spät (Phase VIh), kurz vor der Zerstörung.** Gründe:

- Burgmauer, drei Türme und die großen Häuser stehen gleichzeitig. Die Türme VI h und VI i kamen erst in Phase VIh dazu (Q08).
- Es ist der Stand mit den besten Plänen: Dörpfelds Tafel V zeigt alle Mauern von Troja VI im Maßstab 1:800 mit 20-m-Netz und Höhenzahlen, gemeinfrei (Q01).
- Um die Burg lag eine Unterstadt mit Felsgraben, Toren und Palisade (Q03, Q05, Q07).
- Es ist die Stadt, die man mit der Ilias verbindet, und passt zum Text in `city.json`.

Schwäche: Vom Aufgehenden ist wenig bekannt. Die Mitte der Burg wurde später abgetragen, dort bleibt jede Ergänzung Annahme.

**Alternative: Ilion um 150 n. Chr.**, nach den Bauten unter Hadrian: Athena-Tempel mit Hallenhof, Bouleuterion, Odeion, großes Theater, Stadtmauer von 3,3 km. Nachteil: Straßenraster, Agora und Häuser sind nur teilweise zugänglich veröffentlicht. Der Reiz „Troja“ fehlt dann weitgehend.

**Zwischenlösung:** Troja VIIa (um 1200 v. Chr.) hat mit dem Terrassenhaus den besten Grundriss der Unterstadt, aber eine kleinteilig überbaute Burg.

Beide Hauptstände sind je Bau in `bauwerke.csv` markiert (Spalten `um_1300_v`, `um_150_n`).

## Was vorliegt

| Datei | Inhalt |
|---|---|
| [`bauwerke.csv`](bauwerke.csv) | 46 Einträge mit Koordinaten, Achse, Maßen, Höhen, Dach, Bauzeit |
| [`gebaeude_umrisse.csv`](gebaeude_umrisse.csv) | Eckpunkte von 19 Bauten und ihren Räumen, aus Tafel V und VII abgegriffen |
| [`burgmauer.csv`](burgmauer.csv) | Außen- und Innenkante der Burgmauer, dazu die ergänzte Nordseite |
| [`graben_unterstadt.csv`](graben_unterstadt.csv) | Verlauf beider Verteidigungsgräben, drei Durchgänge |
| [`stadtmauer_ilion.csv`](stadtmauer_ilion.csv) | Stadtmauer der Alternative Ilion |
| [`hoehenpunkte.csv`](hoehenpunkte.csv) | 19 antike Bodenhöhen, verglichen mit dem heutigen Gelände |
| [`stadtplan_gelaende.md`](stadtplan_gelaende.md) | Stadtplan, Mauern, Tore, Wege, Küste, Prüfung von `standort.json` |
| [`innenraeume_wohnen.md`](innenraeume_wohnen.md) | Innenräume, Haustypen, Dichte |
| [`materialien_ausstattung.md`](materialien_ausstattung.md) | Stein, Lehmziegel, Texturen, Ausstattung, Pflanzen, Licht, Rekonstruktionen |
| [`widersprueche_luecken.md`](widersprueche_luecken.md) | Widersprüche, Lücken, Annahmen |
| [`offene_downloads.md`](offene_downloads.md) | Dateien, die der Nutzer selbst laden müsste |
| [`plan_auslesen.py`](plan_auslesen.py) | erzeugt Umrisse, Burgmauer, Gräben und Stadtmauer |

## Wichtigster Fund

Die Grabungspublikation von 1902 ist **vollständig gemeinfrei** und liegt bei archive.org mit allen Farbtafeln: [Band 1](https://archive.org/details/trojaundilionerg01dorp), [Band 2 mit Tafeln](https://archive.org/details/trojaundilionerg02dorp). Das 20-m-Netz der Tafeln ist dasselbe, das die Tübinger Grabung bis heute nutzt. Dadurch passen Dörpfelds Burg und der moderne Grabenplan (Q05) in ein Koordinatensystem.

Kontrolle der Auswertung: Der gemessene Saal von VI A hat 11,2 × 8,9 m, Dörpfeld nennt 11,55 × 9,10 m. Die Stadtmauer von Ilion misst im Plan 3.300 m und umschließt 61,5 ha; der Text nennt „rund 3300 m“ und „mehr als 60 Hektare“.

## Kerndaten

| Angabe | Wert | Quelle | Konfidenz |
|---|---|---|---|
| Umfang der Burgmauer | rund 540 m, davon rund 330 m erhalten | Q01 S. 112 | A |
| Fläche der Burg | 1,8 ha (Q06), 2 bis 3 ha (Q03); aus dem Plan bis zur Maueraußenkante 2,3 ha | Q06; Q03 S. 620; Q01 | B |
| Mauer Ost: Unterbau | rund 6 m hoch, oben 4,60 bis 5,00 m dick, Böschung rund 1 zu 3 | Q01 S. 116 f. | A |
| Obermauer aus Stein | 1,80 bis 2,00 m dick, noch fast 2 m hoch | Q01 S. 117 | A |
| Nordostbastion | rund 18 m breit, Steinunterbau 9 m hoch | Q01 S. 147 | A |
| Pfeilerhaus | 27,75 × 12,57 m | Q07 S. 1106 | A |
| Unterstadt | 25 bis 35 ha mit 5.000 bis 6.000 Menschen (untere Schätzung) | Q03 S. 620 | A, umstritten |
| Graben | 4 bis 4,2 m breit, 1 bis 2 m tief, rund 1 km lang | Q03 S. 616; Q05; Q07 | A |
| Entfernung zum Meer um 1300 v. Chr. | rund 1 km, unsicher | Q12; Q11 | C |

## Größte Lücken

1. **Höhen über dem Steinunterbau**: Obermauer, Türme, Häuser, Zinnen. Kein einziger Wert ist erhalten.
2. **Burgmitte und Nordmauer**: vollständig verloren.
3. **Unterstadt**: weniger als 5 % ausgegraben. Kein vollständiger Hausgrundriss der Phase VI Spät war zugänglich.
4. **Pfeilerhaus**: nur Außenmaß und Beschreibung. Der Plan steht in Blegen, Troy III (1953).
5. **Küstenlinie**: nur kleinmaßstäbliche Karten, keine Vektordaten.
6. **Farben**: außer einem Stück blauem Wandputz (VIIa) nichts belegt.

## Vorschlag für die ersten Modellstufen (nicht umgesetzt)

- Stufe A: Gelände mit tieferer Ebene und Bucht, Burgmauer aus `burgmauer.csv`, Terrassen, Häuser als Volumen, Graben mit Palisade.
- Stufe B: Süd- und Osttor, Nordostbastion mit Brunnen, Häuser VI A bis VI M. Hier sind die Belege am dichtesten.
- Stufe C: Westviertel und Unterstadt nach dem Muster der belegten Hausgrößen, als Annahme gekennzeichnet.

Fortschritt Troja: Rechercheauftrag rund 88 % (der Rest hängt an den offenen Downloads), Gesamtprojekt rund 13 % (eigene Schätzung).
