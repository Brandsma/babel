"""Tests for the xenogrid environment."""

from babel.environment.cell import Position, NORTH, SOUTH, EAST, WEST
from babel.environment.xenogrid import (
    ShapeGenerator,
    XenoGridGenerator,
    route_directions,
)

DIR_MAP = {"N": NORTH, "S": SOUTH, "E": EAST, "W": WEST}


def make_generator(seed=42):
    return XenoGridGenerator(
        size=10, num_objects=8, num_targets=3, num_blocked=10, seed=seed
    )


class TestShapeGenerator:
    def test_shapes_are_connected(self):
        gen = ShapeGenerator(size=5, min_distance=8, seed=42)
        for shape in gen.generate_set(10):
            assert shape.is_connected()

    def test_shapes_are_pairwise_distinct(self):
        gen = ShapeGenerator(size=5, min_distance=8, seed=42)
        shapes = gen.generate_set(10)
        for i, a in enumerate(shapes):
            for b in shapes[i + 1 :]:
                assert a.distance(b) >= 8

    def test_render_dimensions_and_fill(self):
        gen = ShapeGenerator(size=5, seed=42)
        shape = gen.generate_one(8)
        rendered = shape.render()
        assert len(rendered.splitlines()) == 5
        assert rendered.count("█") == 8

    def test_same_seed_same_shapes(self):
        a = ShapeGenerator(size=5, min_distance=8, seed=7).generate_set(5)
        b = ShapeGenerator(size=5, min_distance=8, seed=7).generate_set(5)
        assert a == b


class TestXenoGridGenerator:
    def test_layout_counts(self):
        grid = make_generator().generate()
        assert len(grid.xenoliths) == 8
        assert len(grid.blocked) == 10
        assert len(grid.targets) == 3

    def test_targets_are_distinct_object_ids(self):
        grid = make_generator().generate()
        ids = {xen.id for xen in grid.xenoliths.values()}
        assert len(set(grid.targets)) == 3
        for target in grid.targets:
            assert target in ids

    def test_start_is_walkable_floor(self):
        grid = make_generator().generate()
        assert grid.is_walkable(grid.start)
        assert grid.xenolith_at(grid.start) is None

    def test_shapes_persist_across_episodes(self):
        gen = make_generator()
        first, second = gen.generate(), gen.generate()
        shapes_first = {xen.id: xen.shape for xen in first.xenoliths.values()}
        shapes_second = {xen.id: xen.shape for xen in second.xenoliths.values()}
        assert shapes_first == shapes_second

    def test_all_objects_reachable_from_start(self):
        grid = make_generator().generate()
        for pos in grid.xenoliths:
            assert route_directions(grid, grid.start, pos), f"{pos} unreachable"

    def test_route_reaches_its_goal(self):
        grid = make_generator().generate()
        goal = next(iter(grid.xenoliths))
        pos = grid.start
        for step in route_directions(grid, grid.start, goal):
            pos = pos + DIR_MAP[step]
            assert grid.is_walkable(pos)
        assert pos == goal


class TestViews:
    def test_navigator_view_has_no_digits(self):
        # No coordinates for the Navigator: localization must go through
        # shape description, not position exchange
        grid = make_generator().generate()
        for y in range(grid.height):
            for x in range(grid.width):
                pos = Position(x, y)
                if grid.is_walkable(pos):
                    view = grid.navigator_view(pos)
                    assert not any(ch.isdigit() for ch in view)

    def test_navigator_view_shows_shape_underfoot(self):
        grid = make_generator().generate()
        pos = next(iter(grid.xenoliths))
        view = grid.navigator_view(pos)
        assert "You stand on an object:" in view
        assert "█" in view

    def test_hum_only_when_flagged(self):
        grid = make_generator().generate()
        pos = next(iter(grid.xenoliths))
        assert "hums" in grid.navigator_view(pos, hum=True)
        assert "hums" not in grid.navigator_view(pos, hum=False)

    def test_observer_view_lists_all_objects_and_targets(self):
        grid = make_generator().generate()
        view = grid.observer_view()
        assert view.count("At (") == len(grid.xenoliths)
        assert "Targets" in view

    def test_observer_view_never_names_objects_by_id(self):
        grid = make_generator().generate()
        view = grid.observer_view().lower()
        for xen in grid.xenoliths.values():
            assert f"object {xen.id}" not in view
