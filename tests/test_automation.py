import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.automation import check_hosts, load_hosts, main


class TestAutomation(unittest.TestCase):

    def test_load_hosts_skips_blank_and_comments(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hosts.txt"
            path.write_text("# header\na.com\n\n  b.com  # inline\n", encoding="utf-8")
            self.assertEqual(load_hosts(path), ["a.com", "b.com"])

    @patch("src.automation.check_host", side_effect=lambda h: {"host": h})
    def test_check_hosts_checks_each(self, mock_check):
        self.assertEqual(check_hosts(["a", "b"]), [{"host": "a"}, {"host": "b"}])

    def test_main_without_args_fails(self):
        self.assertEqual(main([]), 1)

    def test_main_missing_file_fails(self):
        self.assertEqual(main(["does-not-exist.txt"]), 1)


if __name__ == "__main__":
    unittest.main()
