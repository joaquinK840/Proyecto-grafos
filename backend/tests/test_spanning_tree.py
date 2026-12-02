import unittest

from backend.core.arista.GE.connection_type import ConnectionType
from backend.core.arista.GE.edgeGE import EdgeGE
from backend.core.arista.GE.travel_mode import TravelMode
from backend.core.grafo.GE.graphGE import GraphGE
from backend.core.grafo.grafoCommon.graph_errors import GraphValidationError, VertexNotFoundError
from backend.core.vertice.GE.position_type import PositionType
from backend.core.vertice.GE.vertexGE import VertexGE
from backend.repository.scenario_repository import ScenarioRepository
from backend.schemas.scenario_schema import ScenarioPayload
from backend.service.elevated_graph.elevated_graph import ElevatedGraphService
from backend.service.scenario.scenario import ScenarioService
from backend.tests.scenario_fixtures import scenario_copy


def _ids(items) -> list:
    """Return the identifiers of a list of vertices or edges."""
    return [item.get_id() for item in items]


class MinimumSpanningTreeTests(unittest.TestCase):
    """Tests for GraphGE.minimum_spanning_tree (Prim rooted at the base).

    Graph used (foot times):

        B --3-- A --1-- C          X (isolated, other component)
        |       |
        4       2
        |       |
        D --5-- E
    """

    def setUp(self):
        """Build the reference graph."""
        self.graph = GraphGE()
        self.vertices = {
            "B": VertexGE("B", 1, 1, PositionType.BASE),
            "A": VertexGE("A", 4, 1, PositionType.TOWER_CANDIDATE, surveillance_radius=5),
            "C": VertexGE("C", 5, 1, PositionType.TRANSIT),
            "D": VertexGE("D", 1, 5, PositionType.TRANSIT),
            "E": VertexGE("E", 4, 5, PositionType.HELIPORT),
            "X": VertexGE("X", 9, 9, PositionType.TOWER_CANDIDATE, surveillance_radius=5),
        }
        for vertex in self.vertices.values():
            self.graph.add_vertex(vertex)
        self._path("e_BA", "B", "A", foot=3)
        self._path("e_AC", "A", "C", foot=1)
        self._path("e_BD", "B", "D", foot=4)
        self._path("e_AE", "A", "E", foot=2)
        self._path("e_DE", "D", "E", foot=5)

    def _path(self, edge_id, v1, v2, foot=None, moto=None):
        """Add a path edge between two vertices of the reference graph."""
        edge = EdgeGE(edge_id, self.vertices[v1], self.vertices[v2], ConnectionType.PATH,
                      foot_time=foot, moto_time=moto)
        self.graph.add_edge(edge)
        return edge

    def test_tree_edges_and_total_weight(self):
        tree = self.graph.minimum_spanning_tree()

        self.assertEqual(tree.get_root().get_id(), "B")
        self.assertEqual(sorted(_ids(tree.get_edges())), ["e_AC", "e_AE", "e_BA", "e_BD"])
        self.assertEqual(tree.get_total_weight(), 10)
        self.assertEqual(len(self.graph.get_edges()), 5)  # the graph keeps every edge

    def test_vertex_outside_base_component_is_excluded(self):
        tree = self.graph.minimum_spanning_tree()

        self.assertFalse(tree.contains("X"))
        self.assertEqual(len(tree.get_vertices()), 5)
        with self.assertRaises(VertexNotFoundError):
            tree.get_distance("X")

    def test_distance_and_path_follow_the_tree(self):
        tree = self.graph.minimum_spanning_tree()

        self.assertEqual(tree.get_distance("B"), 0)
        self.assertEqual(tree.get_distance("E"), 5)  # B-A (3) + A-E (2), not B-D-E
        self.assertEqual(_ids(tree.get_path("E")), ["B", "A", "E"])
        self.assertEqual(_ids(tree.get_path("B")), ["B"])
        self.assertIsNone(tree.get_parent("B"))
        self.assertEqual(tree.get_parent("C").edge.get_id(), "e_AC")

    def test_weight_none_skips_edge_and_other_weight_uses_it(self):
        self._path("e_BX", "B", "X", moto=1)  # motorcycle only

        by_foot = self.graph.minimum_spanning_tree()
        self.assertFalse(by_foot.contains("X"))

        by_moto = self.graph.minimum_spanning_tree(EdgeGE.get_moto_time)
        self.assertEqual(_ids(by_moto.get_vertices()), ["B", "X"])

    def test_destroyed_bridge_is_excluded_until_rebuilt(self):
        bridge = EdgeGE("e_bridge", self.vertices["C"], self.vertices["X"], ConnectionType.BRIDGE,
                        foot_time=1, moto_time=1, max_resistance=1)
        self.graph.add_edge(bridge)
        self.assertTrue(self.graph.minimum_spanning_tree().contains("X"))

        bridge.wear_down()
        self.assertFalse(self.graph.minimum_spanning_tree().contains("X"))

        bridge.rebuild()
        self.assertTrue(self.graph.minimum_spanning_tree().contains("X"))

    def test_tie_break_prefers_lower_edge_id(self):
        self._path("z_BC", "B", "C", foot=1)  # B-C same weight as A-C
        self._path("a_BC", "B", "C", foot=1)  # parallel edge with lower id

        tree = self.graph.minimum_spanning_tree()

        # Parallel B-C edges with equal weight: only the lower id joins.
        self.assertIn("a_BC", _ids(tree.get_edges()))
        self.assertNotIn("z_BC", _ids(tree.get_edges()))
        # The cheaper B-C link makes B-A (3) unnecessary: B-C(1) + A-C(1) reach A.
        self.assertNotIn("e_BA", _ids(tree.get_edges()))
        self.assertEqual(tree.get_total_weight(), 8)

    def test_requires_base(self):
        graph = GraphGE()
        graph.add_vertex(VertexGE("T", 1, 1, PositionType.TOWER_CANDIDATE, surveillance_radius=5))
        with self.assertRaises(GraphValidationError):
            graph.minimum_spanning_tree()


class ElevatedGraphServiceTests(unittest.TestCase):
    """Tests for the GE facade over the loaded scenario."""

    def setUp(self):
        """Load the shared scenario into a fresh repository."""
        repository = ScenarioRepository()
        ScenarioService(repository).load(ScenarioPayload.model_validate(scenario_copy()))
        self.service = ElevatedGraphService(repository)

    def test_foot_tree(self):
        tree = self.service.spanning_tree(TravelMode.FOOT)
        self.assertEqual(tree.get_total_weight(), 9)
        self.assertEqual(tree.get_distance("H1"), 9)

    def test_moto_tree(self):
        tree = self.service.spanning_tree(TravelMode.MOTO)
        self.assertEqual(tree.get_total_weight(), 3)


if __name__ == "__main__":
    unittest.main()
