# Xenolab run 2: informed prompts, mute navigator

Date: 2026-08-26. Second LLM run, informed condition: the prompts state
the purpose of the experiment and the epistemic facts run 1 got wrong.
Stopped after 2 of 6 episodes (about 2.5 hours; turns slowed to nearly
a minute as histories grew). Shapes entered the channel for the first
time, but a new failure mode appeared: the Navigator went mute.

## Setup

Same as run 1 (`qwen3:30b-a3b-instruct-2507-q4_K_M`, 10×10, 10 objects,
3 targets, 12 blocked, seed 7) with two changes: informed prompts and
an 80-turn budget instead of 30. Raw logs: `xenolab-run-02-logs/`.

Reproduce: `PYTHONPATH=src python3 experiments/xenolab_llm.py --episodes 6 --max-turns 80 --seed 7 --informed`

## Results

| Episode | Targets | Turns | Message tokens | Empty Navigator messages |
|---------|---------|-------|----------------|--------------------------|
| 1 | 0/3 | 80 | 5208 | some |
| 2 | 0/3 | 80 | 14834 | 70 of 80 |

## What changed against run 1

- Shape description entered the channel: 8 messages in episode 1 and 9
  in episode 2 carried bitmap glyphs. Run 1 had zero.
- A nascent lexicon appeared in the Navigator's notes: "L shape with
  vertical stem and rightward top extension", "T shape: wide base,
  central vertical, top bar", "solid 2x5 rectangle", plus the strategy
  "describe shapes relative to current view".
- The blind-obedience frame of run 1 ("perception is illusion") did
  not return.

## What still failed

- The Navigator fell silent. Its replies shrank to a bare MOVE line;
  by episode 2, 70 of its 80 messages were empty. The reply format
  made that legal, and each terse reply in the history made the next
  more likely.
- The Observer filled the silence by narrating the Navigator's
  position and view as fact ("You moved west from (3,5) to (3,4). From
  your new position, you can see..."), which it cannot know. Episode 2
  became a 14.8k-token Observer monologue.
- Notes did not transfer to behavior. The Navigator wrote "prioritize
  identifying the first target by shape" between episodes and then
  sent empty messages inside them. The planner and the actor read the
  same notes; only the planner obeyed them.

## Fixes going into run 3

- Short rolling history (system prompt, opening exchange, last few
  turns) so an agent stops imitating its own recent rut, and so
  prefill stays small. Run 2's slowdown came from re-processing
  6k-token histories on every call.
- A separate, append-only findings memory for things that actually
  worked. The Navigator records one the moment it feels a hum; both
  agents are asked at episode end. Findings are never rewritten, so a
  working strategy cannot be talked away. Notes stay as before; both
  enter the next episode's system prompt.
- A reply must carry at least one line of message before the MOVE
  line; an empty message gets one retry. Obligatory signaling, as in
  standard signaling games.
- An 80-word message limit (the generation cap enforces it), against
  the Observer monologues.
- One more Observer fact: never state the Navigator's position or
  view as fact.
- Easier curriculum for run 3: 2 targets, 8 blocked cells, so a hum
  can actually happen and give the findings memory something to hold.
