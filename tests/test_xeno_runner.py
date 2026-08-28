"""Tests for the xenolab episode runner."""

from babel.config import BabelConfig
from babel.environment.xenogrid import XenoGridGenerator
from babel.simulation.xeno_runner import XenoRunner


def make_runner(tmp_path, episodes=1, seed=42):
    config = BabelConfig(results_dir=str(tmp_path))
    generator = XenoGridGenerator(
        size=10, num_objects=8, num_targets=3, num_blocked=10, seed=seed
    )
    return XenoRunner(config, generator, episodes=episodes, max_turns=80, seed=seed)


class TestXenoRunner:
    def test_scripted_episode_succeeds(self, tmp_path):
        runner = make_runner(tmp_path)
        result = runner.run_episode(1)
        assert result.success
        assert result.targets_reached == 3
        assert result.turns <= 80

    def test_exchanges_carry_ground_truth(self, tmp_path):
        runner = make_runner(tmp_path)
        runner.run_episode(1)
        log = runner.episode_logs[0]
        observer = [e for e in log.exchanges if e.sender == "Observer"]
        navigator = [e for e in log.exchanges if e.sender == "Navigator"]
        assert observer and navigator
        assert all("target_id" in e.metadata for e in observer)
        assert any(e.metadata.get("on_id") is not None for e in navigator)
        assert any(e.metadata.get("hum") for e in navigator)

    def test_messages_carry_no_ids_or_coordinates(self, tmp_path):
        # The scripted baseline may only refer to objects by shape
        runner = make_runner(tmp_path)
        runner.run_episode(1)
        for exchange in runner.episode_logs[0].exchanges:
            assert not any(ch.isdigit() for ch in exchange.content)

    def test_run_all_saves_logs_and_summary(self, tmp_path):
        runner = make_runner(tmp_path, episodes=2)
        results = runner.run_all()
        assert len(results) == 2
        assert (tmp_path / "xenolab_summary.json").exists()
        assert (tmp_path / "xenolab_episode_1.json").exists()
        assert (tmp_path / "xenolab_episode_2.json").exists()
