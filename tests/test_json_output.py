"""Tests for JSON output."""

import io
import json
import unittest
from contextlib import redirect_stdout

from gh_awards.cli import main
from gh_awards.data import badge_by_key, badge_to_dict


def run_cli(argv):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = main(argv)
    return code, buffer.getvalue()


class JsonOutputTests(unittest.TestCase):
    def test_list_json_is_valid(self):
        code, output = run_cli(["list", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(output)
        self.assertEqual(len(payload), 8)
        self.assertEqual(payload[0]["key"], "quickdraw")

    def test_badge_to_dict_tiers_are_lists(self):
        payload = badge_to_dict(badge_by_key("pull-shark"))
        self.assertEqual(payload["tiers"], [2, 16, 128, 1024])
        self.assertTrue(payload["self_earnable"])

    def test_badge_to_dict_marks_external_badges(self):
        payload = badge_to_dict(badge_by_key("starstruck"))
        self.assertFalse(payload["self_earnable"])


if __name__ == "__main__":
    unittest.main()
