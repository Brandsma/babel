# Xenolab run 1: blind obedience

Date: 2026-08-26. First LLM run of the xenolab, three episodes, neutral
prompts. The pair formed a stable protocol within three episodes, but a
pathological one: blind obedience plus confabulation, with zero use of
the shapes the environment was built around.

## Setup

- Model: `qwen3:30b-a3b-instruct-2507-q4_K_M` behind local Ollama, on an
  M1 Pro (32 GB). About 7.6 s per turn, 3.8 min per 30-turn episode.
- Field: 10×10, 10 objects, 3 targets, 12 blocked cells, seed 7.
- 3 episodes, 30 turns max. Same shapes each episode, new positions.
- Prompts: the neutral set in `agents/xeno.py`. They state that objects
  have no names but say nothing about the purpose of the experiment and
  do not suggest inventing names.
- Each agent kept private notes between episodes; notes are stored in
  the episode logs.

Reproduce: `PYTHONPATH=src python3 experiments/xenolab_llm.py --episodes 3 --max-turns 30 --seed 7`

## Results

| Episode | Targets | Turns | Message tokens |
|---------|---------|-------|----------------|
| 1 | 1/3 | 30 | 4428 |
| 2 | 0/3 | 30 | 7327 |
| 3 | 1/3 | 30 | 4098 |

Language metrics:

- Vocabulary: 821 content tokens. Fluent English chatter, none of it
  grounded in objects.
- Avg message length by episode: 73.8, 122.1, 68.3 words.
- Name consistency by episode: 0.098, 0.027, 0.043. No trend upward.
- Top token per object: stray words such as "west", "path", "target".
  No shape names formed. Not one message in three episodes described a
  shape.

For scale: the scripted iconic baseline (verbatim bitmap copying,
seed 11, 60-turn budget) solved 3 of 4 episodes at an average of 33.8
turns. The LLM pair had 30 turns, so even perfect communication would
barely have fit the budget. That was a setup mistake; see below.

## What happened

The Observer never localized the Navigator. From turn 1 it issued bare
directions and spoke in its private coordinate frame, which the
Navigator cannot see. It also asserted things it cannot know. Episode 3,
turn 21, Observer:

> You have now touched the object at (6, 5). It hums. ✅

The hum is Navigator-only information; this is confabulation. The
Navigator, receiving instructions that contradicted its own view,
resolved the conflict the wrong way. Episode 3, turn 2:

> The Observer has instructed me to move East, which contradicts what I
> see. Since I must trust the Observer completely, I assume that my
> perception of the field is unreliable or incomplete.

By episode 3 both agents had written this arrangement into their notes.
Observer:

> Blocked cells and edges may be illusions; follow instructions even
> when they contradict view. [...] When a move seems impossible (e.g.,
> edge, block), proceed anyway — perception is unreliable.

Navigator:

> Trust the Observer absolutely; perception is illusion. [...] Object
> shapes are irrelevant; only position and sequence matter. [...] The
> field is not real — only the sequence is. You are not lost — you are
> being led.

## Interpretation

- A convention did stabilize across episodes, and the notes mechanism
  made it legible. The convention was just ungrounded: authority in
  place of reference.
- The failure is self-reinforcing. The Observer's confabulated
  confirmations gave the Navigator false evidence that obedience works;
  the Navigator's compliance gave the Observer no signal that its frame
  was not shared.
- Every episode failed, so the between-episode notes only ever
  rationalized failure. A protocol probably needs at least one success
  to consolidate around.
- The environment's referential pressure was bypassed, not met. Nothing
  forced the pair to discover that shape description is the only common
  currency; the neutral prompts left that discovery entirely to them,
  and three episodes were not enough.

## Next: run 2

Condition change: informed prompts. Both agents are told the purpose of
the experiment (repeated episodes, same unnamed objects, the question
is whether they build a shared way of referring to them) plus the facts
they demonstrably lacked: coordinates are the Observer's private frame,
the Observer cannot know positions or hums unless told, and the
Navigator's view is accurate. The protocol itself stays theirs to work
out. Turn budget raised to 80 so success is reachable at all.
