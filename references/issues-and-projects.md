# Issues and Projects

Tracking work with issues and planning it with Projects. Covers issues (labels, milestones,
templates/forms), issue↔PR linking, and Projects v2 (fields, views, automations).

**When this applies:** creating or organizing issues, authoring issue templates/forms, linking issues
to pull requests, or planning work on a Project board/table/roadmap.

## Issues

Create issues from the web, GitHub Desktop, the `gh` CLI (`gh issue create`), the REST/GraphQL APIs,
or Mobile; large work can be broken into sub-issues. Organize with **assignees**, **Labels**,
**Milestones**, and (at the organization level) **issue types**. Cross-reference another issue or PR
inline with `#<number>`.

```
gh issue create --title "Flaky test" --label bug --milestone v2 --assignee @me
```

## Templates and forms

Standardize new issues with files under `.github/ISSUE_TEMPLATE`:

- **Issue templates** — Markdown files with default body/labels/assignees.
- **Issue forms** — a YAML schema that renders structured input fields.
- `config.yml` — controls the template chooser (e.g., `blank_issues_enabled`, contact links).

```
.github/ISSUE_TEMPLATE/bug_report.yml
.github/ISSUE_TEMPLATE/config.yml
```

## Linking issues to pull requests

A pull request targeting the default branch can close a linked issue when merged. Put a closing
keyword and issue reference in the PR description or a commit message: `close`, `closes`, `closed`, `fix`, `fixes`, `fixed`, `resolve`, `resolves`, `resolved` — for
example `Fixes #123`. (See [pull-requests](pull-requests.md).)

## Projects (Projects v2)

A Project is an adaptable **table**, **board**, and **roadmap** that integrates issues and pull
requests at the user or organization level (it can span repositories).

- **Views:** table, board (kanban), roadmap — each with its own filter/sort/group.
- **Built-in fields:** Status, Assignees, Labels, Milestone, Repository.
- **Custom field types:** text, number, date, single select, iteration (up to 50 fields total).
- **Built-in workflows (automations):** set a field when items are added/changed, auto-add matching
  items, auto-archive. The GraphQL API and GitHub Actions enable advanced automation.

```
# add an issue to a project, then set its Status via a built-in workflow
```

## Operational cautions

- **Don't** expect `Fixes #<n>` in an issue comment to close anything — closing keywords work from a
  PR (body or its commits).
- **Don't** confuse classic issue **labels/milestones** with Project **custom fields** — Projects add
  their own fields on top.
- **Don't** hand-edit a Project's items expecting issues to change unless the field is synced.

- **Do** use issue **forms** (YAML) when you need structured, validated reports.
- **Do** track cross-repo work in an org-level Project.
- **Don't** invent field types — Projects support exactly text, number, date, single select, iteration.

## Related

[pull-requests](pull-requests.md) · [repositories](repositories.md) · [gh-cli](gh-cli.md) · [rest-api](rest-api.md)

## See also

- [GraphQL API](graphql-api.md)
