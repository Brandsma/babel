"""Phase 2: pressure.

Introduce message length limits and exchange count limits.
Observe how the agents compress their English.
"""

from babel.config import get_config
from babel.environment.maze import MazeGenerator
from babel.simulation.runner import SimulationRunner


def run_phase2(num_mazes: int = 10, maze_size: int = 8) -> None:
    """Run Phase 2 pressure experiments with communication limits."""
    config = get_config()
    maze_gen = MazeGenerator(size=maze_size)
    runner = SimulationRunner(
        config=config,
        maze_generator=maze_gen,
        num_mazes=num_mazes,
        max_turns=config.max_exchanges,  # Tighter turn limit
        phase="pressure",
    )
    results = runner.run_all()

    successes = sum(1 for r in results if r.success)
    print(f"\n{'='*50}")
    print(f"Phase 2: pressure results ({num_mazes} mazes)")
    print(f"  Max exchanges: {config.max_exchanges}")
    print(f"  Max message length: {config.max_message_length} chars")
    print(f"{'='*50}")
    print(f"Success rate: {successes}/{num_mazes} ({successes/num_mazes*100:.1f}%)")
    if successes:
        successful = [r for r in results if r.success]
        print(f"Avg steps (successful): {sum(r.steps for r in successful)/len(successful):.1f}")
    print(f"Avg tokens: {sum(r.tokens_used for r in results)/len(results):.1f}")
    print(f"Avg exchanges: {sum(r.exchanges for r in results)/len(results):.1f}")


if __name__ == "__main__":
    run_phase2()