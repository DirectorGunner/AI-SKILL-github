# GitHub

```mermaid
---
config:
  flowchart:
    wrappingWidth: 400
---
flowchart LR
    brand["KAIZEN<br/>SKILL LIBRARY"]:::brand
    skill("GitHub"):::skill
    first(["Collaboration"]):::topic
    second(["Actions + CLI"]):::topic
    third(["APIs + Security"]):::accent
    brand --- skill
    skill --- first
    skill --- second
    skill --- third
    classDef brand fill:#0f172a,color:#67e8f9,stroke:#22d3ee,stroke-width:2px,font-family:monospace
    classDef skill fill:#172554,color:#eff6ff,stroke:#60a5fa,stroke-width:2px,font-size:20px
    classDef topic fill:#0c4a6e,color:#bae6fd,stroke:#38bdf8,stroke-width:1px
    classDef accent fill:#1e293b,color:#fcd34d,stroke:#f59e0b,stroke-width:1px
    linkStyle default stroke:#38bdf8,stroke-width:1px
```

GitHub platform references for repository collaboration, workflow automation and API integration. The package brings pull requests, issues, Actions, authentication and the GitHub CLI into task-specific routes that an agent can consult while working on a repository.

Use for GitHub repositories, branches and protection rules; pull requests, reviews, merge policies and CODEOWNERS; issues, labels, milestones, templates and Projects; GitHub Actions workflows, events, jobs, runners, actions, permissions, tokens, matrices, contexts, caching, artifacts and reusable workflows; gh CLI issue, PR, workflow, run, release and API commands; and commit-email privacy or GH007. Also use for .github files and workflow errors without an explicit GitHub mention. Route core Git mechanics to the git skill.

## What this skill helps with

| Task | Useful reference material |
| --- | --- |
| [Review and merge changes](references/pull-requests.md) | Navigate pull requests, reviews, merge policies and repository controls. |
| [Build Actions workflows](references/actions-workflow-syntax.md) | Check jobs, steps, permissions and workflow syntax, with linked event and runner references. |
| [Use the GitHub CLI](references/gh-cli.md) | Find command guidance for issues, pull requests, workflows and repository operations. |
| [Integrate with GitHub](references/apps-and-webhooks.md) | Connect applications and webhook delivery with the relevant authentication and API material. |

## The work behind the references

Platform documentation is interpreted into focused references that separate workflow syntax, event contexts, runner behavior and API access. Routes retain permission and version conditions so examples can be read with their prerequisites.

## Start here

Start with [SKILL.md](SKILL.md) and follow its context routes.

Use this package for GitHub platform behavior. Consult the Git skill for local staging, history rewriting and other core Git operations. Check the repository permissions and workflow context before adapting an automation example.

## Sources and license

Skill reference documentation is interpreted content for use in open source projects. Check against [official documentation sources](https://docs.github.com/en) when dealing with defects or issues that may come up from interpreting this skill's references.

Licensed under **Apache-2.0**; see [LICENSE](LICENSE). Part of the [Agent Kaizen](https://github.com/LevyBytes/agent-kaizen) skill library.
