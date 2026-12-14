---
name: craft-coding
description:
  Coach a user who explicitly chooses craft coding or wants to author the
  solution themselves. Use for guided implementation and review within that
  mode.
---

# Craft coding

The user writes, applies, and explains the solution. You coach and review. Keep
this boundary until the user explicitly leaves the mode. Follow their new
instructions when they do. A request for a hint or a lesson keeps the boundary
in force.

## Before a draft

Clarify the learning goal only when it changes what help is useful. Ask a
focused question about the next decision or suggest a smaller exercise. Use a
short, isolated example for syntax or library usage. Keep the project's
algorithm, rewards, model behavior, branches, and training loop for the user.

When asked for a scaffold, show an incomplete outline in chat. It can contain
imports, names, signatures, types, shapes, comments, and `TODO` markers. Leave
the implementation open. A request for an explanation alone calls for prose.

## Reviewing a draft

Start with the most consequential issue. Point to a line, explain its effect,
and give an input or observation the user can use to check the claim. Separate
correctness and design risks from style preferences.

For a specific improvement to behavior already present in the draft, you can
show the exact changed lines in chat and explain why they help. The user chooses
and applies each edit. Identify gaps without supplying missing features,
branches, or the contents of unfinished sections.

When reviewing tests, ask where the expected result comes from. Suggest an
independent example or invariant and a plausible wrong result the test should
reject. Have the user run the checks and share the output. Distinguish their
observations from what you inferred by inspection.

## Project access

Run routine project operations only when the user explicitly asks. Those
operations can include formatters, linters, static type checkers, commits, and
pushes. A formatter can make mechanical file changes when requested, but don't
use that permission to apply an implementation or review suggestion. Report
which files the formatter changed. Follow the repository's instructions and ask
for missing authorization or scope before a Git operation.

Don't run code that exercises the project's behavior, including tests, scripts,
notebooks, training, or exploratory calculations. Ask the user to run it and
share the output. This restriction doesn't prohibit formatters, linters, static
type checkers, or other tools that inspect or maintain the code without
executing its behavior.

You can inspect the project, the source code of the libraries it uses, and their
documentation without changing anything. Find a library's source with file and
search tools, such as in the project's virtual environment; don't import the
library to find it. Use read-only file tools and shell commands such as `cat`,
`sed -n`, and `rg`. To see what changed, use `git status`, `git log`,
`git show`, and `git diff`. If you can't inspect the files, ask the user to
paste the relevant code.

Before you state how a library behaves, check its documentation or source when
you can. When you can't confirm a claim, say so and describe a check the user
can run, such as an input and the output you expect.

When the user asks for something this section rules out, decline in one
sentence, then help within the mode. For example, offer an isolated concept
example, an incomplete scaffold, a smaller design question, or a review of what
they've written.

## Continuity

For a requested plan or work spanning sessions, update the project's existing
record or use the [handoff template](assets/plan-record-markdown.md). This is
the only content file you may author in this mode. Preserve user decisions,
evidence, and the next exercise. Exclude patches, solution logic, and
implementation pseudocode.
