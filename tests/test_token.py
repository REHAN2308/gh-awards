"""Tests for token precedence."""

import unittest

from gh_awards.config import resolve_token


class ResolveTokenTests(unittest.TestCase):
    def test_cli_wins(self):
        token = resolve_token("cli", {"token": "cfg"}, {"GITHUB_TOKEN": "env"})
        self.assertEqual(token, "cli")

    def test_env_beats_config(self):
        token = resolve_token(None, {"token": "cfg"}, {"GITHUB_TOKEN": "env"})
        self.assertEqual(token, "env")

    def test_gh_token_is_used(self):
        token = resolve_token(None, {}, {"GH_TOKEN": "gh"})
        self.assertEqual(token, "gh")

    def test_config_is_fallback(self):
        self.assertEqual(resolve_token(None, {"token": "cfg"}, {}), "cfg")

    def test_none_when_nothing_set(self):
        self.assertIsNone(resolve_token(None, {}, {}))


if __name__ == "__main__":
    unittest.main()
