"""Phase 3: emergence.

Remove the English constraint and allow agents to develop arbitrary tokens.
Log and analyze what emerges. Scaffold only; requires LLM-powered agents.
"""

from babel.config import get_config
from babel.environment.maze import MazeGenerator


def run_phase3(num_mazes: int = 5) -> None:
    """Phase 3 emergence: scaffold for LLM-driven emergent communication."""
    config = get_config()
    maze_gen = MazeGenerator(size=config.default_maze_size)

    print(f"\n{'='*50}")
    print("Phase 3: emergence (scaffold)")
    print("  Agents will communicate without language constraints.")
    print("  Requires CrewAI + LLM integration to run fully.")
    print(f"{'='*50}")

    for i in range(num_mazes):
        maze = maze_gen.generate()
        print(f"\nMaze {i+1}: {maze.width}×{maze.height}, {len(maze.landmarks)} landmarks")
        print(f"  Start: ({maze.start.x}, {maze.start.y})")
        print(f"  Exit: ({maze.exit.x}, {maze.exit.y})")
        print(f"  Landmarks:")
        for pos, lm in maze.landmarks.items():
            print(f"    {lm.symbol} {lm.name} at ({pos.x}, {pos.y})")

    print("\n\nTo run the full emergence experiment, integrate the CrewAI Observer and Navigator LLM agents.")


if __name__ == "__main__":
    run_phase3()