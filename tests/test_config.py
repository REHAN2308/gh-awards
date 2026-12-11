"""Tests for config loading."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gh_awards import config


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, payload):
        path = self.dir / "config.json"
        path.write_text(payload, encoding="utf-8")
        return path

    def test_missing_file_returns_empty(self):
        self.assertEqual(config.load_config(self.dir / "absent.json"), {})

    def test_malformed_json_returns_empty(self):
        path = self.write("{not json")
        self.assertEqual(config.load_config(path), {})

    def test_non_object_returns_empty(self):
        path = self.write("[1, 2, 3]")
        self.assertEqual(config.load_config(path), {})

    def test_valid_config_round_trip(self):
        path = self.write(json.dumps({"cache_ttl": 60, "token": "x"}))
        loaded = config.load_config(path)
        self.assertEqual(loaded["cache_ttl"], 60)
        self.assertEqual(config.get(loaded, "token"), "x")

    def test_get_default(self):
        self.assertEqual(config.get({}, "missing", 7), 7)

    def test_env_override_changes_default_path(self):
        target = self.dir / "custom.json"
        with mock.patch.dict(os.environ, {"GH_AWARDS_CONFIG": str(target)}):
            self.assertEqual(config.default_config_path(), target)


if __name__ == "__main__":
    unittest.main()
