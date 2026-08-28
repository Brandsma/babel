"""A field of unknown objects for language emergence experiments.

The field is an open grid with a few blocked cells and a set of
xenoliths: objects that have no name, only a shape. Shapes are
procedurally generated bitmaps, so no existing word fits them. An
agent that wants to refer to one has to invent its own way to do so.

One set of shapes is fixed per run. Each episode reshuffles their
positions and picks new targets, so an invented name for a shape
stays useful across episodes while positional reference does not.
Xenolith ids exist for logs and analysis only; no view ever
contains them.
"""

from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass, field

from babel.environment.cell import Position, DIRECTIONS, DIRECTION_NAMES

FILLED_CHAR = "█"
EMPTY_CHAR = "·"
FLOOR_CHAR = "."
BLOCKED_CHAR = "#"
OBJECT_CHAR = "▣"


@dataclass(frozen=True)
class Shape:
    """A square bitmap. rows[y][x] is True where the shape has material."""

    rows: tuple[tuple[bool, ...], ...]

    @property
    def size(self) -> int:
        return len(self.rows)

    @property
    def filled_count(self) -> int:
        return sum(1 for row in self.rows for cell in row if cell)

    def render(self) -> str:
        return "\n".join(
            "".join(FILLED_CHAR if cell else EMPTY_CHAR for cell in row)
            for row in self.rows
        )

    def distance(self, other: Shape) -> int:
        """Hamming distance to another shape of the same size."""
        return sum(
            1
            for y in range(self.size)
            for x in range(self.size)
            if self.rows[y][x] != other.rows[y][x]
        )

    def is_connected(self) -> bool:
        """True if the filled cells form one 4-connected component."""
        filled = {
            (x, y)
            for y in range(self.size)
            for x in range(self.size)
            if self.rows[y][x]
        }
        if not filled:
            return False
        seen: set[tuple[int, int]] = set()
        stack = [next(iter(filled))]
        while stack:
            x, y = stack.pop()
            if (x, y) in seen:
                continue
            seen.add((x, y))
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                if (x + dx, y + dy) in filled:
                    stack.append((x + dx, y + dy))
        return seen == filled


@dataclass(frozen=True)
class Xenolith:
    """An unknown object: an id for the logs, a shape for the agents."""

    id: int
    shape: Shape


class ShapeGenerator:
    """Grows connected blob shapes that are pairwise distinct."""

    def __init__(self, size: int = 5, min_distance: int = 8, seed: int | None = None):
        self.size = size
        self.min_distance = min_distance
        self.rng = random.Random(seed)

    def generate_one(self, filled_count: int) -> Shape:
        """Grow one connected blob with the given number of filled cells."""
        center = self.size // 2
        cells = {(center, center)}
        while len(cells) < filled_count:
            x, y = self.rng.choice(sorted(cells))
            dx, dy = self.rng.choice(((0, 1), (0, -1), (1, 0), (-1, 0)))
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.size and 0 <= ny < self.size:
                cells.add((nx, ny))
        rows = tuple(
            tuple((x, y) in cells for x in range(self.size))
            for y in range(self.size)
        )
        return Shape(rows)

    def generate_set(self, count: int, max_attempts: int = 5000) -> list[Shape]:
        """Generate shapes that differ pairwise by at least min_distance."""
        shapes: list[Shape] = []
        max_fill = (self.size * self.size) // 2
        for _ in range(max_attempts):
            if len(shapes) == count:
                break
            candidate = self.generate_one(self.rng.randint(6, max_fill))
            if all(candidate.distance(s) >= self.min_distance for s in shapes):
                shapes.append(candidate)
        if len(shapes) < count:
            raise RuntimeError(
                f"Only {len(shapes)} of {count} distinct shapes after {max_attempts} attempts"
            )
        return shapes


