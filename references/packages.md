# GitHub Packages

Publishing and consuming packages, including container images via the Container registry. Covers the
registries, `ghcr.io`, authentication, and visibility.

**When this applies:** publishing or installing a package (npm, container image, etc.), logging in to
`ghcr.io`, or wiring package auth into a workflow.

## Registries

GitHub Packages hosts several registries: the **Container registry** (Docker/OCI images), **npm**,
**RubyGems**, **Apache Maven**, **Gradle**, and **NuGet**. Each integrates with repository
permissions and billing.

## Container registry (ghcr.io)

The Container registry host is **`ghcr.io`**. Authenticate with a personal access token (classic) or
the Actions `GITHUB_TOKEN`:

```
echo "$TOKEN" | docker login ghcr.io -u USERNAME --password-stdin
docker push ghcr.io/NAMESPACE/IMAGE_NAME:TAG     # NAMESPACE = user or org
docker pull ghcr.io/NAMESPACE/IMAGE_NAME:TAG
```

A package's default visibility on first publish is **private**.

## Authentication and permissions

Publishing and privileged package access require authentication; public ghcr.io images can be
pulled anonymously. Other registry access rules differ. In GitHub Actions, use
`GITHUB_TOKEN` (with `packages: write`) to publish packages for the workflow's repository; otherwise
use a PAT (classic) with the `read:packages`, `write:packages`, or `delete:packages` scope. A package's
permissions are inherited from the connected repository or set per user/organization; visibility is
public, private or (where supported for enterprise organizations) internal.

```yaml
permissions:
  packages: write
# then docker login ghcr.io with GITHUB_TOKEN and push
```

## Operational cautions

- **Don't** assume a pushed package is public — first publish defaults to **private**.
- **Don't** use a fine-grained PAT where the registry requires a classic token (`docker login`/some
  registries expect a classic PAT).
- **Don't** grant `write:packages` broadly — scope it to what the job needs.

- **Do** prefer `GITHUB_TOKEN` with `packages: write` for in-workflow publishing.
- **Do** connect a package to its repository and check inherited access separately from visibility.
- **Don't** bake a package token into an image layer or commit it.

## Related

[actions-runners-and-features](actions-runners-and-features.md) · [authentication-and-security](authentication-and-security.md) · [rest-api](rest-api.md) · [repositories](repositories.md)
