# GitHub Actions: Caches and Artifacts

Open when caching dependencies, uploading build outputs, choosing retention or downloading artifacts.

## Dependency caching

`actions/cache@v4` restores and saves dependency directories. Required inputs are `path` and `key`.
Keys have a 512-character limit and often include `hashFiles('package-lock.json')`.
`restore-keys` provides prefix fallbacks, ordered most to least specific; `enableCrossOsArchive`
defaults to `false`. The `cache-hit` output is `true` on an exact-key match.

Cache access follows branch and event rules, including default/base-branch access for eligible runs.
Unused caches expire after seven days. The default storage limit is 10 GB per repository; authorized
administrators can increase it subject to policy and billing. Eviction removes least-recently-used
entries when the configured limit is reached. Many setup actions provide built-in caching.

This is a step-list fragment; use it after checking out the lockfile:

```yaml
- uses: actions/cache@v4
  with:
    path: ~/.npm
    key: npm-${{ hashFiles('package-lock.json') }}
    restore-keys: npm-
```

## Artifacts

`actions/upload-artifact` and `actions/download-artifact` retain outputs and share them between jobs.
The examples here retain the v4 action contract; check GitHub Enterprise Server support separately.
Use an explicit version reference; a reviewed full commit SHA provides an immutable pin.

- Upload: `name` defaults to `artifact`; `path` is required (file/directory/glob).
  `if-no-files-found` accepts `warn` (default), `error` or `ignore`.
  `retention-days: 0` uses repository policy; positive values must fit the configured retention limit
  (90 days by default), rather than assuming a universal 90-day maximum.
  `compression-level` is 0–9, default 6. `overwrite` and `include-hidden-files` default to `false`.
  V4 artifacts are immutable; `overwrite: true` deletes the named artifact and creates a new one.
- Download: `name` selects one artifact; omit it to download all artifacts from the run.
  `path` defaults to `$GITHUB_WORKSPACE`; `pattern` filters names; `merge-multiple` defaults to `false`.
  Cross-run/repository downloads use `github-token`, `repository` and `run-id` with suitable access.

This step-list fragment assumes `dist/` was created by an earlier build step:

```yaml
- uses: actions/upload-artifact@v4
  with:
    name: dist
    path: dist/
    retention-days: 7
```

## Operational cautions

- Cache dependencies for reuse; use artifacts to retain or pass build outputs.
- Key caches on lockfile content and use intentional prefix fallbacks.
- Keep cache keys bounded and monitor the repository's configured storage and billing limits.
- Version tags can move; use a reviewed commit SHA when immutable action code is required.

## Related

[Workflow syntax](actions-workflow-syntax.md) · [Runners and tokens](actions-runners-and-token.md) ·
[Feature index](actions-runners-and-features.md)
