# GitHub — Gotchas

Recurring failure modes when relying on the GitHub reference, and what to do instead. Read alongside `SKILL.md`.

- Treat `gh` subcommands, REST/GraphQL fields, and Actions workflow keys (`on`, `jobs`, `permissions`, `uses`, `with`) as exact; GitHub and `gh` evolve — verify against current GitHub docs and the installed `gh` version.
- Defer core Git mechanics to the `git` skill; this skill covers the GitHub platform layer, not local version control.
- Workflow `permissions`, `GITHUB_TOKEN` scope, and branch-protection/rulesets are security-sensitive — confirm least privilege rather than copying broad defaults.
- Commit **email privacy** is controlled by `git config user.email`, not by GitHub: "Block command line pushes that expose my email" rejects (`GH007`) only your *real* verified private address, so a placeholder like `you@example.com` still pushes (just unattributed). Use your `ID+username@users.noreply.github.com` noreply — see `references/commit-email-privacy.md`.
- If a field, command, or workflow key is not in the references, say so and mark it `TODO` — never invent one.