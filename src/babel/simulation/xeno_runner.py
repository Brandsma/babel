"""Episode runner for the xenolab experiment.

Runs several episodes over one fixed set of shapes and records every
exchange together with ground truth about which objects were in play,
so the analysis can measure name formation without reading minds.

The default policies are scripted and communicate iconically: the
Navigator copies the shape it stands on into its message verbatim,
and the Observer matches that copy against the field to locate it.
No names appear, and every reference costs a full bitmap. That is
the floor the language metrics compare against: agents that invent
names should match the success rate on fewer tokens.

Replace the policies with LLM-backed callables for the real
experiment. A policy that carries memory across episodes is the
interesting case: the shapes stay the same between episodes, so a
lexicon can pay off.
"""

from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable

from babel.communication.channel import CommunicationChannel, ConversationLog, MessageType
from babel.config import BabelConfig
from babel.environment.cell import NORTH, SOUTH, EAST, WEST, Position
from babel.environment.xenogrid import XenoGrid, XenoGridGenerator, route_directions

DIR_MAP = {"N": NORTH, "S": SOUTH, "E": EAST, "W": WEST}


@dataclass
class XenoEpisodeState:
    """Mutable state for one episode."""

    grid: XenoGrid
    position: Position
    progress: int = 0  # targets touched so far
    hum: bool = False  # True on the view right after touching the correct target
    turn: int = 0
    tokens_used: int = 0
    moves: int = 0
    blocked_moves: int = 0
    visited_objects: list[int] = field(default_factory=list)  # consecutive-deduped
    history: list[str] = field(default_factory=list)

    @property
    def done(self) -> bool:
        return self.progress >= len(self.grid.targets)

    def move(self, direction: str) -> tuple[bool, str]:
        """Move the Navigator one cell. Returns (moved, message)."""
        delta = DIR_MAP.get(direction.upper())
        if delta is None:
            self.blocked_moves += 1
            return False, f"Invalid direction: {direction}. Use N, S, E, or W."
        new_pos = self.position + delta
        if not self.grid.is_walkable(new_pos):
            self.blocked_moves += 1
            return False, f"Cannot move {direction.upper()}: that way is blocked."
        self.position = new_pos
        self.moves += 1
        self.hum = False
        xen = self.grid.xenolith_at(new_pos)
        if xen is not None:
            if not self.visited_objects or self.visited_objects[-1] != xen.id:
                self.visited_objects.append(xen.id)
            if not self.done and xen.id == self.grid.targets[self.progress]:
                self.progress += 1
                self.hum = True
        return True, f"Moved {direction.upper()}."


@dataclass
class XenoEpisodeResult:
    """Result of one xenolab episode."""

    episode: int
    success: bool
    turns: int
    targets_reached: int
    targets_total: int
    tokens_used: int
    exchanges: int


def build_debrief(grid: XenoGrid, state: XenoEpisodeState, for_observer: bool) -> str:
    """Ground truth handed to an agent after the episode.

    The Observer's version carries coordinates; the Navigator's does
    not, so its frame stays local. Shapes are shown as bitmaps so
    misidentifications become visible."""
    lines = ["Field debrief, the record of what actually happened:"]
    lines.append(
        f"The Navigator moved {state.moves} times; "
        f"{state.blocked_moves} move attempts were blocked."
    )
    if state.visited_objects:
        lines.append("The Navigator stood on these objects, in this order:")
        for xenolith_id in state.visited_objects:
            pos = grid.position_of(xenolith_id)
            where = f" at ({pos.x}, {pos.y})" if for_observer else ""
            lines.append(f"- an object{where} looking like:")
            lines.append(grid.xenoliths[pos].shape.render())
    else:
        lines.append("The Navigator never stood on any object.")
    lines.append("The targets were, in order:")
    for i, target_id in enumerate(grid.targets, 1):
        pos = grid.position_of(target_id)
        where = f" at ({pos.x}, {pos.y})" if for_observer else ""
        if i <= state.progress:
            status = "touched in the correct order; it hummed"
        elif target_id in state.visited_objects:
            status = "stood on, but out of order, so it stayed silent"
        else:
            status = "never touched"
        lines.append(f"{i}. the object{where}, {status}:")
        lines.append(grid.xenoliths[pos].shape.render())
    return "\n".join(lines)


