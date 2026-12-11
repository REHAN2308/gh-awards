"""Tests for the on-disk response cache."""

import tempfile
import unittest
from pathlib import Path

from gh_awards import cache


class CacheTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_missing_entry_returns_none(self):
        self.assertIsNone(cache.load("k", self.dir, ttl=60))

    def test_round_trip(self):
        cache.save("k", {"hello": "world"}, self.dir)
        self.assertEqual(cache.load("k", self.dir, ttl=60), {"hello": "world"})

    def test_expired_entry_is_ignored(self):
        cache.save("k", [1, 2, 3], self.dir)
        self.assertIsNone(cache.load("k", self.dir, ttl=-1))

    def test_clear_removes_entries(self):
        cache.save("a", 1, self.dir)
        cache.save("b", 2, self.dir)
        self.assertEqual(cache.clear(self.dir), 2)
        self.assertIsNone(cache.load("a", self.dir, ttl=60))

    def test_clear_missing_dir(self):
        self.assertEqual(cache.clear(self.dir / "nope"), 0)

    def test_default_cache_dir_is_under_user_dirs(self):
        self.assertIn("gh-awards", str(cache.default_cache_dir()))


if __name__ == "__main__":
    unittest.main()
