# Babel — Emergent Language Between AI Agents

> *"The limits of my language mean the limits of my world."* — Ludwig Wittgenstein

## What is Babel?

Babel is an experimental framework for studying **emergent communication** between AI agents. Two agents — an **Observer** (who sees the full maze from above) and a **Navigator** (who is inside the maze) — must develop or compress language to solve a coordination task: guide the Navigator to the exit.

Inspired by the philosophical work of David Lewis (*Convention*, 1969), Mordatch & Abbeel (*Emergence of Grounded Compositional Language*, 2018), and Wittgenstein's language games.

## Recommended Framework: CrewAI

**Why CrewAI?**

- **Role-based agents** — Perfect for Observer/Navigator distinction, each with different knowledge and capabilities
- **Task-driven** — Clear task decomposition (localize → navigate → exit)
- **Tool integration** — Agents can use maze-environment tools naturally
- **Structured output** — Easy logging of all inter-agent communication for post-hoc analysis
- **Lightweight** — No heavy orchestration layer; agents communicate via LLM calls

Alternative considered: **pydantic-ai** (lighter but less multi-agent specific), **LangGraph** (more flexible but heavier for this experiment). CrewAI hits the sweet spot for Phase 1-2 baselines.

## Project Structure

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

## Experiment Design

### The Maze

- Grid-based (e.g., 8×8 to 12×12)
- Walls and obstacles, one exit
- **Landmarks** placed on specific tiles (e.g., "red tree", "blue mountain", "green lake")
- Landmarks are visually distinct and known to both agents (their *locations* are public knowledge)

### The Agents

| Agent | Sees | Cannot See |
|-------|------|------------|
| **Observer** | Full maze layout, exit location, landmark positions | Navigator's position |
| **Navigator** | Current cell (walls, landmarks), landmark positions in line-of-sight | Maze layout, exit location |

### Communication Protocol

1. **Observer** sends an observation/clue to Navigator
2. **Navigator** sends a movement direction (N/S/E/W) or a question
3. Repeat until Navigator reaches the exit or max turns exhausted

### Constraints & Metrics

| Metric | Purpose |
|--------|---------|
| Steps to exit | Primary — how efficiently did they coordinate? |
| Total tokens used | Secondary — language efficiency |
| Exchanges used | Communication efficiency |
| Success rate | Across N maze configurations |

### Phases

1. **Phase 1: Baseline** — Unlimited English communication
2. **Phase 2: Pressure** — Message length + exchange count limits
3. **Phase 3: Emergence** — Remove English constraint, allow arbitrary tokens
4. **Phase 4: Competition** — Multiple agent teams, first to exit wins
5. **Phase 5: Generalization** — Swap in naive agents, test language transfer

## Getting Started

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

## Philosophical Foundations

- **David Lewis** — *Convention* (1969): signaling games; meaning emerges from coordination problems
- **Ferdinand de Saussure** — The sign is arbitrary; language is a system of differences
- **Charles Sanders Peirce** — Icon/index/symbol trichotomy
- **Ludwig Wittgenstein** — Language games; meaning as use in context
- **Jürgen Habermas** — Communicative action; rational discourse as pragmatic goal
- **Judith Butler** — Performativity; language as constitutive action

## Literature

- Lewis, D. (1969). *Convention: A Philosophical Study.*
- Mordatch, I. & Abbeel, P. (2018). *Emergence of Grounded Compositional Language in Multi-Agent Populations.*
- Kottur et al. (2017). *Natural Language Does Not Emerge Naturally in Multi-Agent Dialog.*
- Lazaridou et al. — Multi-agent referential games
- Choi et al. — Competitive pressure effects on emergent communication

## License

MIT