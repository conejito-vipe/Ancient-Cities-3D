# Rechercheauftrag für eine neue Stadt

Ziel: alle Informationen sammeln, die für den Nachbau der Stadt als begehbares 3D-Modell nötig sind (Standard: Ephesos). In diesem Schritt nur Recherche, noch kein Modell.

## Regeln

- Arbeit nur im Ordner der Stadt: `<kontinent>/<stadt>/daten/recherche/`. Andere Ordner, `docs/`, `site/` und `tools/` bleiben unberührt; `tools/build_site.py` nicht ausführen (parallel laufen Chats für andere Städte).
- Nur belegbare Angaben. Jede Zahl bekommt Quelle mit Link und Konfidenz: A (Grabungspublikation, Behörde), B (Fachliteratur, Museum), C (Wikipedia, Reiseseite), D (Annahme). Nichts erfinden; Lücken als Lücke eintragen.
- Bei Widersprüchen haben Behördenangaben Vorrang; der Widerspruch wird trotzdem notiert.
- Seiten mit Captcha, Login oder Bezahlschranke nicht umgehen. Solche Dateien mit Link in `offene_downloads.md` sammeln, damit der Nutzer sie herunterladen und anhängen kann.
- Urheberrechtlich geschützte Pläne und Bilder nicht ins Repo legen; Link, Messwerte und Lizenz genügen. Freie Bilder (CC0, CC BY, CC BY-SA, gemeinfrei) nur verlinken, mit Urheber und Lizenz.

## Zu recherchieren

1. **Zeitschnitt:** Welcher Zeitraum ist am besten belegt und lohnt den Nachbau? Vorschlag mit Begründung und Alternative.
2. **Stadtplan:** Ausdehnung, Straßenraster, Straßenbreiten, Viertel, Mauern und Tore, Häfen, Wasserläufe. Beste verfügbare Pläne mit Maßstab und Lizenz.
3. **Bauwerke:** Liste nach Bedeutung mit ID, Name (Deutsch, Englisch), Lage (Koordinaten WGS84), Ausrichtung, Länge, Breite, Höhe, Säulenordnung, -zahl, -höhe und -durchmesser, Dachform, Bauzeit, Erhaltungszustand.
4. **Innenräume:** Bauten mit belegtem Grundriss und Maßen der Räume.
5. **Wohnbebauung:** Haustypen, Grundrisse, Geschosse, Dichte.
6. **Gelände:** antike Bodenhöhe, Küstenlinie, Flusslauf und spätere Veränderungen gegenüber heute (das Repo enthält nur das heutige Copernicus-Gelände).
7. **Materialien und Farben:** Steinarten, Ziegel, Putz, Bemalung, Pflaster; passende CC0-Texturen (ambientCG, Poly Haven).
8. **Ausstattung:** Statuen, Brunnen, Altäre, Inschriften, Straßenmobiliar mit belegtem Standort.
9. **Vegetation und Licht:** belegte Pflanzen, Sonnenstand für den Zeitschnitt.
10. **Vorhandene Rekonstruktionen:** 3D-Modelle, Scans, Laserdaten mit Lizenz.

## Ergebnis in `daten/recherche/`

- `00_uebersicht.md`: Kurzfassung, empfohlener Zeitschnitt, wichtigste Lücken
- `bauwerke.csv`: Tabelle zu Punkt 3 mit Spalten für Quelle und Konfidenz
- `stadtplan_gelaende.md`, `materialien_ausstattung.md`, `innenraeume_wohnen.md`
- `quellen.csv`: ID, Titel, Link, Art, Lizenz, Konfidenz, Abrufdatum
- `widersprueche_luecken.md`, `offene_downloads.md`

Danach `daten/standort.json` prüfen: Liegt der Nullpunkt im Stadtzentrum und reicht die Ausdehnung? Änderungsvorschlag nur notieren.

Zum Schluss committen (Commit-Text zuerst Englisch, Quellen nennen) und nach `main` pushen; bei Ablehnung `git fetch` und `git rebase origin/main`. Schlägt der Push wegen fehlender Rechte fehl, die Dateien im Chat senden. Im Chat auf Deutsch kurz berichten: empfohlener Zeitschnitt, was gut belegt ist, größte Lücken, Dateien zum Herunterladen, Fortschritt in Prozent.
