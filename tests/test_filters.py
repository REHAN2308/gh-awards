"""Tests for catalog filters."""

import io
import json
import unittest
from contextlib import redirect_stdout

from gh_awards.cli import main
from gh_awards.data import BADGES, select_badges


def run_cli(argv):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = main(argv)
    return code, buffer.getvalue()


class SelectBadgeTests(unittest.TestCase):
    def test_no_filters_returns_all(self):
        self.assertEqual(select_badges(BADGES), list(BADGES))

    def test_self_earnable_filter(self):
        selected = select_badges(BADGES, self_earnable=True)
        self.assertTrue(selected)
        self.assertTrue(all(badge.self_earnable for badge in selected))

    def test_needs_others_filter(self):
        selected = select_badges(BADGES, self_earnable=False)
        self.assertTrue(selected)
        self.assertTrue(all(not badge.self_earnable for badge in selected))

    def test_tiered_filter(self):
        selected = select_badges(BADGES, tiered=True)
        self.assertTrue(all(badge.tiers for badge in selected))

    def test_filters_combine(self):
        selected = select_badges(BADGES, self_earnable=True, tiered=True)
        keys = [badge.key for badge in selected]
        self.assertEqual(keys, ["pull-shark", "pair-extraordinaire"])


class FilterCliTests(unittest.TestCase):
    def test_json_filter_is_respected(self):
        code, output = run_cli(["list", "--json", "--self-earnable", "--tiered"])
        self.assertEqual(code, 0)
        keys = [badge["key"] for badge in json.loads(output)]
        self.assertEqual(keys, ["pull-shark", "pair-extraordinaire"])

    def test_mutually_exclusive_earner_flags(self):
        with self.assertRaises(SystemExit):
            run_cli(["list", "--self-earnable", "--needs-others"])


if __name__ == "__main__":
    unittest.main()
