# Agent Skills

A collection of Agent Skills for extending AI capabilities in learning,
programming, writing, and more.

## Available skills

### Learning

- [`tutoring`](skills/learning/tutoring/SKILL.md): Plans multi-session learning
  paths, teaches topics with guided practice, quizzes you to identify gaps, and
  helps you review earlier material through retrieval practice.

`tutoring` can save progress and learning paths in Markdown or Obsidian notes.

### Programming

- [`coding-standards`](skills/programming/coding-standards/SKILL.md): Applies
  coding conventions and tool configurations when writing or reviewing code.
- [`collaborative-coding`](skills/programming/collaborative-coding/SKILL.md): On
  request, lets you direct consequential design choices while the agent
  implements and verifies the code.
- [`commit-message-guidelines`](skills/programming/commit-message-guidelines/SKILL.md):
  Writes and reviews commit messages with consistent structure and formatting.
- [`craft-coding`](skills/programming/craft-coding/SKILL.md): Coaches and
  reviews as you author a solution, with examples, incomplete scaffolds,
  concrete draft edits, and routine operations you explicitly request.

### Research

- [`paper-filing`](skills/research/paper-filing/SKILL.md): Names and files paper
  PDFs as `(Author, Year) Title`, and checks that each has a verified source and
  the right publication version.
- [`zotero-records`](skills/research/zotero-records/SKILL.md): Links filed PDFs
  to their Zotero records and checks the library for duplicates, missing links,
  and differences from Crossref, without unrequested metadata changes.

### Writing

- [`collaborative-skill-writing`](skills/writing/collaborative-skill-writing/SKILL.md):
  On request, helps you turn a preference or observed failure into a focused
  skill and evaluate its effect.
- [`decision-records`](skills/writing/decision-records/SKILL.md): Records a
  finished project's lasting decisions, rejected alternatives, evidence, and
  gaps so that its plan can be deleted.
- [`technical-writing-guidelines`](skills/writing/technical-writing-guidelines/SKILL.md):
  Applies consistent style and wording when writing or reviewing documentation.

## Install the skills

Install the collection as a plugin, or install the skills alone. Use one
installation method for each agent, so that each skill loads from one place.

### Claude

To install the plugin in Claude Code, run the following command:

```text
/plugin install nolaskyni-skills --marketplace nolaskyni/skills
```

To install it in the Claude desktop app, follow these steps:

1. Open **Customize** and go to the **Plugins** tab.
2. Click **Add**, then select **Add marketplace**.
3. Enter `nolaskyni/skills`, and install nolaskyni Skills from the marketplace.

### Codex and ChatGPT

To install the plugin in Codex, follow these steps:

1. Add the marketplace:

   ```sh
   codex plugin marketplace add nolaskyni/skills
   ```

2. Install the plugin:

   ```sh
   codex plugin add nolaskyni-skills@nolaskyni-skills
   ```

After you add the marketplace, the ChatGPT desktop app also lists it in its
plugin directory.

### Cursor

To use the plugin in Cursor, copy a checkout of this repository to
`~/.cursor/plugins/local/nolaskyni-skills/`, then reload the editor.

### Other agents

To install only the skills, run the following command:

```sh
npx skills add nolaskyni/skills
```

## Use the skills

After installation, name the skill in your request to the agent. For example:

```text
Use the tutoring skill to help me build a study plan for linear algebra.
```

In Claude Code, the plugin also provides each skill as a command with a prefix,
such as `/nolaskyni-skills:tutoring`.

## AI usage

AI assists with drafting, reviewing, refining, and testing Agent Skills, with
human review.

## Acknowledgements

The `craft-coding` skill is based on
[an article by Peter Bloem](https://peterbloem.nl/blog/craft-coding).

## License

The contents of this repository are available under the [MIT License](LICENSE).
