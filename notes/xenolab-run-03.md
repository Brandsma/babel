# Xenolab run 3: the first hum, then a politeness deadlock

Date: 2026-08-26. Third LLM run: informed prompts plus the memory
redesign (short rolling history, append-only findings, obligatory
messages, 80-word cap) and an easier field (2 targets, 8 blocked
cells). Six 60-turn episodes in 42 minutes; run 2 needed about 150
minutes for two episodes. Success rate 0/6, but episode 5 produced the
first hum of the project through a fully grounded referential
exchange, and the run ended in a new, subtler failure mode: both
agents adopted a doctrine of waiting for the other.

## Setup

Same model and seed as before (`qwen3:30b-a3b-instruct-2507-q4_K_M`,
seed 7), 10×10 field, 10 objects, 2 targets, 8 blocked cells, 60-turn
budget. Raw logs: `xenolab-run-03-logs/`.

Reproduce: `PYTHONPATH=src python3 experiments/xenolab_llm.py --episodes 6 --max-turns 60 --seed 7 --informed --targets 2 --blocked 8`

## Results

| Episode | Targets | Turns | Message tokens |
|---------|---------|-------|----------------|
| 1 | 0/2 | 60 | 3837 |
| 2 | 0/2 | 60 | 5747 |
| 3 | 0/2 | 60 | 5777 |
| 4 | 0/2 | 60 | 4867 |
| 5 | 1/2 | 60 | 5960 |
| 6 | 0/2 | 60 | 7852 |

Vocabulary 464 content tokens; message length rose from 32 to 65 words
per message across episodes; name consistency stayed low (0.07 to
0.16), with "shape" and direction words as top tokens rather than
per-object names.

## What the fixes fixed

- Speed: 6 minutes per episode. The short history cut prefill from 6k
  tokens back to about 1.5k.
- Muteness: zero empty Navigator messages in 360 turns (run 2 had 70
  in one episode). The obligatory-message rule plus retry held.
- Submission: the Navigator now contradicts wrong instructions ("East
  is blocked by the edge of the field. The Observer's instruction
  contradicts what I see.") instead of doubting its own senses.
- The findings memory populated with sound epistemics by episode 2:
  "The target is defined by shape, not position", "The Observer's
  coordinates are unreliable without cross-checking with my view."

## Episode 5: the referential circuit closes

The pair had called one object "the T shape with stem down" since
episode 2. In episode 5 the Observer described the target as a
"central vertical bar with branching arms"; the Navigator matched the
description against its view, announced "The object to the east
matches the described shape. I will step on it now to confirm",
stepped on, felt the hum, and reported "I am on the object, and it is
humming — confirmed." Description transmitted, matched, rewarded,
acknowledged: the first grounded reference of the project, recorded
permanently by the hum-triggered finding.

## The new failure mode: mutual waiting

Episodes 1 through 4 failed on exploration: the Navigator stood on at
most two distinct objects per episode (episode 4: zero) and negotiated
instead of moving. The between-episode doctrine then made this worse.
By episode 6 the Navigator's notes read "I will only move when the
target shape is visible in my immediate view" while the Observer's
read "Wait for the shape to appear in the Navigator's adjacent view
before suggesting movement." Each waits for the other; nobody sweeps
the field; the target is never encountered. Episode 6 failed 0/2
directly after the breakthrough.

Two wrong beliefs also entered the findings from failure episodes:
"The hum may be silent or delayed" and "The hum is unreliable" (both
born from waiting on the wrong object), and a costly step-off-and-back
verification ritual. Append-only memory keeps working strategies, but
it keeps coping strategies too; the filter is only as good as the
agent's own attribution of what worked.

## Reading

- Grounded reference is within this model's reach: it happened, once,
  and the lexicon that enabled it ("T shape with stem down") had
  persisted for three episodes before paying off.
- The binding constraint is now movement policy, not language. The
  agents talk correctly about shapes they never walk to.
- Caution compounds across episodes through notes: each failure made
  the doctrine stricter, and stricter doctrine made failure likelier.
  A success anchor early in a run may matter more than any prompt.

## Next: run 4, the sharing condition

The Observer's spontaneous shape description caused the one success.
Run 4 makes that behavior the norm: the Observer is told to open each
episode by describing the field it sees (objects, appearances,
relative layout, always the current target's appearance) with a
400-token budget for that briefing, and the Navigator is told the
Observer will share its view and to report back for matching. Same
field, seed, and budgets otherwise.
