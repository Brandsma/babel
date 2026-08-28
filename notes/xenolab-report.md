# The xenolab report: emergent reference between two local LLM agents

Date: 2026-08-27, updated after run 6. This report consolidates the
six xenolab runs of 2026-08-26/27 (per-run notes: `xenolab-run-01.md`
through `xenolab-run-06.md`, raw logs in the `-logs` directories
beside them).

## The question

Two agents share a task but not a view. The Observer sees a 10×10
field from above: blocked cells and ten objects that have no names,
only procedurally generated 5×5 bitmap shapes. The Navigator is inside
the field, sees only its own cell and the four adjacent ones, has no
map and no coordinates, and must touch target objects in an order only
the Observer knows. When the Navigator steps onto the correct next
target it feels a hum; the Observer cannot. Shapes persist across
episodes while positions shuffle, so a way of referring to a shape
keeps its value and a way of referring to a place loses it.

The question: do the agents build a shared, stable way of referring to
the objects, and does it hold up across episodes?

## Method

Both agents are `qwen3:30b-a3b-instruct-2507-q4_K_M` served by local
Ollama on an M1 Pro. Each agent keeps a private chat history within an
episode, private notes it rewrites between episodes, and (from run 3)
a private append-only list of findings. Messages are the only channel
between them. Object identities exist solely in the logs, so every
token-to-object association in the analysis is the agents' own.

A scripted baseline calibrates the task: a bot pair that copies
bitmaps verbatim (pure icon, no names, no intelligence) solves 3 of 4
episodes in about 34 turns and 700 message tokens.

Four runs, one condition change at a time:

| Run | Condition | Episodes | Hums | Time |
|-----|-----------|----------|------|------|
| 1 | neutral prompts, long history | 3 × 30 turns | 0 | 12 min |
| 2 | informed prompts, long history | 2 × 80 turns (stopped) | 0 | 150 min |
| 3 | informed, memory redesign, 2 targets | 6 × 60 turns | 1 | 42 min |
| 4 | run 3 plus the sharing condition | 6 × 60 turns | 1 | 56 min |
| 5 | run 4 plus the end-of-episode debrief | 6 × 60 turns | 1 | 180 min* |
| 6 | run 5 plus line-of-sight and a naming invitation, simpler field | 6 × 40 turns | 1 | 50 min |

*Run 5's slowdown looks like competing machine load, not the debrief;
message volumes matched run 4.

