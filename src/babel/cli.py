"""Babel CLI entry point."""

import argparse
import sys

from babel.config import get_config
from babel.simulation.runner import SimulationRunner
from babel.environment.maze import MazeGenerator
from rich.console import Console


def main() -> None:
    parser = argparse.ArgumentParser(description="Babel: emergent language experiment")
    parser.add_argument("--phase", choices=["baseline", "pressure", "emergence"], default="baseline")
    parser.add_argument("--mazes", type=int, default=5, help="Number of mazes to run")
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