@dataclass
class XenoGrid:
    """An open field with blocked cells, xenoliths, and a target sequence."""

    width: int
    height: int
    blocked: set[Position]
    xenoliths: dict[Position, Xenolith]
    targets: list[int]  # xenolith ids, in the order they must be touched
    start: Position
    sight: bool = False  # Navigator sees shapes along open lines, no distance
    _positions_by_id: dict[int, Position] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._positions_by_id = {xen.id: pos for pos, xen in self.xenoliths.items()}

    def is_in_bounds(self, pos: Position) -> bool:
        return 0 <= pos.x < self.width and 0 <= pos.y < self.height

    def is_walkable(self, pos: Position) -> bool:
        return self.is_in_bounds(pos) and pos not in self.blocked

    def xenolith_at(self, pos: Position) -> Xenolith | None:
        return self.xenoliths.get(pos)

    def position_of(self, xenolith_id: int) -> Position:
        return self._positions_by_id[xenolith_id]

    def visible_ids(self, pos: Position) -> list[int]:
        """Ids of the xenoliths on and adjacent to a position. Log use only."""
        ids = []
        xen = self.xenolith_at(pos)
        if xen:
            ids.append(xen.id)
        for d in DIRECTIONS:
            xen = self.xenolith_at(pos + d)
            if xen:
                ids.append(xen.id)
        return sorted(ids)

    def observer_view(self) -> str:
        """The full field for the Observer: map, shapes, and targets.

        Objects are identified only by position and shape. The view has
        no ids and no hint of where the Navigator is.
        """
        lines = ["Field layout (from above):"]
        lines.append("   " + " ".join(str(x % 10) for x in range(self.width)))
        for y in range(self.height):
            row = []
            for x in range(self.width):
                pos = Position(x, y)
                if pos in self.blocked:
                    row.append(BLOCKED_CHAR)
                elif pos in self.xenoliths:
                    row.append(OBJECT_CHAR)
                else:
                    row.append(FLOOR_CHAR)
            lines.append(f"{y:2d} " + " ".join(row))

        lines.append("\nObjects (they have no names; each is shown by its shape):")
        for pos in sorted(self.xenoliths, key=lambda p: (p.y, p.x)):
            lines.append(f"\nAt ({pos.x}, {pos.y}):")
            lines.append(self.xenoliths[pos].shape.render())

        lines.append("\nTargets, in the order the Navigator must touch them:")
        for i, xenolith_id in enumerate(self.targets, 1):
            pos = self.position_of(xenolith_id)
            lines.append(f"{i}. the object at ({pos.x}, {pos.y})")
        return "\n".join(lines)

    def line_of_sight(self, pos: Position) -> dict[str, Shape | None]:
        """The first object shape visible along each cardinal line, at
        distance two or more. Blocked cells, the field edge, and nearer
        objects cut the line. Distance itself is never reported."""
        sights: dict[str, Shape | None] = {}
        for d in DIRECTIONS:
            name = DIRECTION_NAMES[d]
            sights[name] = None
            step = 1
            current = pos + d
            while self.is_in_bounds(current) and current not in self.blocked:
                xen = self.xenoliths.get(current)
                if xen is not None:
                    if step >= 2:
                        sights[name] = xen.shape
                    break
                current = current + d
                step += 1
        return sights

    def navigator_view(self, pos: Position, hum: bool = False) -> str:
        """The local view: the current cell, the four adjacent cells,
        and, when the field has sight enabled, shapes along open lines.

        The view has no coordinates, so the Navigator cannot report a
        position; it can only report what things look like.
        """
        lines = []
        xen = self.xenolith_at(pos)
        if xen:
            lines.append("You stand on an object:")
            lines.append(xen.shape.render())
            if hum:
                lines.append("The object under you hums.")
        else:
            lines.append("You stand on open floor.")

        lines.append("Around you:")
        for d in DIRECTIONS:
            name = DIRECTION_NAMES[d]
            neighbor = pos + d
            if not self.is_in_bounds(neighbor):
                lines.append(f"  {name}: the edge of the field")
            elif neighbor in self.blocked:
                lines.append(f"  {name}: blocked")
            elif neighbor in self.xenoliths:
                shape = self.xenoliths[neighbor].shape.render()
                lines.append(f"  {name}: an object:")
                for shape_line in shape.splitlines():
                    lines.append(f"     {shape_line}")
            else:
                lines.append(f"  {name}: open floor")

        if self.sight:
            visible = {n: s for n, s in self.line_of_sight(pos).items() if s}
            lines.append("In the distance, along open lines:")
            if visible:
                for name, shape in visible.items():
                    lines.append(f"  {name}: an object, distance unknown:")
                    for shape_line in shape.render().splitlines():
                        lines.append(f"     {shape_line}")
            else:
                lines.append("  nothing")
        return "\n".join(lines)


