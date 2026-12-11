"""Tests for Markdown output."""

import io
import unittest
from contextlib import redirect_stdout

from gh_awards.cli import format_markdown_table, main
from gh_awards.data import BADGES, badge_by_key


class MarkdownOutputTests(unittest.TestCase):
    def test_table_has_header_and_one_row_per_badge(self):
        table = format_markdown_table(BADGES)
        lines = table.splitlines()
        self.assertEqual(lines[0], "| Badge | Tiers | Self-earnable |")
        self.assertEqual(len(lines), len(BADGES) + 2)

    def test_tiered_and_single_level_cells(self):
        table = format_markdown_table([badge_by_key("pull-shark"), badge_by_key("yolo")])
        self.assertIn("2 / 16 / 128 / 1024", table)
        self.assertIn("single level", table)

    def test_cli_markdown_flag(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(["list", "--markdown"])
        self.assertEqual(code, 0)
        self.assertIn("| Badge | Tiers | Self-earnable |", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
