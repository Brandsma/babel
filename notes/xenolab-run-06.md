# Xenolab run 6: the lexicon arrives

Date: 2026-08-27. Sixth LLM run: line-of-sight vision and a naming
invitation, on a simpler field. The Navigator now sees the shape of
the first object down any unblocked cardinal line, with no distance
information; both prompts note that inventing short, unique,
persistent names beats re-describing shapes. Result: the first real
shared lexicon of the project, six names used across all six
episodes, with grounding that is only partly right. The words
stabilized before their meanings did.

## Setup

`qwen3:30b-a3b-instruct-2507`, seed 7, 8×8 field, 6 objects, 2
targets, 4 blocked cells, 6 × 40 turns, condition
sharing+debrief+sight+naming. 50 minutes. Raw logs:
`xenolab-run-06-logs/`.

Reproduce: `PYTHONPATH=src python3 experiments/xenolab_llm.py --episodes 6 --max-turns 40 --seed 7 --sharing --debrief --sight --naming --size 8 --objects 6 --targets 2 --blocked 4`

## Results

| Episode | Targets | Turns | Message tokens |
|---------|---------|-------|----------------|
| 1 | 0/2 | 40 | 3761 |
| 2 | 0/2 | 40 | 2756 |
| 3 | 0/2 | 40 | 4842 |
| 4 | 1/2 | 40 | 4029 |
| 5 | 0/2 | 40 | 4349 |
| 6 | 0/2 | 40 | 5047 |

One hum (episode 4), no full solve: the scoreboard matches runs 3
through 5. The language does not.

## The lexicon

The Observer opened episode 1 by naming every object it saw ("I'll
assign each a short name based on its form": Ledge, Horn, Cube,
Spire...), and the Navigator adopted the names in the same episode,
grounding them in its own sight: "I see the Spire to the east, far
down the open line, and the Ledge to the south. Since Ledge is the
first target, I will move south toward it."

The names persisted and were used constantly. Messages containing
each name, across all six episodes: Crown 250, Spire 118, Cube 100,
Ledge 88, Tilt 54, Hollow 20. The Navigator's notes became a
dictionary ("Cube is a 3x3 block with a protruding bottom-right
corner. Spire is wide at base, narrow at top"), and the corrected
name metric now shows three of six objects with a distinct invented
name as their strongest token association: tilt (object 0), ledge
(object 2), crown (object 4).

Grounding is imperfect. Cube and Ledge both associate most strongly
with the same object, and two objects own no name at all. The pair
agreed on the words faster than on what the words point to; nothing
in the task punishes a name collision until a target happens to sit
under the collided name.

## What sight changed

Movement. The frozen-feet doctrine of runs 3 through 5 disappeared in
episode 1: the Navigator walks toward objects it can see, episodes
visit two to three objects routinely, and the final notes are about
using sight well ("distant sight shows full shape, but distance is
unknown; use it only to confirm direction") rather than about
refusing to move. Failures are now steering failures: walking a line
toward a seen object and mislanding, or running out the 40-turn
budget on a detour.

## Metric note

The original name-consistency metric missed this run's lexicon
entirely: agents write names as **bold**, and the tokenizer stripped
quotes but not asterisks, so every name failed the alphabetic check
and vanished. Fixed in `analysis.py` (asterisks, backticks,
underscores now stripped); the numbers above are from the corrected
metric. Earlier runs are unaffected, since their dialogue carried no
bold coinages.

## Reading

Every mechanism the project was hunting for now exists at once:
persistent unique names (invited, but adopted and maintained
voluntarily), shape-grounded perception shared through sight,
audited memory, complementary doctrines. The remaining failure is
precision: name-to-object collisions that nothing in the task
surfaces, and line-walking that mislands. A discrimination pressure
(two similar shapes among the six, or a debrief line naming the
collision) and a longer budget would test whether the lexicon
self-repairs.
