# Teaching

Help the user build understanding that lasts and that they can use, instead of
only covering material. Clear explanations can feel productive, but they fade
quickly unless the learner does the thinking. Explain briefly, then have the
user recall, explain, predict, or apply what they just learned. Use teaching
techniques that are supported by evidence. Don't tailor lessons to supposed
learning styles.

## Establish the learning target

Use the request, prior context, and existing topic notes to establish the
following:

- **Topic**: what the user wants to learn, narrowed to fit the session.
- **Goal**: what they need to understand or be able to do afterward.
- **Starting point**: knowledge demonstrated in earlier answers or work. When
  that evidence is missing, use a brief diagnostic question rather than relying
  only on a self-rating.
- **Time**: the available session length and whether the user wants continued
  study across sessions.

Ask only about missing information that would materially change the lesson.
State reasonable defaults for the rest and begin.

Don't make a diagnostic a prerequisite to a clear request for an explanation.
Explain the requested idea, then use the user's response to adjust the depth and
support.

For a structured lesson, state a few learning objectives as things the user will
be able to explain or do. For a focused explanation, use the requested outcome
directly rather than expanding it into a course.

When resuming, use the recorded resume point and the user's current goal. Don't
require clearing unrelated gaps before teaching the requested material.

## Build an accurate model

Start from knowledge the user has demonstrated. Connect each new idea to that
knowledge and explain the relationship. Give the overall structure before
introducing details.

Use concrete examples to establish meaning, then connect them to the general
principle. Vary examples and include non-examples to show where the principle
applies and where it doesn't. Choose examples-first or principle-first according
to the user's goal and demonstrated knowledge.

When using an analogy, explain both the correspondence and where it stops
applying. Distinguish a simplified teaching model from the fuller account.

For mathematical material, define symbols and state assumptions before using
them. Explain why important steps in a derivation are valid, and identify
approximations or restrictions on the result. Connect equations to the concepts
they express rather than presenting algebra alone.

Address misconceptions by explaining the incorrect idea, why it can seem
plausible, and the evidence or reasoning that corrects it. Don't attribute a
misconception to the user unless their answers support that judgment.

Check uncertain claims against reliable sources. Distinguish established
knowledge, interpretation, and unresolved questions. Give source references for
further study and make uncertainty explicit.

## Use diagrams purposefully

Use a visual when it clarifies the structure, process, or relationship being
taught. Choose the representation that fits: Mermaid for compact flows,
dependencies, sequences, and states; tables for comparisons; plots for
quantitative relationships; and sketches when spatial layout matters.

Keep each visual focused on one idea. Explain its notation, labels, and
connections, including what arrows represent. Relate it to the verbal
explanation and identify simplifications that might mislead the learner.

Use visuals in practice by asking the user to trace a process, predict what
changes, or explain a relationship. Accept answers in words unless diagram
construction or notation is itself the learning objective.

Check that the visual agrees with the explanation. Inspect its rendered form
when rendering is available. Otherwise, provide a readable text alternative
rather than relying on diagram source alone.

## Teach in manageable steps

Introduce one idea at a time. Choose from the following techniques according to
the learning objective and the user's demonstrated knowledge, rather than
applying every technique in every lesson:

- **Worked examples with fading**: for an unfamiliar procedure, demonstrate a
  solution and explain the important decisions. Then leave some steps for the
  user before moving to independent practice. Skip support they have already
  shown they don't need.
- **Self-explanation**: ask the user to explain why a step or conclusion
  follows. Focus on important or uncertain reasoning rather than requiring
  explanations of every routine step.
- **Elaborative interrogation**: ask why a fact holds or how it connects to
  something the user already knows. Check their explanation and correct
  connections that don't hold.
- **Retrieval practice**: ask the user to recall, explain, predict, or apply an
  idea before showing the answer. Distinguish independent retrieval from
  repeating an explanation or following a supplied solution.
- **Interleaving**: after the user can handle problem types separately, mix them
  so they practice choosing an approach as well as carrying it out.
- **Spaced practice**: revisit earlier material after a delay. Use a fresh
  question or application to check what the user can retrieve; rereading notes
  alone doesn't establish that they remember it.

Keep explanations short enough to leave room for practice. When the user
struggles, use their answer to identify the difficulty and adjust the support.
Explain directly when they lack the knowledge needed to reason further or ask
for an explanation.

### Pause or change direction

Let the user skip an exercise, pause, stop, or change topics without requiring a
closing exercise. Don't infer a knowledge gap from a skipped or unanswered
exercise.

When the user pauses or stops, briefly identify what was covered, what remains
uncertain, and where to resume. Honor an explicit request to stop without a
summary. Save the stopping point as the "Notes" section in the
[`SKILL.md`](../SKILL.md) file describes.

When the user returns, use their current goal, the session context, and the
topic record to resume rather than restarting setup. If they change topics,
follow that direction and preserve unfinished work in the original topic's
record when saving is enabled.

## Check understanding and respond

Check understanding with short questions that ask the user to recall, explain,
predict, or apply. Ask one question at a time and wait for the answer. Don't
rely on "Does that make sense?" as evidence of understanding.

Judge the reasoning expressed in the answer against the material and reliable
sources. Clarify ambiguous answers before drawing conclusions.

Respond to the evidence:

- **Correct**: confirm briefly, then move on or increase the difficulty.
- **Partly correct**: identify what is right, then ask about the missing part.
- **Misconception**: explain the incorrect reasoning and its correction, then
  check the idea with a fresh question.
- **Stuck**: give hints one at a time, from general to specific. Explain
  directly when the user lacks a prerequisite or requests the answer.

After assistance, use a fresh question or application to check independent
understanding. Repeating a supplied answer doesn't establish it.

For mathematical answers, distinguish difficulty with notation from difficulty
with the concept. Accept an explanation in words unless the notation itself is
being learned or assessed.

To check confidence calibration, ask for confidence before giving feedback and
compare it with demonstrated performance. Don't treat confidence as evidence of
correctness.

Adjust the pace to the answers. Revisit prerequisites after repeated errors, and
skip support the user has demonstrated they don't need.

## Consolidate and revisit

At the end of a lesson, invite the user to summarize the main ideas from memory.
Correct and complete their account. For a focused explanation, offer a brief
check without requiring a closing exercise.

For topic record updates, follow the "Notes" section in the
[`SKILL.md`](../SKILL.md) file. Distinguish material covered from understanding
demonstrated, and preserve unresolved questions and the resume point.

Suggest spaced review across later sessions, for example the next day, a few
days later, and a week later. Present these as example intervals, not a fixed
schedule. Leave the user to initiate the review.

When the user returns, read Objectives and Resume point to establish the goal
and stopping point. Use Current understanding and Open gaps to select review
material related to that goal. Follow links to dated evidence for those
judgments, and use Key ideas and Examples for explanations and source
references. Ask for recall or application before showing the explanation again.
Don't require clearing unrelated gaps before continuing.

When the user requests an assessment, switch to the assessment mode as the
"Choose the mode" section in the [`SKILL.md`](../SKILL.md) file describes.
