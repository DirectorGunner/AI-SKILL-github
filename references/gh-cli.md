# GitHub CLI (gh)

Driving GitHub from the terminal. Covers `gh` authentication, the core command groups, and `gh api`
for raw REST/GraphQL calls.

**When this applies:** scripting or performing GitHub actions from a shell — auth, repos, PRs, issues,
runs/workflows, releases, secrets/variables, or any endpoint via `gh api`.

## Authentication

- `gh auth login` (interactive), `gh auth status`, `gh auth token`, `gh auth setup-git`,
  `gh auth refresh`, `gh auth switch`, `gh auth logout`.
- Non-interactive auth reads `GH_TOKEN` (or `GITHUB_TOKEN`) from the environment.

```
gh auth login
echo "$TOKEN" | gh auth login --with-token
```

## Core command groups

- `gh repo` — create, clone, fork, view, list, edit, set-default, sync, rename, delete, …
- `gh pr` — create, list, view, diff, checkout, checks, review, ready, merge, comment, close, reopen,
  edit, update-branch, …
- `gh issue` — create, list, view, status, comment, close, reopen, edit, develop, transfer, pin, …
- `gh run` — list, view, watch, rerun, cancel, download, delete.
- `gh workflow` — list, view, run, enable, disable.
- `gh release` — create, list, view, download, upload, edit, delete, delete-asset.
- `gh secret`, `gh variable`, `gh cache`, `gh label`, `gh gist`, `gh browse`, `gh search`,
  `gh codespace`, `gh extension`, `gh config`, `gh alias`.

```
gh pr create --base main --head feature --title "Add parser" --body "Fixes #123"
gh run watch
gh release create v1.2.0 --notes "..." ./dist/*.zip
```

## Raw API access with gh api

`gh api <endpoint>` calls REST (or GraphQL) using your `gh` auth. Useful flags: `-X`/`--method`,
`-f`/`--raw-field` (string field), `-F`/`--field` (typed field), `-H`/`--header`, `--paginate`
(follow pagination), `--jq` (filter with a jq expression).

```
gh api 'repos/{owner}/{repo}/issues' --paginate --jq '.[].number'
gh api -X POST 'repos/{owner}/{repo}/issues' -f title=Bug -f body=Details
gh api graphql -f query='query { viewer { login } }'
```

`-f` or `-F` selects POST by default; use `--method GET` when sending query parameters to a GET
endpoint. GraphQL `--paginate` needs a `$endCursor` variable and `pageInfo` fields in the query.
Examples below the authentication section use POSIX-shell quoting; quote brace-containing endpoint
arguments when the calling shell interprets braces. See [rest-api](rest-api.md) and [graphql-api](graphql-api.md).

## Operational cautions

- **Don't** hardcode tokens — let `gh` use `GH_TOKEN`/`GITHUB_TOKEN` from the environment.
- **Don't** use `-f` for non-string values that must be typed (numbers/booleans/arrays) — use `-F`.
- **Don't** forget `--paginate` when a list endpoint spans multiple pages.

- **Do** prefer `gh` over hand-rolled `curl` for authenticated GitHub calls.
- **Do** script reviews/merges with `gh pr review`/`gh pr merge`.
- **Don't** assume a subcommand exists — `gh <command> --help` lists the authoritative subcommands and
  flags.

## Related

[repositories](repositories.md) · [pull-requests](pull-requests.md) · [rest-api](rest-api.md) · [actions-runners-and-features](actions-runners-and-features.md)
