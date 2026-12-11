"""Tests for the CLI formatting helpers."""

import unittest

from gh_awards.cli import format_badge, format_progress
from gh_awards.data import badge_by_key


class FormatBadgeTests(unittest.TestCase):
    def test_single_level_badge(self):
        text = format_badge(badge_by_key("yolo"))
        self.assertIn("YOLO", text)
        self.assertIn("single level", text)

    def test_tiered_badge_lists_thresholds(self):
        text = format_badge(badge_by_key("pull-shark"))
        self.assertIn("2 / 16 / 128 / 1024", text)

    def test_non_self_earnable_note(self):
        text = format_badge(badge_by_key("starstruck"))
        self.assertIn("depends on other people", text)


class FormatProgressTests(unittest.TestCase):
    def test_below_first_tier(self):
        text = format_progress(badge_by_key("pull-shark"), 1)
        self.assertIn("1/2", text)
        self.assertIn("locked", text)

    def test_reached_tier(self):
        text = format_progress(badge_by_key("pull-shark"), 2)
        self.assertIn("bronze", text)
        self.assertIn("next tier at 16", text)

    def test_maxed_badge(self):
        text = format_progress(badge_by_key("pull-shark"), 2048)
        self.assertIn("maxed", text)


if __name__ == "__main__":
    unittest.main()
