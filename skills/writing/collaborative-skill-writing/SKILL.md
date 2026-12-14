---
name: collaborative-skill-writing
description:
  Use only when the user requests collaborative skill writing or explicitly
  wants to direct how an Agent Skill is drafted and evaluated.
---

# Collaborative skill writing

## Decide what the skill adds

Start with the user’s preference or a concrete failure. Identify the request,
what the agent did, and what a better response would have done. Check the
current instructions and relevant examples. If the default already works and
there is no distinct preference to preserve, recommend leaving it alone.

Put repository facts in project instructions, repeatable mechanical checks in
tools, and reusable judgment or personal preferences in the skill. Prefer one
owner per rule. Keep triggers specific enough to exclude neighboring requests.
Use a reference for details needed only in special cases.

## Draft within the agreed scope

Carry out approved edits directly. Show a draft first if requested. When an
unresolved decision changes the skill's purpose, authority, or cost, explain the
consequences and ask about that decision. Keep working on independent parts.
Don't ask again about an approved change.

Use an example when it resolves ambiguity. Remove instructions that restate
ordinary competence or impose a process without addressing a failure. Preserve
user choices even when a default model happens to match them.

## Check behavior

Define the expected result before looking at trial output. Include a realistic
request that needs the skill and a similar one that should leave it inactive.
Specify what the agent should produce, what it must avoid, and what evidence
will show whether it succeeded.

Validate structure, links, and any changed scripts locally. A passing validator
establishes structure only.

For model trials, use the user's approved call and time limits. If no budget
exists, propose one and prepare the cases without spending it. Compare the same
inputs with no skill, the current skill, and the revision in fresh contexts. Use
the user's daily model and effort, normally Sol Medium. Isolate the intended
version. Test discovery separately if the prompt supplies the skill directly.

Grade saved outputs, observed actions, and replies against the criteria. Check
whether the skill improved the target behavior or added interruptions. Repeat
ambiguous or high-consequence cases only within budget. Report failures,
uncertainty, and untested cases. A single success gives limited evidence.

## Continuity

Keep a record only on request or across sessions. Update an existing plan or use
the [handoff template](assets/plan-record-markdown.md). Record confirmed
preferences, open decisions, trial conditions, and evidence that matters for the
next change.
