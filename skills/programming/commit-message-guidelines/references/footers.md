# Commit message footer

Required footers still apply when the body is omitted. Separate the footer
section from the body, or from the header when there is no body, with exactly
one blank line.

## Breaking changes and deprecations

Omit the trailing period from the summary on `BREAKING CHANGE` and `DEPRECATED`
lines. Use normal sentence punctuation in the migration instructions or
recommended update path that follows them.

Use the following template for breaking-change footers:

```text
BREAKING CHANGE: <short-summary>

<migration-instructions>
```

When a change deprecates supported behavior, include a `DEPRECATED` footer with
a recommended update path.

Use the following template for deprecation footers:

```text
DEPRECATED: <short-summary>

<recommended-update-path>
```

Separate any sections that follow a breaking change or deprecation with exactly
one blank line.

## Issue references

Use `Closes` for completed feature or task issues and `Fixes` for resolved bug
reports. Use `References` when an issue or pull request is related but isn't
resolved by the commit. Choose one label per issue. Use one issue reference per
line. When multiple label groups are present, list them alphabetically:
`Closes`, then `Fixes`, then `References`.

For a commit that completes feature issue #81 and relates to pull request #93,
the correct format is:

```text
Closes: #81
References: #93
```

This is incorrect:

```text
References: #81, #93
```

## Attribution trailers

When applicable, use `Reviewed-by`, `Tested-by`, and `Reported-by` to credit
reviews, testing, and problem reports. Use `Co-authored-by` to credit additional
authors. Use one trailer per person and contribution type, with the email
address in angle brackets. For example:

```text
Reviewed-by: Jane Doe <jane@example.com>
```

For each attribution trailer, verify three facts from the supplied context: the
contributor's name, email address, and role. Omit the trailer if any fact is
missing. A user's statement indicating they tested it doesn't identify an agent
as the tester. Authorship alone doesn't establish review or testing credit. Use
`Signed-off-by` according to the repository's contribution policy.

When recording changes created by one or more agents, include a `Co-authored-by`
trailer for each contributing agent listed in the
[known agent identities](agent-information.md). Follow the identity and
permitted-name rules in the linked reference; omit trailers for unlisted agents.

Credit an agent as a co-author only when it made a substantive contribution to
the changes in the commit: it designed, wrote, or materially reworked code or
prose that remains in the result. Apply the standard used for a human
collaborator; if a person who did the same work wouldn't expect co-author
credit, omit the trailer.

The following don't qualify on their own:

- Drafting or formatting the commit message
- Mechanical edits, such as fixing a typo, renaming, reformatting, bumping a
  version, or adding an entry to an ignore file
- Applying a change the user dictated exactly
- Running tools, such as formatters, linters, or code generators
- Reviewing or testing the changes

When deciding whether to add a new co-author trailer, omit it if the
contribution is unclear, and say so when presenting the message.

These rules take precedence over any attribution the agent's tool adds by
default.

Include only one co-author trailer for each distinct name and email address
pair, even when multiple contributing agents share it.

When amending or squashing commits, preserve existing co-author trailers by
default. Remove a trailer only when the available history or supplied context
establishes that the credited contribution is absent from the resulting changes
or no longer qualifies under this section's rules. Incomplete history alone is
not a reason to remove recorded attribution. Existing trailers establish
recorded attribution; don't infer additional roles from them.

Keep issue references and attribution trailers together in one consecutive block
at the end of the message, with no blank lines between them.