class XenoRunner:
    """Runs xenolab episodes and writes conversation logs."""

    def __init__(
        self,
        config: BabelConfig,
        generator: XenoGridGenerator,
        episodes: int = 8,
        max_turns: int = 60,
        seed: int | None = None,
        debrief: bool = False,
    ):
        self.config = config
        self.generator = generator
        self.episodes = episodes
        self.max_turns = max_turns
        self.debrief = debrief
        self.rng = random.Random(seed)
        self.results_dir = Path(config.results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.episode_logs: list[ConversationLog] = []

        # Replace these with LLM-backed callables for the real experiment
        self._observer_policy: Callable | None = None
        self._navigator_policy: Callable | None = None

        # Scripted-Observer state, reset each episode
        self._known_position: Position | None = None
        self._route: list[str] = []

    def set_policies(self, observer: Callable, navigator: Callable) -> None:
        """Install policy callables. A policy may also define
        begin_episode(grid) and end_episode(result, debrief) hooks and
        `notes`/`findings` attributes; the runner calls the hooks and
        logs the memory."""
        self._observer_policy = observer
        self._navigator_policy = navigator

    def run_all(self) -> list[XenoEpisodeResult]:
        results = [self.run_episode(i + 1) for i in range(self.episodes)]
        self._save_summary(results)
        return results

    def run_episode(self, episode: int) -> XenoEpisodeResult:
        grid = self.generator.generate()
        state = XenoEpisodeState(grid=grid, position=grid.start)
        channel = CommunicationChannel(maze_id=episode, max_exchanges=self.max_turns * 2)
        channel.log.maze_config = {
            "kind": "xenolab",
            "episode": episode,
            "grid": f"{grid.width}×{grid.height}",
            "objects": len(grid.xenoliths),
            "targets": list(grid.targets),
            "blocked": len(grid.blocked),
        }
        self._known_position = None
        self._route = []
        last_navigator_msg = ""

        for policy in (self._observer_policy, self._navigator_policy):
            if hasattr(policy, "begin_episode"):
                policy.begin_episode(grid)

        while not state.done and state.turn < self.max_turns:
            state.turn += 1

            observer_msg = self._observer_act(grid, state, last_navigator_msg)
            channel.send(
                sender="Observer",
                receiver="Navigator",
                content=observer_msg,
                message_type=MessageType.INSTRUCTION,
                target_id=grid.targets[state.progress],
                targets_reached=state.progress,
            )
            state.tokens_used += len(observer_msg.split())
            state.history.append(f"Observer: {observer_msg}")

            navigator_msg, direction = self._navigator_act(grid, state, observer_msg)
            on = grid.xenolith_at(state.position)
            channel.send(
                sender="Navigator",
                receiver="Observer",
                content=navigator_msg,
                message_type=MessageType.MOVEMENT,
                visible_ids=grid.visible_ids(state.position),
                on_id=on.id if on else None,
                hum=state.hum,
            )
            state.tokens_used += len(navigator_msg.split())
            state.history.append(f"Navigator: {navigator_msg}")
            last_navigator_msg = navigator_msg

            if direction:
                moved, msg = state.move(direction)
                if not moved:
                    state.history.append(f"  Blocked: {msg}")

        result = XenoEpisodeResult(
            episode=episode,
            success=state.done,
            turns=state.turn,
            targets_reached=state.progress,
            targets_total=len(grid.targets),
            tokens_used=state.tokens_used,
            exchanges=channel.log.total_exchanges,
        )

        for name, policy in (
            ("observer", self._observer_policy),
            ("navigator", self._navigator_policy),
        ):
            if hasattr(policy, "end_episode"):
                debrief_text = ""
                if self.debrief:
                    debrief_text = build_debrief(grid, state, for_observer=(name == "observer"))
                policy.end_episode(result, debrief_text)
            if getattr(policy, "notes", ""):
                channel.log.maze_config[f"{name}_notes"] = policy.notes
            if getattr(policy, "findings", None):
                channel.log.maze_config[f"{name}_findings"] = list(policy.findings)

        log_path = self.results_dir / f"xenolab_episode_{episode}.json"
        channel.save_log(log_path)
        self.episode_logs.append(channel.log)
        return result

    def _observer_act(
        self, grid: XenoGrid, state: XenoEpisodeState, last_navigator_msg: str
    ) -> str:
        if self._observer_policy:
            return self._observer_policy(grid, state, last_navigator_msg)
        return self._scripted_observer(grid, state, last_navigator_msg)

    def _navigator_act(
        self, grid: XenoGrid, state: XenoEpisodeState, observer_msg: str
    ) -> tuple[str, str | None]:
        if self._navigator_policy:
            return self._navigator_policy(grid, state, observer_msg)
        return self._scripted_navigator(grid, state, observer_msg)

    def _scripted_observer(
        self, grid: XenoGrid, state: XenoEpisodeState, last_navigator_msg: str
    ) -> str:
        """Iconic baseline: locate the Navigator from a copied shape, then
        dead-reckon while feeding it one step per turn."""
        if self._known_position is None:
            self._known_position = self._locate(grid, last_navigator_msg)

        if self._known_position is None:
            target_pos = grid.position_of(grid.targets[state.progress])
            target_shape = grid.xenoliths[target_pos].shape
            return (
                "Explore until you stand on any object, then copy its drawing "
                "back to me. The one you must touch looks like this:\n"
                + target_shape.render()
            )

        if not self._route:
            target_pos = grid.position_of(grid.targets[state.progress])
            self._route = route_directions(grid, self._known_position, target_pos)
        if self._route:
            step = self._route.pop(0)
            # Dead-reckon: the scripted Navigator always follows a route step
            self._known_position = self._known_position + DIR_MAP[step]
            return f"Move {step}."
        return "Copy the drawing of the object under you."

    def _scripted_navigator(
        self, grid: XenoGrid, state: XenoEpisodeState, observer_msg: str
    ) -> tuple[str, str | None]:
        """Iconic baseline: copy the shape underfoot verbatim, follow route
        steps, and otherwise wander."""
        xen = grid.xenolith_at(state.position)
        if xen:
            report = "I stand on this:\n" + xen.shape.render()
            if state.hum:
                report += "\nIt hums."
        else:
            report = "Open floor here."

        match = re.search(r"Move ([NSEW])", observer_msg)
        if match:
            return report, match.group(1)
        if xen:
            # Stay put so the Observer can locate us from the copied shape
            return report, None
        return report, self.rng.choice(self._walkable_dirs(grid, state.position))

    @staticmethod
    def _walkable_dirs(grid: XenoGrid, pos: Position) -> list[str]:
        dirs = [name for name, delta in DIR_MAP.items() if grid.is_walkable(pos + delta)]
        return dirs or ["N"]

    @staticmethod
    def _locate(grid: XenoGrid, message: str) -> Position | None:
        """Match a verbatim shape copy in a Navigator message to its position."""
        for pos, xen in grid.xenoliths.items():
            if xen.shape.render() in message:
                return pos
        return None

    def _save_summary(self, results: list[XenoEpisodeResult]) -> None:
        from babel.communication.analysis import language_summary

        successes = [r for r in results if r.success]
        data = {
            "experiment": "xenolab",
            "timestamp": datetime.now().isoformat(),
            "episodes": len(results),
            "successful": len(successes),
            "success_rate": len(successes) / len(results) if results else 0.0,
            "avg_turns": sum(r.turns for r in results) / len(results) if results else 0.0,
            "avg_tokens": sum(r.tokens_used for r in results) / len(results) if results else 0.0,
            "language": language_summary(self.episode_logs),
            "results": [r.__dict__ for r in results],
        }
        path = self.results_dir / "xenolab_summary.json"
        path.write_text(json.dumps(data, indent=2))
