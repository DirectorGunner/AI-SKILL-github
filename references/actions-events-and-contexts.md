# GitHub Actions: Events and Contexts

What triggers a workflow and the data available to it. Covers trigger events and activity types,
contexts, and `${{ }}` expressions.

**When this applies:** choosing or filtering triggers, reading run data (refs, event payload, matrix),
gating steps with `if:`, or wiring outputs between jobs.

## Events and activity types

- `push`, `pull_request` (default activity types `opened`, `synchronize`, `reopened`; also `closed`,
  `ready_for_review`; does not run when the PR has a merge conflict).
- `pull_request_target` — uses the base repository's default-branch context. Token permissions
  and event policies control access; privileged runs must not execute untrusted fork code.
- `workflow_dispatch` (manual, with `inputs`), `workflow_call` (reusable), `workflow_run`
  (`completed`, `requested`, `in_progress`).
- `schedule` (POSIX `cron`, 5-minute minimum; runs on the latest commit of the default branch).
- `release` (`published`, `created`, `edited`, `prereleased`, `released`, …), `issues`,
  `issue_comment` (`created`, `edited`, `deleted`), `create`, `delete`, `fork`, `label`, `milestone`,
  `deployment`, `registry_package`, `repository_dispatch`, `page_build`.

Many events (`delete`, `fork`, `issues`, `label`, …) only trigger when the workflow file exists on the
**default branch**.

This trigger fragment belongs at workflow root:

```yaml
on:
  pull_request:
    types: [opened, reopened, synchronize]
  schedule:
    - cron: '0 2 * * *'
```

## Contexts

Read run data through contexts: `github`, `env`, `vars`, `job`, `jobs`, `steps`, `runner`, `secrets`,
`strategy`, `matrix`, `needs`, `inputs`. Common members:

- `github.sha`, `github.ref`, `github.ref_name`, `github.event_name`, `github.actor`,
  `github.repository`, `github.run_id`, `github.run_number`, `github.workflow`, `github.token`,
  `github.event` (full webhook payload).
- `runner.os` (`Linux`/`Windows`/`macOS`), `runner.arch` (`X86`/`X64`/`ARM`/`ARM64`), `runner.temp`,
  `runner.tool_cache`.
- `vars.*` (repo/org/environment variables), `secrets.*`, `needs.<job>.outputs.*`,
  `steps.<id>.outputs.*`, `matrix.<key>`.

## Expressions

Wrap expressions in `${{ }}`; access members by property (`github.sha`) or index (`github['sha']`).

This condition is a step/job field, not a complete workflow:

```yaml
if: ${{ github.event_name == 'push' && github.ref == 'refs/heads/main' }}
```

## Operational cautions

- **Don't** run untrusted fork code under `pull_request_target` with a write token — it's a common
  security pitfall.
- **Don't** expect a `schedule` to run off a non-default branch — it uses the default branch's latest
  commit.
- **Don't** read `github.event` fields without checking `github.event_name` — payloads differ per
  event.

- **Do** scope triggers with `types`/`paths` to avoid wasteful runs.
- **Do** pass data between jobs via `outputs` + `needs.<job>.outputs`.
- **Don't** print `secrets.*` to logs.

## Related

[actions-workflow-syntax](actions-workflow-syntax.md) · [actions-runners-and-features](actions-runners-and-features.md) · [pull-requests](pull-requests.md) · [gh-cli](gh-cli.md)