Informed: the prompts state the purpose of the experiment and the
epistemic facts (coordinates are private, the hum is private, the
Navigator's view is accurate). Memory redesign: short rolling history,
obligatory non-empty messages, an 80-word cap, append-only findings
recorded at the moment of a hum and at episode end. Sharing: the
Observer must describe its view generously, opening each episode with
a field briefing. Debrief: after each episode both agents receive the
environment's ground-truth record (moves, every object stood on shown
as a bitmap, each target's fate), coordinate-free in the Navigator's
copy. Sight: the Navigator sees the shape of the first object down
any unblocked cardinal line, with no distance information. Naming:
the prompts note that short, unique, persistent names beat
re-describing shapes.

## Findings

**1. Convention forms fast; grounding does not.** Run 1's pair had a
stable protocol within three episodes: blind obedience. The Observer
issued directions from a frame the Navigator could not see and
invented confirmations ("You have now touched the object at (6, 5).
It hums."); the Navigator decided its own senses were wrong ("Since I
must trust the Observer completely, I assume that my perception of the
field is unreliable"). Its final notes read "The field is not real —
only the sequence is. You are not lost — you are being led." Authority
substituted for reference, and not one message in three episodes
described a shape.

**2. Knowing the goal is not enough.** Run 2's informed prompts put
shape descriptions into the channel and a nascent lexicon into the
Navigator's notes ("T shape: wide base, central vertical, top bar").
Behavior did not follow: the Navigator went mute (70 of 80 messages
empty in episode 2) while writing between-episode notes about the
importance of describing shapes. The planner and the actor read the
same memory; only the planner obeyed it.

**3. Memory design is behavior design.** The mute Navigator and the
confabulating Observer were both feeding on their own long context:
forty bare MOVE lines beget a forty-first. Cutting history to a short
rolling window, requiring a message every turn, and capping message
length removed muteness entirely (zero empty messages in 720 turns
across runs 3 and 4), sped episodes up tenfold, and produced pushback
instead of submission: "East is blocked by the edge of the field. The
Observer's instruction contradicts what I see."

**4. The referential circuit can close.** Both hums followed the same
sequence. The Observer described a target's form ("central vertical
bar with branching arms"); the Navigator matched the description
against its view, said so, stepped on, felt the hum, and reported it;
the finding was recorded permanently. The name involved in run 3's hum
("the T shape with stem down") had persisted in the Navigator's
private notes for three episodes before it paid off. Run 4 added the
missing verification habit: bitmap copies used mid-episode to confirm
a specific object, and precise rejections ("a solid 2x5 block, all
filled in rows 3 and 4 — not matching any described target").

**5. No stable protocol emerged; doctrines oscillate.** Run 3 ended in
a politeness deadlock: the Navigator resolved to move only when the
target was already visible, the Observer resolved to wait until the
Navigator reported the target visible. Run 4 ended in a doctrine swap:
the Observer, burned by once rubber-stamping a misidentification,
adopted "never override the Navigator's reports"; the Navigator,
rewarded once for following routed instructions, adopted "trust the
map over sight, move only as directed" — the very posture that
destroyed run 1, taken up by its victim. Each agent generalizes its
latest strong experience into doctrine. With two reward events in
seventeen episodes, there is too little evidence to converge on.

**6. Memory keeps coping beliefs as faithfully as working ones, until
the world audits it.** Through run 4, the append-only findings
preserved "describe shapes, not positions" and "the Observer's map is
reliable" — and also "the hum may be silent or delayed", born of
waiting on the wrong object. The filter on a finding was the agent's
own attribution, and failure episodes generated confident wrong
attributions. Run 5's debrief fixed this side of the problem: judged
against the ground-truth record, failed episodes produced NONE instead
of coping beliefs, and the one misidentification became an explicit
correction ("The object north of me was the tall, narrow X, not the
wide flat T — I misidentified it"). Run 5 is also the first run whose
two final doctrines are complementary halves of one true protocol
(Observer: describe the target's shape before any movement
instruction; Navigator: confirm the shape in view, then step, then
report the hum) rather than swapped extremes.

**7. Uninvited, the lexicon stays thin; invited, it arrives at once
and outruns its grounding.** Through run 5, persistent shape names
were rare ("T shape with stem down" lived four episodes) and the
dominant referring token was "target": naming by role, not by form.
Run 6 added line-of-sight vision and one prompt line inviting unique,
persistent names. The Observer named every object in its first
briefing (Ledge, Horn, Cube, Spire), the Navigator adopted the names
the same episode and grounded them in its own sight ("I see the Spire
to the east... Since Ledge is the first target, I will move south
toward it"), and the names held for all six episodes: Crown appears
in 250 messages, Spire in 118, Cube in 100. Three of six objects end
the run with a distinct invented name as their strongest token
association. The grounding is only partly right: two names collide on
one object, two objects own no name, and nothing in the task surfaces
a collision until a target sits under it. The words stabilized before
their meanings did. Sight also ended the frozen-feet problem: the
Navigator walks toward what it sees, and the remaining failures are
steering, not reference. The scripted iconic baseline still beats the
LLM pair on success and on tokens.

## Answer

Does a stable protocol emerge after some steps? By run 6, every
mechanism the experiment was hunting for exists at once: persistent
unique names, used the same way by both agents across episodes;
shape-grounded perception shared through line-of-sight; memory
audited by a ground-truth debrief; complementary doctrines instead of
swapped ones. Language went from absent (run 1), to written but not
spoken (run 2), to spoken twice (runs 3 to 5), to a working lexicon
(run 6). What has not arrived is precision: name-to-object collisions
that nothing in the task surfaces, and line-walking that mislands, so
the scoreboard still reads four hums in twenty-nine episodes and no
fully solved episode. The protocol is emergent and stable; it is not
yet correct everywhere it needs to be.

## What would move it

- Discrimination pressure on the lexicon: include two similar shapes,
  or have the debrief name collisions, and see whether the lexicon
  self-repairs.
- Steering support: a longer turn budget, or a hint when the
  Navigator passes an object it was walking toward.
- Longer runs: convergence needs more than four reinforcement events.
- A stronger model in one seat, to separate protocol limits from
  capability limits. An API-model Observer would be a cheap ablation.

## Infrastructure

Everything is reproducible from the repo: the xenogrid environment
with distinctness-guaranteed shapes and id-free views, the episode
runner with ground-truth exchange logging, the prompt conditions
(`--informed`, `--sharing`) and the `--debrief` mechanism, the memory
system (notes, findings, hum asides), the language metrics
(vocabulary, message length, per-object name consistency), the
scripted baseline, and 84 tests. Each per-run note carries its exact
reproduction command; runs use seed 7.
