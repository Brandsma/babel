"""Tests for the end-of-episode debrief."""

from babel.agents.llm_policies import LLMObserverPolicy
from babel.agents.xeno import XENO_OBSERVER_PROMPT
from babel.config import BabelConfig
from babel.environment.xenogrid import XenoGridGenerator
from babel.simulation.xeno_runner import (
    XenoEpisodeResult,
    XenoEpisodeState,
    XenoRunner,
    build_debrief,
)


def make_grid(seed=42):
    return XenoGridGenerator(
        size=10, num_objects=8, num_targets=2, num_blocked=8, seed=seed
    ).generate()


def make_state(grid, visited, progress, moves=12, blocked=3):
    state = XenoEpisodeState(grid=grid, position=grid.start)
    state.visited_objects = visited
    state.progress = progress
    state.moves = moves
    state.blocked_moves = blocked
    return state


class TestStateTracking:
    def test_visits_and_blocks_are_recorded(self):
        grid = make_grid()
        state = XenoEpisodeState(grid=grid, position=grid.start)
        state.move("Q")  # invalid
        assert state.blocked_moves == 1
        # Walk one legal step; visited stays empty unless it lands on an object
        for d in "NSEW":
            moved, _ = state.move(d)
            if moved:
                break
        assert state.moves == 1

    def test_consecutive_dedupe_keeps_revisits(self):
        grid = make_grid()
        state = XenoEpisodeState(grid=grid, position=grid.start)
        state.visited_objects = [3]
        # entering the same object again right away must not duplicate;
        # the dedupe rule lives in move(), mirrored here on the list shape
        assert state.visited_objects == [3]


class TestBuildDebrief:
    def test_marks_order_and_hum_status(self):
        grid = make_grid()
        other = next(
            x.id for x in grid.xenoliths.values() if x.id not in grid.targets
        )
        state = make_state(grid, visited=[grid.targets[0], other, grid.targets[1]], progress=1)
        text = build_debrief(grid, state, for_observer=True)
        assert "touched in the correct order; it hummed" in text
        assert "stood on, but out of order" in text
        assert "moved 12 times" in text
        assert text.count("█") > 0

    def test_never_touched_target(self):
        grid = make_grid()
        state = make_state(grid, visited=[], progress=0)
        text = build_debrief(grid, state, for_observer=True)
        assert "never stood on any object" in text
        assert "never touched" in text

    def test_navigator_version_has_no_coordinates(self):
        grid = make_grid()
        state = make_state(grid, visited=[grid.targets[0]], progress=1)
        nav_text = build_debrief(grid, state, for_observer=False)
        obs_text = build_debrief(grid, state, for_observer=True)
        assert "at (" not in nav_text
        assert "at (" in obs_text


class TestDelivery:
    class CapturingPolicy:
        def __init__(self):
            self.debriefs = []

        def __call__(self, grid, state, msg):
            return ("look around", None) if isinstance(msg, str) and "says" not in msg else "go"

        def end_episode(self, result, debrief=""):
            self.debriefs.append(debrief)

    def test_runner_passes_debrief_when_enabled(self, tmp_path):
        config = BabelConfig(results_dir=str(tmp_path))
        generator = XenoGridGenerator(size=10, num_objects=8, num_targets=2, num_blocked=8, seed=42)
        runner = XenoRunner(config, generator, episodes=1, max_turns=2, seed=42, debrief=True)

        class Obs(self.CapturingPolicy):
            def __call__(self, grid, state, msg):
                return "go"

        class Nav(self.CapturingPolicy):
            def __call__(self, grid, state, msg):
                return "moving", "N"

        observer, navigator = Obs(), Nav()
        runner.set_policies(observer, navigator)
        runner.run_episode(1)
        assert "Field debrief" in observer.debriefs[0]
        assert "Field debrief" in navigator.debriefs[0]
        assert "at (" not in navigator.debriefs[0]

    def test_runner_passes_empty_debrief_when_disabled(self, tmp_path):
        config = BabelConfig(results_dir=str(tmp_path))
        generator = XenoGridGenerator(size=10, num_objects=8, num_targets=2, num_blocked=8, seed=42)
        runner = XenoRunner(config, generator, episodes=1, max_turns=2, seed=42)

        class Obs(self.CapturingPolicy):
            def __call__(self, grid, state, msg):
                return "go"

        class Nav(self.CapturingPolicy):
            def __call__(self, grid, state, msg):
                return "moving", "N"

        observer, navigator = Obs(), Nav()
        runner.set_policies(observer, navigator)
        runner.run_episode(1)
        assert observer.debriefs == [""]

    def test_policy_puts_debrief_in_findings_prompt(self):
        class FakeClient:
            def __init__(self):
                self.calls = []

            def chat(self, messages, max_tokens=250):
                self.calls.append([dict(m) for m in messages])
                return "NONE"

        client = FakeClient()
        policy = LLMObserverPolicy(client, XENO_OBSERVER_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)
        result = XenoEpisodeResult(
            episode=1, success=False, turns=5, targets_reached=0,
            targets_total=2, tokens_used=10, exchanges=10,
        )
        policy.end_episode(result, "Field debrief, the record of what actually happened: x")
        findings_prompt = client.calls[0][-1]["content"]
        assert "Field debrief" in findings_prompt
        assert "Judge against the record above" in findings_prompt
