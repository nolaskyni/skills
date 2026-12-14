# Examples

These examples assume the described facts are established, any scopes used
already exist, and listed agents made qualifying contributions to the changes.

## Header only

```text
docs: clarify local setup requirements
```

## Header with agent co-author trailer

```text
docs: clarify README setup instructions

Co-authored-by: Codex <noreply@openai.com>
```

## Bug fix with regression tests

```text
fix: preserve `0` when applying timeout defaults

A timeout of `0` was replaced by the default, preventing callers from
disabling the timeout. Apply the default only when the value is absent
and add regression coverage for `0`.

Fixes: #26
```

## Revert with rationale

```text
revert: restore synchronous indexing

Revert `7e4b9c2` because background indexing allowed searches to return
stale results immediately after an update.
```

## Breaking change with migration instructions and trailers

```text
feat(api)!: paginate project responses

Large workspaces could exceed the response size limit when listing
projects. Return a bounded page with a cursor for the next request.

BREAKING CHANGE: `GET /projects` now returns an object

Read projects from `items` instead of treating the response as an array.
To fetch the next page, pass `nextCursor` as the `cursor` query
parameter.

Closes: #12
Co-authored-by: Cursor <cursoragent@cursor.com>
```

## Deprecation with recommended update path

```text
feat(auth): accept scoped access tokens

Scoped tokens let integrations request only the permissions they need.
Existing API keys continue to work during the transition.

DEPRECATED: legacy API keys

Create a scoped access token in account settings and replace the API key
used by your integration. Send the token in the `Authorization` header
using the `Bearer` scheme.
```

## Multiple footers and agent co-author trailers

```text
feat(search): add an option to clear all filters

Clearing a complex search required removing each filter individually.
Provide one action that resets the filters and refreshes the results.

Closes: #78
Closes: #90
References: #57
Co-authored-by: Codex <noreply@openai.com>
Co-authored-by: Claude <noreply@anthropic.com>
Co-authored-by: Cursor <cursoragent@cursor.com>
```
