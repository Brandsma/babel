"""Babel CLI entry point."""

import argparse
import sys

from babel.config import get_config
from babel.simulation.runner import SimulationRunner
from babel.environment.maze import MazeGenerator
from rich.console import Console


def main() -> None:
    parser = argparse.ArgumentParser(description="Babel: emergent language experiment")
    parser.add_argument("--phase", choices=["baseline", "pressure", "emergence", "xeno"], default="baseline")
    parser.add_argument("--mazes", type=int, default=5, help="Number of mazes to run")
    parser.add_argument("--episodes", type=int, default=None, help="Episodes for the xeno phase")
    parser.add_argument("--llm", action="store_true", help="Use local LLM policies in the xeno phase")
    parser.add_argument("--informed", action="store_true", help="Tell the LLM agents the purpose of the experiment")
    parser.add_argument("--size", type=int, default=8, help="Maze grid size (N×N)")
    parser.add_argument("--max-turns", type=int, default=50, help="Max communication turns")
    parser.add_argument("--results", action="store_true", help="Show past results")
    args = parser.parse_args()

    console = Console()

    if args.results:
        console.print("[yellow]Results viewing not yet implemented in Phase 1[/yellow]")
        sys.exit(0)

    config = get_config()
    console.print(f"[bold green]Babel[/bold green] phase: [cyan]{args.phase}[/cyan]")

    if args.phase == "xeno":
        from babel.communication.analysis import language_summary
        from babel.environment.xenogrid import XenoGridGenerator
        from babel.simulation.xeno_runner import XenoRunner

        episodes = args.episodes or config.xeno_episodes
        console.print(
            f"Episodes: {episodes} | Field: {args.size}×{args.size} | Max turns: {args.max_turns}"
        )
        generator = XenoGridGenerator(
            size=args.size,
            num_objects=config.xeno_num_objects,
            num_targets=config.xeno_num_targets,
            num_blocked=config.xeno_num_blocked,
            shape_size=config.xeno_shape_size,
            min_shape_distance=config.xeno_min_shape_distance,
        )
        runner = XenoRunner(config, generator, episodes=episodes, max_turns=args.max_turns)
        if args.llm:
            from babel.agents.llm_policies import make_llm_policies

            observer, navigator = make_llm_policies(config, informed=args.informed)
            runner.set_policies(observer, navigator)
        xeno_results = runner.run_all()

        console.print("\n[bold]Results[/bold]")
        for r in xeno_results:
            status = "[green]ok[/green]" if r.success else "[red]fail[/red]"
            console.print(
                f"  {status} Episode {r.episode}: {r.targets_reached}/{r.targets_total} targets, "
                f"{r.turns} turns, {r.tokens_used} tokens"
            )
        summary = language_summary(runner.episode_logs)
        console.print(f"\nVocabulary: {summary['vocabulary_size']} content tokens")
        console.print(f"Avg message length by episode: {summary['avg_message_length_by_episode']}")
        sys.exit(0)

    console.print(f"Mazes: {args.mazes} | Size: {args.size}×{args.size} | Max turns: {args.max_turns}")

    maze_gen = MazeGenerator(size=args.size)
    runner = SimulationRunner(
        config=config,
        maze_generator=maze_gen,
        num_mazes=args.mazes,
        max_turns=args.max_turns,
        phase=args.phase,
    )
    results = runner.run_all()

    console.print("\n[bold]Results[/bold]")
    for r in results:
        status = "[green]ok[/green]" if r.success else "[red]fail[/red]"
        console.print(f"  {status} Maze {r.maze_id}: {r.steps} steps, {r.tokens_used} tokens, {r.exchanges} exchanges")


if __name__ == "__main__":
    main()