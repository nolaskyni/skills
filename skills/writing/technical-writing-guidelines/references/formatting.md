# Formatting details

## Symbols

In prose, write words instead of symbols that stand for words:

- Write "to," "then," or "becomes" instead of an arrow, such as `→` or `->`.
- Write "about" or "approximately" instead of `~`.
- Write "3.10 or later" or "at least 8 GB" instead of a comparison symbol, such
  as `>=` or `≥`.
- Write menu paths in words: "In the **Settings** menu, click **Credentials**."
  For a long path, give each menu its own numbered step. Never put `>` between
  menu names.

Keyboard shortcuts are the exception. Put each key in its own `<kbd>` element,
and join keys that the reader holds down together with `+` and no spaces, as in
`<kbd>Control</kbd>+<kbd>C</kbd>`. For keys that the reader presses one after
another, write "then," as in `press <kbd>G</kbd>, then <kbd>I</kbd>`. Follow
these rules for key names and operating systems:

- Capitalize letter keys, as in `<kbd>S</kbd>`.
- Spell out modifier keys, such as Control, Command, and Option, and keys that
  look like punctuation, such as Plus, Minus, and Comma.
- Write arrow keys as words, as in `<kbd>Up Arrow</kbd>`.
- When a shortcut differs by operating system, give the Windows and Linux
  shortcut first and the macOS one in parentheses, as in
  `<kbd>Control</kbd>+<kbd>C</kbd> (or <kbd>Command</kbd>+<kbd>C</kbd> on macOS)`.

In code, math, and tables, symbols are fine. Use the correct character, such as
`≥`, `×`, or `°`, not an ASCII stand-in, such as `>=`, `x`, or `deg`. Other
non-ASCII characters are fine anywhere, but take care with characters that look
like ASCII ones, such as the minus sign, curly quotes, and the non-breaking
space, because raw text can't show the difference.

For rendered mathematical expressions, follow the source syntax specified by
`coding-standards` or the document's math-rendering tool. LaTeX commands such as
`\times` and `\geq` produce mathematical symbols and aren't ASCII substitutes
for them.

In a document that renders math, write a power of ten in math syntax, such as
`$2.6 \times 10^{-7}$`, not in E notation, such as `2.6e-07`, which is code
syntax. Keep E notation in code, in commands, and in names, such as the setting
name `adam-lr-1e-3`.

Never use em dashes or en dashes. In Pandoc files, this includes `---` and `--`
inside a sentence, which Pandoc turns into dashes. Use a period, comma, colon,
or parentheses instead, or rewrite the sentence.

In prose, write ranges with "to," as in "Python 3.10 to 3.13." In tables and
other tight spaces, use a hyphen with no spaces, as in "2012-2016."

## Headings and page structure

Write headings in sentence case. Capitalize the first word and preserve the
casing of proper names, acronyms, and code identifiers. When quoting an
interface label or the title of another work, use its original casing.

Start a task heading with a verb, as in "Configure a remote." Write statement
headings such as "Features." FAQ entries can be questions, such as "Does
Tidepool delete files from my bucket?" Omit the final period in headings.

Give every heading a unique name within its file, so that a reference such as
the "Examples" section points to one place. When a repeated name feels natural,
qualify it, as in "Python examples."

Put text between a heading and its first subheading when readers need help
understanding what the subsections have in common or choosing among them. Refer
to them as "the following sections," not "this section" or "these sections,"
which are ambiguous. A page title, catalog, or reference outline can lead
directly into subheadings when their relationship is clear from the headings
alone.

Use these sections where they help the reader: an introduction that says what
the reader will do, a "Before you begin" section for prerequisites, expected
output after a step, a "Next steps" section, an FAQ, and a closing summary.
Don't label a summary "TL;DR."

## Code in text and placeholders

Use code font for anything the reader types, runs, or matches exactly, such as
commands, flags, filenames, paths, names from code, environment variables, and
literal values like `true`. Don't use code font for product names or domain
names, and link to a URL that the reader opens in a browser instead.

