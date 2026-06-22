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
  to that source publish the site, built with Jekyll's default build.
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

Point a custom domain at the site (a `CNAME`) and **Enforce HTTPS**. Deploying requires admin
permission on the repo and a verified email.

## Edge cases / anti-patterns

- **Don't** expect a `/src` or arbitrary folder as the branch source — only **`/ (root)`** or
  **`/docs`** are offered.
- **Don't** use the branch (Jekyll) source for a framework build (Next/Vite/etc.) — use the **GitHub
  Actions** source.
- **Don't** forget **Enforce HTTPS** after adding a custom domain.

## Do / Don't

- **Do** use the **GitHub Actions** source for any non-Jekyll static-site generator.
- **Do** name the repo `OWNER.github.io` for a user/org site.
- **Don't** commit build secrets into a Pages site — everything published is public for public repos.

## Related

`actions-workflow-syntax.md` · `repositories.md` · `actions-runners-and-features.md` · `packages.md`
