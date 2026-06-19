"""Simulation runner — orchestrates the Observer-Navigator interaction loop.

This module implements the core turn-based loop for Babel experiments.
In Phase 1 (baseline), agents use CrewAI with English communication.
For later phases, constraints are progressively tightened.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable

from babel.config import BabelConfig
from babel.environment.maze import Maze, MazeGenerator
from babel.environment.metrics import SimulationResult, ExperimentSummary
from babel.communication.channel import CommunicationChannel, Exchange, MessageType


@dataclass
class SimulationState:
    """Mutable state for a single simulation run."""
    maze: Maze
    navigator_position: tuple[int, int]
    turn: int = 0
    tokens_used: int = 0
    history: list[str] = field(default_factory=list)
    done: bool = False
    success: bool = False

    def move(self, direction: str) -> tuple[bool, str]:
        """Attempt to move the Navigator. Returns (success, message)."""
        from babel.environment.cell import NORTH, SOUTH, EAST, WEST, DIRECTION_NAMES

        dir_map = {"N": NORTH, "S": SOUTH, "E": EAST, "W": WEST}
        delta = dir_map.get(direction.upper())
        if delta is None:
            return False, f"Invalid direction: {direction}. Use N, S, E, or W."

        current = self.maze.grid[self.navigator_position[1]][self.navigator_position[0]]
        from babel.environment.cell import Position

        new_pos = current.position + delta
        if not self.maze.is_walkable(new_pos):
            return False, f"Cannot move {direction.upper()} — that way is blocked."

        self.navigator_position = (new_pos.x, new_pos.y)
        if self.maze.is_exit(new_pos):
            self.done = True
            self.success = True
            return True, f"Moved {direction.upper()} and reached the EXIT! 🎉"

        return True, f"Moved {direction.upper()} to ({new_pos.x}, {new_pos.y})."


class SimulationRunner:
    """Orchestrates multiple maze simulations for an experiment phase."""

    def __init__(
        self,
        config: BabelConfig,
        maze_generator: MazeGenerator,
        num_mazes: int = 5,
        max_turns: int = 50,
        phase: str = "baseline",
    ):
        self.config = config
        self.maze_generator = maze_generator
        self.num_mazes = num_mazes
        self.max_turns = max_turns
        self.phase = phase
        self.results_dir = Path(config.results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)

        # Callbacks for experiment phases
        self._observer_policy: Callable | None = None
        self._navigator_policy: Callable | None = None

    def run_all(self) -> list[SimulationResult]:
        """Run simulations for all mazes."""
        results = []
        for i in range(self.num_mazes):
            result = self.run_single(maze_id=i + 1)
            results.append(result)
        summary = ExperimentSummary.from_results(results)
        self._save_summary(summary)
        return results

    def run_single(self, maze_id: int = 1) -> SimulationResult:
        """Run a single maze simulation."""
        maze = self.maze_generator.generate()
        state = SimulationState(
            maze=maze,
            navigator_position=(maze.start.x, maze.start.y),
        )
        channel = CommunicationChannel(maze_id=maze_id, max_exchanges=self.max_turns)
        channel.log.maze_config = {
            "size": f"{maze.width}×{maze.height}",
            "landmarks": len(maze.landmarks),
            "phase": self.phase,
            "shortest_path": self._compute_shortest_path(maze),
        }

        # Turn loop
        import random as _random
        _random.seed()

        while not state.done and not channel.is_exhausted:
            state.turn += 1

            # --- Observer sends a clue ---
            observer_msg = self._observer_act(maze, state, channel)
            channel.send(
                sender="Observer",
                receiver="Navigator",
                content=observer_msg,
                message_type=MessageType.OBSERVATION,
            )
            state.tokens_used += len(observer_msg.split())
            state.history.append(f"Observer: {observer_msg}")

            if state.done:
                break
            if channel.is_exhausted:
                break

            # --- Navigator observes and decides ---
            navigator_view = maze.navigator_local_view(
                self._pos(state.navigator_position)
            )
            navigator_msg = self._navigator_act(navigator_view, state, channel)
            channel.send(
                sender="Navigator",
                receiver="Observer",
                content=navigator_msg,
                message_type=MessageType.MOVEMENT,
            )
            state.tokens_used += len(navigator_msg.split())
            state.history.append(f"Navigator: {navigator_msg}")

            # --- Process movement ---
            direction = self._extract_direction(navigator_msg)
            if direction:
                moved, msg = state.move(direction)
                if not moved:
                    state.history.append(f"  ↳ Blocked: {msg}")

            # --- Check exit ---
            if state.done:
                break

        # Save communication log
        log_path = self.results_dir / f"maze_{maze_id}_phase_{self.phase}.json"
        channel.save_log(log_path)

        return SimulationResult(
            maze_id=maze_id,
            success=state.success,
            steps=state.turn,
            tokens_used=state.tokens_used,
            exchanges=channel.log.total_exchanges,
            max_exchanges_allowed=self.max_turns,
            maze_size=maze.width,
            trajectory=state.history,
        )

    def _observer_act(self, maze: Maze, state: SimulationState, channel: CommunicationChannel) -> str:
        """Generate Observer's message based on current state."""
        if self._observer_policy:
            return self._observer_policy(maze, state, channel)

        # Phase 1 baseline: simple landmark-based strategy
        exit_pos = maze.exit
        landmarks_near_exit = [
            (pos, lm) for pos, lm in maze.landmarks.items()
            if pos.manhattan_distance(exit_pos) < maze.width // 2
        ]

        msg = f"The exit is in the {maze.exit.x},{maze.exit.y} area."
        if landmarks_near_exit:
            pos, lm = landmarks_near_exit[0]
            msg += f" Near the {lm.name} ({lm.symbol}) at ({pos.x},{pos.y})."
        msg += " Look around and tell me what you see."

        if state.turn > len(state.history) // 4 and state.history:
            # After a few turns, give directional guidance
            np = state.navigator_position
            dx = maze.exit.x - np[0]
            dy = maze.exit.y - np[1]
            hints = []
            if abs(dx) > abs(dy):
                hints.append("E" if dx > 0 else "W")
            else:
                hints.append("S" if dy > 0 else "N")
            msg += f" Try moving {hints[0]}."

        return msg

    def _navigator_act(self, local_view: str, state: SimulationState, channel: CommunicationChannel) -> str:
        """Generate Navigator's response based on local view."""
        if self._navigator_policy:
            return self._navigator_policy(local_view, state, channel)

        # Phase 1 baseline: guided by Observer, make random valid moves
        last_obs = ""
        for h in reversed(state.history[-3:]):
            if h.startswith("Observer:"):
                last_obs = h

        # Simple direction extraction from Observer's message
        import re
        direction_match = re.search(r'\b[NSEW]\b', last_obs + " N")
        direction = direction_match.group(0) if direction_match else "N"

        # Check if direction is valid
        from babel.environment.cell import NORTH, SOUTH, EAST, WEST, DIRECTION_NAMES
        dir_map = {"N": NORTH, "S": SOUTH, "E": EAST, "W": WEST}
        delta = dir_map.get(direction)
        if delta:
            from babel.environment.cell import Position
            np = state.navigator_position
            target = Position(np[0] + delta.x, np[1] + delta.y)
            if not state.maze.is_walkable(target):
                # Pick a valid direction
                valid_dirs = self._find_valid_dirs(state)
                direction = valid_dirs[0] if valid_dirs else "N"

        return f"MOVE {direction}"

    def _find_valid_dirs(self, state: SimulationState) -> list[str]:
        """Find walkable directions from Navigator's current position."""
        from babel.environment.cell import NORTH, SOUTH, EAST, WEST
        dirs = []
        for d_name, d_delta in [("N", NORTH), ("S", SOUTH), ("E", EAST), ("W", WEST)]:
            from babel.environment.cell import Position
            np = state.navigator_position
            target = Position(np[0] + d_delta.x, np[1] + d_delta.y)
            if state.maze.is_walkable(target):
                dirs.append(d_name)
        return dirs

    def _compute_shortest_path(self, maze: Maze) -> int:
        """BFS shortest path from start to exit."""
        from babel.environment.maze import compute_path_length
        return compute_path_length(maze, maze.start, maze.exit)

    def _pos(self, pos: tuple[int, int]):
        """Convert tuple to Position."""
        from babel.environment.cell import Position
        return Position(pos[0], pos[1])

    @staticmethod
    def _extract_direction(msg: str) -> str | None:
        """Extract a cardinal direction from a message."""
        import re
        m = re.search(r'(?:MOVE|move|Go|go)\s+([NSEWnsew])', msg)
        if m:
            return m.group(1).upper()
        # Single letter
        m = re.search(r'\b([NSEWnsew])\b', msg)
        if m:
            return m.group(1).upper()
        return None

    def _save_summary(self, summary: ExperimentSummary) -> None:
        """Save experiment summary to results directory."""
        path = self.results_dir / f"summary_phase_{self.phase}.json"
        data = {
            "phase": self.phase,
            "timestamp": datetime.now().isoformat(),
            "total_mazes": summary.total_mazes,
            "successful": summary.successful,
            "failed": summary.failed,
            "success_rate": summary.success_rate,
            "avg_steps": summary.avg_steps,
            "avg_tokens": summary.avg_tokens,
            "avg_exchanges": summary.avg_exchanges,
        }
        path.write_text(json.dumps(data, indent=2))