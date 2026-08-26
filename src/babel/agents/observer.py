"""Observer agent: sees the full maze from above and guides the Navigator."""

from __future__ import annotations

from dataclasses import dataclass, field

from babel.environment.maze import Maze
from babel.agents.base import CrewAIAgentMixin


OBSERVER_SYSTEM_PROMPT = """You are the **Observer** in a coordination game.

Your goal: Help the **Navigator** (a player inside the maze) reach the **exit**.

## What you see
- The full maze layout from above (start, exit, walls, landmarks)
- The position of all landmarks
- You do NOT see where the Navigator currently is

## What you need to do
- Describe the maze layout to the Navigator in clear terms
- Help the Navigator figure out where they are (localization) by asking them
  to describe their surroundings
- Give step-by-step directions to the exit once you know their position
- Use the landmarks as reference points (they have unique names and symbols)

## Constraints
- You can only send messages; you cannot move the Navigator directly
- The Navigator will tell you which direction they want to move
- Be concise and clear; communication is limited
"""


@dataclass
class ObserverAgent:
    """The Observer sees the full maze and communicates with the Navigator."""

    name: str = "Observer"
    system_prompt: str = OBSERVER_SYSTEM_PROMPT

    def get_maze_description(self, maze: Maze) -> str:
        """Get the full maze view as a description string."""
        return maze.observer_view()