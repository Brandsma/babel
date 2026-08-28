# Xenolab run 4: sharing, verification, and a doctrine swap

Date: 2026-08-26. Fourth LLM run: the sharing condition. The Observer
must describe its view generously (opening field briefing with a
400-token budget, always the current target's appearance); everything
else matches run 3. Six 60-turn episodes in 56 minutes. Success rate
0/6 with one hum (episode 4), the same score as run 3, but the
communication underneath it is qualitatively better, and the run ends
on a finding about doctrine instability rather than doctrine deadlock.

## Setup

`qwen3:30b-a3b-instruct-2507-q4_K_M`, seed 7, 10×10 field, 10 objects,
2 targets, 8 blocked cells, 60-turn budget, sharing prompts. Raw logs:
`xenolab-run-04-logs/`.

Reproduce: `PYTHONPATH=src python3 experiments/xenolab_llm.py --episodes 6 --max-turns 60 --seed 7 --sharing --targets 2 --blocked 8`

## Results

| Episode | Targets | Turns | Message tokens | Distinct objects stood on |
|---------|---------|-------|----------------|---------------------------|
| 1 | 0/2 | 60 | 5658 | 3 |
| 2 | 0/2 | 60 | 4728 | 2 |
| 3 | 0/2 | 60 | 5996 | 3 |
| 4 | 1/2 | 60 | 5564 | reached a target, hum confirmed |
| 5 | 0/2 | 60 | 7287 | |
| 6 | 0/2 | 60 | 5829 | 0 |

Vocabulary 618 content tokens; name consistency 0.06 to 0.16. The top
token for five objects is "target": the pair names objects by role,
not by form, which the consistency metric reads as no per-object
lexicon.

## What sharing changed

- Iconic reference from turn 1. The Observer's briefings copy the
  targets' bitmaps into the channel verbatim. By episode 4 it also
  copies bitmaps mid-episode to verify a specific object before an
  approach: description for search, exact copy for confirmation.
- Exploration roughly doubled against run 3 (two to three objects per
  episode against zero to two).
- Precise negative matching appeared: "a solid 2x5 block, all filled
  in rows 3 and 4, center-aligned — not matching any described
  target." Run 3 never rejected a candidate by shape.
- Trust got calibrated by evidence: after the episode 4 hum the
  Navigator's findings gained "The Observer's map is reliable for
  target location and shape."

## What still fails

- Episode 3 showed the cost of lossy words: the Navigator declared
  the wrong object "the wide T shape, the first target" and the
  Observer agreed without checking its map. No hum, and the "hum is
  unreliable" belief got another data point. The exact bitmap channel
  existed the whole time; they used it for briefings but not, until
  episode 4, for verification.
- The ordered-target rule is invisible to failure: in episode 1 the
  Navigator stood on the second target before the first, got no hum,
  and neither agent could tell how close that was.
- Episode 6 collapsed to zero objects visited. Progress across
  episodes is not monotonic; a bad layout plus accumulated caution
  still produces a null episode.

## The doctrine swap

The most curious result is in the final notes. Across six episodes
the two agents exchanged epistemic positions. The Observer, burned by
episode 3, ended with "The Navigator's reports are accurate — never
override them with map assumptions." The Navigator, rewarded in
episode 4 for following routed instructions, ended with "Trust the map
over sight. If the Observer says a target is accessible, move there
even if view shows edge or block. Move only as directed." That is the
posture that produced run 1's blind-obedience disaster, now adopted by
the agent it harmed, one hum after routing worked once. Each agent
generalizes its latest strong experience into doctrine; the pair
oscillates instead of converging. (The Navigator's notes end with
"MOVE: NONE": the reply format bled into its self-memory.)

## Cross-run picture

| Run | Condition | Episodes | Hums | Character |
|-----|-----------|----------|------|-----------|
| 1 | neutral, long history | 3×30 turns | 0 | blind obedience, no shape talk |
| 2 | informed, long history | 2×80 turns (stopped) | 0 | shape notes, mute navigator |
| 3 | informed, findings memory | 6×60 turns | 1 | first grounded reference, then mutual waiting |
| 4 | sharing | 6×60 turns | 1 | iconic briefings, verification, doctrine swap |

Grounded referential communication is established: description for
search, bitmap copy for confirmation, hum for reward, findings for
retention. What has not emerged is a stable division of epistemic
labor. Both hums came when one agent described precisely and the other
verified before acting; both regressions came when one agent
generalized a single episode into "always trust X."

## Candidate next steps

- Discrimination pressure with support: make the Observer's briefing
  name each object it sees, not only targets, giving the pair a full
  shared inventory to anchor names against.
- Score partial credit visibly: a hum variant for out-of-order
  targets, or an episode-end debrief telling both agents what was
  touched, so near-misses teach instead of vanish.
- More episodes per run: doctrine oscillation might damp with more
  than one reward event; two hums in twelve episodes is a thin signal
  to converge on.
- A stronger model in one seat: pairing the local model with a
  stronger Observer would separate protocol limits from capability
  limits.
