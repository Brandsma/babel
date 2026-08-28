"""Xenolab with LLM agents: does a stable protocol form?

Runs episodes with a local model behind both agents. The shapes stay
the same across episodes while positions change, and each agent keeps
private notes between episodes. Read three things to judge emergence:
the consistency trend (rising means names are stabilizing), the
message length trend (falling means references are compressing), and
the notes themselves, which are stored in every episode log.
"""

import argparse

from babel.agents.llm_policies import make_llm_policies
from babel.communication.analysis import language_summary
from babel.config import get_config
from babel.environment.xenogrid import XenoGridGenerator
from babel.simulation.xeno_runner import XenoRunner


def run_xenolab_llm(
    episodes: int = 6,
    max_turns: int = 40,
    seed: int | None = None,
    informed: bool = False,
    sharing: bool = False,
    debrief: bool = False,
    sight: bool = False,
    naming: bool = False,
    size: int | None = None,
    objects: int | None = None,
    targets: int | None = None,
    blocked: int | None = None,
) -> None:
    """Run the LLM xenolab experiment and print its metrics."""
    config = get_config()
    size = size if size is not None else config.xeno_grid_size
    generator = XenoGridGenerator(
        size=size,
        num_objects=objects if objects is not None else config.xeno_num_objects,
        num_targets=targets if targets is not None else config.xeno_num_targets,
        num_blocked=blocked if blocked is not None else config.xeno_num_blocked,
        shape_size=config.xeno_shape_size,
        min_shape_distance=config.xeno_min_shape_distance,
        seed=seed,
        sight=sight,
    )
    runner = XenoRunner(
        config, generator, episodes=episodes, max_turns=max_turns, seed=seed, debrief=debrief
    )
    observer, navigator = make_llm_policies(
        config, informed=informed, sharing=sharing, sight=sight, naming=naming
    )
    runner.set_policies(observer, navigator)

    condition = "sharing" if sharing else "informed" if informed else "neutral"
    if debrief:
        condition += "+debrief"
    if sight:
        condition += "+sight"
    if naming:
        condition += "+naming"
    print(f"Model: {config.llm_model}")
    print(f"Condition: {condition}")
    print(f"Episodes: {episodes} | Max turns: {max_turns} | Grid: {size}")
    results = []
    for i in range(episodes):
        result = runner.run_episode(i + 1)
        results.append(result)
        status = "ok  " if result.success else "fail"
        print(
            f"  {status} episode {result.episode}: {result.targets_reached}/"
            f"{result.targets_total} targets, {result.turns} turns, "
            f"{result.tokens_used} message tokens"
        )
    runner._save_summary(results)

    summary = language_summary(runner.episode_logs)
    print(f"\n{'=' * 50}")
    print(f"Xenolab LLM results ({episodes} episodes)")
    print(f"{'=' * 50}")
    successes = sum(1 for r in results if r.success)
    print(f"Success rate: {successes}/{episodes}")
    print(f"Vocabulary: {summary['vocabulary_size']} content tokens")
    print(f"Avg message length by episode: {summary['avg_message_length_by_episode']}")
    print(f"Name consistency by episode:   {summary['consistency_by_episode']}")
    print("Name candidates per object:")
    for report in summary["name_reports"]:
        marker = "distinct" if report["distinctive"] else "shared"
        print(
            f"  object {report['object_id']}: {report['top_token']!r} "
            f"(consistency {report['consistency']}, {marker})"
        )

    print("\nObserver notes after the last episode:")
    print(observer.notes or "  (none)")
    print("\nNavigator notes after the last episode:")
    print(navigator.notes or "  (none)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Xenolab with local LLM agents")
    parser.add_argument("--episodes", type=int, default=6)
    parser.add_argument("--max-turns", type=int, default=40)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument(
        "--informed", action="store_true",
        help="Tell the agents the purpose of the experiment",
    )
    parser.add_argument(
        "--sharing", action="store_true",
        help="Informed, plus the Observer describes its view generously",
    )
    parser.add_argument(
        "--debrief", action="store_true",
        help="Give both agents the ground-truth record at episode end",
    )
    parser.add_argument(
        "--sight", action="store_true",
        help="Navigator sees object shapes along open lines, no distance",
    )
    parser.add_argument(
        "--naming", action="store_true",
        help="Invite the agents to invent unique persistent names",
    )
    parser.add_argument("--size", type=int, default=None, help="Field size (N by N)")
    parser.add_argument("--objects", type=int, default=None, help="Objects in the field")
    parser.add_argument("--targets", type=int, default=None, help="Targets per episode")
    parser.add_argument("--blocked", type=int, default=None, help="Blocked cells in the field")
    args = parser.parse_args()
    run_xenolab_llm(
        episodes=args.episodes,
        max_turns=args.max_turns,
        seed=args.seed,
        informed=args.informed or args.sharing,
        sharing=args.sharing,
        debrief=args.debrief,
        sight=args.sight,
        naming=args.naming,
        size=args.size,
        objects=args.objects,
        targets=args.targets,
        blocked=args.blocked,
    )
