# Babel: emergent language between AI agents

> "The limits of my language mean the limits of my world." — Ludwig Wittgenstein

## What is Babel?

Babel is an experimental framework for studying emergent communication between AI agents. Two agents must develop or compress language to solve a coordination task: an Observer, who sees the full maze from above, guides a Navigator, who is inside the maze, to the exit.

The design draws on David Lewis (*Convention*, 1969), Mordatch & Abbeel (*Emergence of Grounded Compositional Language*, 2018), and Wittgenstein's language games.

## Recommended framework: CrewAI

Reasons to use CrewAI here:

- Role-based agents fit the Observer/Navigator split, each with different knowledge and capabilities.
- The task decomposes cleanly into CrewAI tasks: localize, navigate, exit.
- Agents can call maze-environment tools.
- Every inter-agent message can be logged as structured output for post-hoc analysis.
- There is no heavy orchestration layer; agents communicate via LLM calls.

Alternatives considered: pydantic-ai (lighter, but not built for multi-agent work) and LangGraph (more flexible, but heavier than this experiment needs). CrewAI covers the Phase 1-2 baselines with the least setup.

## Project structure

```
babel/
├── README.md                        # This file
├── pyproject.toml                   # Project metadata & dependencies
├── .gitignore
├── src/
│   └── babel/
│       ├── __init__.py
│       ├── cli.py                   # CLI entry point
│       ├── config.py                # Configuration (env, API keys)
│       ├── environment/
│       │   ├── __init__.py
│       │   ├── maze.py              # Grid maze generation + rendering
│       │   ├── landmarks.py         # Landmark definitions (red tree, blue mountain, etc.)
│       │   ├── cell.py              # Cell types (wall, empty, landmark, start, exit)
│       │   └── metrics.py           # Evaluation metrics (steps, tokens, success rate)
│       ├── agents/
│       │   ├── __init__.py
│       │   ├── observer.py          # Observer agent (sees full maze, not Navigator)
│       │   ├── navigator.py         # Navigator agent (inside maze, local view only)
│       │   └── tools.py             # CrewAI-compatible tools for maze interaction
│       ├── communication/
│       │   ├── __init__.py
│       │   ├── channel.py           # Turn-based communication channel
│       │   ├── types.py             # Message types (observation, instruction, question)
│       │   └── logger.py            # Structured logging of all exchanges
│       └── simulation/
│           ├── __init__.py
│           └── runner.py            # Simulation orchestrator (turn loop)
├── tests/
│   ├── __init__.py
│   ├── test_maze.py
│   ├── test_agents.py
│   ├── test_communication.py
│   └── test_simulation.py
└── experiments/
    ├── phase1_baseline.py           # Phase 1: English communication, full credit
    ├── phase2_pressure.py           # Phase 2: Message limits
    └── phase3_emergence.py          # Phase 3: Arbitrary tokens
```

## Experiment design

### The maze

- Grid-based, 8×8 to 12×12
- Walls and obstacles, one exit
- Landmarks on specific tiles: "red tree", "blue mountain", "green lake"
- Landmarks are visually distinct, and both agents know the full set of landmarks

### The agents

| Agent | Sees | Cannot see |
|-------|------|------------|
| Observer | Full maze layout, exit location, landmark positions | Navigator's position |
| Navigator | Current cell (walls, landmarks), landmark positions in line-of-sight | Maze layout, exit location |

### Communication protocol

1. The Observer sends an observation or clue to the Navigator
2. The Navigator replies with a movement direction (N/S/E/W) or a question
3. Repeat until the Navigator reaches the exit or the turn limit runs out

### Constraints and metrics

| Metric | Purpose |
|--------|---------|
| Steps to exit | Primary: how efficiently did the agents coordinate? |
| Total tokens used | Language efficiency |
| Exchanges used | Communication efficiency |
| Success rate | Across N maze configurations |

### Phases

1. Baseline: unlimited English communication
2. Pressure: message length and exchange count limits
3. Emergence: remove the English constraint, allow arbitrary tokens
4. Competition: multiple agent teams, first to exit wins
5. Generalization: swap in naive agents, test language transfer

## Getting started

```bash
# Install
uv venv
source .venv/bin/activate
uv sync

# Run a baseline experiment
python -m babel.cli --phase baseline --mazes 10

# View results
python -m babel.cli --results
```

## Philosophical foundations

- David Lewis, *Convention* (1969): signaling games; meaning emerges from coordination problems
- Ferdinand de Saussure: the sign is arbitrary; language is a system of differences
- Charles Sanders Peirce: the icon/index/symbol trichotomy
- Ludwig Wittgenstein: language games; meaning as use in context
- Jürgen Habermas: communicative action; rational discourse as pragmatic goal
- Judith Butler: performativity; language as constitutive action

## Literature

- Lewis, D. (1969). *Convention: A Philosophical Study.*
- Mordatch, I. & Abbeel, P. (2018). *Emergence of Grounded Compositional Language in Multi-Agent Populations.*
- Kottur et al. (2017). *Natural Language Does Not Emerge Naturally in Multi-Agent Dialog.*
- Lazaridou et al., multi-agent referential games
- Choi et al., competitive pressure effects on emergent communication

## License

MIT
