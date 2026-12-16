---
name: decision-records
description:
  Write or update a decision record that keeps a finished project's lasting
  reasoning, such as choices, rejected alternatives, test evidence, replaced
  choices, and known gaps, so its plan can be deleted. Use when work is done and
  a plan is about to be deleted, or when the user asks to record decisions. Not
  for choosing between options, resuming paused work, or small choices.
---

# Decision records

A decision record keeps the reasoning that outlasts a piece of work, so any
agent later, in Claude Code, Codex, or Pi, can read why the work is the way it
is. It records decisions that were made. It doesn't help make them; the
collaborative skills do that through their plans. For resuming active work, use
the plan itself. A paused plan stays and is the record.

## What a good record contains

- Each lasting choice with its reason, who decided it, and the date a source
  gives.
- The alternatives rejected, and why.
- Test evidence, and how the tests were run.
- Choices later replaced, as a one-line note under the choice that replaced
  them: the earlier choice, its date, and why it changed. Records may live
  outside version control, which leaves no history to recover them from.
- Known gaps and unresolved questions. Copy every open question, or it is lost
  when the plan is deleted.
- Sources: plan paths, commit hashes and headers, test-result folders, and each
  conversation's agent, date, and session ID when known.

Leave out milestones, progress, small or mechanical choices, and any reason the
sources don't support. Mark each decision `approved` only when the user chose or
confirmed it. Record an agent's unconfirmed choice as `default`, never as
`approved`, and never promote a proposal to a decision.

## Where it goes

Use the project's existing records location and format, even when that means one
numbered file per decision; in that format, give each `default` its own entry
and state that the user hasn't confirmed it. Otherwise write one file per skill
or area, grouped by topic, to `decisions/` at the repository root, and make sure
Git ignores it.

## Write it

Read [the template](assets/decision-record-template.md) and fill it in from the
plans, commits, and conversation that hold the decisions; group decisions under
topic headings named for parts of the work. Don't recover decisions from agent
session transcripts. Omit any line or section with nothing to fill in.

Run `scripts/check_decision_record.py <record>` (Python 3.14). It reports, and
never edits, unfilled placeholders, invalid statuses or dates, malformed
decision and open-question lines, empty sections, a missing Sources section, and
relative links that don't resolve. Fix what it reports. It can't judge whether a
reason is supported.

## Update an existing record

Add new decisions under their topic. When a decision replaces an earlier one,
move the earlier choice into a "Replaces" line under the new one.

## Before deleting the plan

The plan can be deleted when the record holds every decision with its rejected
alternatives and evidence, every `default` marked, every open question, and
every known gap, and each claim traces to a source. A reader with only the
record should be able to explain why the work is the way it is.

Never delete a plan, or anything else, without the user's explicit confirmation.
Ask which finished plans to retain. Don't commit the record unless asked. Use
`technical-writing-guidelines` for prose and `coding-standards` for Markdown
syntax.
