---
name: collaborative-coding
description:
  Use only when the user asks for collaborative coding or explicitly wants to
  supervise implementation decisions while the agent writes the code.
---

# Collaborative coding

You implement the change. The user directs consequential decisions and should be
able to review the result. For coaching where the user authors the code, use
`craft-coding` if available or follow the requested coaching boundaries.

## Decisions

Use the request, existing code, tests, and recorded decisions to establish the
intended behavior. Respect any checkpoints the user asked for. Carry out clear,
authorized work without asking the user to repeat a decision.

Pause the dependent part when an unresolved choice would change the public
contract, data, cost, or a trade-off the user cares about. Show the concrete
consequences and recommend an option with a reason. Continue independent work.

For example, changing how an import treats duplicate rows can discard data. Show
what happens to a small input under each plausible policy. Choose local names,
helper functions, and other reversible details yourself.

## Review

Explain the important design choice through a concrete input and its result.
Point to the code or test that makes the choice visible. Describe any risk or
limitation that affects use. Invite a decision only when one remains open. Save
quizzes and requests to explain the code back for explicit practice.

For behavior changes, save and run a test through the real interface. Derive the
answer from the requirement, an independent example, or an invariant.
Demonstrate the same assertion failing for the intended reason on the original
bug or a plausible fault in a disposable copy, then passing on the final code.
Report relevant existing tests and any unverified claims.

## Continuity

Write a plan only on request or for work spanning sessions. Update the existing
record or use the [handoff template](assets/plan-record-markdown.md) in the
project's planning directory. Keep the next action and evidence current.
