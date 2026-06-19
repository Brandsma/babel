"""Landmark definitions for the maze environment.

Landmarks are visually distinct features that help agents localize.
Both agents know the set of landmarks and their visual descriptions,
but only the Observer knows exact positions in the maze.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Landmark:
    """A named, visually distinct landmark in the maze."""
    name: str
    description: str
    color: str
    symbol: str

    def __str__(self) -> str:
        return f"{self.symbol} ({self.name}: {self.description})"


# The canonical set of landmarks for Babel experiments
LANDMARKS = [
    Landmark("Red Tree", "A tall tree with crimson leaves", "red", "🌳"),
    Landmark("Blue Mountain", "A jagged blue peak", "blue", "⛰️"),
    Landmark("Green Lake", "A calm green body of water", "green", "🌊"),
    Landmark("Golden Bridge", "A narrow golden arch", "gold", "🌉"),
    Landmark("Silver Tower", "A gleaming silver spire", "silver", "🗼"),
    Landmark("Crystal Cave", "A glittering crystal entrance", "cyan", "💎"),
]


def get_landmark_by_name(name: str) -> Landmark | None:
    for lm in LANDMARKS:
        if lm.name.lower() == name.lower():
            return lm
    return None