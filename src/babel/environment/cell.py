"""Cell types and grid coordinates for the maze environment."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class CellType(Enum):
    EMPTY = "."
    WALL = "#"
    START = "S"
    EXIT = "E"
    LANDMARK = "L"


@dataclass(frozen=True)
class Position:
    """A 2D grid position."""
    x: int
    y: int

    def __add__(self, other: Position) -> Position:
        return Position(self.x + other.x, self.y + other.y)

    def manhattan_distance(self, other: Position) -> int:
        return abs(self.x - other.x) + abs(self.y - other.y)


# Cardinal directions
NORTH = Position(0, -1)
SOUTH = Position(0, 1)
EAST = Position(1, 0)
WEST = Position(-1, 0)
DIRECTIONS = [NORTH, SOUTH, EAST, WEST]
DIRECTION_NAMES = {NORTH: "N", SOUTH: "S", EAST: "E", WEST: "W"}


@dataclass
class Cell:
    """A single cell in the maze grid."""
    position: Position
    cell_type: CellType = CellType.EMPTY
    landmark_name: str | None = None

    @property
    def is_walkable(self) -> bool:
        return self.cell_type in (CellType.EMPTY, CellType.START, CellType.EXIT, CellType.LANDMARK)

    @property
    def is_landmark(self) -> bool:
        return self.cell_type == CellType.LANDMARK

    @property
    def symbol(self) -> str:
        if self.is_landmark:
            return self.landmark_name[0].upper() if self.landmark_name else "L"
        return self.cell_type.value