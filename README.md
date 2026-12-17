# CPU Monitor

Ein leichtgewichtiges Python-CLI-Dashboard für die aktuelle CPU-Auslastung. Es
zeigt die Gesamtauslastung, einzelne logische Kerne und einen Verlauf der letzten
Messungen in einer Live-Ansicht.

## Funktionen

- Live-Dashboard mit farbigen Auslastungsbalken und Verlaufsgrafik
- Anzeige der Auslastung pro logischem CPU-Kern
- Anpassbares Messintervall
- Kompakte Textausgabe für schmale Terminals und Weiterleitungen
- Einzelmessung und JSON-Ausgabe für Skripte
- Farben werden in nicht-interaktiven Ausgaben automatisch deaktiviert

## Voraussetzungen

- Python 3.8 oder neuer
- Windows, macOS oder Linux

## Installation

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

In einer Unix-Shell:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

## Verwendung

Live-Dashboard starten:

```sh
python cpu_monitor.py
```

Das Messintervall auf eine halbe Sekunde setzen:

```sh
python cpu_monitor.py --interval 0.5
```

Eine einzelne Dashboard-Ausgabe anzeigen oder eine Messung als JSON ausgeben:

```sh
python cpu_monitor.py --once
python cpu_monitor.py --json
```

Weitere Optionen:

| Option | Beschreibung |
| --- | --- |
| `-i`, `--interval SEKUNDEN` | Messintervall ab 0,1 Sekunden; Standard ist 1 Sekunde |
| `--once` | Eine Messung als Dashboard ausgeben und beenden |
| `--json` | Eine Messung als JSON ausgeben und beenden |
| `--compact` | Kompakte Einzeilen-Ansicht statt des Dashboards |
| `--no-color` | Farben deaktivieren |
| `-h`, `--help` | Hilfe anzeigen |

In einer Pipe oder bei umgeleiteter Ausgabe wechselt das Programm automatisch
zu einer schlichten Zeile pro Messung. Mit `--json` enthält das Objekt
`timestamp`, `total` und `per_core`.

## Tests

```sh
python -m unittest discover -s tests -v
```
