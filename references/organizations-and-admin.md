# Organizations and Administration

Managing people and access in a GitHub organization. Covers organization roles, repository roles,
teams, outside collaborators, and the audit log.

**When this applies:** assigning org or repository roles, structuring teams, adding outside
collaborators, or reviewing org activity.

## Organization roles

- **Organization owners** — complete administrative access (keep at least two).
- **Organization members** — the default, non-admin role; can create repositories and projects by
  default.
- **Billing managers** — manage billing settings only.
- **Security managers** — an org-level role (assignable to a member or team) that can view security
  alerts and manage security settings, with read access to all repositories.
- **Moderators** — members who can additionally block/unblock non-member contributors, set
  interaction limits, and hide comments.

## Repository roles

Built-in repository roles, in order of increasing access:

| Role | Can… |
| --- | --- |
| **Read** | view, clone, and discuss |
| **Triage** | manage issues/discussions/PRs without write access |
| **Write** | push and contribute code |
| **Maintain** | manage the repo without sensitive/destructive actions |
| **Admin** | full access, including sensitive/destructive actions (security, deleting the repo) |

GitHub Enterprise Cloud organizations can also define **custom repository roles**.

## Teams and collaborators

**Teams** group members for mentions and access grants; teams can be **nested** (parent/child), and
**team maintainers** administer a team. An **outside collaborator** has access to specific
repositories without being an organization member.

```
# grant a team Write on a repo, then manage people via the team rather than per-user
```

## Audit log

The organization **audit log** records activity (membership, access, and configuration changes) for
review and compliance.

## Operational cautions

- **Don't** give **Admin** when **Maintain** suffices — Admin includes destructive actions.
- **Don't** manage access person-by-person when a **team** grant scales better.
- **Don't** rely on a single organization owner — keep a backup owner.

- **Do** grant the least repository role that fits (Read/Triage/Write/Maintain before Admin).
- **Do** use **outside collaborators** for temporary, repo-scoped access.
- **Don't** forget the **audit log** when investigating access changes.

## Related

[repositories](repositories.md) · [authentication-and-security](authentication-and-security.md) · [pull-requests](pull-requests.md) · [apps-and-webhooks](apps-and-webhooks.md)
