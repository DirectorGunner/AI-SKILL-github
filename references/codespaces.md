# Codespaces

Cloud development environments configured by a dev container. Covers `devcontainer.json`, its key
properties, and prebuilds.

**When this applies:** setting up or customizing a Codespace, authoring a `devcontainer.json`, or
speeding up creation with prebuilds.

## What it is

A Codespace is a cloud development environment — a Docker container configured as a full dev
environment. Its configuration lives in a **`devcontainer.json`** file, at either
**`.devcontainer/devcontainer.json`** or **`.devcontainer.json`** in the repo root (multiple configs
can live in subdirectories of `.devcontainer/`, one level deep).

## Key properties

- **`image`** or **`build`** (with `build.dockerfile`) — the base image or build instructions.
- **`features`** — self-contained units that add tools/runtimes to the container.
- **`customizations`** — editor setup (e.g. VS Code extensions and settings).
- **`forwardPorts`** — ports to forward from the container.
- **`postCreateCommand`** — command(s) run after the container is created.
- **`remoteUser`** — the user for editor tools and their subprocesses; `containerUser` controls
  the container-wide user.

```json
{
  "image": "mcr.microsoft.com/devcontainers/javascript-node:20",
  "features": {},
  "forwardPorts": [3000],
  "postCreateCommand": "npm install"
}
```

Without a `devcontainer.json`, GitHub uses a default Linux image with common runtimes (Python, Node,
Java, …).

## Prebuilds

**Prebuilds** (built via GitHub Actions) cache the container setup so new Codespaces start faster —
useful for large repos or heavy `postCreateCommand` steps.

## Operational cautions

- **Do** use `.devcontainer/devcontainer.json`, root `.devcontainer.json`, or a named configuration
  at `.devcontainer/SUBDIRECTORY/devcontainer.json`; arbitrary paths are not discovered.
- **Don't** rely on the default image for project-specific tools — declare them via `image`/`features`.
- **Don't** run heavy setup on every start when a **prebuild** can cache it.

- **Do** install project dependencies in `postCreateCommand`.
- **Do** add tools through `features` rather than ad-hoc shell where possible.
- **Don't** store secrets in `devcontainer.json` — use Codespaces secrets.

## Related

[actions-runners-and-features](actions-runners-and-features.md) · [repositories](repositories.md) · [authentication-and-security](authentication-and-security.md) · [gh-cli](gh-cli.md)
