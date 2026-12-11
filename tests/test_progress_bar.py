"""Tests for the ASCII progress bar."""

import unittest

from gh_awards.cli import _bar_target, render_bar
from gh_awards.data import badge_by_key


class RenderBarTests(unittest.TestCase):
    def test_empty_bar(self):
        self.assertEqual(render_bar(0, 16), "\u2591" * 20)

    def test_full_bar(self):
        self.assertEqual(render_bar(16, 16), "\u2588" * 20)

    def test_partial_bar(self):
        bar = render_bar(8, 16)
        self.assertEqual(bar.count("\u2588"), 10)
        self.assertEqual(len(bar), 20)

    def test_over_target_is_clamped(self):
        self.assertEqual(render_bar(100, 16), "\u2588" * 20)

    def test_zero_target_is_full(self):
        self.assertEqual(render_bar(0, 0), "\u2588" * 20)


class BarTargetTests(unittest.TestCase):
    def test_uses_next_threshold(self):
        badge = badge_by_key("pull-shark")
        self.assertEqual(_bar_target(5, badge), 16)

    def test_maxed_uses_last_tier(self):
        badge = badge_by_key("pull-shark")
        self.assertEqual(_bar_target(5000, badge), 1024)


if __name__ == "__main__":
    unittest.main()
