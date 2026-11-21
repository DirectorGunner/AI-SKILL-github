# Upstream Contributions

Prepare the smallest maintainable contribution that satisfies the current upstream requirement while preserving the maintainer's architecture, naming, APIs, formatting, and normal behavior.

**When this applies:** before planning, editing, testing, or preparing a pull request for a GitHub repository the user does not own or currently maintain.

## Authority and current truth

- A fork or feature branch supplies implementation space; it does not transfer design authority from the upstream maintainer.
- Read current repository instructions and inspect the current upstream source before selecting an integration surface.
- Treat historical branches, earlier PRs, local experiments, and generated summaries as evidence until reverified against current upstream.
- The task owner retains staging, commits, pushes, PR creation, releases, publication, and external-message authority unless an exact action is explicitly delegated.

## Declare scope before editing

Create a task-specific manifest from [`assets/upstream-pr-scope.json`](../assets/upstream-pr-scope.json) and record its approved SHA-256 before implementation.

Declare the repository and exact base revision, requested outcome and exclusions, allowed additions and modifications, approved deletions or renames, protected paths and text matches, public-behavior invariants, text policy, review thresholds, required tests, and owner-reserved actions.

Treat every existing path and public or protected symbol not explicitly allowed as protected. Keep the manifest, plans, evidence, comparison reports, and recovery material outside the upstream repository unless its maintainer requests them.

Resolve `<github-skill-root>` from the active GitHub skill's `SKILL.md` location; do not assume the external repository contains the validator or that it is on `PATH`.

Run an initial read-only preflight to inspect the declarations and obtain the manifest SHA-256:

```text
python <github-skill-root>/scripts/validate-upstream-pr-scope.py preflight --repo <repo> --manifest <manifest>
```

After the owner reviews and approves that exact hash, rerun strict preflight before editing:

```text
python <github-skill-root>/scripts/validate-upstream-pr-scope.py preflight --repo <repo> --manifest <manifest> --approved-manifest-sha256 <sha256> --strict
```

## Use the narrowest current seam

- Prefer a new command, observer, adapter, extension, or leaf component around an established seam.
- Pause before changing an existing public API, core factory, parser, renderer, command router, dependency file, build workflow, or generated artifact unless the approved manifest names that surface.
- Explain why adjacent or new code cannot satisfy the requirement before expanding into a protected surface, then obtain explicit owner approval and update the approved manifest hash.
- Do not introduce broad wrappers, mass identifier substitutions, mechanical renames, reorganizations, or opportunistic cleanup into a feature PR.
- Do not alter normal behavior merely to expose metadata that can be computed after the existing call or inside an optional path.
- Preserve established names, switch arms, call sites, formatting, line endings, and BOM state unless the requested behavior requires their change.

Numerical diff size is a review signal, not proof of correctness. Semantic necessity controls.

## Verify the proposed snapshot

Use `verify` against the worktree, index, or committed range. Supply the owner-approved manifest hash; use strict mode before publication so unwaived warnings fail.

```text
python <github-skill-root>/scripts/validate-upstream-pr-scope.py verify --repo <repo> --manifest <manifest> --mode range --head HEAD --approved-manifest-sha256 <sha256> --strict
```

The validator checks measurable boundaries such as base and remote identity, exact changed paths, protected content, unauthorized additions, deletions or renames, text-policy drift, whitespace-only churn, repeated substitutions, diff hygiene, and declared review thresholds. It performs only read-only Git operations.

Waivers are limited to declared review signals: mechanical substitution, existing-file spread, existing-line churn, and an unused allowed-path declaration. Record the exact check, optional path, reason, approver, and date, then approve the changed manifest hash again. Protected content, undeclared paths, binary or text-policy failures, base identity, repository identity, and diff hygiene cannot be waived.

Require a separate independent minimality review to answer:

1. Can every changed existing path and symbol be traced to the declared outcome?
2. Could the same behavior be achieved with fewer changes to maintainer-owned code?
3. Can metadata or classification be computed after an existing call instead of wrapping or replacing it?
4. Does any helper obscure an established upstream name or control flow?
5. Does the normal path remain behaviorally equivalent?
6. Are public and protected APIs unchanged unless explicitly approved?
7. Are text, generated-file, dependency, workflow, and configuration changes intentional?
8. Were the smallest viable design and its failure cases tested on the exact proposed commit?

Do not prepare or publish the PR while an unexplained scope expansion, protected-surface change, unwaived warning, high- or medium-severity finding, or unanswered minimality question remains.

## Evidence and limits

After refreshing the upstream base, repeat scope validation, build, focused tests, broader relevant tests, and bounded behavioral evidence on the exact commit intended for publication. Report passed, failed, warned, skipped, and not-run checks separately.

The validator proves only the declared structural boundaries and measurable preservation. It cannot prove that the manifest protected every important surface, the design is necessary or semantically correct, downstream behavior is complete, or the upstream maintainer will prefer the approach.

## Related

[Pull Requests](pull-requests.md) · [Repositories and Branch Protection](repositories.md) · [GitHub CLI](gh-cli.md)
