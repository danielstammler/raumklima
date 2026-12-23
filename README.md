# Raumklima & Heizung

Website zu den Loxone-Klimadaten: Ist- und Solltemperaturen aller Räume als Hausschnitt, Verlauf je
Raum, Heatmaps für Soll-Abweichung, Luftfeuchte und Ventilöffnung. Funktioniert auf Handy und PC,
hell und dunkel.

**Live:** <https://danielstammler.github.io/raumklima/>

## Daten

Seit 23.12.2026 kommen die Daten aus der Loxone-Datenbank (SQLite in WSL). Die Ausfuhr
`raumklima-ausfuhr` schreibt sie alle 10 Minuten auf den Zweig
[`daten`](https://github.com/danielstammler/raumklima/tree/daten):

| Datei | Inhalt |
|---|---|
| `stand.json` | Zeitpunkt der neuesten Messung (klein, die Seite fragt ihn alle 5 Minuten ab) |
| `daten.json` | alle Tabellen als CSV-Text mit denselben Spalten wie früher im Google Sheet: 30 Tage, die letzten 3 Tage alle 10 Minuten, davor stündlich |

Der Zweig `daten` beginnt jeden Tag neu (force-push), seine Historie ist bedeutungslos. Bis
23.12.2026, 13:10 kamen die Daten aus dem Google Sheet „loxone_climate“; die Seite kann den Weg
noch (`RK_CONFIG.dataUrl = ''`), das Sheet wird aber nicht mehr fortgeschrieben.

## Dateien

| Datei | Zweck |
|---|---|
| `src/page.html` | Quelltext der Seite (HTML, CSS, JavaScript) |
| `build.py` | baut daraus die fertigen Seiten |
| `docs/index.html` | **die Live-Website** (von GitHub Pages ausgeliefert): lädt die Daten vom Zweig `daten` und prüft alle 5 Minuten auf neue Werte |
| `dist/artifact.html` | Variante mit eingebettetem Datenstand (für das claude.ai-Artifact, dort sind externe Abrufe gesperrt) |

## Neu bauen

```bash
python3 build.py              # docs/index.html
python3 build.py --snapshot   # dist/artifact.html mit dem aktuellen Stand vom Zweig daten
```

## Öffentlich bereitstellen

`docs/index.html` ist eine einzelne statische Datei ohne Server-Logik. Sie läuft über GitHub Pages
(Branch `main`, Ordner `/docs`). Nach einer Änderung `python3 build.py` ausführen, committen und
pushen; GitHub veröffentlicht sie nach etwa einer Minute.

Die Seite setzt `noindex`, damit Suchmaschinen sie nicht aufnehmen. Seite und Daten sind
öffentlich: Wer den Link kennt, kann beides lesen.

## Annahmen

- „Im Soll“ = Ist-Temperatur höchstens 0,5 K vom Sollwert entfernt.
- Modus-Bezeichnungen kommen aus der Tabelle `codebook`, Raum- und Stellantriebsnamen aus `controllers` und `actuators`.
- Zeiträume ab 7 Tagen zeigen ältere Werte stündlich (die letzten 24 Std weiterhin alle 10 Min), damit die Seite auch bei großen Datenmengen schnell bleibt.
