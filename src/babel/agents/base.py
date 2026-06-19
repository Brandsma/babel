"""CrewAI integration mixin for Babel agents.

CrewAI agents wrap LLM-powered agents with roles, goals, and tools.
This module provides the CrewAI configuration for both Observer and Navigator.

Usage in Phase 1+:
    observer = CrewAIObserverAgent()
    navigator = CrewAINavigatorAgent()
    crew = Crew(agents=[observer, navigator], tasks=[...])
"""

from __future__ import annotations

from dataclasses import dataclass

# CrewAI is imported lazily to allow the project to function without it installed
# (e.g., for maze generation testing)


@dataclass
class CrewAIAgentMixin:
    """Shared configuration for CrewAI-based agents.

    CrewAI agents are defined with:
    - role: The agent's function (Observer/Navigator)
    - goal: What the agent is trying to achieve
    - backstory: Context about the agent's perspective
    - tools: Functions the agent can call
    - llm: Which LLM to use (defaults to configured model)
    """

    role: str = ""
    goal: str = ""
    backstory: str = ""
    allow_delegation: bool = False
    verbose: bool = True


def create_crewai_observer() -> dict:
    """Create configuration dict for CrewAI Observer agent."""
    return {
        "role": "Maze Observer",
        "goal": "Guide the Navigator to the maze exit using landmark-based navigation",
        "backstory": (
            "You have a bird's-eye view of the entire maze. You can see the exit, "
            "the walls, and all landmarks. You must help the Navigator (who is inside "
            "the maze and disoriented) find their way out. You communicate by describing "
            "the maze and giving directions."
        ),
        "allow_delegation": False,
        "verbose": True,
    }


def create_crewai_navigator() -> dict:
    """Create configuration dict for CrewAI Navigator agent."""
    return {
        "role": "Maze Navigator",
        "goal": "Navigate through the maze to reach the exit with the Observer's guidance",
        "backstory": (
            "You are inside the maze and can only see your immediate surroundings. "
            "You can feel walls, see landmarks when nearby, and hear the Observer's "
            "instructions. You must describe what you see and follow the Observer's "
            "directions to reach the exit."
        ),
        "allow_delegation": False,
        "verbose": True,
    }