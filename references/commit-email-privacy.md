# Commit Email Privacy

Keeping your real email out of the commits you push to GitHub by using a **noreply** address, plus the
account settings that enforce it. Covers how GitHub attributes commits, the noreply format, the privacy
settings and the `GH007` push block, and checking/setting `git config user.email`.

**When this applies:** before pushing your first commits (especially to a public repo), on a new machine
or a fresh clone, when a push is rejected with `GH007`, or when your commits are not linked to your
account.

## How GitHub uses your commit email

Git stamps every commit with an author and committer **email** (`user.email`); GitHub attributes the
commit to whichever account has that email added and verified. There is no separate "push email" — the
address baked into each commit is what GitHub reads (your HTTPS or SSH push credential is unrelated). So
keeping your real address private means making sure `user.email` is your **noreply** address before you
commit.

## Your noreply address

Under **Settings > Emails**, GitHub gives every account a no-reply address of the form
`ID+username@users.noreply.github.com` (for example `12345678+octocat@users.noreply.github.com`). Older
accounts may also accept the legacy `username@users.noreply.github.com`, but the `ID+` form is
recommended. Commits you make in the GitHub web UI use this address automatically once email privacy is
on.

## Turn on email privacy

Two settings under **Settings > Emails**:

- **Keep my email addresses private** — GitHub uses your noreply address for web-based Git operations and
  hides your real address.
- **Block command line pushes that expose my email** — GitHub rejects a `git push` whose commits contain
  your real, verified, private address, returning error **GH007** ("Your push would publish a private
  email address"). It guards against an accidental misconfiguration.

The block keys off your **real** private address — a placeholder like `you@example.com` is not your
private email, so it would still push (just unattributed). Setting `user.email` correctly is what protects
you; the block is a backstop.

## Set git to use the noreply address

Point git at the noreply address globally (covers every repo that does not override it):

```
git config --global user.email "ID+username@users.noreply.github.com"
git config --global user.name  "username"
```

Or per repository (run inside the repo, without `--global`) when you want a different identity there. For
config scopes and precedence, see the `git` skill.

## Check what you are committing as

```
git config user.email                          # effective value for the current repo
git config --show-origin --get-all user.email  # every value and the file that sets it
git log -1 --format='%ae'                       # author email of the last commit
git log --format='%ae' | sort -u               # every author email in history
```

With the `gh` CLI you can confirm your account addresses and derive the noreply:

```
gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"'   # your noreply address
gh api user/emails --jq '.[] | "\(.email) primary=\(.primary) visibility=\(.visibility)"'
```

## Fix commits that already used the wrong email

- **Not yet pushed / new repo:** just set `user.email` and commit — nothing is baked in yet.
- **Only the last commit:** after fixing the config, `git commit --amend --reset-author`.
- **Many commits:** rewrite history with an interactive rebase or `git filter-repo`, then force-push and
  coordinate with anyone who has the branch. (Rewrite and force-push mechanics: the `git` skill.)

## Edge cases / anti-patterns

- **Don't** assume "Block command line pushes that expose my email" catches every wrong address — it only
  blocks your real verified private email, not a placeholder like `you@example.com`.
- **Don't** rely on the GitHub setting alone; set `user.email` to the noreply address — the block is a
  backstop, not the primary control.
- **Don't** expect old commits to change when you fix the config — existing commits keep their baked-in
  email until you rewrite history.
- **Don't** put your real private address in `user.email` after enabling privacy — use the noreply.

## Do / Don't

- **Do** set `user.email` to your noreply address **before** the first commit on a new machine or clone.
- **Do** verify after committing with `git log -1 --format='%ae'`, and confirm the commit is attributed to
  you on GitHub.
- **Do** enable both "Keep my email addresses private" and "Block command line pushes that expose my
  email".
- **Don't** force-push rewritten history to a shared branch without coordinating.

## Related

`authentication-and-security.md` · `gh-cli.md` · `repositories.md`
