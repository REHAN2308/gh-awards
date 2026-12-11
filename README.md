# gh-awards

A tiny, dependency-free command-line tool for tracking GitHub achievement badges.

GitHub hands out cosmetic achievement badges (Quickdraw, YOLO, Pull Shark, and
friends) for certain kinds of activity. This tool keeps the requirements in one
place and can check some of your progress against the public GitHub API.

## Why

The badge rules are scattered across blog posts and profile pages. `gh-awards`
gives you:

- a single, readable list of every badge and its tiers;
- a `check` command that reports progress toward the ones that can be measured
  from public data;
- a clear distinction between badges you can earn yourself and badges that
  depend on other people.

## Install

`gh-awards` uses only the Python standard library, so there is nothing to install:

```console
$ git clone https://github.com/REHAN2308/gh-awards.git
$ cd gh-awards
$ python -m gh_awards list
```

Python 3.9 or newer is required.

## Usage

List every badge:

```console
$ python -m gh_awards list
```

Check progress for a user:

```console
$ python -m gh_awards check octocat
```

Set `GITHUB_TOKEN` to raise the API rate limit:

```console
$ set GITHUB_TOKEN=ghp_xxx   # Windows
$ export GITHUB_TOKEN=ghp_xxx # macOS / Linux
$ python -m gh_awards check octocat
```

Both commands support machine-readable JSON:

```console
$ python -m gh_awards list --json
$ python -m gh_awards check octocat --json
```

`list` can also emit a Markdown table, handy for READMEs:

```console
$ python -m gh_awards list --markdown
```

Filter the catalog to what you can realistically earn:

```console
$ python -m gh_awards list --self-earnable
$ python -m gh_awards list --needs-others
$ python -m gh_awards list --tiered
```

`check` can cache API responses so repeated runs don't burn rate limit:

```console
$ python -m gh_awards check octocat --cache        # 300 second TTL
$ python -m gh_awards check octocat --cache 3600   # custom TTL
```

Defaults can live in `~/.gh-awards.json`:

```json
{
  "token": "ghp_xxx",
  "cache_ttl": 3600
}
```

Override the location with `check --config PATH` or `GH_AWARDS_CONFIG`.

Tokens are resolved in this order: `--token`, then `GITHUB_TOKEN` / `GH_TOKEN`,
then the `token` key in the config file.

> Storing a token here is convenient but keep the file private (`chmod 600`).

## Shell completion

`gh-awards` can print completion scripts for bash, zsh and PowerShell:

```console
$ gh-awards completion bash > ~/.gh-awards.bash   # then source it
$ gh-awards completion zsh > "${fpath[1]}/_gh-awards"
$ gh-awards completion powershell | Out-String | Invoke-Expression
```

## Documentation

- [Usage guide](docs/usage.md) — every command and flag
- [Contributing](CONTRIBUTING.md) — local setup and guidelines

## Development

Run the tests with:

```console
$ python -m unittest discover -s tests -t .
```

The `-t .` flag keeps the repository root on `sys.path` so the `gh_awards`
package can be imported without installing it first.

Measure coverage with:

```console
$ pip install -e .[dev]
$ coverage run -m unittest discover -s tests -t .
$ coverage report
```

## License

MIT