class XenoGridGenerator:
    """Generates episode layouts over one fixed set of xenoliths."""

    def __init__(
        self,
        size: int = 10,
        num_objects: int = 10,
        num_targets: int = 3,
        num_blocked: int = 12,
        shape_size: int = 5,
        min_shape_distance: int = 8,
        seed: int | None = None,
        sight: bool = False,
    ):
        if size * size <= num_objects + num_blocked + 1:
            raise ValueError("Grid too small for the requested objects and blocked cells")
        self.size = size
        self.num_targets = num_targets
        self.num_blocked = num_blocked
        self.sight = sight
        self.rng = random.Random(seed)
        shape_gen = ShapeGenerator(
            size=shape_size,
            min_distance=min_shape_distance,
            seed=self.rng.randrange(2**31),
        )
        self.xenoliths = [
            Xenolith(i, s) for i, s in enumerate(shape_gen.generate_set(num_objects))
        ]

    def generate(self, max_attempts: int = 100) -> XenoGrid:
        """Lay out a new episode: same xenoliths, new positions and targets."""
        all_cells = [Position(x, y) for y in range(self.size) for x in range(self.size)]
        for _ in range(max_attempts):
            cells = all_cells[:]
            self.rng.shuffle(cells)
            blocked = set(cells[: self.num_blocked])
            free = cells[self.num_blocked :]
            placed = dict(zip(free, self.xenoliths))
            start = free[len(self.xenoliths)]
            target_ids = [
                x.id for x in self.rng.sample(self.xenoliths, self.num_targets)
            ]
            grid = XenoGrid(
                width=self.size,
                height=self.size,
                blocked=blocked,
                xenoliths=placed,
                targets=target_ids,
                start=start,
                sight=self.sight,
            )
            if self._all_reachable(grid):
                return grid
        raise RuntimeError(f"No layout with all objects reachable in {max_attempts} attempts")

    def _all_reachable(self, grid: XenoGrid) -> bool:
        reached = flood_fill(grid, grid.start)
        return all(pos in reached for pos in grid.xenoliths)


def flood_fill(grid: XenoGrid, start: Position) -> set[Position]:
    """All walkable positions reachable from start."""
    seen = {start}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for d in DIRECTIONS:
            neighbor = current + d
            if grid.is_walkable(neighbor) and neighbor not in seen:
                seen.add(neighbor)
                queue.append(neighbor)
    return seen


def route_directions(grid: XenoGrid, start: Position, goal: Position) -> list[str]:
    """BFS route as direction letters. Empty if start is the goal or the
    goal is unreachable."""
    if start == goal:
        return []
    parents: dict[Position, tuple[Position, str]] = {}
    seen = {start}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for d in DIRECTIONS:
            neighbor = current + d
            if not grid.is_walkable(neighbor) or neighbor in seen:
                continue
            seen.add(neighbor)
            parents[neighbor] = (current, DIRECTION_NAMES[d])
            if neighbor == goal:
                steps: list[str] = []
                node = goal
                while node != start:
                    node, step = parents[node]
                    steps.append(step)
                steps.reverse()
                return steps
            queue.append(neighbor)
    return []
