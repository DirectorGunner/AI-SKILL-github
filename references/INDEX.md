# GitHub References — Index

Start here. Each reference is a self-contained, original, task-organized guide. Load only what the
task needs (progressive disclosure). Metadata: `topics.json` (topic → file + keywords). Identifiers
(commands, flags, workflow YAML keys, API fields) are preserved verbatim from the official GitHub
documentation. Core git mechanics live in the separate `git` skill.

| Reference | One-line summary | Read this when… |
| --- | --- | --- |
| [repositories.md](repositories.md) | `gh repo`, visibility/collaborators, branch protection rules, rulesets | creating or guarding a repository |
| [pull-requests.md](pull-requests.md) | `gh pr`, merge vs squash vs rebase, reviews/CODEOWNERS, draft PRs, issue links | proposing/reviewing/merging changes |
| [issues-and-projects.md](issues-and-projects.md) | issues, labels, milestones, templates/forms, Projects v2 | tracking and planning work |
| [actions-workflow-syntax.md](actions-workflow-syntax.md) | `.github/workflows` YAML: `on`/`jobs`/`steps`/`runs-on`/`uses`/`with`/`permissions`/`matrix` | authoring/editing a workflow file |
| [actions-events-and-contexts.md](actions-events-and-contexts.md) | triggers & activity types, contexts, `${{ }}` expressions | choosing triggers or reading run data |
| [actions-runners-and-features.md](actions-runners-and-features.md) | runners, `GITHUB_TOKEN`/permissions, caching, artifacts, reusable workflows | runner choice, token scope, cache/artifacts/reuse |
| [gh-cli.md](gh-cli.md) | `gh` auth and command groups; `gh api` for REST/GraphQL | scripting GitHub from a terminal |
| [rest-api.md](rest-api.md) | base URL, auth, `X-GitHub-Api-Version`, pagination (`Link`/`per_page`), rate limits | calling the REST API directly |
| [graphql-api.md](graphql-api.md) | single endpoint, query vs mutation, connection/cursor pagination | calling the GraphQL API |
| [apps-and-webhooks.md](apps-and-webhooks.md) | GitHub Apps vs OAuth apps + auth (JWT/installation token); webhooks + `X-Hub-Signature-256` validation | building integrations / receiving events |
| [authentication-and-security.md](authentication-and-security.md) | PATs (fine-grained/classic), SSH keys, Dependabot, code scanning (CodeQL), secret scanning | authenticating or enabling code security |
| [pages.md](pages.md) | site URLs, Deploy-from-a-branch vs GitHub Actions, custom domains/HTTPS | publishing a static site |
| [packages.md](packages.md) | registries, the `ghcr.io` Container registry, auth, visibility | publishing/consuming packages |
| [codespaces.md](codespaces.md) | `devcontainer.json` properties, prebuilds | configuring a cloud dev environment |
| [organizations-and-admin.md](organizations-and-admin.md) | org roles, repository roles (Read/Triage/Write/Maintain/Admin), teams, audit log | managing organization access |
| [commit-email-privacy.md](commit-email-privacy.md) | noreply addresses, "keep my email private", the `GH007` push block, `git config user.email` | keeping your commit email private before pushing |

## Reading paths

- **Everyday GitHub flow:** repositories → pull-requests → issues-and-projects.
- **CI/CD authoring:** actions-workflow-syntax → actions-events-and-contexts → actions-runners-and-features.
- **Automation/scripting:** gh-cli (→ REST/GraphQL references, added in a later batch).

## Coverage note

Comprehensive across 16 references: core developer workflow (repos, PRs, issues/Projects, Actions,
gh CLI), the REST and GraphQL APIs, Apps & webhooks, authentication & security, commit email privacy,
Pages, Packages, Codespaces, and organizations & administration. Core git mechanics live in the separate
`git` skill.
