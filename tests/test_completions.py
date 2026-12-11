"""Tests for shell completion scripts."""

import io
import unittest
from contextlib import redirect_stdout

from gh_awards.cli import main
from gh_awards.completions import SHELLS, script_for


class CompletionTests(unittest.TestCase):
    def test_every_shell_has_a_script(self):
        for shell in SHELLS:
            script = script_for(shell)
            self.assertIn("gh-awards", script)

    def test_bash_mentions_key_flags(self):
        script = script_for("bash")
        self.assertIn("--markdown", script)
        self.assertIn("complete", script)

    def test_powershell_registers_completer(self):
        self.assertIn("Register-ArgumentCompleter", script_for("powershell"))

    def test_unknown_shell_raises(self):
        with self.assertRaises(ValueError):
            script_for("fish")

    def test_cli_prints_script(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(["completion", "bash"])
        self.assertEqual(code, 0)
        self.assertIn("_gh_awards", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
