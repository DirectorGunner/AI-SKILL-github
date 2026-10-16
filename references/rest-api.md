# REST API

Calling GitHub's REST API: base URL, authentication, versioning, pagination, and rate limits. Pairs
with `gh api` for ad-hoc calls.

**When this applies:** making authenticated HTTP calls to GitHub, handling paginated list endpoints,
setting the API version/media type, or diagnosing rate-limit errors.

## Basics

- **Base URL:** `https://api.github.com`.
- **Auth:** send `Authorization: Bearer <TOKEN>` (a PAT, a GitHub App installation token, or the
  Actions `GITHUB_TOKEN`).
- **Media type:** `Accept: application/vnd.github+json`.
- **API version:** `X-GitHub-Api-Version: 2022-11-28` (pin it for stability).
- A valid `User-Agent` header is **required** — requests without one get `403 Forbidden`.
- Methods: `GET`, `POST`, `PATCH`, `PUT`, `DELETE`.

```
curl -H "Authorization: Bearer $TOKEN" \
     -H "Accept: application/vnd.github+json" \
     -H "X-GitHub-Api-Version: 2022-11-28" \
     "https://api.github.com/repos/OWNER/REPO/issues?per_page=100"
```

## Pagination

List endpoints page with `per_page` (default **30**, max **100**) and `page`; some endpoints use
`before`/`after` (cursor) or `since`. Responses carry a `Link` header with URLs tagged
`rel="next"`, `rel="prev"`, `rel="first"`, `rel="last"`. **Follow the `Link` header** rather than
building page URLs yourself — parameters differ per endpoint.

```
# follow rel="next" from the Link header until it is absent
```

## Rate limits

- Common primary limits: unauthenticated requests **60/hour per IP**; user authentication
  **5,000/hour**. App installation limits can scale; qualifying enterprise contexts can get higher limits.
- Actions `GITHUB_TOKEN`: normally **1,000/hour per repository**, or **15,000/hour** for requests to
  GitHub Enterprise Cloud resources. Use the response headers for the applicable budget.
- Response headers: `x-ratelimit-limit`, `x-ratelimit-remaining`, `x-ratelimit-used`,
  `x-ratelimit-reset` (UTC epoch seconds), `x-ratelimit-resource`.
- `GET /rate_limit` reports your status without spending the primary limit.
- A rate-limit response can be `403` or `429`. Honor `retry-after` when present. If primary
  remaining is zero, wait until `x-ratelimit-reset`; otherwise, for a secondary limit without retry
  guidance, wait at least one minute and use bounded exponential backoff if failures continue.

## Operational cautions

- **Don't** omit the `User-Agent` header — GitHub rejects the request with `403`.
- **Don't** construct pagination URLs by hand — follow the `Link` header's `rel="next"`.
- **Don't** hammer through a `429`/secondary limit — respect `retry-after`.

- **Do** pin `X-GitHub-Api-Version` and request `application/vnd.github+json`.
- **Do** set `per_page=100` to reduce round-trips on large lists.
- **Don't** treat the `GITHUB_TOKEN`'s per-repo hourly budget like a user PAT's 5,000/hour.

## Related

[gh-cli](gh-cli.md) · [graphql-api](graphql-api.md) · [apps-and-webhooks](apps-and-webhooks.md) · [authentication-and-security](authentication-and-security.md)
