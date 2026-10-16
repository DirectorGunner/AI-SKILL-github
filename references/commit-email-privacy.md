# Commit Email Privacy

Open when choosing a GitHub noreply identity, checking author and committer addresses, or repairing
commits after a GH007 rejection or an email-privacy mistake.

## Identity is stored in commits

Git records separate author and committer identities when it creates a commit. `user.email` is a
default; environment variables, explicit options or preserved authorship can override it. Push
authentication is separate. Changing configuration does not change any existing commit, even one
that has never been pushed.

GitHub associates commits with account email addresses. Choose the exact noreply address shown in
**Settings > Emails** before creating commits you intend to publish.

## Noreply address and account settings

GitHub commonly provides `ID+username@users.noreply.github.com`; some older accounts use the legacy
`username@users.noreply.github.com` form. Copy the address from your settings rather than guessing it.
With email privacy enabled, GitHub uses the noreply address for web-based Git operations.

- **Keep my email addresses private** controls account display and web-based commit identity.
- **Block command line pushes that expose my email** checks the author email of the most recent
  commit being pushed. If it is a private email on your account, GitHub blocks the push with GH007.
  This is not an audit of every author or committer address throughout history.

A placeholder such as `you@example.com` may not trigger that account-specific check, yet still give
the wrong identity. Inspect the commits you intend to publish, not only the account settings.

## Configure the intended identity

These commands are templates: replace the address with your account's exact noreply address.
Global settings affect repositories without local overrides; omit `--global` for repository scope.

```text
git config --global user.email "ID+username@users.noreply.github.com"
git config --global user.name "username"
```

## Inspect recorded identity

```text
git config user.email
git config --show-origin --get-all user.email
git log -1 --format='%ae %ce'
```

`%ae` is the author email; `%ce` is the committer email. To inspect all recorded addresses in a
POSIX shell, use `git log --format='%ae %ce' | sort -u`. PowerShell uses `Sort-Object -Unique`.
Inspect the relevant outgoing revision range as well as the tip when reviewing publication privacy.

The following `gh` examples use POSIX-shell quoting. The first computes the common ID-based form;
confirm it against Settings > Emails. Listing account emails needs appropriate token permissions.

```sh
gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"'
gh api user/emails --jq '.[] | "\(.email) primary=\(.primary) visibility=\(.visibility)"'
```

## Repair existing commits

- **Before the first commit:** configure the correct identity, then commit.
- **Existing unpushed commits:** their identities are already recorded. Correct configuration first,
  then deliberately rewrite the affected commits; merely making another commit will not repair them.
- **Only the last commit:** if it should be attributed to the current configured identity,
  `git commit --amend --reset-author --no-edit` recreates it with that author and committer.
  Check the index first: amend also incorporates staged changes and changes the commit ID.
- **Multiple commits:** choose a bounded rewrite, for example an interactive rebase or git-filter-repo,
  preserve other contributors' authorship, and verify both email fields afterward.
- **Already published commits:** coordinate with collaborators before an authorized rewrite and
  remote update. A local rewrite cannot retract copies already held elsewhere.

## Operational cautions

- Set the desired identity before committing; inspect `%ae` and `%ce` after creating or rewriting commits.
- Do not treat GH007 as a comprehensive privacy guarantee or assume a push credential sets authorship.
- Enable the account privacy controls where desired, while still checking recorded commit identities.
- Preserve recoverability and coordinate before changing shared history.

## Related

[Authentication](authentication-and-security.md) · [GitHub CLI](gh-cli.md) · [Repositories](repositories.md)
