import unittest

from backend.core.arista.GE.connection_type import ConnectionType
from backend.core.arista.GE.edgeGE import EdgeGE
from backend.core.arista.GM.edgeGM import EdgeGM
from backend.core.torre.planificacion.funciones.tower_score import tower_score
from backend.core.torre.planificacion.funciones.watched_corridors import watched_corridors
from backend.core.grafo.GE.graphGE import GraphGE
from backend.core.vertice.GE.position_type import PositionType
from backend.core.vertice.GE.vertexGE import VertexGE
from backend.core.vertice.GM.vertexGM import VertexGM
from backend.repository.scenario_repository import ScenarioRepository
from backend.schemas.scenario_schema import ScenarioPayload
from backend.service.elevated_graph.elevated_graph import ElevatedGraphService
from backend.service.scenario.scenario import ScenarioService
from backend.tests.scenario_fixtures import scenario_copy


def corridor(corridor_id: str, midpoint: tuple, length: float = 10) -> EdgeGM:
    """Create a GM corridor whose midpoint is ``midpoint``.

    Receives:
        corridor_id: identifier of the corridor.
        midpoint: (x, y) where its midpoint must be.
        length: l(e); independent from the drawing, as in the JSON.
    Returns:
        EdgeGM: horizontal corridor of drawing width 2 around the midpoint.
    """
    x, y = midpoint
    start = VertexGM(f"{corridor_id}-a", x - 1, y)
    end = VertexGM(f"{corridor_id}-b", x + 1, y)
    return EdgeGM(corridor_id, start, end, length=length, speed=1)


def ids(items) -> list:
    """Return the identifiers of vertices or edges."""
    return [item.get_id() for item in items]


class VertexGETowerDataTests(unittest.TestCase):
    """Rules for the surveillance radius and height of GE vertices."""

    def test_candidate_requires_radius(self):
        with self.assertRaises(ValueError):
            VertexGE("T", 1, 1, PositionType.TOWER_CANDIDATE)

    def test_only_candidates_have_tower_data(self):
        with self.assertRaises(ValueError):
            VertexGE("X", 1, 1, PositionType.TRANSIT, surveillance_radius=3)
        with self.assertRaises(ValueError):
            VertexGE("X", 1, 1, PositionType.BASE, height=2)

    def test_height_defaults_to_zero_and_cannot_be_negative(self):
        tower = VertexGE("T", 1, 1, PositionType.TOWER_CANDIDATE, surveillance_radius=3)
        self.assertEqual(tower.get_height(), 0)
        with self.assertRaises(ValueError):
            VertexGE("T", 1, 1, PositionType.TOWER_CANDIDATE, surveillance_radius=3, height=-1)
        with self.assertRaises(ValueError):
            VertexGE("T", 1, 1, PositionType.TOWER_CANDIDATE, surveillance_radius=0)


class CoverageAndScoreTests(unittest.TestCase):
    """Building blocks: watched corridors and the score S(p)."""

    def test_midpoint_exactly_at_radius_is_watched(self):
        # Distance between (1, 5) and (4, 1) is exactly 5 (3-4-5 triangle).
        near = corridor("c", (4, 1))
        exact = VertexGE("P", 1, 5, PositionType.TOWER_CANDIDATE, surveillance_radius=5)
        short = VertexGE("Q", 1, 5, PositionType.TOWER_CANDIDATE, surveillance_radius=4.99)
        self.assertEqual(ids(watched_corridors(exact, [near])), ["c"])
        self.assertEqual(watched_corridors(short, [near]), [])

    def test_score_formula_with_user_example(self):
        self.assertAlmostEqual(tower_score(30, 5, 10), 20)
        self.assertAlmostEqual(tower_score(50, 20, 10), 50 / 3)
        self.assertAlmostEqual(tower_score(20, 2, 10), 50 / 3)


