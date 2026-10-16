# GitHub Pages

Publishing a static site from a repository. Covers site URLs, the two publishing sources, custom
domains, and HTTPS.

**When this applies:** turning a repo into a website, choosing branch-based vs Actions-based
deployment, or setting a custom domain.

## What it is

GitHub Pages hosts static files (HTML, CSS, JavaScript) from a repository. Site URLs:

- **User/org site:** `https://OWNER.github.io` (from a repo named `OWNER.github.io`).
- **Project site:** `https://OWNER.github.io/REPO`.

## Publishing sources

Choose one under repository **Settings > Pages**:

- **Deploy from a branch** — pick a branch and a folder, either **`/ (root)`** or **`/docs`**. Pushes
  to that source publish the site; Jekyll processes it by default unless disabled with `.nojekyll`.
- **GitHub Actions** — a custom workflow builds and deploys (typically checkout → build →
  `actions/upload-pages-artifact` → `actions/deploy-pages`). Use this for non-Jekyll builds (or when
  the repo uses symbolic links).

```yaml
# Actions-based deploy (sketch)
permissions:
  pages: write
  id-token: write
# ... build, then upload-pages-artifact, then deploy-pages
```

## Custom domains and HTTPS

Configure the domain in Pages settings and the matching DNS records: subdomains use a `CNAME`;
apex domains use the documented `A`/`AAAA`, `ALIAS` or `ANAME` setup. Enable **Enforce HTTPS**
once the domain and certificate are ready. Custom-domain settings require repository admin access;
publishing-source configuration permits admin or maintainer access. Deployment permissions depend
on the chosen publishing method; Actions deployments use the workflow token and environment rules.

## Operational cautions

- **Don't** expect a `/src` or arbitrary folder as the branch source — only **`/ (root)`** or
  **`/docs`** are offered.
- **Do** use Actions for a custom build, or publish prebuilt static output to the branch source
  with `.nojekyll` when Jekyll processing is unwanted.
- **Don't** forget **Enforce HTTPS** after adding a custom domain.

- **Do** choose an Actions build or a prebuilt branch source appropriate for the static output.
- **Do** name the repo `OWNER.github.io` for a user/org site.
- **Don't** commit build secrets into a Pages site — everything published is public for public repos.

## Related

[actions-workflow-syntax](actions-workflow-syntax.md) · [repositories](repositories.md) · [actions-runners-and-features](actions-runners-and-features.md) · [packages](packages.md)
