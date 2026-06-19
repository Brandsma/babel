"""Tests for maze generation and navigation."""

import pytest
from babel.environment.maze import MazeGenerator, Maze, compute_path_length
from babel.environment.cell import Position, CellType
from babel.environment.landmarks import LANDMARKS


class TestMazeGeneration:
    def test_maze_is_correct_size(self):
        for size in [4, 6, 8, 10]:
            gen = MazeGenerator(size=size, seed=42)
            maze = gen.generate()
            assert maze.width == size
            assert maze.height == size
            assert len(maze.grid) == size
            assert len(maze.grid[0]) == size

    def test_maze_has_start(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate()
        cell = maze.get_cell(maze.start)
        assert cell.cell_type == CellType.START

    def test_maze_has_exit(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate()
        cell = maze.get_cell(maze.exit)
        assert cell.cell_type == CellType.EXIT

    def test_start_differs_from_exit(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate()
        assert maze.start != maze.exit

    def test_maze_start_and_exit_are_walkable(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate()
        assert maze.is_walkable(maze.start)
        assert maze.is_walkable(maze.exit)

    def test_start_and_exit_are_positions(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate()
        assert isinstance(maze.start, Position)
        assert isinstance(maze.exit, Position)

    def test_maze_is_solvable(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate()
        path_len = compute_path_length(maze, maze.start, maze.exit)
        assert path_len > 0, "Maze should have a solvable path"

    def test_maze_reproduces_with_seed(self):
        gen1 = MazeGenerator(size=8, seed=42)
        gen2 = MazeGenerator(size=8, seed=42)
        maze1 = gen1.generate()
        maze2 = gen2.generate()
        assert maze1.start == maze2.start
        assert maze1.exit == maze2.exit


class TestLandmarks:
    def test_maze_has_landmarks(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate(3)
        assert len(maze.landmarks) >= 1

    def test_landmarks_have_names(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate(3)
        for pos, lm in maze.landmarks.items():
            assert lm.name in [l.name for l in LANDMARKS]

    def test_landmarks_are_not_on_start_or_exit(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate(3)
        for pos in maze.landmarks:
            assert pos != maze.start
            assert pos != maze.exit

    def test_landmarks_are_walkable(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate(3)
        for pos in maze.landmarks:
            assert maze.is_walkable(pos), "Landmarks should be walkable (for maze connectivity)"


class TestNavigatorLocalView:
    def test_local_view_mentions_current_position(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate()
        view = maze.navigator_local_view(maze.start)
        assert f"({maze.start.x}" in view

    def test_local_view_mentions_directions(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate()
        view = maze.navigator_local_view(maze.start)
        # Should have at least some adjacent info
        assert "N:" in view or "S:" in view or "E:" in view or "W:" in view

    def test_observer_view_contains_all_info(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate()
        view = maze.observer_view()
        assert "Maze Layout" in view
        assert "Landmarks:" in view
        assert "Start:" in view
        assert "Exit:" in view


class TestIsExit:
    def test_exit_returns_true_for_exit_position(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate()
        assert maze.is_exit(maze.exit)

    def test_exit_returns_false_for_start(self):
        gen = MazeGenerator(size=8, seed=42)
        maze = gen.generate()
        assert not maze.is_exit(maze.start)