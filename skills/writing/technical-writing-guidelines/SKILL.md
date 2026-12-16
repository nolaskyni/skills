---
name: technical-writing-guidelines
description:
  Apply personal editorial conventions to technical documentation, READMEs,
  guides, and reference material. Use for requested prose review and drafting.
---

# Technical writing guidelines

Follow project style and any rules specific to the format. For code and
docstrings, use the applicable language conventions. Use the
[Google developer documentation style guide](https://developers.google.com/style)
as background for unresolved questions.

## Document structure

Lead with the task, outcome, or decision the reader needs. Put conditions and
prerequisites before actions. Keep a README short and link to details. When
creating or reorganizing one, use the [README guidance](references/readme.md)
and [template](assets/readme-template.md).

## Tone

Write in a conversational, direct voice, and address the reader as "you." Avoid
the following:

- Marketing words, such as "powerful," "seamless," and "a breeze"
- Exclamation marks and emoji
- Rhetorical questions
- "Please" in instructions
- Words that make a task sound easy, such as "simply," "just," "easy," and
  "basically"
- Idioms, slang, metaphors, and humor, which are hard to translate and can
  confuse readers who aren't native English speakers
- "Let's," and "we" for anyone but the organization that writes the docs

Don't describe the product or its features with words that go out of date, such
as "currently," "now," "new," "soon," "latest," and "eventually." This doesn't
apply to release notes, commit messages, and other dated content. For versions,
write "later," not "newer."

In instructions, use "must" for a requirement, "can" for ability or permission,
and "might" for possibility. Avoid "should," "could," and "may" where they leave
the reader unsure whether an action is required, permitted, or possible. Use
"could" for past ability or hypothetical situations. Hedge only when the outcome
really is uncertain, and praise the reader only where it helps, such as at the
end of a long tutorial.

## Word choice

Write the shortest phrase that keeps the meaning. Cut filler such as "in order"
from "in order to," "it's important to note that," and "please note."

The following table lists words to use in place of common alternatives:

| Use                        | Instead of               |
| -------------------------- | ------------------------ |
| after                      | once, for time           |
| although                   | while, for a contrast    |
| because                    | since or as, for a cause |
| by, through, or with       | via                      |
| click                      | click on                 |
| final check                | sanity check             |
| for example, or such as    | e.g.                     |
| lets you                   | allows you to            |
| placeholder                | dummy                    |
| primary and replica        | master and slave         |
| allowlist and denylist     | whitelist and blacklist  |
| stop, exit, cancel, or end | kill or abort            |
| that is                    | i.e.                     |
| use                        | utilize or leverage      |

Also follow these rules:

- Use "select" for checkboxes and options, and "click" for everything else that
  the reader clicks.
- Write "and/or" only where space is tight, such as in a table.
- Use the present tense for behavior that always happens: "This function
  compares," not "will compare."
- Use "that" for restrictive clauses.
- Write "the following" to point to what comes next. In procedures, avoid
  "above" and "below," because they become wrong when content moves.
- Spell out an unfamiliar or domain-specific abbreviation the first time it
  appears. Keep abbreviations that are familiar to the intended audience, such
  as AI, API, CLI, CSV, and URL in developer documentation. Never use internet
  shorthand such as "TL;DR" or "YMMV," or symbols such as "=" in place of words.
- For changes to files, write "the changes" or "changed lines." Use "diff" only
  to name something a tool calls a diff, such as GitHub's "rich diff" or the
  `git diff` command.

## Grammar and punctuation

- Prefer active voice, and make the doer the subject. Use passive voice only
  when the doer doesn't matter or isn't known.
- Put conditions and goals before instructions: "To delete the document, click
  **Delete**," not "Click **Delete** if you want to delete the document."
- Write reference descriptions in the third person, such as "Compares two
  manifests." For docstrings, follow `coding-standards`.
- Use italics for emphasis. Use bold only for UI labels and for labels at the
  start of a list item. Never use all caps for emphasis.
- Use the Oxford comma.
- Use semicolons only between closely related clauses or in a list whose items
  contain commas.
- Keep text in parentheses short, and don't put anything the reader needs inside
  it.
- Use straight quotation marks. Put periods and commas inside the closing
  quotation mark, except after a literal string that the reader types or matches
  exactly.
- Spell out zero through nine. Use numerals for 10 or more, for versions, for
  technical quantities and measurements, such as "8 pixels," "128 bits," or "4
  spaces" of indentation, and for any number in a sentence that also has one
  greater than 9.
- Use commas as thousands separators, as in "1,532." Write "10 times," not
  "10x."
- Write dates as "January 19, 2026." When a date must be numeric, use
  "2026-01-19."

## Headings and navigation

Give headings unique names in sentence case. Start task headings with a verb.
Keep questions for FAQs. Preserve the spelling of proper names and interface
labels. Use descriptive link text and relative links within a project.

For page hierarchy, cross-references, and how to write symbols or key
combinations, consult the [formatting reference](references/formatting.md).

## Lists, tables, and procedures

Introduce every list, table, and procedure with a complete sentence, unless it
directly follows a heading that already says what it is. End that sentence with
a colon when the list, table, or procedure comes right after it. Write "To
customize the buttons, follow these steps:", not "To customize the buttons:".

For lists, follow these rules:

- Use a numbered list when order matters, and a bulleted list otherwise.
- Don't make a list of one item, except for a procedure with one step.
- If any item is a full sentence, end every item with a period, including the
  fragments. Otherwise, end none of them with a period.
- A bold label can start an item. Put the colon outside the bold, as in
  `**Fast**: uploads only the files that changed`.

Use a table when readers benefit from comparing entries side by side, not just
because the entries have several fields. A table of pairs, such as a word and
its replacement, is fine when it has enough rows that two columns are quicker to
scan than a list.

Use one notation for all the numbers in a table column, such as decimals or
powers of ten, so that readers can compare the rows.

For procedures, follow these rules:

- Give each action its own step.
- Say where before saying what: "In the Tidepool dashboard, click **Settings**."
- Start an optional step with "Optional:".
- Put each command the reader runs in its own code block. After a command with
  one placeholder, explain it in a sentence, such as "Replace `FILE-PATH` with
  the path to the file." For several placeholders, write "Replace the
  following:" and explain them in a list.
- For runnable examples, show output in a separate code block, introduced with
  "The output is similar to the following:". Show left-out lines of output as
  `...`.
- Include a step as obvious as "Open a terminal" only for beginners.

Use a note or warning only for something the reader must not miss, and never put
two in a row. Don't put a step, a prerequisite, or something the reader needs to
continue inside a note.

## Code and placeholders

Put exact commands, options, identifiers, values, filenames, and paths in
backticks. Write "file" after a filename, outside any link. Keep punctuation
outside literal strings. Fence examples with a language and omit prompts from
copyable commands.

Write `<lowercase-with-hyphens>` for a placeholder in a syntax description and
`UPPERCASE-WITH-HYPHENS` in a command to copy. See the
[formatting reference](references/formatting.md) for examples and exceptions.

## Check a saved document

Use the optional checker for a substantial draft or a requested style audit. Run
it from the skill directory with the path to the Markdown file.

```sh
uv run --no-project --no-python-downloads --python 3.14 scripts/check_draft_style.py DRAFT-PATH
```

Replace `DRAFT-PATH` with the file path. The JSON report flags possible issues
with list introductions, inconsistent periods in simple lists, filenames, bold
labels, and quoted references to headings without the word "section". It also
flags exclamation marks and phrases such as "simply" and "click on" in prose.
Exit status 0 means no candidates, 1 means review the findings in context, and 2
means the check failed. Preserve literal examples and intentional exceptions.
