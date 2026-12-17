import unittest
import argparse
from io import StringIO
from unittest.mock import MagicMock, patch

from rich.console import Console

import cpu_monitor


class CpuMonitorTests(unittest.TestCase):
    def test_sample_uses_same_per_core_sample_for_total(self):
        with patch("cpu_monitor.psutil.cpu_percent", return_value=[10.0, 30.0]) as read:
            snapshot = cpu_monitor.sample_cpu(0.5)

        read.assert_called_once_with(interval=0.5, percpu=True)
        self.assertEqual(snapshot["per_core"], [10.0, 30.0])
        self.assertEqual(snapshot["total"], 20.0)
        self.assertIn("timestamp", snapshot)

    def test_meter_clamps_out_of_range_values(self):
        self.assertEqual(cpu_monitor.meter(-10, 4).plain, "░░░░")
        self.assertEqual(cpu_monitor.meter(140, 4).plain, "████")

    def test_meter_keeps_load_colors_in_truecolor_output(self):
        expected = {
            25: "\x1b[38;2;74;222;128m",
            65: "\x1b[38;2;251;191;36m",
            90: "\x1b[38;2;251;113;133m",
        }
        for value, color_code in expected.items():
            output = StringIO()
            console = Console(
                file=output,
                force_terminal=True,
                color_system="truecolor",
                legacy_windows=False,
            )

            console.print(cpu_monitor.meter(value, 4), end="")

            self.assertIn(color_code, output.getvalue())

    def test_history_chart_has_fixed_size_and_visible_scale(self):
        chart = cpu_monitor.history_chart([0, 25, 50, 75, 100], width=5).plain
        rows = chart.splitlines()

        self.assertEqual(len(rows), 5)
        self.assertTrue(rows[0].startswith("100"))
        self.assertIn("█", rows[0])
        self.assertTrue(rows[-1].startswith("  0"))

    def test_dashboard_contains_total_and_each_core(self):
        snapshot = {
            "timestamp": "2026-12-17T09:00:00+01:00",
            "total": 25.0,
            "per_core": [20.0, 30.0, 25.0],
        }
        console = Console(file=StringIO(), record=True, width=100, color_system=None)

        console.print(cpu_monitor.dashboard(snapshot, [10, 25]))
        output = console.export_text()

        self.assertIn("Gesamtlast", output)
        self.assertIn("Kern 00", output)
        self.assertIn("Kern 02", output)
        self.assertIn("25.0%", output)

    def test_compact_mode_stays_on_one_line(self):
        snapshot = {
            "timestamp": "2026-12-17T09:00:00+01:00",
            "total": 25.0,
            "per_core": [20.0, 30.0, 25.0],
        }

        output = cpu_monitor.compact_line(snapshot).plain

        self.assertNotIn("\n", output)
        self.assertIn("3 Kerne", output)
        self.assertIn("Spitze 30.0%", " ".join(output.split()))

    def test_live_mode_updates_only_the_dashboard_region(self):
        snapshot = {
            "timestamp": "2026-12-17T09:00:00+01:00",
            "total": 25.0,
            "per_core": [20.0, 30.0],
        }
        console = MagicMock(is_terminal=True, width=100, height=40)
        console.update_screen.side_effect = KeyboardInterrupt

        with patch("cpu_monitor.Console", return_value=console), patch(
            "cpu_monitor.sample_cpu", return_value=snapshot
        ):
            result = cpu_monitor.main(["--interval", "0.1"])

        self.assertEqual(result, 0)
        console.screen.assert_called_once_with(hide_cursor=True)
        console.update_screen.assert_called_once()
        self.assertEqual(
            console.update_screen.call_args.kwargs["region"],
            cpu_monitor.Region(0, 0, 100, 40),
        )

    def test_dashboard_frame_overwrites_without_erasing_lines(self):
        output = StringIO()
        console = Console(
            file=output,
            force_terminal=True,
            color_system="truecolor",
            legacy_windows=False,
            width=80,
            height=24,
        )
        snapshot = {
            "timestamp": "2026-12-17T09:00:00+01:00",
            "total": 25.0,
            "per_core": [20.0, 30.0],
        }

        with console.screen(hide_cursor=True):
            console.update_screen(
                cpu_monitor.dashboard(snapshot, [20, 25]),
                region=cpu_monitor.Region(0, 0, 80, 24),
            )

        self.assertNotIn("\x1b[2K", output.getvalue())

    def test_interval_rejects_values_below_minimum(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            cpu_monitor.parse_interval("0.05")
        with self.assertRaises(argparse.ArgumentTypeError):
            cpu_monitor.parse_interval("nan")
        self.assertEqual(cpu_monitor.parse_interval("0.5"), 0.5)


if __name__ == "__main__":
    unittest.main()
