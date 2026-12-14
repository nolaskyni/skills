---
name: coding-standards
description:
  Apply personal naming, comment, message, and formatting conventions when
  writing or reviewing code. Consult the relevant language reference for
  specific rules.
---

# Coding standards

Follow project conventions and explicit requests first. Apply these defaults to
the code in scope. Preserve public names, external APIs, and tool directives.

## Language conventions

Consult the reference for the file you are changing when a language-specific
choice matters. Use the project's own commands and configuration. The linked
style guides provide background for unresolved details.

| Language          | Files                                                                  | Reference                         |
| ----------------- | ---------------------------------------------------------------------- | --------------------------------- |
| CSS               | `*.css`                                                                | `references/css.md`               |
| HTML              | `*.html`                                                               | `references/html.md`              |
| JSON              | `*.json`, `*.jsonc`, `*.geojson`, `*.code-workspace`                   | `references/json.md`              |
| Jupyter notebooks | `*.ipynb`                                                              | `references/jupyter-notebooks.md` |
| Lua               | `*.lua`                                                                | `references/lua.md`               |
| Markdown          | `*.md`                                                                 | `references/markdown.md`          |
| Python            | `*.py`, `*.pyi`                                                        | `references/python.md`            |
| reStructuredText  | `*.rst`                                                                | `references/restructuredtext.md`  |
| Shell             | `*.sh`, `*.zsh`, `*.fish`, scripts without an extension, startup files | `references/shell.md`             |
| TOML              | `*.toml`                                                               | `references/toml.md`              |
| TypeScript        | `*.ts`, `*.tsx`                                                        | `references/typescript.md`        |

## Names

Spell out words, including units on plain numeric values. Use
`delay_milliseconds`, `sampling_rate_hertz`, and `number_of_choices`. Keep
familiar abbreviations such as ID, HTTP, and UTC, conventional loop indices, and
coordinate names. Omit a unit when the type expresses it.

Name values for their role. Avoid repeating the type or enclosing name. Use
`contacts` and `user.name`. Name side effects with imperative verbs and pure
functions for the value returned, such as `sort()`, `sorted()`, and
`distance_to(point)`. Phrase Booleans, including options, as assertions such as
`is_empty` or `has_permission(user)`.

Keep each acronym in uniform case within the language's case convention.

| Style        | Use                        | Avoid                      |
| ------------ | -------------------------- | -------------------------- |
| `PascalCase` | `EncodeUTF8`, `HTTPServer` | `EncodeUtf8`, `HttpServer` |
| `camelCase`  | `parseURL`, `urlString`    | `parseUrl`, `URLString`    |
| `snake_case` | `parse_json`, `user_id`    | `parse_JSON`, `user_ID`    |

Separate adjacent acronyms with a meaningful word if needed, as in
`HTMLToXMLConverter`. Default to lowercase `kebab-case` filenames except where
language or tool conventions specify another spelling.

## Comments and documentation

Explain non-obvious constraints and reasons supported by the available evidence.
Omit edit history, commented-out code, and speculative rationale. Keep comments
accurate when code changes.

Write complete sentences in present tense. Capitalize short inline fragments and
omit their final period. Use plain text, backticks for identifiers, bare URLs,
and simple lists. Follow the language reference for rendered comments.

Reserve `TODO` for agreed deferrals. Write `TODO(<issue-url>): <explanation>` or
`TODO: <explanation>` when there is no issue.

Keep docstrings and documentation comments consistent with parameters,
attributes, types, return values, errors, requirements, behavior, and examples.

## Messages

For errors, warnings, and logs, give the expected value before the received
value. Put identifiers in backticks and omit the trailing period. For parse
errors, prefix the message with the location and a colon. Follow the language
reference for capitalization and quoting.

## Tool configuration

Use existing formatters, linters, and type checkers on the affected files. Treat
findings as evidence to review. Leave unrelated formatting alone.

When setting up tools, use the shared `assets/.editorconfig` and
`assets/.oxfmtrc.json` files and the relevant language directory under
`assets/`. Select only tools the project uses. Preserve local overrides and
avoid replacing configuration without authorization.
