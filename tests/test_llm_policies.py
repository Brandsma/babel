"""Tests for the LLM policies, with a fake client instead of a model."""

from babel.agents.llm_policies import (
    LLMNavigatorPolicy,
    LLMObserverPolicy,
    make_llm_policies,
    split_move,
)
from babel.agents.xeno import XENO_NAVIGATOR_PROMPT, XENO_OBSERVER_PROMPT
from babel.config import BabelConfig
from babel.environment.xenogrid import XenoGridGenerator
from babel.simulation.xeno_runner import XenoEpisodeResult, XenoRunner


class FakeClient:
    """Returns canned replies and records every request."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []

    def chat(self, messages, max_tokens=250):
        self.calls.append([dict(m) for m in messages])
        self.max_tokens_seen = getattr(self, "max_tokens_seen", [])
        self.max_tokens_seen.append(max_tokens)
        return self.replies.pop(0) if self.replies else "MOVE: N"


def make_grid(seed=42):
    return XenoGridGenerator(
        size=10, num_objects=8, num_targets=3, num_blocked=10, seed=seed
    ).generate()


class TestSplitMove:
    def test_message_and_direction(self):
        message, direction = split_move("I see a spiky thing.\nMOVE: E")
        assert message == "I see a spiky thing."
        assert direction == "E"

    def test_none_means_no_movement(self):
        assert split_move("Waiting here.\nMOVE: NONE") == ("Waiting here.", None)

    def test_missing_move_line(self):
        assert split_move("What do you see?") == ("What do you see?", None)

    def test_last_move_line_wins_and_all_are_stripped(self):
        message, direction = split_move("MOVE: N no wait\nMOVE: W")
        assert direction == "W"
        assert "MOVE" not in message

    def test_case_insensitive(self):
        assert split_move("going west move: w")[1] == "W"


class TestObserverPolicy:
    def test_first_call_sends_field_view(self):
        client = FakeClient(["Go find the tall one."])
        policy = LLMObserverPolicy(client, XENO_OBSERVER_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)
        reply = policy(grid, None, "")
        assert reply == "Go find the tall one."
        first_user = client.calls[0][1]["content"]
        assert "Field layout" in first_user

    def test_later_calls_send_navigator_words(self):
        client = FakeClient(["msg one", "msg two"])
        policy = LLMObserverPolicy(client, XENO_OBSERVER_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)
        policy(grid, None, "")
        policy(grid, None, "I see something round")
        assert "I see something round" in client.calls[1][-1]["content"]
        assert "Field layout" not in client.calls[1][-1]["content"]


class TestNavigatorPolicy:
    def test_returns_stripped_message_and_direction(self):
        client = FakeClient(["A blocky thing is east of me.\nMOVE: E"])
        policy = LLMNavigatorPolicy(client, XENO_NAVIGATOR_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)

        class FakeState:
            position = grid.start
            hum = False

        message, direction = policy(grid, FakeState(), "Find the blocky one.")
        assert message == "A blocky thing is east of me."
        assert direction == "E"
        sent = client.calls[0][-1]["content"]
        assert "Your view:" in sent
        assert "Find the blocky one." in sent


class TestNotes:
    def make_result(self):
        return XenoEpisodeResult(
            episode=1, success=True, turns=10, targets_reached=3,
            targets_total=3, tokens_used=100, exchanges=20,
        )

    def test_end_episode_stores_notes(self):
        client = FakeClient(["first message", "NONE", "watch the tall shape"])
        policy = LLMObserverPolicy(client, XENO_OBSERVER_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)
        policy(grid, None, "")
        policy.end_episode(self.make_result())
        assert policy.notes == "watch the tall shape"
        assert policy.notes_history == ["watch the tall shape"]

    def test_notes_reach_next_episode_system_prompt(self):
        client = FakeClient(["m", "NONE", "my notes", "m2"])
        policy = LLMObserverPolicy(client, XENO_OBSERVER_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)
        policy(grid, None, "")
        policy.end_episode(self.make_result())
        policy.begin_episode(grid)
        policy(grid, None, "")
        system = client.calls[-1][0]["content"]
        assert "my notes" in system

    def test_history_resets_between_episodes(self):
        client = FakeClient(["m", "NONE", "notes"])
        policy = LLMObserverPolicy(client, XENO_OBSERVER_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)
        policy(grid, None, "")
        policy.end_episode(self.make_result())
        policy.begin_episode(grid)
        assert len(policy.messages) == 1  # just the system prompt


class TestFindings:
    def make_result(self):
        return XenoEpisodeResult(
            episode=1, success=False, turns=10, targets_reached=1,
            targets_total=3, tokens_used=100, exchanges=20,
        )

    def test_end_episode_appends_findings(self):
        client = FakeClient(
            ["m", "- describing the L shape got useful guidance\nNONE of the rest", "notes"]
        )
        policy = LLMObserverPolicy(client, XENO_OBSERVER_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)
        policy(grid, None, "")
        policy.end_episode(self.make_result())
        assert policy.findings == ["describing the L shape got useful guidance"]

    def test_none_reply_adds_nothing(self):
        client = FakeClient(["m", "NONE", "notes"])
        policy = LLMObserverPolicy(client, XENO_OBSERVER_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)
        policy(grid, None, "")
        policy.end_episode(self.make_result())
        assert policy.findings == []

    def test_findings_survive_and_reach_next_system_prompt(self):
        client = FakeClient(["m", "the hum came after the T shape", "notes", "m2"])
        policy = LLMObserverPolicy(client, XENO_OBSERVER_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)
        policy(grid, None, "")
        policy.end_episode(self.make_result())
        policy.begin_episode(grid)
        policy(grid, None, "")
        system = client.calls[-1][0]["content"]
        assert "Important findings" in system
        assert "the hum came after the T shape" in system

    def test_add_finding_dedupes(self):
        client = FakeClient([])
        policy = LLMObserverPolicy(client, XENO_OBSERVER_PROMPT)
        policy.add_finding("- same thing")
        policy.add_finding("same thing")
        assert policy.findings == ["same thing"]


class TestNavigatorRetryAndHum:
    def make_state(self, grid, hum=False):
        class FakeState:
            pass

        state = FakeState()
        state.position = grid.start
        state.hum = hum
        return state

    def test_empty_message_gets_one_retry(self):
        client = FakeClient(["MOVE: E", "I see open floor east.\nMOVE: E"])
        policy = LLMNavigatorPolicy(client, XENO_NAVIGATOR_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)
        message, direction = policy(grid, self.make_state(grid), "go east")
        assert message == "I see open floor east."
        assert direction == "E"
        assert len(client.calls) == 2

    def test_hum_records_a_finding_outside_history(self):
        client = FakeClient(
            ["Standing on it now.\nMOVE: NONE", "The wide flat shape hums when stepped on."]
        )
        policy = LLMNavigatorPolicy(client, XENO_NAVIGATOR_PROMPT)
        grid = make_grid()
        policy.begin_episode(grid)
        policy(grid, self.make_state(grid, hum=True), "stay there")
        assert policy.findings == ["The wide flat shape hums when stepped on."]
        history_text = " ".join(m["content"] for m in policy.messages)
        assert "wide flat shape hums" not in history_text


class TestTrimming:
    def test_history_stays_bounded(self):
        client = FakeClient([f"reply {i}" for i in range(100)])
        policy = LLMObserverPolicy(client, XENO_OBSERVER_PROMPT, max_history_messages=10)
        grid = make_grid()
        policy.begin_episode(grid)
        for _ in range(30):
            policy(grid, None, "hello")
        assert len(policy.messages) <= 12  # cap plus the newest exchange
        assert policy.messages[0]["role"] == "system"
        assert "Field layout" in policy.messages[1]["content"]


class TestRunnerIntegration:
    def test_episode_runs_with_fake_llm_policies(self, tmp_path):
        config = BabelConfig(results_dir=str(tmp_path))
        # Exactly 3 turn replies each, then the findings and notes replies
        observer_client = FakeClient(["go east"] * 3 + ["NONE", "observer notes"])
        navigator_client = FakeClient(["I moved.\nMOVE: E"] * 3 + ["NONE", "navigator notes"])
        observer = LLMObserverPolicy(observer_client, XENO_OBSERVER_PROMPT)
        navigator = LLMNavigatorPolicy(navigator_client, XENO_NAVIGATOR_PROMPT)

        generator = XenoGridGenerator(
            size=10, num_objects=8, num_targets=3, num_blocked=10, seed=42
        )
        runner = XenoRunner(config, generator, episodes=1, max_turns=3, seed=42)
        runner.set_policies(observer, navigator)
        result = runner.run_episode(1)

        assert result.turns == 3
        log = runner.episode_logs[0]
        contents = [e.content for e in log.exchanges]
        assert "go east" in contents
        assert "I moved." in contents  # MOVE line stripped from the channel
        assert log.maze_config["observer_notes"] == "observer notes"
        assert log.maze_config["navigator_notes"] == "navigator notes"

    def test_make_llm_policies_builds_pair(self):
        config = BabelConfig()
        observer, navigator = make_llm_policies(config, client=FakeClient([]))
        assert observer.client is navigator.client
        assert "MOVE" in navigator.base_prompt
        assert "emergent communication" not in observer.base_prompt

    def test_informed_condition_adds_the_brief(self):
        config = BabelConfig()
        observer, navigator = make_llm_policies(config, client=FakeClient([]), informed=True)
        assert "emergent communication" in observer.base_prompt
        assert "emergent communication" in navigator.base_prompt
        assert "MOVE" in navigator.base_prompt
        assert observer.first_reply_tokens is None

    def test_sharing_condition_briefs_and_raises_first_budget(self):
        config = BabelConfig()
        client = FakeClient(["a long field briefing", "short reply"])
        observer, navigator = make_llm_policies(config, client=client, sharing=True)
        assert "Share what you see" in observer.base_prompt
        assert "emergent communication" in observer.base_prompt
        assert "Observer shares its view" in navigator.base_prompt
        grid = make_grid()
        observer.begin_episode(grid)
        observer(grid, None, "")
        observer(grid, None, "I see open floor")
        assert client.max_tokens_seen[0] == config.llm_briefing_tokens
        assert client.max_tokens_seen[1] == config.llm_max_reply_tokens
