# Apps and Webhooks

Building integrations: GitHub Apps vs OAuth apps and their authentication, plus webhooks and secure
delivery validation.

**When this applies:** deciding between a GitHub App and an OAuth app, authenticating an app, or
receiving and verifying webhook events.

## GitHub Apps vs OAuth apps

GitHub offers **GitHub Apps** and **OAuth apps** (GitHub Apps are preferred). A **GitHub App** uses
**fine-grained permissions**, issues short-lived tokens, and lets users control which repositories it
can access; it is installed on accounts/organizations/repositories and can subscribe to webhook
events. An **OAuth app** acts only on behalf of a user using **OAuth scopes**, and its tokens don't
expire by default.

## Authenticating a GitHub App

A GitHub App authenticates three ways:

- **As the app** — a JSON Web Token (JWT) signed with the app's **private key** (for app-level
  endpoints and to mint installation tokens).
- **As an installation** — an **installation access token** (obtained via the app JWT), scoped to that
  installation's permissions and selected repositories. These tokens are short-lived.
- **On behalf of a user** — a **user access token**, so actions are attributed to the user and respect
  their permissions.

```
# 1) sign a JWT with the app private key  →  2) POST to get an installation access token
#    →  3) call the API with: Authorization: Bearer <installation-access-token>
```

## Webhooks

When a subscribed event fires, GitHub sends an HTTP **POST** to the payload URL. Repository/org
webhooks can deliver JSON directly or a form-encoded `payload` field, according to configuration. Configure webhooks on a repository, organization, or GitHub App. Each
delivery carries headers:

- `X-GitHub-Event` — the event name (e.g. `push`, `pull_request`, `issues`).
- `X-GitHub-Delivery` — a unique GUID per delivery.
- `X-Hub-Signature-256` — the payload signature.

## Validating deliveries

Set a webhook **secret**. GitHub signs the raw request body and sends
`X-Hub-Signature-256: sha256=<hex>` — an HMAC hex digest computed with **SHA-256** using your secret
(the legacy `X-Hub-Signature` used SHA-1). Validate by computing your own HMAC-SHA256 over the raw
body and comparing with a **constant-time** comparison (e.g. `secure_compare`) — never a plain `==`,
which is vulnerable to timing attacks. Keep the `sha256=` prefix when comparing.

A Python verifier receives the configured secret and unmodified request body as bytes:

```python
import hashlib
import hmac
import re

def valid_signature(secret: bytes, raw_body: bytes, signature: str | None) -> bool:
    if not isinstance(signature, str) or not re.fullmatch(r"sha256=[0-9a-f]{64}", signature):
        return False
    expected = "sha256=" + hmac.new(secret, raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)
```

Only process a delivery after this check passes. For form encoding, verify the raw body before
extracting and parsing its `payload` field. Missing, malformed or mismatched signatures must fail.

## Operational cautions

- **Don't** verify a webhook with `==` — use a constant-time comparison.
- **Don't** validate against a re-serialized body — sign the **raw** bytes GitHub sent.
- **Don't** reach for an OAuth app when a GitHub App's fine-grained, per-repo, short-lived tokens fit
  better.

- **Do** prefer GitHub Apps (fine-grained permissions, short-lived installation tokens).
- **Do** branch webhook handling on `X-GitHub-Event` and dedupe on `X-GitHub-Delivery`.
- **Don't** log or commit the webhook secret or app private key.

## Related

[rest-api](rest-api.md) · [graphql-api](graphql-api.md) · [authentication-and-security](authentication-and-security.md) · [actions-events-and-contexts](actions-events-and-contexts.md)
