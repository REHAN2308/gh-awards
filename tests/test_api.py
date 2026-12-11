"""Tests for the GitHub REST client error mapping and caching."""

import io
import json
import tempfile
import unittest
import urllib.error
from unittest import mock

from gh_awards import api


def http_error(code, message):
    return urllib.error.HTTPError("https://api.github.com", code, message, {}, None)


class ErrorMappingTests(unittest.TestCase):
    def test_404_is_reported_as_not_found(self):
        with mock.patch("urllib.request.urlopen", side_effect=http_error(404, "Not Found")):
            with self.assertRaises(api.GitHubError) as raised:
                api.get_json("/users/ghost")
        self.assertIn("not found", str(raised.exception))

    def test_403_mentions_rate_limit(self):
        with mock.patch("urllib.request.urlopen", side_effect=http_error(403, "Forbidden")):
            with self.assertRaises(api.GitHubError) as raised:
                api.get_json("/users/octocat")
        self.assertIn("rate limit", str(raised.exception))

    def test_other_http_errors_include_status(self):
        with mock.patch("urllib.request.urlopen", side_effect=http_error(500, "Boom")):
            with self.assertRaises(api.GitHubError) as raised:
                api.get_json("/users/octocat")
        self.assertIn("500", str(raised.exception))

    def test_network_errors_are_wrapped(self):
        with mock.patch(
            "urllib.request.urlopen",
            side_effect=urllib.error.URLError("offline"),
        ):
            with self.assertRaises(api.GitHubError) as raised:
                api.get_json("/users/octocat")
        self.assertIn("network error", str(raised.exception))


class CacheIntegrationTests(unittest.TestCase):
    def test_successful_response_is_cached(self):
        with tempfile.TemporaryDirectory() as cache_dir:
            body = io.BytesIO(json.dumps({"login": "octocat"}).encode("utf-8"))
            with mock.patch("urllib.request.urlopen", return_value=body):
                first = api.get_json("/users/octocat", cache_dir=cache_dir, ttl=60)
            self.assertEqual(first["login"], "octocat")

            with mock.patch(
                "urllib.request.urlopen",
                side_effect=AssertionError("cache should avoid the network"),
            ):
                second = api.get_json("/users/octocat", cache_dir=cache_dir, ttl=60)
            self.assertEqual(second, first)

    def test_cache_disabled_uses_network_each_time(self):
        calls = []

        def fake_urlopen(request, timeout=30):
            calls.append(request.full_url)
            return io.BytesIO(b'{"login": "octocat"}')

        with mock.patch("urllib.request.urlopen", side_effect=fake_urlopen):
            api.get_json("/users/octocat")
            api.get_json("/users/octocat")
        self.assertEqual(len(calls), 2)


class SearchHelpersTests(unittest.TestCase):
    def test_merged_pull_requests_reads_total_count(self):
        body = io.BytesIO(b'{"total_count": 7, "items": []}')
        with mock.patch("urllib.request.urlopen", return_value=body):
            self.assertEqual(api.fetch_merged_pull_requests("octocat"), 7)

    def test_max_repo_stars_picks_the_maximum(self):
        body = io.BytesIO(
            json.dumps(
                [{"stargazers_count": 3}, {"stargazers_count": 42}, {}]
            ).encode("utf-8")
        )
        with mock.patch("urllib.request.urlopen", return_value=body):
            self.assertEqual(api.fetch_max_repo_stars("octocat"), 42)


if __name__ == "__main__":
    unittest.main()
