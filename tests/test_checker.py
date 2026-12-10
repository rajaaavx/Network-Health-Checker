
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

from src.checker import build_ping_command, check_host, save_report


class TestNetworkHealthChecker(unittest.TestCase):

    def test_empty_host(self):
        with self.assertRaises(ValueError):
            check_host("")

    @patch("src.checker.subprocess.run")
    @patch("src.checker.platform.system", return_value="Windows")
    def test_host_up(self, mock_system, mock_run):
        mock_run.return_value = Mock(
            returncode=0,
            stdout="Reply from 127.0.0.1: time=2ms",
            stderr=""
        )

        result = check_host("127.0.0.1")

        self.assertEqual(result["status"], "UP")
        self.assertEqual(result["latency_ms"], 2.0)

    @patch("src.checker.subprocess.run")
    @patch("src.checker.platform.system", return_value="Windows")
    def test_host_down(self, mock_system, mock_run):
        mock_run.return_value = Mock(
            returncode=1,
            stdout="Request timed out.",
            stderr=""
        )

        result = check_host("192.0.2.1")

        self.assertEqual(result["status"], "DOWN")
        self.assertIsNone(result["latency_ms"])

    @patch("src.checker.platform.system", return_value="Windows")
    def test_ping_command_windows(self, mock_system):
        self.assertEqual(
            build_ping_command("a.com"), ["ping", "-n", "1", "-w", "2000", "a.com"]
        )

    @patch("src.checker.platform.system", return_value="Linux")
    def test_ping_command_unix(self, mock_system):
        self.assertEqual(build_ping_command("a.com"), ["ping", "-c", "1", "a.com"])

    def test_save_report_writes_header_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "report.csv"
            with patch("src.checker.REPORT_FILE", report):
                save_report({"host": "a.com", "status": "UP", "latency_ms": 1.0})
                save_report({"host": "b.com", "status": "DOWN", "latency_ms": None})

            with report.open(encoding="utf-8") as file:
                rows = list(csv.DictReader(file))

        self.assertEqual([r["host"] for r in rows], ["a.com", "b.com"])
        self.assertEqual(rows[1]["latency_ms"], "")


if __name__ == "__main__":
    unittest.main()
