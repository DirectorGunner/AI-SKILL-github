# GitHub Actions: Workflow Syntax

The structure of a workflow file: top-level keys, triggers, jobs, and steps. Covers the YAML schema
under `.github/workflows/*.yml`.

**When this applies:** authoring or editing a workflow file — choosing triggers, defining jobs and
steps, setting permissions/concurrency, or configuring a build matrix.

## File shape

A workflow lives in `.github/workflows/` and has these **top-level keys**: `name`, `run-name`, `on`,
`permissions`, `env`, `defaults`, `concurrency`, `jobs`.

```yaml
name: CI
on:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm ci && npm test
```

## Triggers (`on`)

Common events: `push`, `pull_request`, `pull_request_target`, `workflow_dispatch`, `schedule`
(POSIX cron, 5-minute minimum), `workflow_call`, `workflow_run`. Filter with `branches` /
`branches-ignore`, `tags` / `tags-ignore`, `paths` / `paths-ignore`, and `types`. You cannot combine
a filter with its `*-ignore` counterpart. See `actions-events-and-contexts.md`.

## Jobs

Each job under `jobs.<job_id>` accepts: `name`, `needs` (dependencies), `runs-on`, `permissions`,
`environment`, `concurrency`, `if`, `strategy` (`matrix`, `fail-fast`, `max-parallel`), `steps`,
`uses` (call a reusable workflow), `with`, `secrets`, `outputs`, `env`, `defaults`,
`timeout-minutes`, `continue-on-error`, `container`, `services`.

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        node: [18, 20, 22]
    steps:
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node }}
```

## Steps

Each step accepts: `id`, `if`, `name`, `uses`, `run`, `shell` (`bash`, `pwsh`, `python`, `sh`, `cmd`,
`powershell`), `with`, `env`, `working-directory`, `continue-on-error`. Use `uses: owner/repo@version`
to run an action or `run:` for shell commands.

## Permissions

`permissions` (workflow- or job-level) scopes the `GITHUB_TOKEN`. Each scope takes `read`, `write`, or
`none`; workflow-level shortcuts are `read-all`, `write-all`, and `{}`. Scopes include `contents`,
`issues`, `pull-requests`, `packages`, `actions`, `id-token`, `checks`, `deployments`, `statuses`,
`pages`, `security-events`. See `actions-runners-and-features.md`.

## Edge cases / anti-patterns

- **Don't** combine `branches` with `branches-ignore` (or `paths`/`paths-ignore`) — pick one.
- **Don't** rely on default token permissions; set least-privilege `permissions:` explicitly.
- **Don't** confuse a step's `uses` (run an action) with a job's `uses` (call a reusable workflow).

## Do / Don't

- **Do** pin actions by version/SHA in `uses` (`actions/checkout@v4`).
- **Do** set `concurrency` to cancel superseded runs on a branch/PR.
- **Don't** put secrets in `run:` echo — pass via `env:` from `secrets.*`.

## Related

`actions-events-and-contexts.md` · `actions-runners-and-features.md` · `gh-cli.md` · `repositories.md`