class SelectTowersTests(unittest.TestCase):
    """Greedy, iterative selection over the MST (point 4)."""

    def build_graph(self, candidates: dict) -> GraphGE:
        """Create GE with a base and candidates joined to it.

        Receives:
            candidates: {id: (x, y, radius, foot time from the base)}. A
                foot time of None leaves the candidate disconnected
                (outside the base's component).
        Returns:
            GraphGE: graph ready to plan towers.
        """
        graph = GraphGE()
        base = VertexGE("base", 1, 1, PositionType.BASE)
        graph.add_vertex(base)
        for vertex_id, (x, y, radius, foot) in candidates.items():
            vertex = VertexGE(vertex_id, x, y, PositionType.TOWER_CANDIDATE,
                              surveillance_radius=radius)
            graph.add_vertex(vertex)
            if foot is not None:
                graph.add_edge(EdgeGE(f"base-{vertex_id}", base, vertex, ConnectionType.PATH,
                                      foot_time=foot))
        return graph

    def setUp(self):
        """Corridors 1..5 in a row; A watches {1,2,3}, B {2,3,4}, C {4,5}."""
        self.corridors = [corridor(f"c{i}", (10 * i, 10)) for i in range(1, 6)]
        self.graph = self.build_graph({
            "A": (20, 11, 10.5, 4),
            "B": (30, 11, 10.5, 5),
            "C": (45, 11, 6, 5),
        })

    def test_scores_are_recalculated_after_each_choice(self):
        plan = self.graph.plan_towers(self.corridors, tower_limit=3, reference_time=10)
        towers = plan.get_towers()

        # Initially B (C=30) beats C (C=20); after A covers 1-3, B only adds
        # corridor 4 while C adds 4 and 5, so C is chosen second.
        self.assertEqual([tower.vertex.get_id() for tower in towers], ["A", "C"])
        self.assertEqual(ids(towers[1].new_corridors), ["c4", "c5"])
        self.assertAlmostEqual(towers[0].score, 30 / 1.4)
        self.assertEqual(towers[0].tree_distance, 4)

    def test_stops_when_no_candidate_adds_coverage(self):
        plan = self.graph.plan_towers(self.corridors, tower_limit=3, reference_time=10)

        self.assertEqual(len(plan.get_towers()), 2)  # K=3 but B adds nothing new
        self.assertEqual(plan.get_covered_length(), 50)  # each corridor counted once
        self.assertEqual(plan.get_coverage_ratio(), 1)
        self.assertEqual(plan.get_uncovered_corridors(), [])

    def test_stops_at_tower_limit(self):
        plan = self.graph.plan_towers(self.corridors, tower_limit=1, reference_time=10)

        self.assertEqual([tower.vertex.get_id() for tower in plan.get_towers()], ["A"])
        self.assertEqual(ids(plan.get_uncovered_corridors()), ["c4", "c5"])

    def test_equal_score_prefers_lower_tree_distance(self):
        # S(P) = 50 / (1 + 20/10) and S(Q) = 20 / (1 + 2/10): both 16.67.
        corridors = [corridor("p", (10, 50), length=50), corridor("q", (60, 50), length=20)]
        graph = self.build_graph({"P": (10, 51, 2, 20), "Q": (60, 51, 2, 2)})

        plan = graph.plan_towers(corridors, tower_limit=1, reference_time=10)

        self.assertEqual(plan.get_towers()[0].vertex.get_id(), "Q")

    def test_equal_score_and_distance_prefers_lower_id(self):
        corridors = [corridor("y", (10, 50)), corridor("z", (60, 50))]
        graph = self.build_graph({"Z": (60, 51, 2, 3), "Y": (10, 51, 2, 3)})

        plan = graph.plan_towers(corridors, tower_limit=1, reference_time=10)

        self.assertEqual(plan.get_towers()[0].vertex.get_id(), "Y")

    def test_candidate_outside_tree_is_never_chosen(self):
        corridors = [corridor("far", (80, 80), length=100), corridor("near", (20, 10))]
        graph = self.build_graph({"X": (80, 81, 5, None), "A": (20, 11, 5, 4)})

        plan = graph.plan_towers(corridors, tower_limit=2, reference_time=10)

        self.assertEqual([tower.vertex.get_id() for tower in plan.get_towers()], ["A"])
        self.assertFalse(plan.is_covered("far"))

    def test_invalid_parameters(self):
        with self.assertRaises(ValueError):
            self.graph.plan_towers(self.corridors, tower_limit=0, reference_time=10)
        with self.assertRaises(ValueError):
            self.graph.plan_towers(self.corridors, tower_limit=1, reference_time=0)


class ElevatedGraphServiceTowerTests(unittest.TestCase):
    """Tower planning over the loaded scenario."""

    def test_plan_uses_scenario_parameters(self):
        repository = ScenarioRepository()
        ScenarioService(repository).load(ScenarioPayload.model_validate(scenario_copy()))

        plan = ElevatedGraphService(repository).plan_towers()

        self.assertEqual([tower.vertex.get_id() for tower in plan.get_towers()], ["T1"])
        self.assertEqual(plan.get_tower_limit(), 2)
        self.assertEqual(plan.get_total_length(), 28)
        self.assertEqual(plan.get_coverage_ratio(), 1)


if __name__ == "__main__":
    unittest.main()
