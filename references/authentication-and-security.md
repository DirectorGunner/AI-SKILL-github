# Authentication and Security

Authenticating to GitHub and the built-in code-security features. Covers personal access tokens, SSH
keys, Dependabot, code scanning, and secret scanning.

**When this applies:** choosing/creating a token, setting up SSH, or enabling Dependabot, code
scanning (CodeQL), or secret scanning on a repository.

## Personal access tokens

Create tokens under **Settings > Developer settings > Personal access tokens**. Two kinds:

- **Fine-grained personal access tokens** (recommended) — per-resource fine-grained permissions,
  access limited to specific repositories, configurable expiration and possible org approval.
  Organization policy can require a maximum lifetime; do not assume expiration is universally mandatory.
- **Personal access tokens (classic)** — broad **scopes** such as `repo`, `workflow`, `read:org`,
  `gist`.

Use a token as the password for HTTPS Git or as a `Bearer` token for the API (see [rest-api](rest-api.md)).
Treat tokens like passwords; GitHub automatically removes personal access tokens unused for a year.

## SSH keys

Generate a key and add the **public** half to your account:

```
ssh-keygen -t ed25519 -C "you@example.com"   # RSA 4096 for legacy systems
ssh-add ~/.ssh/id_ed25519                     # keys live in ~/.ssh (id_ed25519, id_ed25519.pub)
```

Then paste `~/.ssh/id_ed25519.pub` into your GitHub account. SSH keys can also sign commits.

## Dependabot

- **Dependabot alerts** flag vulnerable dependencies; **Dependabot security updates** open PRs to fix
  them.
- **Dependabot version updates** keep dependencies current, configured in `.github/dependabot.yml`.
- The **dependency graph** shows what your repository depends on.

```yaml
# .github/dependabot.yml
version: 2
updates:
  - package-ecosystem: npm
    directory: "/"
    schedule: { interval: weekly }
```

## Code scanning and secret scanning

- **Code scanning** (powered by **CodeQL**) finds vulnerabilities and coding errors; it commonly runs
  as a GitHub Actions workflow (see [actions-workflow-syntax](actions-workflow-syntax.md)) and needs `security-events: write`.
- **Secret scanning** detects hardcoded credentials; **secret scanning push protection** blocks pushes
  that contain a detected secret.
- **Security advisories** let maintainers privately fix a vulnerability, then publish it.

## Operational cautions

- **Don't** reach for a classic token's broad `repo` scope when a fine-grained token scoped to one
  repo will do.
- **Don't** add your **private** key to GitHub — only the `.pub` half.
- **Don't** disable secret scanning push protection to "just push" a key — rotate the secret instead.

- **Do** prefer fine-grained tokens with an expiration and minimal repositories.
- **Do** enable Dependabot alerts + secret scanning push protection on important repos.
- **Don't** commit tokens/keys — if leaked, revoke/rotate immediately.

## Related

[rest-api](rest-api.md) · [apps-and-webhooks](apps-and-webhooks.md) · [repositories](repositories.md) · [actions-runners-and-features](actions-runners-and-features.md)
