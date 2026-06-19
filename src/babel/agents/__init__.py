"""Base agent types and tools for Babel."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class AgentRole(Enum):
    OBSERVER = "observer"
    NAVIGATOR = "navigator"


@dataclass
class AgentAction:
    """An action an agent can take in the simulation."""
    kind: str  # "move", "communicate", "wait"
    content: str  # e.g., "N", "The exit is near the red tree"
    metadata: dict = field(default_factory=dict)