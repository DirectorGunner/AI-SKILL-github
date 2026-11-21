# Pull Requests

Proposing, reviewing, and merging changes. Covers `gh pr`, the three merge methods, reviews and
CODEOWNERS, draft PRs, and linking issues.

**When this applies:** opening or reviewing a pull request, choosing how to merge, gating merges with
required reviews/checks, or auto-closing issues from a PR.

Before planning, editing, testing, or preparing a PR for a repository the user does not own or maintain, read the [upstream contribution policy](upstream-contributions.md). It defines the pre-edit scope, protected maintainer surfaces, minimality review, and owner-controlled publication boundary.

## Working with PRs via gh

- `gh pr create`: open a PR (`--base`, `--head`, `--title`, `--body`, `--draft`, `--reviewer`).
- `gh pr list`, `gh pr view`, `gh pr diff`, `gh pr checkout <n>`, `gh pr checks`, `gh pr status`.
- `gh pr review` (`--approve`, `--request-changes`, `--comment`), `gh pr ready` (un-draft),
  `gh pr merge`, `gh pr comment`, `gh pr edit`, `gh pr close`/`reopen`.

```
gh pr create --base main --head feature --title "Add parser" --body "Fixes #123"
gh pr merge 42 --squash --delete-branch
```

## Merge methods

Three methods, each enabled/disabled per repository:

| Method | What it does | Flag |
| --- | --- | --- |
| Merge commit | adds all PR commits to base via a merge commit (`--no-ff`); non-linear history | `--merge` |
| Squash and merge | combines all PR commits into **one** commit on base; streamlined history | `--squash` |
| Rebase and merge | replays each PR commit onto base with **new SHAs**; no merge commit; linear | `--rebase` |

Squash yields a single consolidated commit; rebase keeps the individual commits, linearized. Rebase
merging cannot proceed through conflicts or "unsafe" rebases.

## Reviews, CODEOWNERS, drafts

When the base branch requires reviews (see [repositories](repositories.md)), a PR needs the configured number of
approvals before merging; **Require review from Code Owners** pulls reviewers from a `CODEOWNERS`
file (paths → owners). **Draft** pull requests cannot be merged — mark ready with `gh pr ready`.
Auto-merge merges automatically once all required reviews and status checks pass.

```
# .github/CODEOWNERS
/src/api/   @org/api-team
*.md        @org/docs
```

## Linking issues

A PR targeting the default branch can close an issue on merge when its description or a commit
message contains a closing keyword and issue reference:
`close`, `closes`, `closed`, `fix`, `fixes`, `fixed`, `resolve`, `resolves`, `resolved`: e.g.
`Fixes #123`. Reference any issue/PR inline with `#<number>`.

## Operational cautions

- **Don't** expect a **Draft** PR to merge — it's blocked until marked ready.
- **Don't** mix up squash vs rebase: squash = one commit, rebase = many commits replayed.
- **Don't** assume `Fixes #123` works from any text — it must be in the PR description or a commit on
  the PR, and the PR must merge into the default branch.

- **Do** put `Fixes #<n>` in the PR body to close the tracking issue on merge.
- **Do** use `CODEOWNERS` to route required reviews automatically.
- **Don't** force a merge method the repo has disabled — check the repo's allowed methods first.

## Related

[repositories](repositories.md) · [issues-and-projects](issues-and-projects.md) · [gh-cli](gh-cli.md) · [actions-events-and-contexts](actions-events-and-contexts.md)
