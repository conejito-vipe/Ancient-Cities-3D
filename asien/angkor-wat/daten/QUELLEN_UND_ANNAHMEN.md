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

## Stufe B: zusätzliche Annahmen
- Galerie-Säulen: 0,9 x 0,9 m, 11 m hoch, alle 4,5 m außen vor der Wand (1,5 m Abstand).
- Dachring der Galerie mit 2 m Überstand, 0,8 m stark.
- Treppen Zentralheiligtum: 70° (aus der Datei), Stufenhöhe 0,45 m, 6 m breit, an allen vier Seiten.
- Gesimse an zwei Geschossen, Lotusknospen auf Hauptturm und Ecktürmen (Maße frei gewählt).
- Dvarapalas: vier Figuren an den Enden der Westpassage, 0,7 x 0,7 x 2,0 m plus Kopf.
- Naga-Balustraden: 2,5 m lang, 1,1 m hoch, alle 3 m, ±6,2 m zur Dammachse, nur westlich des Gopura.

## Stufe C: Details und Materialien
- Reliefplatten an der Außengalerie: 0,4 m vor der Wand, 8 m hoch, 3,5 m lang, Lücken bei den Säulen. ANNAHME: Platzhalter ohne echte Motive; die Apsara-Friese sind nicht belegt.
- Nischen mit Devatas: je Geschoss des Hauptturms eine Nische pro Seite, 1,6 m breit, Figur 0,6 x 0,6 x 2,0 m. ANNAHME: Maße frei gewählt, Devatas sind Blöcke mit Kopf.
- Sandsteinabdeckung (0,6 m) auf der Laterit-Umfassung.
- Materialien: PBR-Texturen (Farbe, Rauheit, Normal) mit Farbe aus der Datei getönt. Die Rauheit kommt aus der Textur, nicht aus dem Wert der Datei.

### Texturquellen (ambientCG, CC0 1.0, https://ambientcg.com/)
| Material | Set | Kachel | Farbe aus der Datei |
|---|---|---|---|
| Sandstein (Galerie, Türme, Gopuras) | Bricks084 | 2 m | MAT_SANDSTONE_ANGKOR_GREY |
| Laterit (Umfassung, Kern) | Rock061 | 3 m | MAT_LATERITE_KHMER |
| Stuck (Nischen, Stuck) | Plaster001 | 2 m | MAT_PLASTER_STUCCO_KHMER |
| Reliefplatten | Plaster003 | 2 m (Normal-Stärke 2,5) | Sandstein |
| Vegetation (Umland) | Grass004 | 6 m | MAT_TROPICAL_JUNGLE_FLORA |
| Boden (Tempelhof, Grabensohle) | Ground054 | 8 m | Sandstein |
| Wasser | keine Textur | – | MAT_ANGKOR_MOAT_WATER (Rauheit 0,14) |

Die Texturen liegen als 512-px-Dateien in `modell/tex/`. Das Skript `prepare_textures.py` lädt die Originale neu und speichert den Zwischenstand unter `daten/texturen/_cache/` (nicht im Repo).

## Stufe D: Innenräume (seit 17.12.2026 nach Glaize 1944, Rest Annahme)
- Galerie (Querschnitt, von außen nach innen): Gesamttiefe 9 m (Plan EFEO 1929, gemessen 8,4–9,7 m). Darin: Seitenschiff mit Säulen 0,7 m (ANNAHME 2,5 m breit, 4 m hoch), Hauptsäulen 0,9 m alle 3 m (ANNAHME), Gang 2,45 m (Glaize), Reliefwand 3 m stark (ANNAHME, Rest der 9 m), Wandhöhe 9 m (ANNAHME; die Datei nennt 14 m Galeriehöhe, das passt nicht zu einem 2,45 m breiten Gang). Durchgang 4 m an der Achse jeder Seite.
- Reliefs: 2 m hoch (Glaize), Unterkante 1 m über dem Boden (ANNAHME), auf der Gangseite der Reliefwand.
- Eckpavillons an allen vier Ecken (Plan EFEO 1929), kreuzförmig (Glaize). Arme rund 10 m breit und rund 8,4 m über die Galerie-Außenkante hinaus (Plan, gemessen). ANNAHME: Wände 1 m, Höhe 8 m, Türen 2,5 x 3,5 m, Turm bis 16 m. Reliefplatten nur in SW und NW, Lage nach Glaize; Höhe 4–6 m ANNAHME.
- Zelle im Hauptgeschoss: lichte Weite 5 m (Glaize: höchstens 5 m), Außenmaß 24 m wie bisher, daher Wände 9,5 m (ANNAHME). Tür 2,5 x 3,5 m im Westen (ANNAHME). Decke `Decke_Zelle` im Viewer ausblendbar.

