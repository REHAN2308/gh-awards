# Contributing to gh-awards

Thanks for taking a look! This project is intentionally small and
dependency-free, which keeps contributing straightforward.

## Set up a development environment

```console
$ python -m venv .venv
$ .venv\Scripts\activate        # Windows
$ source .venv/bin/activate     # macOS / Linux
$ pip install -e .[dev]
```

## Run the checks

```console
$ python -m unittest discover -s tests -t .
$ coverage run -m unittest discover -s tests -t . && coverage report
$ ruff check .
```

All three should pass before you open a pull request.

## Guidelines

- **Standard library only.** The runtime package must not add dependencies.
- **One change per pull request.** Keep diffs focused so they are easy to
  review and revert.
- **Test new behaviour.** Add or extend tests under `tests/`. Bug fixes should
  include a regression test.
- **Match the surrounding style.** Four-space indentation, type hints on public
  functions, and short docstrings. `ruff` enforces formatting and import order.
- **Keep output encoding-safe.** Badge emoji must not crash legacy consoles
  (see `_configure_output`).

## Adding a badge

1. Append a `Badge` entry to `BADGES` in `gh_awards/data.py`.
2. Set `tiers` and `unit` if the badge has levels.
3. Set `self_earnable=False` if it depends on other people or a retired program.
4. Add a case to `tests/test_data.py` if the badge has unusual behaviour.

## Reporting bugs

Open an issue with the command you ran, the output, and your Python version
(`python --version`). If the problem is API-related, include the HTTP status if
you have it.
