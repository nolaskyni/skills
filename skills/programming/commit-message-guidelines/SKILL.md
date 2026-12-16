---
name: commit-message-guidelines
description:
  Write or review a Conventional Commit message for a specific set of changes.
  Apply personal scope, attribution, and formatting rules.
---

# Commit message guidelines

Base the message on the intended changes. Inspect the staged changes for a
normal commit. Use supplied context for motivation, tests, and issue resolution.
Project rules take precedence.

A request for a message authorizes drafting only. When the user already
requested a commit, proceed within the authorized scope. Pause for review when
requested or when the intended contents are unclear. Amending, rebasing, and
pushing require their own authorization.

## Header

Use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).

```text
<type>[(<scope>)][!]: <short-summary>
```

Aim for 50 characters or fewer and keep the entire header within 72. Use
imperative present tense. Start lowercase except for proper names and
case-sensitive identifiers. Omit the final period.

Choose the type by primary purpose. Supporting tests belong with the feature or
fix. Reuse an established scope for a feature or package, otherwise omit it.

The type must be one of the following:

| Type       | Description                                        |
| ---------- | -------------------------------------------------- |
| `build`    | Build system or external dependencies              |
| `ci`       | CI configuration or workflows                      |
| `chore`    | Repository maintenance not covered by another type |
| `docs`     | Documentation only                                 |
| `feat`     | New feature                                        |
| `fix`      | Bug fix                                            |
| `perf`     | Performance improvements                           |
| `refactor` | Restructuring without changing behavior            |
| `revert`   | Reversal of an earlier commit                      |
| `style`    | Formatting changes without changing behavior       |
| `test`     | Add or update tests                                |

## Body and footers

Include a body when the motivation, behavior change, or constraint adds
information. For reverts include the hash and reason. Separate header, body, and
footer sections by one blank line. Wrap prose at 72 characters. Keep indivisible
URLs or code references on their own line and metadata trailers intact.

Mark breaking changes with `!` and a `BREAKING CHANGE` footer. Use `DEPRECATED`
for deprecations. Give migration guidance after a blank line. List `Closes`,
`Fixes`, and `References` in that order, one per issue. Keep issue references
and attribution together in the final block.

For these cases consult the [footer rules](references/footers.md). Verify each
contributor's identity and role. Include one `Co-authored-by` trailer per
distinct [listed agent identity](references/agent-information.md) that
substantively designed, wrote, or reworked content retained in the change.
Mechanical edits, testing, review, and message drafting alone don't qualify.
Preserve existing attribution when amending or squashing unless evidence shows
it no longer applies.

## Backticks

Use backticks when referring to a code symbol, such as `enqueue`. Use plain text
when describing the general concept, such as insertion. Keep backticks around
standalone code references, including overlong paths. Write type, scope, and
trailer labels without backticks.

Also use backticks for the names of case styles, such as `kebab-case` and
`snake_case`, because each name is written in the style it names.

Use the exact filename or path in backticks when that detail matters. When
referring to the following files in general, write their names without
backticks:

| Use       | Avoid                               |
| --------- | ----------------------------------- |
| AGENTS.md | `AGENTS.md`                         |
| CLAUDE.md | `CLAUDE.md`                         |
| README    | `README`, `README.txt`, `README.md` |

## Structural checks

See [example messages](references/examples.md) for complete messages. For a
saved message, run the checker from the skill directory when useful.

```sh
uv run --no-project --no-python-downloads --python 3.14 scripts/check_commit_message.py MESSAGE-PATH
```

Replace `MESSAGE-PATH` with the path to the message file. Exit status 0 means no
structural findings, 1 identifies candidates for review, and 2 indicates an
error. Review suggestions for misspelled labels, repeated or conflicting issue
references, and missing breaking-change markers or migration text. Verify the
meaning of the migration instructions, factual claims, exceptions, and credit
separately.

For projects that restrict scopes, pass `--scopes-file PATH` with the path to a
UTF-8 file containing one allowed scope per line. Blank lines and lines starting
with `#` are ignored. A message without a scope is still allowed.

## Local Git hook

The optional [commit-msg hook](scripts/commit-msg) runs the same checker offline
against Git's message file. It prints advice without editing the message or
blocking a commit. The hook reads the optional `.commit-scopes` file in the
repository root. It expects uv, Python 3.14, and this skill in
`~/.agents/skills/commit-message-guidelines/`. In a repository that uses the
default hooks directory, install it only when the hook path is free.

```sh
ln -s "$HOME/.agents/skills/commit-message-guidelines/scripts/commit-msg" "$(git rev-parse --git-path hooks)/commit-msg"
```

To uninstall, remove only the symlink you created.
