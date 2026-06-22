# GitHub Actions: Runners and Features

Where jobs run and the built-in features they use. Covers runners, the `GITHUB_TOKEN`, caching,
artifacts, and reusable workflows.

**When this applies:** choosing a runner, scoping the workflow token, speeding builds with a cache,
sharing files between jobs, or factoring shared logic into a reusable workflow.

## Runners

`runs-on` selects the runner: GitHub-hosted labels (`ubuntu-latest`, `windows-latest`,
`macos-latest`) or self-hosted runners by label. Run steps inside a Docker image with `container:`,
and attach sidecar services (databases, etc.) with `services:`.

## The GITHUB_TOKEN

GitHub auto-creates a `GITHUB_TOKEN` for each run; read it as `secrets.GITHUB_TOKEN` or via the
`github.token` context. It **expires when the job finishes**. Scope it with `permissions` (each scope
`read`/`write`/`none`; workflow shortcuts `read-all`/`write-all`/`{}`). Pass it explicitly to actions
(`with:`) or scripts (`env:`, commonly `GH_TOKEN` for the `gh` CLI).

```yaml
permissions:
  contents: read
  pull-requests: write
steps:
  - run: gh pr comment "$NUMBER" --body "built"
    env:
      GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

## Caching

`actions/cache@v4` restores/saves dependency directories. Inputs: `path` (required), `key` (required,
≤ 512 chars, often `hashFiles('package-lock.json')`), `restore-keys` (prefix fallback, most→least
specific), `enableCrossOsArchive` (default `false`); output `cache-hit` (true on exact-key match).
Caches are branch-scoped (current/default/base-for-PR), limited to **10 GB per repository**, and
unused caches expire after **7 days** (LRU eviction). Many `setup-*` actions offer built-in caching.

```yaml
- uses: actions/cache@v4
  with:
    path: ~/.npm
    key: npm-${{ hashFiles('package-lock.json') }}
    restore-keys: npm-
```

## Artifacts

`actions/upload-artifact` and `actions/download-artifact` share files between jobs and make them
downloadable after the run (distinct from caching). Pin each to a major version tag.

- **upload** inputs: `name` (default `artifact`), `path` (required; file/dir/glob), `if-no-files-found`
  (`warn`/`error`/`ignore`, default `warn`), `retention-days` (1–90; `0` = repository default),
  `compression-level` (0–9, default `6`), `overwrite` (default `false`), `include-hidden-files`
  (default `false`). v4+ artifacts are immutable — re-uploading the same `name` needs `overwrite: true`.
- **download** inputs: `name` (omit to download all run artifacts), `path` (destination, default
  `$GITHUB_WORKSPACE`), `pattern` (glob over artifact names), `merge-multiple` (default `false`), and
  `github-token` / `repository` / `run-id` for cross-run/cross-repo downloads.

```yaml
- uses: actions/upload-artifact   # pin to a major version tag
  with: { name: dist, path: dist/, retention-days: 7 }
```

## Reusable workflows

Define one with `on: workflow_call:` (declaring `inputs`, `secrets`, `outputs`). Call it from a job:

```yaml
jobs:
  call:
    uses: octo-org/repo/.github/workflows/build.yml@main   # or ./.github/workflows/build.yml
    with: { config-path: .github/labeler.yml }
    secrets: inherit
```

Read its results via `needs.<job>.outputs.<name>`. Nesting is limited to **10 levels** with no loops.

## Edge cases / anti-patterns

- **Don't** rely on the default token scope — set least-privilege `permissions:`; the token dies at
  job end.
- **Don't** confuse caching with artifacts: cache = restore dependencies fast; artifacts = pass/keep
  outputs.
- **Don't** float reusable-workflow refs on a mutable branch for security-sensitive callers — pin a
  SHA/tag.

## Do / Don't

- **Do** key caches on a lockfile hash with a `restore-keys` prefix fallback.
- **Do** use `secrets: inherit` to forward secrets to a trusted reusable workflow.
- **Don't** exceed the 10 GB repo cache budget with unbounded keys.

## Related

`actions-workflow-syntax.md` · `actions-events-and-contexts.md` · `authentication-and-security.md` · `gh-cli.md`
