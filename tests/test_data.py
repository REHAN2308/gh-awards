"""Tests for the static badge data and tier helpers."""

import unittest

from gh_awards.data import BADGES, badge_by_key, level_for, next_threshold


class BadgeDataTests(unittest.TestCase):
    def test_keys_are_unique(self):
        keys = [badge.key for badge in BADGES]
        self.assertEqual(len(keys), len(set(keys)))

    def test_lookup_returns_badge(self):
        badge = badge_by_key("pull-shark")
        self.assertEqual(badge.name, "Pull Shark")
        self.assertEqual(badge.tiers, (2, 16, 128, 1024))

    def test_unknown_key_raises(self):
        with self.assertRaises(KeyError):
            badge_by_key("not-a-badge")

    def test_badges_without_tiers_are_single_level(self):
        quickdraw = badge_by_key("quickdraw")
        self.assertEqual(quickdraw.tiers, ())


class TierTests(unittest.TestCase):
    tiers = (2, 16, 128, 1024)

    def test_below_first_threshold_is_zero(self):
        self.assertEqual(level_for(0, self.tiers), 0)
        self.assertEqual(level_for(1, self.tiers), 0)

    def test_each_threshold_levels_up(self):
        self.assertEqual(level_for(2, self.tiers), 1)
        self.assertEqual(level_for(15, self.tiers), 1)
        self.assertEqual(level_for(16, self.tiers), 2)
        self.assertEqual(level_for(128, self.tiers), 3)
        self.assertEqual(level_for(5000, self.tiers), 4)

    def test_next_threshold(self):
        self.assertEqual(next_threshold(0, self.tiers), 2)
        self.assertEqual(next_threshold(2, self.tiers), 16)
        self.assertIsNone(next_threshold(1024, self.tiers))
        self.assertIsNone(next_threshold(2000, self.tiers))


if __name__ == "__main__":
    unittest.main()
