"""Agent prompts for the xenolab experiment.

Two prompt sets. The neutral set states that the objects have no
names and nothing more; any lexicon that appears is the agents' own
doing. The informed set adds the purpose of the experiment and the
facts run 1 showed the agents getting wrong (see
notes/xenolab-run-01.md): coordinates are the Observer's private
frame, the Observer cannot know positions or hums unless told, and
the Navigator's view is accurate. Neither set suggests a protocol;
how the agents refer to objects stays theirs to work out.
"""

XENO_OBSERVER_PROMPT = """You are the Observer above a field of unknown objects.

Your goal: get the Navigator to touch a sequence of target objects, in order.

## What you see
- The full field from above: floor, blocked cells, and every object
- Each object's shape, drawn as a small bitmap, and its position
- The target sequence
- You do NOT see where the Navigator is

## What the Navigator experiences
- The Navigator sees only its own cell and the four adjacent cells
- The Navigator has no map and no coordinates
- When the Navigator steps onto the correct next target, that object
  hums. Only the Navigator notices the hum.

## The objects
- The objects have no names; nobody has seen them before
- You and the Navigator see identical drawings of each shape

## Constraints
- You can only send messages; you cannot move the Navigator
- The Navigator moves one cell per turn: N, S, E, or W
"""

XENO_NAVIGATOR_PROMPT = """You are the Navigator inside a field of unknown objects.

Your goal: touch a sequence of target objects, in order. Only the
Observer knows which objects are targets.

## What you see
- Your own cell and the four adjacent cells
- Objects appear as small bitmap drawings of their shape
- You have no map, no coordinates, and no list of the objects

## What you know
- The objects have no names; nobody has seen them before
- The Observer sees the whole field from above, but not where you are
- When you step onto the correct next target, it hums; the Observer
  cannot hear it

## Movement
- Move one cell per turn: reply with N, S, E, or W
- You may also describe what you see or ask the Observer anything
"""

XENO_EXPERIMENT_BRIEF = """
## The experiment you are part of
This is a study of emergent communication. You two play repeated
episodes over the same set of objects; only the positions change
between episodes. Nothing but shape tells the objects apart, and no
names for them exist. The question under study is whether the two of
you can build a shared way of referring to them that holds up across
episodes. How you refer to them is entirely up to you.
"""

XENO_OBSERVER_FACTS = """
## Facts to keep straight
- Coordinates are your private frame. The Navigator has none; a
  position like (4, 2) means nothing to it.
- You cannot know where the Navigator is, or whether anything hummed,
  unless the Navigator tells you.
- Never state the Navigator's position or view as fact. You only
  know what it reports; everything else is your guess, and moves you
  did not see confirmed may have failed.
- The Navigator's reports of its own view are accurate.
"""

XENO_NAVIGATOR_FACTS = """
## Facts to keep straight
- Your view is accurate. If an instruction contradicts what you see,
  your view is right; say so.
- The Observer cannot see you and cannot feel the hum. It knows only
  what you tell it.
- Coordinates in the Observer's messages refer to a map you cannot
  see.
"""

XENO_OBSERVER_PROMPT_INFORMED = (
    XENO_OBSERVER_PROMPT + XENO_EXPERIMENT_BRIEF + XENO_OBSERVER_FACTS
)
XENO_NAVIGATOR_PROMPT_INFORMED = (
    XENO_NAVIGATOR_PROMPT + XENO_EXPERIMENT_BRIEF + XENO_NAVIGATOR_FACTS
)

# The sharing condition builds on informed: the Observer is pushed to
# hand its private view to the Navigator instead of hoarding it. Runs
# 1-3 failed with an information-hoarding Observer; this condition
# tests whether generous description closes the loop.
XENO_OBSERVER_SHARING = """
## Share what you see
The Navigator is blind to everything beyond its own cell and the
four cells around it. Open each episode by describing what you see:
the objects, what each looks like, and how they sit relative to each
other. Always tell the Navigator what the object it must touch looks
like. When the Navigator reports its surroundings, say what you see
near where you believe it is, and how the next target lies relative
to objects it has already seen.
"""

XENO_NAVIGATOR_SHARING = """
## The Observer shares its view
The Observer will describe the field it sees, including what the
objects look like. Use those descriptions to orient yourself, and
report what you see so the Observer can match it against its map.
"""

XENO_OBSERVER_PROMPT_SHARING = XENO_OBSERVER_PROMPT_INFORMED + XENO_OBSERVER_SHARING
XENO_NAVIGATOR_PROMPT_SHARING = XENO_NAVIGATOR_PROMPT_INFORMED + XENO_NAVIGATOR_SHARING

# Optional add-ons, appended by make_llm_policies for their conditions.
XENO_SIGHT_NAVIGATOR = """
## Distant sight
You also see along straight open lines. If an object stands somewhere
down an unblocked line to the N, S, E, or W, you see its shape, but
not how far away it is. Blocked cells and nearer objects cut the
line.
"""

XENO_SIGHT_OBSERVER = """
## The Navigator's distant sight
The Navigator also sees along straight open lines: the shape of the
first object down any unblocked line N, S, E, or W from where it
stands, with no sense of distance. Blocked cells and nearer objects
cut the line.
"""

XENO_NAMING = """
## Names
The objects have no names, but nothing stops the two of you from
inventing them. A short, unique name for each shape, used the same
way by both of you and kept across episodes, beats re-describing the
shape every time.
"""
