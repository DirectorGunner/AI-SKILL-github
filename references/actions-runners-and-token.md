# GitHub Actions: Runners and Job Tokens

Open when selecting a runner or container and configuring a job's authentication and permissions.

## Runners

`runs-on` selects GitHub-hosted labels such as `ubuntu-latest`, `windows-latest` and `macos-latest`,
or self-hosted runner labels. `container:` runs job steps in a container; `services:` provides
sidecar services. Container jobs and service containers require a Linux runner; self-hosted runners
also need Docker installed.

## The GITHUB_TOKEN

GitHub creates an installation token for each job. Read it through `secrets.GITHUB_TOKEN` or
`github.token`. It expires when the job finishes or reaches its effective lifetime limit; that
limit depends on the runner. It is not a durable credential for later jobs or services.

Set `permissions` at workflow or job level. Most scopes support `read`, `write` or `none`;
`id-token` supports `write` or `none`. When specifying individual scopes, omitted scopes become
`none`. The shortcuts `read-all`, `write-all` and `{}` apply at either level.

Actions can access `github.token` even when it is not passed as an explicit input. Scope permissions
at the job boundary. Scripts using `gh` normally receive the token as `GH_TOKEN` through `env:`.

This job fragment belongs under `jobs:` in a trusted same-repository pull-request workflow.
It needs a pull-request event number and write permission; fork PRs have different token limits.
`GH_REPO` supplies repository context without requiring a checkout.

```yaml
runs-on: ubuntu-latest
permissions:
  contents: read
  pull-requests: write
steps:
  - name: Comment on the pull request
    env:
      GH_TOKEN: ${{ github.token }}
      GH_REPO: ${{ github.repository }}
      NUMBER: ${{ github.event.pull_request.number }}
    run: gh pr comment "$NUMBER" --body "built"
```

## Operational cautions

- Set the permissions needed for the operation; do not assume the default token scope.
- Keep privileged jobs separate from untrusted fork code; see [events](actions-events-and-contexts.md).
- Treat the YAML above as a job fragment, not a complete workflow or proof that a comment was posted.

## Related

[Workflow syntax](actions-workflow-syntax.md) · [Authentication](authentication-and-security.md) ·
[GitHub CLI](gh-cli.md) · [Feature index](actions-runners-and-features.md)
