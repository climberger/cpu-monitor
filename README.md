# CPU Monitor

A lightweight Python CLI dashboard for monitoring CPU usage. It displays total
usage, per-core usage, and a live chart of recent measurements.

## Features

- Live dashboard with colored usage bars and a history chart
- Usage breakdown for each logical CPU core
- Configurable sampling interval
- Compact output for narrow terminals and redirected output
- Single-sample and JSON output for scripts
- Colors are automatically disabled for non-interactive output

## See It in Action

<p align="center">
  <img src="assets/cpu-monitor-dashboard.png" alt="CPU Monitor live dashboard showing overall and per-core usage" width="100%">
</p>

<p align="center"><em>Live CPU usage with a rolling per-core breakdown.</em></p>

## Requirements

- Python 3.8 or later
- Windows, macOS, or Linux

## Installation

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On Unix-like shells:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

## Usage

Start the live dashboard:

```sh
python cpu_monitor.py
```

Set the sampling interval to half a second:

```sh
python cpu_monitor.py --interval 0.5
```

Display a single dashboard sample or output a measurement as JSON:

```sh
python cpu_monitor.py --once
python cpu_monitor.py --json
```

Available options:

| Option | Description |
| --- | --- |
| `-i`, `--interval SECONDS` | Sampling interval of at least 0.1 seconds; defaults to 1 second |
| `--once` | Display one dashboard sample and exit |
| `--json` | Output one measurement as JSON and exit |
| `--compact` | Use compact single-line output instead of the dashboard |
| `--no-color` | Disable colors |
| `-h`, `--help` | Show help |

When output is piped or redirected, the program automatically switches to a
plain line per measurement. The JSON object contains `timestamp`, `total`, and
`per_core`.

## Tests

```sh
python -m unittest discover -s tests -v
```
