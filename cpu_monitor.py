import argparse
import json
import math
import os
import statistics
import sys
from collections import deque
from datetime import datetime

import psutil
from rich import box
from rich.console import Console, Group
from rich.panel import Panel
from rich.region import Region
from rich.table import Table
from rich.text import Text


ACCENT = "#67e8f9"
BACKGROUND = "#111827"
MUTED = "#94a3b8"


def parse_interval(value):
    try:
        interval = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("muss eine Zahl sein") from exc
    if not math.isfinite(interval) or interval < 0.1:
        raise argparse.ArgumentTypeError("muss endlich und mindestens 0,1 Sekunden sein")
    return interval


def sample_cpu(interval):
    per_core = psutil.cpu_percent(interval=interval, percpu=True)
    if not per_core:
        raise RuntimeError("Es konnten keine CPU-Kernwerte ermittelt werden.")
    return {
        "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
        "per_core": per_core,
        "total": statistics.fmean(per_core),
    }


def meter(value, width=28):
    value = max(0.0, min(100.0, value))
    filled = round(width * value / 100)
    if value < 50:
        color = "#4ade80"
    elif value < 80:
        color = "#fbbf24"
    else:
        color = "#fb7185"
    result = Text()
    result.append("█" * filled, style=color)
    result.append("░" * (width - filled), style="#334155")
    return result


def history_chart(values, width=32):
    if width <= 0:
        return Text()
    samples = list(values)[-width:]
    samples = [None] * (width - len(samples)) + samples
    chart = Text()
    for level in (100, 75, 50, 25):
        chart.append(f"{level:>3} ┤", style=MUTED)
        for value in samples:
            if value is not None and value >= level:
                chart.append("█", style=ACCENT)
            else:
                chart.append("·", style="#334155")
        chart.append("\n")
    chart.append("  0 └" + "─" * width, style=MUTED)
    return chart


def dashboard(snapshot, history, interval=1.0, width=100):
    summary = Table.grid(expand=True, padding=(0, 1))
    summary.add_column(style="bold white", width=12)
    summary.add_column(justify="right", width=7)
    summary.add_column(ratio=1)
    summary.add_row(
        "Gesamtlast",
        Text(f"{snapshot['total']:5.1f}%", style="bold white"),
        meter(snapshot["total"], 36),
    )
    summary.add_row(
        "Verlauf",
        Text(f"{len(history) * interval:g} s", style=MUTED),
        history_chart(history),
    )

    core_grid = Table.grid(expand=True, padding=(0, 1))
    core_columns = max(1, min(4, width // 38))
    for _ in range(core_columns):
        core_grid.add_column(ratio=1)
    core_rows = []
    for index, value in enumerate(snapshot["per_core"]):
        color = "#4ade80" if value < 50 else "#fbbf24" if value < 80 else "#fb7185"
        cell = Table.grid(expand=True, padding=(0, 1))
        cell.add_column(width=8, style=MUTED)
        cell.add_column(width=7, justify="right")
        cell.add_column(ratio=1)
        cell.add_row(
            f"Kern {index:02d}",
            Text(f"{value:5.1f}%", style=color),
            meter(value, 16),
        )
        core_rows.append(cell)
    for index in range(0, len(core_rows), core_columns):
        row = core_rows[index:index + core_columns]
        row.extend(Text("") for _ in range(core_columns - len(row)))
        core_grid.add_row(*row)

    header = Text(" CPU MONITOR ", style=f"bold {ACCENT}")
    timestamp = Text(
        f"Aktualisiert {snapshot['timestamp']}  ·  Strg+C zum Beenden",
        style=MUTED,
    )
    return Group(
        Panel(
            summary,
            title=header,
            title_align="left",
            border_style=ACCENT,
            box=box.ROUNDED,
            padding=(1, 2),
            style=f"on {BACKGROUND}",
        ),
        Panel(
            core_grid,
            title=Text(f" {len(snapshot['per_core'])} logische Kerne ", style=f"bold {ACCENT}"),
            title_align="left",
            border_style="#334155",
            box=box.ROUNDED,
            padding=(1, 2),
            style=f"on {BACKGROUND}",
        ),
        timestamp,
    )


def compact_line(snapshot):
    peak = max(snapshot["per_core"])
    line = Text(
        f"{snapshot['timestamp']}  CPU {snapshot['total']:5.1f}%  "
    )
    line.append_text(meter(snapshot["total"], 16))
    line.append(f"  {len(snapshot['per_core'])} Kerne  Spitze {peak:5.1f}%")
    return line


def json_snapshot(snapshot):
    print(json.dumps(snapshot, ensure_ascii=False))


def main(argv=None):
    if os.name == "nt" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="Live-Dashboard für Gesamt- und Kern-Auslastung der CPU."
    )
    parser.add_argument(
        "-i",
        "--interval",
        type=parse_interval,
        default=1.0,
        metavar="SEKUNDEN",
        help="Mess- und Aktualisierungsintervall (mindestens 0,1; Standard: 1)",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Eine Messung ausgeben und beenden",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Eine einzelne Messung als JSON ausgeben",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="Kompakte Einzeilen-Ansicht statt Dashboard",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Farben deaktivieren",
    )
    args = parser.parse_args(argv)
    if os.name == "nt" and sys.stdout.isatty():
        os.system("")
        console = Console(no_color=args.no_color, legacy_windows=False)
    else:
        console = Console(no_color=args.no_color)

    try:
        if args.json:
            json_snapshot(sample_cpu(args.interval))
            return 0

        if args.once:
            snapshot = sample_cpu(args.interval)
            if args.compact:
                console.print(compact_line(snapshot))
            else:
                console.print(
                    dashboard(snapshot, [snapshot["total"]], args.interval, console.width)
                )
            return 0

        if not console.is_terminal:
            while True:
                snapshot = sample_cpu(args.interval)
                console.print(compact_line(snapshot))

        history = deque(maxlen=60)
        with console.screen(hide_cursor=True):
            while True:
                snapshot = sample_cpu(args.interval)
                history.append(snapshot["total"])
                view = (
                    compact_line(snapshot)
                    if args.compact
                    else dashboard(snapshot, history, args.interval, console.width)
                )
                console.update_screen(
                    view,
                    region=Region(0, 0, console.width, console.height),
                )
    except KeyboardInterrupt:
        if console.is_terminal:
            console.print("\n[dim]Beendet.[/dim]")
        return 0
    except (OSError, psutil.Error, RuntimeError) as exc:
        print(f"Fehler beim Lesen der CPU-Auslastung: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
