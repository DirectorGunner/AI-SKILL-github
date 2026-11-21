# GitHub Agent Skill

![GitHub agent skill: Pull Requests + Reviews, Actions + gh CLI, APIs + Upstream PRs](.github/readme-banner.png)

Gives Claude Code, Codex and other coding agents a GitHub platform reference: pull requests and reviews, branch protection and rulesets, issues and Projects, Actions workflows, the gh CLI, the REST and GraphQL APIs, apps and webhooks, and security settings. It also includes a policy and a scope validator for small, maintainer-friendly pull requests to repositories you do not own.

## Install

```sh
npx skills add LevyBytes/AI-SKILL-github -g
```

This installs the skill as `github` for each coding agent it finds on your computer; without `-g` it goes into the current project only. The command needs Node.js 22.20 or later.

<details>
<summary>Install without Node.js</summary>

Clone the repository into your agent's skills folder:

| Agent | Command |
| --- | --- |
| Claude Code | `git clone https://github.com/LevyBytes/AI-SKILL-github ~/.claude/skills/github` |
| Codex | `git clone https://github.com/LevyBytes/AI-SKILL-github ~/.agents/skills/github` |

</details>

## Use

Ask your agent about GitHub as usual; it loads the skill when a task matches. You can also call it by name with `/github` in Claude Code or `$github` in Codex.

- "Is `pull_request_target` safe for running tests on pull requests from forks?"
- "How do I verify a webhook delivery with the `X-Hub-Signature-256` header?"
- "My push was rejected with GH007. How do I fix the commit email?"
- "Plan a minimal pull request to someone else's repository and declare its allowed paths before editing."

## What's inside

| Area | Pages | Covers |
| --- | ---: | --- |
| [Repositories and branch protection](references/repositories.md) | 1 | Creating and cloning, visibility, branch protection, rulesets |
| [Upstream contributions](references/upstream-contributions.md) | 1 | Scope manifests, the narrowest change, verifying the proposed snapshot before a pull request |
| [Pull requests](references/pull-requests.md) | 1 | Opening, reviewing and merging, merge methods, CODEOWNERS, required reviews |
| [Issues and Projects](references/issues-and-projects.md) | 1 | Issues, labels, milestones, templates and forms, Projects fields and views |
| [Actions: workflow syntax](references/actions-workflow-syntax.md) | 1 | Triggers, jobs, steps, runner selection, matrices, permission declarations |
| [Actions: events and contexts](references/actions-events-and-contexts.md) | 1 | Events and activity types, `pull_request_target`, contexts and expressions |
| [Actions: runners and features](references/actions-runners-and-features.md) | 3 | Runners and `GITHUB_TOKEN` permissions, caches and artifacts, reusable workflows |
| [GitHub CLI (gh)](references/gh-cli.md) | 1 | Authentication, command groups, REST and GraphQL calls with `gh api` |
| [REST API](references/rest-api.md) | 1 | Authentication, API version headers, pagination, rate limits |
| [GraphQL API](references/graphql-api.md) | 1 | Queries and mutations, cursor pagination, REST versus GraphQL |
| [Apps and webhooks](references/apps-and-webhooks.md) | 1 | GitHub Apps versus OAuth apps, app authentication, webhook signature checks |
| [Authentication and security](references/authentication-and-security.md) | 1 | Personal access tokens, SSH keys, Dependabot, code scanning, secret scanning |
| [GitHub Pages](references/pages.md) | 1 | Publishing sources, site URLs, custom domains, HTTPS |
| [GitHub Packages](references/packages.md) | 1 | Publishing and consuming packages, ghcr.io images, package authentication |
| [Codespaces](references/codespaces.md) | 1 | `devcontainer.json` and prebuilds |
| [Organizations and administration](references/organizations-and-admin.md) | 1 | Organization and repository roles, teams, collaborators, audit logs |
| [Commit email privacy](references/commit-email-privacy.md) | 1 | Noreply addresses, author and committer checks, GH007 push rejections |

| Tool | What it does |
| --- | --- |
| `scripts/validate-upstream-pr-scope.py` | Checks a proposed change against a declared scope manifest without modifying the repository: `preflight` reviews the manifest and prints its SHA-256 for approval, and `verify` compares the working tree, index or a commit range against the allowed and protected paths. It reads the repository through Git, so Git must be installed. Tests are in `scripts/tests/`. |
| `assets/upstream-pr-scope.json` | The scope manifest template: base revision, intent, exclusions, invariants, required checks, owner-reserved actions, allowed and protected paths |
| `evals/activation-cases.json` | Ten activation cases for checking when the skill loads |

Core Git operations such as staging, rebasing and history rewriting belong to the separate [Git skill](https://github.com/LevyBytes/AI-SKILL-git).

## When agents load this skill

Use for GitHub repositories; planning, editing, testing or preparing upstream contributions to repositories the user does not own or maintain; pull requests, reviews, merge policies and CODEOWNERS; branches and protection rules; issues, labels, milestones, templates and Projects; GitHub Actions workflows, events, jobs, runners, permissions, tokens, matrices, contexts, caching, artifacts and reusable workflows; gh CLI issue, PR, workflow, run, release and API commands; commit-email privacy or GH007; and .github files or workflow errors. Route core Git mechanics to the git skill.

## The work behind the references

Platform documentation is interpreted into focused references that separate workflow syntax, event contexts, runner behavior and API access. Routes retain permission and version conditions so examples can be read with their prerequisites.

## Contributing

Pull requests are accepted from approved contributors only. To propose a fix or a feature, first open an issue that describes the change your pull request would make, such as a workflow setting that is wrong or out of date and the GitHub documentation it should match. The maintainer reviews the issue and your GitHub account, then approves or declines. New maintainers are approved the same way. See [CONTRIBUTING](.github/CONTRIBUTING.md).

## Sources and license

Skill reference documentation is interpreted content for use in open source projects. Check against [official documentation sources](https://docs.github.com/en) when dealing with defects or issues that may come up from interpreting this skill's references.

Licensed under **Apache-2.0**; see [LICENSE](LICENSE). Part of the [Agent Kaizen](https://github.com/LevyBytes/agent-kaizen) skill library.