Also follow these rules for code in text:

- Don't use code as an English word. Write "send a `POST` request," not "`POST`
  the data."
- Never make code plural or possessive. Write "the value of `ADDRESS`," not
  "`ADDRESS`'s value."
- Add "file" after a filename, as in "the `.gitignore` file." When the filename
  is linked, keep "file" outside the link, as in "the [`.gitignore`](.gitignore)
  file."
- Don't put quotation marks around code unless they're part of the code.
- Use code font, not `<kbd>`, for text that the reader types, such as a command.

Fence every code block and name its language, as in ` ```sh `, or ` ```text `
for output. Never mark a code block by indenting it. For line length and
indentation inside code, follow `coding-standards`.

Omit shell prompts from commands and scripts intended to be copied and run,
including commands split across multiple lines. Use `$` only in terminal
transcripts where it helps distinguish commands from output. Put it before each
new command, never before continuation lines.

Write placeholders in one of two styles, depending on what the reader does with
them:

- To show syntax, such as a command synopsis or the form of a template, use Git
  style. Write `<lowercase-with-hyphens>` for a value, `[...]` for an optional
  part, `a | b` for a choice, `( )` to group a choice, and `...` for a part that
  can repeat, as in `git commit [-m <message>]`.
- For content that the reader fills in and uses, such as a command they run or a
  Markdown template they copy, use GitHub style. Write `UPPERCASE-WITH-HYPHENS`
  where the value goes, ideally inside a string, as in
  `tidepool remote add NAME URL`.

Git style matches Git's own documentation and doesn't clash with all-caps
literals, such as `BREAKING CHANGE`. GitHub style is safe to paste into a shell
and doesn't clash with angle brackets in code, such as generics or HTML.

Always put a placeholder in code font. In a code block, write it without
backticks: the block is already code font, and backticks would become part of
the text. In a template file shown as rendered Markdown, put each placeholder in
backticks. If a placeholder would need literal angle brackets around it, as an
email address does, show a filled-in example instead. In a Markdown template,
describe optional sections in prose rather than marking them with `[...]`. After
a command with placeholders, explain them as the "Lists, tables, and procedures"
section describes.

## Cross-references

Link to another file with a path relative to the current file. Integrate the
link into the sentence when it supports the instruction. For a standalone
reference, introduce the link with "For more information, see":

```markdown
For more information, see [Push data](push-data.md).
```

When the link text doesn't show why the destination is relevant, say what it's
about. Write "about," not "on":

```markdown
For more information about remotes, see [Push data](push-data.md).
```

For link text, use either the destination's exact title, with the title's
capitalization, or a description capitalized as part of the sentence, as in
`see [how to push data](push-data.md)`. Link text must make sense on its own, so
never use "click here," "here," or "this document" as link text. Don't put link
text in quotation marks.

Refer to a section of the same file by name, in quotation marks, with the word
"section," and without a link, as in `see the "Backticks" section`. Agents
mostly read raw Markdown, and a link to a heading breaks when the heading is
renamed. In a long document that people read on GitHub, you can link to the
section instead, as in `see the [Backticks](#backticks) section`.

Capitalize the label in a reference to a numbered or lettered part of a
publication, such as Figure 1, Algorithm 1, Section 3.2, Equation (1), Table 2,
or Appendix A. Preserve the source's numbering, including parentheses around
equation numbers. For example, write "Equation (1)" if the source labels it
`(1)`, and "Equation 1" if the source labels it `1`. Use lowercase for generic
references, such as "the figure," "the algorithm," and "the next section."

Refer to another skill by name in code font, as in `coding-standards`, without a
link. Skills are often installed one folder at a time, so a relative path from
one skill to another can break.

Write example links as code, as this section does, because editors and
markdownlint flag a link whose file or heading doesn't exist.

Put the title of a full-length work, such as a book, in italics, as in _The
Chicago Manual of Style_.
