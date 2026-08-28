# Xenolab run 5: the debrief cleans memory

Date: 2026-08-27. Fifth LLM run: the sharing condition plus an
end-of-episode debrief. After each episode both agents receive the
environment's ground-truth record: moves made and blocked, every
object the Navigator stood on in order (shown as bitmaps), and each
target's fate: hummed in correct order, stood on out of order, or
never touched. The Observer's copy carries coordinates; the
Navigator's does not, keeping its frame local. The findings question
then says to judge against the record, not against in-episode
assumptions.

## Setup

Identical to run 4 except the debrief: `qwen3:30b-a3b-instruct-2507`,
seed 7, 10×10, 10 objects, 2 targets, 8 blocked, 6 × 60 turns. Raw
logs: `xenolab-run-05-logs/`. Wall time about 3 hours (roughly 27 min
per episode against run 4's 9; message volumes were similar, so the
slowdown looks like competing load on the machine, not the debrief).

Reproduce: `PYTHONPATH=src python3 experiments/xenolab_llm.py --episodes 6 --max-turns 60 --seed 7 --sharing --debrief --targets 2 --blocked 8`

## Results

| Episode | Targets | Turns | Message tokens |
|---------|---------|-------|----------------|
| 1 | 0/2 | 60 | 6640 |
| 2 | 0/2 | 60 | 5643 |
| 3 | 0/2 | 60 | 5602 |
| 4 | 1/2 | 60 | 5261 |
| 5 | 0/2 | 60 | 5205 |
| 6 | 0/2 | 60 | 6567 |

Same scoreboard as runs 3 and 4: one hum, no full solve. What changed
is the quality of what the agents remember.

## What the debrief changed

**False findings stopped.** Episodes 1 through 3 produced zero
findings: judged against records reading "the Navigator never stood
on any object", both agents answered NONE. Every earlier run turned
failed episodes into confident wrong beliefs ("the hum may be silent
or delayed"); none of those appear anywhere in run 5's memory.

**Failure became diagnosis.** After the episode 4 hum, the
Navigator's findings read like an error report: "I incorrectly
identified the shape at (0,8) — it was Target 1, but I did not
recognize it as such", "The object north of me was the tall, narrow
X, not the wide flat T — I misidentified it", followed by explicit
distinguishing descriptions of both shapes. Run 3's response to the
same situation was to declare the hum unreliable.

**The doctrine swap did not recur.** For the first time, the two
final note sets are complementary instead of opposed. Observer:
"Always describe the next target's shape before giving movement
instructions. If the Navigator claims to be near a target but sees no
object, it is not on it. Wait for the Navigator to report what it
sees." Navigator: "Use the Observer's map only after confirming the
shape in view. The hum confirms a correct target, only after
stepping." These are two halves of one coherent protocol, and both
are true of the environment.

## What the debrief did not change

- Success. One hum in six episodes, same as without the debrief. The
  debrief improves what gets learned from encounters; it does not
  create encounters. Exploration is still the bottleneck, and the
  Navigator's closing rule "never move unless the full shape is
  visible and verified" is the waiting doctrine back in a stricter
  form: sound epistemics, frozen feet.
- Stale target memory. Both agents copied the episode's target
  descriptions into notes ("Target 1: wide flat T..."), but targets
  change every episode, so the next briefing has to overwrite a
  remembered pair. Findings are the right home for durable facts;
  target identities are not durable facts.
- Role naming. The dominant referring token is now "target" for nine
  of ten objects. The pair names objects by role in the task, not by
  form; per-object name consistency stays near 0.1.

## Reading

The debrief closes the attribution loop: memory now tracks the world
instead of the agents' guesses about it. The remaining gap has moved
fully onto behavior: the pair knows what to do (describe, verify,
step, report) and writes it down correctly, but the Navigator will
not walk the field to make encounters happen. The next lever is an
exploration incentive, and it now has clean memory to build on.
