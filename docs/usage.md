# Usage

`gh-awards` has three subcommands: `list`, `check`, and `completion`.

## list

Print the badge catalog.

```console
$ python -m gh_awards list
```

Output formats:

| Flag | Output |
|---|---|
| `--json` | JSON array of badge objects |
| `--markdown` | GitHub-flavoured Markdown table |

Filters:

| Flag | Effect |
|---|---|
| `--self-earnable` | only badges you can earn without other people |
| `--needs-others` | only badges that need other people or a retired program |
| `--tiered` | only badges that have multiple tiers |

`--json`/`--markdown` and `--self-earnable`/`--needs-others` are each mutually
exclusive pairs; filters can be combined with either output format.

## check

Report measurable progress for a user.

```console
$ python -m gh_awards check octocat
```

Options:

| Flag | Effect |
|---|---|
| `--json` | emit a JSON summary |
| `--cache [SECONDS]` | cache responses for SECONDS (default 300) |
| `--config PATH` | use a specific config file |
| `--token TOKEN` | supply a token explicitly |

`check` currently measures **Pull Shark** (merged pull requests authored) and
**Starstruck** (stars on the user's best repository). Quickdraw, YOLO and Galaxy
Brain are not exposed by the REST API and must be checked on your profile.

## completion

Print a completion script for your shell.

```console
$ python -m gh_awards completion bash
$ python -m gh_awards completion zsh
$ python -m gh_awards completion powershell
```

## Configuration

Defaults are read from `~/.gh-awards.json` (override with `--config` or the
`GH_AWARDS_CONFIG` environment variable):

```json
{
  "token": "ghp_xxx",
  "cache_ttl": 3600
}
```

Token precedence, highest first:

1. `--token`
2. `GITHUB_TOKEN`
3. `GH_TOKEN`
4. `token` in the config file

## Exit codes

| Code | Meaning |
|---|---|
| `0` | success |
| `1` | API or network error |
| `2` | invalid command-line usage |
