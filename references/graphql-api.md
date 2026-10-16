# GraphQL API

Calling GitHub's GraphQL API: the single endpoint, queries vs mutations, and cursor pagination over
connections.

**When this applies:** fetching exactly the fields you need in one request, performing typed
mutations, or paginating large connections (pull requests, issues, etc.).

## Forming calls

- **Single endpoint:** `https://api.github.com/graphql`. Normal queries and mutations use HTTP
  **POST** with a JSON `query` string; GitHub also documents GET for schema introspection.
- **Auth:** `Authorization: bearer <TOKEN>`.
- **`query`** reads data; **`mutation`** writes it
  (`mutation { name(input: { ... }) { ...payload } }`). You specify exactly the fields to return, down
  to scalars — the response mirrors the query shape.

```
curl -H "Authorization: bearer $TOKEN" -X POST \
  -d '{"query":"query { viewer { login } }"}' \
  https://api.github.com/graphql
```

## Pagination over connections

A connection exposes `nodes` (and `edges`) plus a `pageInfo` object with `hasNextPage`,
`hasPreviousPage`, `startCursor`, and `endCursor`. Page **forward** with `first` (1–100) + `after`,
**backward** with `last` + `before`. Pass `pageInfo.endCursor` into the next query's `after` until
`hasNextPage` is `false`. Many connections also expose `totalCount`.

```graphql
query($cursor: String) {
  repository(owner: "OWNER", name: "REPO") {
    pullRequests(first: 50, after: $cursor) {
      nodes { number title }
      pageInfo { hasNextPage endCursor }
    }
  }
}
```

## Choosing REST vs GraphQL

GraphQL fetches exactly the fields you ask for in one round-trip and is well suited to deep, related
data; REST is simpler for single resources and is what most `gh api` examples use. `gh api graphql`
runs GraphQL with your CLI auth (see [gh-cli](gh-cli.md)).

## Operational cautions

- **Don't** use `GET` for GraphQL data — it's always `POST` with a `query` body (introspection is the
  exception).
- **Don't** stop paginating on a full page — continue until `pageInfo.hasNextPage` is `false`.
- **Don't** over-fetch: request only the fields you need (that's the point of GraphQL).

- **Do** drive pagination from `endCursor` + `hasNextPage`.
- **Do** use variables (`$cursor`) instead of string-concatenating queries.
- **Don't** assume REST field names map 1:1 to GraphQL — the schemas differ.

## Related

[rest-api](rest-api.md) · [gh-cli](gh-cli.md) · [apps-and-webhooks](apps-and-webhooks.md) · [issues-and-projects](issues-and-projects.md)
