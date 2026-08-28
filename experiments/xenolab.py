"""Xenolab: coordination in a field of unknown objects.

The field holds procedurally generated shapes with no names. Across
episodes the shapes stay the same while their positions change, and
the Observer must get the Navigator to touch three targets in order.
The open question for LLM agents: do stable names for the shapes
appear? The scripted baseline copies bitmaps verbatim instead of
naming anything, and sets the token-cost floor to beat.
"""

from babel.communication.analysis import language_summary
from babel.config import get_config
from babel.environment.xenogrid import XenoGridGenerator
from babel.simulation.xeno_runner import XenoRunner


def run_xenolab(episodes: int | None = None, seed: int | None = None) -> None:
    """Run the scripted xenolab baseline and print its metrics."""
    config = get_config()
    episodes = episodes or config.xeno_episodes
    generator = XenoGridGenerator(
        size=config.xeno_grid_size,
        num_objects=config.xeno_num_objects,
        num_targets=config.xeno_num_targets,
        num_blocked=config.xeno_num_blocked,
        shape_size=config.xeno_shape_size,
        min_shape_distance=config.xeno_min_shape_distance,
        seed=seed,
    )
    runner = XenoRunner(
        config, generator, episodes=episodes, max_turns=config.xeno_max_turns, seed=seed
    )
    results = runner.run_all()

    successes = sum(1 for r in results if r.success)
    print(f"\n{'=' * 50}")
    print(f"Xenolab: baseline results ({episodes} episodes)")
    print(f"{'=' * 50}")
    print(f"Success rate: {successes}/{episodes} ({successes / episodes * 100:.1f}%)")
    print(f"Avg turns: {sum(r.turns for r in results) / len(results):.1f}")
    print(f"Avg tokens: {sum(r.tokens_used for r in results) / len(results):.1f}")

    summary = language_summary(runner.episode_logs)
    print(f"\nVocabulary: {summary['vocabulary_size']} content tokens")
    print(f"Avg message length by episode: {summary['avg_message_length_by_episode']}")
    print("Name candidates per object:")
    for report in summary["name_reports"]:
        marker = "distinct" if report["distinctive"] else "shared"
        print(
            f"  object {report['object_id']}: {report['top_token']!r} "
            f"(consistency {report['consistency']}, {marker})"
        )


if __name__ == "__main__":
    run_xenolab()
