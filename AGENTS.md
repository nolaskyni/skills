# Agent instructions

This repository contains reusable Agent Skills. Keep instructions for agents
working in this repository in this file. Keep instructions that agents need when
using an installed skill in that skill's directory.

## Before writing

Read the files you will change, the relevant plan in `plans/` if one exists, and
related skills before proposing changes. Check the working tree and preserve
unrelated changes.

Use the repository copies of
[`coding-standards`](skills/programming/coding-standards/SKILL.md) and
[`technical-writing-guidelines`](skills/writing/technical-writing-guidelines/SKILL.md)
for the conventions relevant to the change. Use
[`collaborative-skill-writing`](skills/writing/collaborative-skill-writing/SKILL.md)
only when the user requests collaborative drafting or that skill.

Refer to existing guidance rather than copying its rules into this file or
another skill. When proposed instructions overlap with an existing skill,
identify which skill owns the behavior before adding them.

## Write and organize skills

Place each skill at `skills/<category>/<skill-name>/SKILL.md`. Use an existing
category when it fits, and use lowercase kebab-case for the skill's directory
name.

Follow the [Agent Skills specification](https://agentskills.io/specification)
for the skill format. The category layout and companion-skill rules in this
section are repository conventions, not specification requirements.

Start each `SKILL.md` file with YAML frontmatter containing `name` and
`description`. Match `name` to the skill's directory name. Names must be 1 to 64
characters, contain only lowercase letters, numbers, and hyphens, and neither
start nor end with a hyphen nor contain consecutive hyphens.

Descriptions must be 1 to 1,024 characters. Describe what the skill does and
when to use it so that an agent can identify relevant requests without reading
its body. Include exclusions when similar requests need different behavior.

Describe the outcome a skill must produce and how to recognize a good result.
Prescribe a procedure or a required step only when an evaluation shows that
agents fail without it. Record that evidence, with a link to the record in
`plans/evals/`, in the skill's plan in `plans/`, not in the distributed
`SKILL.md` file. When a script or test can check a rule, enforce the rule with
one, as the commit-message-guidelines checker does, and keep prose for judgment.

Keep the skill's purpose, core instructions, and directions to supporting files
in the `SKILL.md` file. Add supporting files when they serve a specific need:

- Put detailed guidance that applies only to some tasks in `references/`.
- Put templates, configuration files, and other files used in outputs in
  `assets/`.
- Put reusable executable helpers in `scripts/`.

Put tests for a skill's scripts in `tests/<category>/<skill-name>/` at the
repository root, not in the skill's directory, so that installed copies don't
include them.

In the `SKILL.md` file, explain when to read or use each supporting file.
Resolve paths to supporting files relative to the skill's directory.

Keep the `SKILL.md` file under 500 lines and aim for fewer than 5,000 tokens in
its instructions, as the specification recommends. Keep the core workflow in
that file and move detailed material into references that agents read when
needed.

Use relative links to skills in repository-only documents, such as the root
`AGENTS.md` file and `README.md` file. In files distributed with a skill, refer
to other skills by name in code font, as in `coding-standards`. A companion
skill might be installed in a different directory. For each required companion
skill, explain what it handles and what to do if it is unavailable.

## Verify changes

Use the repository's formatter and linter configurations for changed files.
Follow [`coding-standards`](skills/programming/coding-standards/SKILL.md) for
the tools and commands to run.

When you add a skill or change its frontmatter or directory layout, run the
[specification's validator](https://agentskills.io/specification#validation)
with `uvx --from skills-ref agentskills validate <skill-directory>`. If the
validator is unavailable, report that specification validation did not run.

When you add a skill, or when the models you target change, compare the skill
against a run with no skill installed, not only against its previous version.
Record the host, model, and reasoning effort. If a skill or instruction doesn't
beat the no-skill run on a target model, propose narrowing or removing it.
Removing instructions is a valid change.

`scripts/target-models.txt` lists the models that skills are expected to be
evaluated on. A skill can record its evaluations in the optional
`metadata.evaluated-models` field of its frontmatter, as space-separated model
IDs, and the date of the latest one in `metadata.evaluated-on`. List a model
only when an evaluation record compared the skill's current text against a run
with no skill installed on that model. `evaluated-on` is the date of the latest
such evaluation. Run `uv run --no-project scripts/check_evaluated_models.py` to
list skills that lack a target model. The check reports by default and fails
with `--strict`.

For a behavior change, describe a realistic request and the observable result
that would count as success. Check a nearby case where the skill should stay out
of the way. Run model trials only within an authorized budget. Report structural
checks separately from observed agent behavior.

## Maintain the repository

When an approved change adds, removes, renames, or changes the purpose of a
skill, update its entry in the README catalog.

Update a plan when the user asks or work spans sessions. Preserve confirmed
decisions and distinguish proposals from results.

Limit changes to the requested work and supporting updates it requires. Report
unrelated issues without fixing them unless the user approves.

## Write commit messages

Follow the repository's copy of
[`commit-message-guidelines`](skills/programming/commit-message-guidelines/SKILL.md).
Apply its attribution rules alongside the README's "AI usage" disclosure.

When a commit changes one skill, use the skill's directory name as the scope,
such as `docs(coding-standards): add Lua rules`. Use the same scope for a change
to that skill's README catalog entry. Omit the scope when a commit spans
multiple skills or changes only repository files, such as the `AGENTS.md` file,
the `README.md` file, or root configuration.