## Korrektur
Stufen B und C hatten drei Türme des Westgopura mit absoluten statt relativen Koordinaten. Sie standen über dem Heiligtum. Behoben in den Stufen B, C und D.

## Stufe D: Relieffoto (ergänzt)
- Foto: „Angkor Wat reliefs (Sept2009j).jpg“, Wikimedia Commons: https://commons.wikimedia.org/wiki/File:Angkor_Wat_reliefs_(Sept2009j).jpg
- Lizenz: CC BY 2.0 (https://creativecommons.org/licenses/by/2.0/), Urheberin Allie Caulfield, Original auf Flickr: https://www.flickr.com/photos/wm_archiv/3936434704/
- Datei: `daten/relief_foto/quelle_angkor_wat_reliefs_sept2009j.jpg` (unverändert). Daraus `modell/tex/relieffoto_*.jpg`: quadratischer Ausschnitt aus der Mitte, 1024 px, entsättigt, Farbe auf den Sandstein-Wert der Datei getönt, Normal-Map aus der Helligkeit (Annahme).
- Verwendung: Reliefplatten der Außengalerie, Kachel 2,5 m. Das Foto wird auf alle Platten gelegt, es zeigt nicht die echte Abfolge der Friese.

## Reliefabfolge (Recherche, nur Eckpavillons belegt)
- Roveda, Vittorio: *Narrative Reliefs from the NW and SW Corner Pavilions of Angkor Wat, Part I*, Dissertation, SOAS London, 1999 (ProQuest 11015903). Nummerierung der Eckpavillon-Reliefs: SW S.1–S.12, NW N.1–N.12. Beispiel: S.1 „Churning of the Ocean of Milk“ am nördlichen Arm, Westwand. Die Arbeit ist urheberrechtlich geschützt; nur die Fakten werden genannt, keine Abbildungen übernommen.
- Galerien der dritten Umfassung (Roveda, Abschnitt 4.2 „The large panels“): acht große Einzelpaneele, Längen als Schätzung der Quelle:
  1. Westliche Galerie, Südflügel: Schlacht von Kurukshetra, ca. 50 m
  2. Südliche Galerie, Westflügel: Historische Prozession, über 100 m
  3. Südliche Galerie, Ostflügel: Himmel und Höllen, ca. 60 m
  4. Östliche Galerie, Südflügel: Quirlen des Milchozeans, ca. 50 m
  5. Östliche Galerie, Nordflügel: Sieg Vishnus über die Asuras, ca. 50 m (16. Jh.)
  6. Nördliche Galerie, Ostflügel: Sieg Krishnas über den Asura Bana, ca. 60 m (16. Jh.)
  7. Nördliche Galerie, Westflügel: Kampf zwischen Devas und Asuras, über 100 m
  8. Westliche Galerie, Nordflügel: Schlacht von Lanka, ca. 50 m
- Zuordnung im Modell (Stufe D, `skripte/build_stufe_d.py`): Jede Galeriewand wird an der Achse in zwei Flügel geteilt. Himmelsrichtungen wie in der Quelle (N = +y, W = -x). Die Platten tragen das Motiv im Objektnamen (`Relief_<Wand>_<Flügel>_<Motiv>_<Nr>`). Alle Platten zeigen weiterhin dasselbe Foto. ANNAHME: Die Flügelgrenze liegt in der Mitte der Galeriewand, nicht an der Quelle.
  - Westwand: Süd = Kurukshetra, Nord = Lanka
  - Südwand: West = Prozession, Ost = Himmel und Höllen
  - Ostwand: Süd = Quirlen des Milchozeans, Nord = Vishnu gegen die Asuras
  - Nordwand: Ost = Bana, West = Deva gegen Asura
- Richtungen geprüft: Wikipedia (en, „Angkor Wat“, Abruf 14.12.2026) nennt Westausrichtung, Westdamm als Haupteingang und dieselbe Wand-Zuordnung der Motive (W: Lanka und Kurukshetra, S: Prozession und Himmel/Höllen, E: Milchozean und Vishnu, N: Bana). Die Teilung in Flügel innerhalb einer Wand ist daraus nicht belegt (Annahme).
- Viewer: Klick auf ein Relief zeigt Wand, Motiv und Plattennummer.
- Widersprüche: Die Längen summieren sich zu rund 520 m, die WMF nennt 49 m Gesamtlänge. Die Quelle nennt die „Churning“-Szene an einer Stelle „unvollendet“, an anderer „aufgegeben“ (Ostseite), listet sie aber als vollständiges Paneel. Die Panelnummern innerhalb einer Wand fehlen.
- Die Liste ist aus Auszügen der Dissertation per automatischer Zusammenfassung übernommen; vor der Verwendung im Modell im PDF prüfen.
- WMF (https://wmf.org/node/13852): Gesamtlänge der Reliefs etwa 49 m; keine Wand- oder Panelangaben.
- Eckpavillons (Stufe D, `Eckpavillon_SW`, `Eckpavillon_NW`): Die Nummern S.01–S.12 und N.01–N.12 stammen aus Roveda 1999 und sind als Platten mit Motivnamen im Modell. ANNAHME: Grundfläche 20 x 20 m, Höhe Galerie + 6 m, Lage an den westlichen Galerieecken; Verteilung je 6 Platten auf Westseite und Außenseite. Roveda nennt die Wand je Platte, nicht die Fläche; die Zuordnung zu den Flächen ist nicht belegt.
- Galeriewände: Die Motive stehen an den Wänden (siehe oben), die Flügelgrenze in der Wandmitte ist Annahme.

## Quellenrecherche 17.12.2026 (Glaize-Maße im Modell umgesetzt, Szenenfotos noch nicht)

### Glaize 1944 (Maße und Lage der Pavillon-Reliefs)
Quelle: Maurice Glaize, *Les monuments du groupe d'Angkor* (1944), englische Online-Fassung: https://www.theangkorguide.com/text/part-two/angkorwat-to-angkorthom/angkorwat.htm. Urheberrecht am Text besteht (Glaize † 1964); nur Fakten übernommen.
- Reliefgalerie (3. Umfassung): 187 x 215 m. Gang 2,45 m breit, mit Gewölbe; glatte Innenwand mit den Reliefs, außen Säulen, davor ein Seitenschiff mit Halbgewölbe auf Säulen. → umgesetzt (vorher 13 m).
- Reliefs: 2 m hoch auf der Rückwand der Galerie, über 1.000 m² ohne die Eckpavillons. → umgesetzt (vorher 8 m).
- Einzellängen: Südgalerie, historische Prozession 90 m; Südgalerie, Ostteil (Himmel und Höllen) 60 m; Ostgalerie, Südteil (Milchozean) fast 50 m.
- Zentralheiligtum: Kammer der Gottheit höchstens 5 m breit. → umgesetzt (vorher 20 m).
- Hauptturm 42 m hoch, 62 m über dem Damm. Galerie der 2. Umfassung 100 x 115 m, 2,45 m breit.
- Eckpavillons: kreuzförmiger Grundriss mit vier Armen, sich kreuzenden Schiffen und Treppen; Reliefs über den vier Türen und an den Wänden der Arme (meist über den Öffnungen). → umgesetzt (vorher Block 20 x 20 m).
- Lage der Pavillon-Reliefs (Glaize-Nummern, andere Zählung als Roveda):
  - SW: 1 über Nordtür (Rama tötet Marica); 2 Nordarm, Ostwand (Govardhana); 3 Nordarm, Westwand (Milchozean); 4 Westarm, Nordwand (Ravana als Chamäleon); 5 über Westtür (Krishna mit dem Mörser); 6 Westarm, Südwand (Ravana schüttelt den Kailasa); 7 Südarm, Westwand (Shiva und Kama); 8 über Südtür (Pralamba, Feuer); 9 Südarm, Ostwand (Valin und Sugriva); 10 Ostarm, Südwand (nicht bestimmt); 11 über Osttür (Opfer für Indra); 12 Ostarm, Nordwand (Wasserfest Dvaravati).
  - NW: 1 über Osttür (Rama und Sugriva); 2 Ostarm, Nordwand (Vishnu auf Ananta); 3 Ostarm, Südwand (Maniparvata); 4 Nordarm, Ostwand (Gespräch im Palast); 5 über Nordtür (Viradha); 6 Nordarm, Westwand (Feuerprobe Sitas); 7 Westarm, Nordwand (Pushpaka); 8 über Westtür (Vibhishana); 9 „Ostarm, Südwand“ laut Text (Sita und Hanuman; doppelt belegt, wohl Westarm); 10 Südarm, Ostwand (nicht bestimmt); 11 über Südtür (Kabandha); 12 „Südarm, Ostwand“ laut Text (Svayamvara; doppelt belegt, wohl Westwand).
- Widerspruch Panellängen geklärt: Die 49 m der WMF-Seite gelten nur für das Milchozean-Relief (Glaize: fast 50 m). Die Summe von rund 520 m bei Roveda passt zu Glaize (über 1.000 m² bei 2 m Höhe).

### Plan der EFEO 1929 (Messung)
- Quelle: *Le temple d'Angkor Vat*, Mémoires archéologiques EFEO II, Paris: G. van Oest 1929, Tafel B „Plan du temple d'Angkor Vat“; Scan der NYPL Digital Collections (https://digitalcollections.nypl.org/items/510d47d9-a889-a3d9-e040-e00a18064a99), vom Nutzer bereitgestellt (490 x 760 px). Rechtsstatus nicht geprüft; der Plan liegt deshalb nicht im Repo, nur die gemessenen Werte.
- Maßstab aus Glaize (187 x 215 m): 289 x 335 px, also rund 0,645 m/px; Seitenverhältnis passt (1,159 gegen 1,150). Messgenauigkeit etwa ±1 px = ±0,65 m.
- Galerieband (3. Umfassung): 13–15 px = 8,4–9,7 m tief. → Ersetzt durch die Messung am Plan von 1969 (siehe unten).
- Eckpavillons: an allen vier Ecken; Armbreite etwa 16 px = 10 m; Vorsprung über die Galerie-Außenkante etwa 13 px = 8,4 m. → Modell übernommen.
- Lage des Heiligtums: Mitte (Terrasse und zweite Galerie) rund 146 px = 94 m von der Ostkante der Reliefgalerie, 121 m von der Westkante. Die Datei ergibt 75 m und 140 m. → Stufen A bis D verschieben die Galerie um 19 m nach Osten (seit dem Umbau der Stufen A–C gleich). Die Hofterrasse AW_05 ragt dadurch im Westen über die Galerie hinaus.
- Gopuras der Nord- und Südgalerie: auf der Achse des Heiligtums (Plan), Vorsprung etwa 18 px = 12 m breit. → Modell: Durchgang an dieser Achse, Reliefs enden 6 m davor.
- Flügellängen damit: Südgalerie West (Prozession) 96,5 m, Ost (Himmel und Höllen) 69,5 m; Glaize nennt 90 m und 60 m. Das Verhältnis passt, die Längen sind im Modell 6–9 m größer (Gopura- und Pavillonbreite nur auf ±1 px genau).
- Die Commons-Kategorien „Reliefs of Angkor Wat by gallery“ ordnen die acht Motive denselben Galerieflügeln zu wie Roveda (Bestätigung der Wandzuordnung).
- Hinweis: Die NYPL bietet den Plan nur in 490 x 760 px an (IIIF-Bilddienst `https://iiif.nypl.org/iiif/3/76812`, Höchstgröße 490 x 760). Eine größere Fassung gibt es dort nicht.

### Plan der EFEO 1969 (Messung, 17.12.2026)
- Quelle: Svamivastu, V.; Maleesee, K.: „The Geometrical Relationship Between Ancient Hindu Technical Treatises and the Planning and Organization of Angkor Wat“. *Buildings* 15 (8), 1210 (2025), https://doi.org/10.3390/buildings15081210, Artikel CC BY 4.0. Abbildung 29 gibt den Plan aus Nafilyan, *Angkor Vat. Description graphique du temple* (EFEO, Mémoires archéologiques 4, 1969) mit Modulraster wieder (2946 x 3907 px). Der Plan selbst ist ein Werk der EFEO; er liegt deshalb nicht im Repo, nur die gemessenen Werte.
- Maßstab: Außenkanten der Galerie 1844 x 2122 px (N–S x O–W); Verhältnis 1,151 gegen 1,150 bei 187 x 215 m, also 0,1014 m/px. Der eingezeichnete Maßstabsbalken ergibt 0,093 m/px und das Raster (2,75 m) 0,098 m/px; beide passen nicht zu 187 x 215 m und wurden nicht verwendet. Die Linien sind unscharf (etwa ±3 px = ±0,3 m).
- Lage des Heiligtums Ost–West: 93,3 m von der Ostkante, 121,9 m von der Westkante. Bestätigt die Werte aus dem Plan von 1929 (94 / 121 m). → Modell unverändert.
- Lage Nord–Süd (neu): Die Tempelachse liegt 96,0 m von der Nordkante und 91,0 m von der Südkante, also 2,5 m südlich der Galeriemitte. Der Artikel nennt im Raster dafür 31 und 29 Module. → Stufen A bis D verschieben die Galerie um 2,5 m nach Norden; die Gopuras der West- und Ostgalerie liegen auf der Tempelachse.
- Galerietiefe, gemessen von der Außenkante an allen vier Seiten: äußere Säulenreihe 1,7–2,4 m, Hauptsäulen 2,7–3,9 m (Mittel 3,2 m), Reliefwand 6,6–7,1 m, Rückseite der Wand 7,1–8,7 m (Mittel 7,9 m), Säulen etwa 0,9 m. → Modell: äußere Säulenreihe 2,0 m (vorher 0,6 m), Wandrückseite 8,0 m (vorher 9,0 m). Reliefwand bleibt bei 6,0 m, damit der Gang 2,45 m breit ist wie bei Glaize; der Plan ergibt rund 2,8 m. Der Unterschied liegt im Rahmen der Unschärfe.
- Eckpavillons: Vorsprung über die Galerie-Außenkante 8,4 m (Osten) und 9,1 m (Norden), mit Treppen. Bestätigt die 8,4 m von 1929. → Modell unverändert.
- Die Messwerte aus dem Plan von 1929 zur Galerietiefe (8,4–9,7 m) sind durch die genauere Messung ersetzt.

### Szenenfotos (eingebaut 17.12.2026)
Vom Nutzer angehängt, Lizenzen auf den Commons-Seiten geprüft; Liste und Zuordnung: `daten/relief_foto/LIZENZEN.md`. Texturen: `skripte/prepare_relief_textures.py` (512 px).
- Devas gegen Asuras: Foto „Agni on a Rhinoceros 0914“ (Gunther). Die Commons-Kategorie dieses Motivs gehört zu „N Gallery, W section. Battle between Devas and Asuras“ (bestätigt).
- Krishna gegen Bana: Foto „Military Orchestra Angkor Wat 0912“ (Gunther, CC BY-SA 4.0) aus der Commons-Kategorie „N Gallery, E section“, als 1920-px-Vorschau geladen.
- „Angkor Wat.- Battle of Devas and Asuras (4)“ (Leclercq) nicht verwendet: Das Bild zeigt Blockmauerwerk und Stil der Bayon-Reliefs; der Dateiname ist zweifelhaft.
- Eckturm-Foto „Awatcornertower01“: zeigt einen Turm der oberen Terrasse, nicht der Umfassung; nicht verwendet.

### Pläne
- Nafilyan, G.: *Angkor Vat. Description graphique du temple*, EFEO, Mémoires archéologiques 4, Paris 1969, 113 Tafeln. Die genaueste Bauaufnahme; nur gedruckt (EFEO Diffusion, 110 €, https://publications.efeo.fr/en/livres/18_angkor-vat), nicht frei online. Für Einzelmaße (Türme, Wände) wäre sie die nächste Quelle.
- Commons, „Angkor Wat map(cs).svg“ (Podzemnik nach Markalexander100), CC BY-SA 3.0 / GFDL: schematischer Plan.
- Commons, „Angkor wat plano v.png“ (3coma14), CC BY-SA 3.0 / GFDL: Skizze; der Autor schreibt selbst, Lage und Maße der Einzelteile seien nicht genau.
- Finot, Goloubew, Marchal u. a.: *Le temple d'Angkor Vat*, Mémoires archéologiques EFEO II, 1929–1932, mit „Plan d'ensemble“ und „Plan du temple“; Scans bei der NYPL Digital Collections (https://digitalcollections.nypl.org/items/510d47d9-a889-a3d9-e040-e00a18064a99). Vermessener Plan, aber die Seite ist aus der Arbeitsumgebung nicht erreichbar, und der Rechtsstatus ist nicht geprüft (in den USA vermutlich gemeinfrei, in Frankreich nicht sicher).

### Fotos je Szene (Wikimedia Commons, Lizenzen geprüft auf den Dateiseiten)
| Motiv | Datei | Lizenz | Urheber |
|---|---|---|---|
| Kurukshetra | 008 Kurukshetra Warrior at Angkor Wat, Cambodia.jpg | CC BY 3.0 | Anandajoti |
| Lanka | Angkor Wat - 101 Battle of Lanka (8580536367).jpg | CC BY 2.0 | Photo Dharma from Penang |
| Prozession | Procession of Suryavarman II Angkor Wat 0873.jpg | CC BY-SA 4.0 | Michael Gunther |
| Himmel und Höllen | Angkor Wat - Heaven and Hell1.jpg | CC BY 2.0 | Peter Pak |
| Milchozean | Awatoceanofmilk01.JPG | CC BY-SA 3.0 / GFDL | Markalexander100 |
| Vishnu gegen die Asuras | Vishnu Defeats the Asuras Angkor Wat 0903.jpg | CC BY-SA 4.0 | Michael Gunther |
| Krishna gegen Bana | Agni on a Rhinoceros 0914.jpg (Ausschnitt der Bana-Szene, Zuordnung nach Szenenkenntnis, nicht durch die Datei belegt) | CC BY-SA 4.0 | Michael Gunther |
| Devas gegen Asuras | Angkor Wat.- Battle of Devas and Asuras (4).jpg | CC BY-SA 4.0 / GFDL | Pierre André Leclercq |
- Die Bilddateien selbst sind aus der Arbeitsumgebung nicht ladbar (upload.wikimedia.org antwortet mit HTTP 429). CC-BY-SA-Fotos verlangen, dass die daraus erzeugten Texturen ebenfalls unter CC BY-SA stehen.
- Ecktürme: Commons „Awatcornertower01.JPG“ (CC BY-SA 3.0 / GFDL) zeigt einen Eckturm; Maße der Umfassungsecken nennt keine der Quellen. In den gelesenen Abschnitten erwähnt Glaize an der äußeren Laterit-Umfassung keine Ecktürme (nicht geprüft für den ganzen Text), nur die Westgopura (235 m Kolonnade) und Gopuras auf den anderen Seiten.

## Nicht in Stufe D (offen)
- Echte Anordnung der Reliefs an den Galeriewänden (welches Motiv an welcher Wand): Braucht Panelpläne oder Bauaufnahmen; die Roveda-Dissertation (Teil II) und der Galerieteil sind noch nicht eingesehen.
- Innenräume aus Plänen: Grundrisse und Maße fehlen.
- Details an den Ecktürmen der Umfassung (nicht modelliert), Abgleich der Maße mit geprüften Quellen.

## German summary (Kurz)
Stufe A: ebenes Gelände auf 65 m (das DEM der Datei ist nicht realistisch), Graben, Umfassung, Galerie, Zentralheiligtum, zwei Gopuras, Damm, Bibliotheken, Platzhalter-Bäume. Annahmen oben. Offen: Höhe des Zentralturms (143 vs. 130 m), Gelände, echte Pläne.
