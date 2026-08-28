"""Tests for line-of-sight vision and the naming/sight prompt add-ons."""

from babel.agents.llm_policies import make_llm_policies
from babel.config import BabelConfig
from babel.environment.cell import Position
from babel.environment.xenogrid import Shape, Xenolith, XenoGrid, XenoGridGenerator


def full_shape():
    return Shape(tuple(tuple(True for _ in range(5)) for _ in range(5)))


def sparse_shape():
    rows = [[False] * 5 for _ in range(5)]
    rows[2][2] = True
    return Shape(tuple(tuple(r) for r in rows))


def make_grid(sight=True):
    # Layout on 7x7: objects at (4,3) and (5,3) on row 3, one at (3,4);
    # a blocked cell at (3,1)
    return XenoGrid(
        width=7,
        height=7,
        blocked={Position(3, 1)},
        xenoliths={
            Position(4, 3): Xenolith(0, full_shape()),
            Position(5, 3): Xenolith(1, sparse_shape()),
            Position(3, 4): Xenolith(2, sparse_shape()),
        },
        targets=[0],
        start=Position(0, 0),
        sight=sight,
    )


class TestLineOfSight:
    def test_object_on_clear_line_is_visible(self):
        grid = make_grid()
        sights = grid.line_of_sight(Position(1, 3))
        assert sights["E"] == full_shape()  # (4,3), three cells east

    def test_nearer_object_hides_farther_one(self):
        grid = make_grid()
        sights = grid.line_of_sight(Position(1, 3))
        assert sights["E"] != sparse_shape()  # (5,3) hidden behind (4,3)

    def test_blocked_cell_cuts_the_line(self):
        grid = make_grid()
        # Looking north from (3,3): blocked at (3,1) is beyond (3,2), but
        # there is no object on that line at all; looking south finds (3,4)
        # at distance 1, which is adjacent, so the distance list is empty
        sights = grid.line_of_sight(Position(3, 3))
        assert sights["N"] is None
        # From (3,0), looking south: (3,1) is blocked, cutting sight of (3,4)
        sights = grid.line_of_sight(Position(3, 0))
        assert sights["S"] is None

    def test_adjacent_object_blocks_but_is_not_distant(self):
        grid = make_grid()
        sights = grid.line_of_sight(Position(3, 3))
        # (4,3) is adjacent east: not a distant sighting, and it hides (5,3)
        assert sights["E"] is None

    def test_view_gains_distance_section_only_with_sight(self):
        grid_on = make_grid(sight=True)
        grid_off = make_grid(sight=False)
        assert "In the distance" in grid_on.navigator_view(Position(1, 3))
        assert "In the distance" not in grid_off.navigator_view(Position(1, 3))

    def test_sight_view_still_has_no_digits(self):
        grid = make_grid()
        view = grid.navigator_view(Position(1, 3))
        assert not any(ch.isdigit() for ch in view)

    def test_generator_passes_sight_flag(self):
        gen = XenoGridGenerator(
            size=8, num_objects=6, num_targets=2, num_blocked=4, seed=42, sight=True
        )
        assert gen.generate().sight


class TestPromptAddOns:
    class FakeClient:
        def chat(self, messages, max_tokens=250):
            return "ok"

    def test_sight_and_naming_reach_both_prompts(self):
        config = BabelConfig()
        observer, navigator = make_llm_policies(
            config, client=self.FakeClient(), sharing=True, sight=True, naming=True
        )
        assert "Distant sight" in navigator.base_prompt
        assert "distant sight" in observer.base_prompt.lower()
        assert "Names" in observer.base_prompt
        assert "unique name" in navigator.base_prompt

    def test_add_ons_absent_by_default(self):
        config = BabelConfig()
        observer, navigator = make_llm_policies(
            config, client=self.FakeClient(), sharing=True
        )
        assert "Distant sight" not in navigator.base_prompt
        assert "## Names" not in observer.base_prompt
