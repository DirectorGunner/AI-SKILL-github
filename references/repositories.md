# Repositories and Branch Protection

Creating and configuring GitHub repositories, and guarding important branches. Covers `gh repo`,
default branch and collaborators, branch protection rules, and repository rulesets.

**When this applies:** creating/cloning a repo, changing visibility or collaborators, or enforcing
rules on branches (required reviews, status checks, linear history) via protection rules or rulesets.

## Creating and cloning

The `gh repo` command manages repositories from the terminal:

- `gh repo create [<name>]` — make a new repo (prompts for visibility: public/private/internal).
- `gh repo clone <owner>/<repo>` — clone (wraps `git clone` and configures the remote).
- `gh repo fork`, `gh repo view`, `gh repo list`, `gh repo edit`, `gh repo set-default`, `gh repo sync`.

```
gh repo create my-org/app --private --clone
```

Core git mechanics (commits, branches, push/pull) live in the `git` skill; this reference covers the
GitHub-hosted layer on top.

## Branch protection rules

A protection rule guards branches matching a name pattern. The available settings (exact names):

- **Require pull request reviews before merging** — set the number of required approving reviews;
  *Dismiss stale pull request approvals when commits are pushed*; require review from Code Owners;
  *Require approval of the most recent reviewable push*.
- **Require status checks before merging** — *Strict* adds *Require branches to be up to date before
  merging*; *Loose* does not.
- **Require conversation resolution before merging**, **Require signed commits**,
  **Require linear history**, **Require merge queue**, **Require deployments to succeed before merging**.
- **Lock branch**, **Do not allow bypassing the above settings**,
  **Restrict who can push to matching branches**, **Allow force pushes**, **Allow deletions**.

Only a **single** branch protection rule applies to a given branch at a time.

```
# protect main: require a PR, 1 approval, passing strict status checks
```

## Repository rulesets

Rulesets are the newer, more flexible mechanism. Unlike a single protection rule, multiple rulesets
can layer on the same branch. Enforcement is **active** or **disabled**; eligible plans and
ruleset types also offer **evaluate** to record violations without enforcement. Rulesets target branches or tags by pattern and can enforce the
same kinds of requirements (PRs, status checks, signed commits, linear history) plus bypass lists.

Prefer rulesets for new setups; protection rules remain for existing repos.

## Operational cautions

- **Don't** assume two branch protection rules combine — only one applies; use a ruleset if you need
  layering.
- **Don't** confuse *Strict* vs *Loose* status checks: *Strict* forces the branch to be up to date
  first.
- **Don't** leave **Allow force pushes**/**Allow deletions** on for a protected default branch.

- **Do** protect the default branch with required PRs + status checks before inviting collaborators.
- **Do** preview ruleset impact with **evaluate** where your plan and ruleset support it.
- **Don't** rely on client-side hooks for policy — enforce on the server via protection/rulesets.

## Related

[pull-requests](pull-requests.md) · [actions-workflow-syntax](actions-workflow-syntax.md) · [gh-cli](gh-cli.md) · [authentication-and-security](authentication-and-security.md)
