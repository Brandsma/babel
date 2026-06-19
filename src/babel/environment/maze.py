"""Maze generation, rendering, and navigation for Babel experiments.

Uses recursive backtracking to generate perfect mazes (exactly one path
between any two cells), then places landmarks and exit.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Iterator

from babel.environment.cell import (
    Cell,
    CellType,
    Position,
    DIRECTIONS,
    DIRECTION_NAMES,
)
from babel.environment.landmarks import LANDMARKS, Landmark


@dataclass
class Maze:
    """A grid maze with walls, landmarks, start, and exit."""
    width: int
    height: int
    grid: list[list[Cell]] = field(repr=False)
    start: Position
    exit: Position
    landmarks: dict[Position, Landmark]
    _landmark_positions_by_name: dict[str, Position] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._landmark_positions_by_name = {
            lm.name: pos for pos, lm in self.landmarks.items()
        }

    def get_cell(self, pos: Position) -> Cell:
        return self.grid[pos.y][pos.x]

    def is_walkable(self, pos: Position) -> bool:
        if not (0 <= pos.x < self.width and 0 <= pos.y < self.height):
            return False
        return self.get_cell(pos).is_walkable

    def get_landmark_at(self, pos: Position) -> Landmark | None:
        return self.landmarks.get(pos)

    def landmark_position(self, name: str) -> Position | None:
        return self._landmark_positions_by_name.get(name)

    def navigator_local_view(self, pos: Position) -> str:
        """The navigator's local view: current cell + adjacent cells + visible landmarks."""
        lines = [f"You are at ({pos.x}, {pos.y})."]
        
        cell = self.get_cell(pos)
        if cell.is_landmark:
            lm = self.landmarks[pos]
            lines.append(f"You are at the {lm}")

        # Adjacent cells
        adj = []
        for d in DIRECTIONS:
            neighbor = pos + d
            if self.is_walkable(neighbor):
                lm = self.get_landmark_at(neighbor)
                if lm:
                    adj.append(f"{DIRECTION_NAMES[d]}: {lm}")
                else:
                    adj.append(f"{DIRECTION_NAMES[d]}: walkable")
            else:
                if self.is_in_bounds(neighbor) and self.get_cell(neighbor).is_landmark:
                    lm = self.landmarks[neighbor]
                    adj.append(f"{DIRECTION_NAMES[d]}: {lm} (blocked by wall)")
                else:
                    adj.append(f"{DIRECTION_NAMES[d]}: wall")

        lines.append("Surroundings:")
        for a in adj:
            lines.append(f"  {a}")
        return "\n".join(lines)

    def is_exit(self, pos: Position) -> bool:
        return pos == self.exit

    def is_in_bounds(self, pos: Position) -> bool:
        return 0 <= pos.x < self.width and 0 <= pos.y < self.height

    def observer_view(self) -> str:
        """Full maze view for the Observer (without Navigator position)."""
        lines = ["Maze Layout (from above):"]
        for y in range(self.height):
            row = ""
            for x in range(self.width):
                pos = Position(x, y)
                cell = self.get_cell(pos)
                if pos == self.start:
                    row += "S "
                elif pos == self.exit:
                    row += "E "
                elif cell.is_landmark:
                    lm = self.landmarks[pos]
                    row += f"{lm.symbol} "
                elif cell.cell_type == CellType.WALL:
                    row += "# "
                else:
                    row += ". "
            lines.append(row)

        lines.append("\nLandmarks:")
        for pos, lm in sorted(self.landmarks.items(), key=lambda x: (x[0].y, x[0].x)):
            lines.append(f"  {lm.symbol} {lm.name} at ({pos.x}, {pos.y})")
        lines.append(f"\nStart: ({self.start.x}, {self.start.y})")
        lines.append(f"Exit: ({self.exit.x}, {self.exit.y})")
        return "\n".join(lines)

    def render(self) -> str:
        """Simple ASCII render of the full maze."""
        lines = []
        for y in range(self.height):
            row = ""
            for x in range(self.width):
                pos = Position(x, y)
                cell = self.get_cell(pos)
                if pos == self.start:
                    row += "S"
                elif pos == self.exit:
                    row += "E"
                elif cell.is_landmark:
                    lm = self.landmarks[pos]
                    row += lm.name[0].upper()
                else:
                    row += cell.cell_type.value
            lines.append(row)
        return "\n".join(lines)


class MazeGenerator:
    """Generates mazes using recursive backtracking."""

    def __init__(self, size: int = 8, seed: int | None = None):
        self.size = size
        self.rng = random.Random(seed)

    def generate(self, num_landmarks: int = 3) -> Maze:
        width, height = self.size, self.size
        grid = [[Cell(Position(x, y), CellType.WALL) for x in range(width)] for y in range(height)]
        
        # Carve paths using recursive backtracking
        self._carve(grid, Position(1, 1), width, height)

        # Pick start and exit from walkable cells
        walkable = [
            Position(x, y)
            for y in range(height)
            for x in range(width)
            if grid[y][x].is_walkable
        ]
        start = self.rng.choice(walkable)
        exit_pos = self.rng.choice([p for p in walkable if p != start])
        grid[start.y][start.x].cell_type = CellType.START
        grid[exit_pos.y][exit_pos.x].cell_type = CellType.EXIT

        # Place landmarks
        available = [
            p for p in walkable
            if p != start and p != exit_pos
        ]
        self.rng.shuffle(available)
        n_landmarks = min(num_landmarks, len(available), len(LANDMARKS))
        landmark_positions = available[:n_landmarks]
        
        landmarks: dict[Position, Landmark] = {}
        for i, pos in enumerate(landmark_positions):
            lm = LANDMARKS[i % len(LANDMARKS)]
            grid[pos.y][pos.x].cell_type = CellType.LANDMARK
            grid[pos.y][pos.x].landmark_name = lm.name
            landmarks[pos] = lm

        return Maze(
            width=width,
            height=height,
            grid=grid,
            start=start,
            exit=exit_pos,
            landmarks=landmarks,
        )

    def _carve(self, grid: list[list[Cell]], pos: Position, w: int, h: int) -> None:
        grid[pos.y][pos.x].cell_type = CellType.EMPTY
        dirs = DIRECTIONS[:]
        self.rng.shuffle(dirs)
        for d in dirs:
            nx, ny = pos.x + d.x * 2, pos.y + d.y * 2
            if 0 <= nx < w and 0 <= ny < h and grid[ny][nx].cell_type == CellType.WALL:
                # Carve the wall between
                wall_x, wall_y = pos.x + d.x, pos.y + d.y
                grid[wall_y][wall_x].cell_type = CellType.EMPTY
                self._carve(grid, Position(nx, ny), w, h)


def compute_path_length(maze: Maze, start: Position, end: Position) -> int:
    """BFS shortest path length (not counting start). Returns -1 if unreachable."""
    from collections import deque
    visited = {start}
    queue = deque([(start, 0)])
    while queue:
        current, dist = queue.popleft()
        if current == end:
            return dist
        for d in DIRECTIONS:
            neighbor = current + d
            if maze.is_walkable(neighbor) and neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, dist + 1))
    return -1