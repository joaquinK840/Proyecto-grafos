import unittest

from backend.core.arista.connection_type import ConnectionType
from backend.core.arista.edgeGE import EdgeGE
from backend.core.arista.edgeGM import EdgeGM
from backend.core.grafo.graphGE import GraphGE
from backend.core.grafo.graphGM import GraphGM
from backend.core.vertice.maze_vertex_role import MazeVertexRole
from backend.core.vertice.position_type import PositionType
from backend.core.vertice.vertexGE import VertexGE
from backend.core.vertice.vertexGM import VertexGM
from backend.domain.scenario import Scenario
from backend.repository.scenario_repository import ScenarioRepository
from backend.service.tower_planning.tower_planning import TowerPlanningService


class MinimumSpanningTreeTests(unittest.TestCase):
    def test_builds_base_component_using_foot_times_without_mutating_graph(self):
        graph = GraphGE()
        vertices = {
            "B": VertexGE("B", 1, 1, PositionType.BASE),
            "A": VertexGE("A", 2, 1, PositionType.TRANSIT),
            "C": VertexGE("C", 3, 1, PositionType.TRANSIT),
            "M": VertexGE("M", 4, 1, PositionType.TRANSIT),
        }
        for vertex in vertices.values():
            graph.add_vertex(vertex)

        edges = [
            EdgeGE("E-BA", vertices["B"], vertices["A"], ConnectionType.PATH,
                   foot_time=10),
            EdgeGE("E-BC", vertices["B"], vertices["C"], ConnectionType.PATH,
                   foot_time=2),
            EdgeGE("E-AC", vertices["A"], vertices["C"], ConnectionType.PATH,
                   foot_time=3),
            EdgeGE("E-CM", vertices["C"], vertices["M"], ConnectionType.PATH,
                   moto_time=1),
        ]
        for edge in edges:
            graph.add_edge(edge)

        tree = graph.minimum_spanning_tree_from_base()

        self.assertEqual(set(tree.vertex_ids), {"A", "B", "C"})
        self.assertEqual(tree.edge_ids, ("E-BC", "E-AC"))
        self.assertEqual(tree.access_time_to("B"), 0)
        self.assertEqual(tree.access_time_to("C"), 2)
        self.assertEqual(tree.access_time_to("A"), 5)
        self.assertEqual(len(graph.get_edges()), 4)

    def test_equal_weight_edges_have_identifier_based_deterministic_tie_break(self):
        graph = GraphGE()
        base = VertexGE("B", 1, 1, PositionType.BASE)
        first = VertexGE("A", 2, 1, PositionType.TRANSIT)
        second = VertexGE("C", 3, 1, PositionType.TRANSIT)
        for vertex in (base, first, second):
            graph.add_vertex(vertex)
        edges = [
            EdgeGE("z-edge", base, first, ConnectionType.PATH, foot_time=1),
            EdgeGE("b-edge", first, second, ConnectionType.PATH, foot_time=1),
            EdgeGE("a-edge", base, second, ConnectionType.PATH, foot_time=1),
        ]
        for edge in edges:
            graph.add_edge(edge)

        tree = graph.minimum_spanning_tree_from_base()

        self.assertEqual(tree.edge_ids, ("a-edge", "b-edge"))

    def test_excludes_disabled_and_destroyed_foot_edges(self):
        graph = GraphGE()
        base = VertexGE("B", 1, 1, PositionType.BASE)
        destination = VertexGE("T", 2, 1, PositionType.TRANSIT)
        graph.add_vertex(base)
        graph.add_vertex(destination)
        disabled = EdgeGE(
            "disabled", base, destination, ConnectionType.PATH,
            foot_time=1, enabled=False,
        )
        graph.add_edge(disabled)

        tree = graph.minimum_spanning_tree_from_base()
        self.assertEqual(tree.vertex_ids, ("B",))
        self.assertEqual(tree.edge_ids, ())

        bridge = EdgeGE(
            "bridge", base, destination, ConnectionType.BRIDGE,
            foot_time=1, max_resistance=1,
        )
        graph.add_edge(bridge)
        bridge.wear_down()

        tree = graph.minimum_spanning_tree_from_base()
        self.assertEqual(tree.vertex_ids, ("B",))
        self.assertEqual(tree.edge_ids, ())

    def test_equal_scores_and_access_times_choose_lexicographically_first_tower(self):
        ge = GraphGE()
        base = VertexGE("B", 1, 1, PositionType.BASE)
        first = VertexGE("A", 2, 1, PositionType.TOWER_CANDIDATE, watch_radius=2)
        second = VertexGE("Z", 2, 1, PositionType.TOWER_CANDIDATE, watch_radius=2)
        for vertex in (base, first, second):
            ge.add_vertex(vertex)
        ge.add_edge(EdgeGE("EA", base, first, ConnectionType.PATH, foot_time=1))
        ge.add_edge(EdgeGE("EZ", base, second, ConnectionType.PATH, foot_time=1))
        ge.validate()

        gm = GraphGM()
        entry = VertexGM("IN", 1, 1, MazeVertexRole.ENTRY)
        exit_vertex = VertexGM("OUT", 3, 1, MazeVertexRole.EXIT)
        gm.add_vertex(entry)
        gm.add_vertex(exit_vertex)
        gm.add_edge(EdgeGM("C1", entry, exit_vertex, length=10, speed=1))
        gm.validate()

        repository = ScenarioRepository()
        repository.save(
            Scenario(
                "Tie",
                ge,
                gm,
                {"tower_limit": 1, "reference_time": 10},
                {},
            )
        )

        plan = TowerPlanningService(repository).get_plan()

        self.assertEqual([tower.vertex_id for tower in plan.selected_towers], ["A"])

    def test_equal_scores_choose_the_tower_with_less_tree_access_time(self):
        ge = GraphGE()
        base = VertexGE("B", 1, 1, PositionType.BASE)
        near_tower = VertexGE(
            "Z-near", 2, 1, PositionType.TOWER_CANDIDATE, watch_radius=0.1
        )
        far_tower = VertexGE(
            "A-far", 10, 1, PositionType.TOWER_CANDIDATE, watch_radius=0.1
        )
        for vertex in (base, near_tower, far_tower):
            ge.add_vertex(vertex)
        ge.add_edge(EdgeGE("E1", base, near_tower, ConnectionType.PATH, foot_time=1))
        ge.add_edge(EdgeGE("E2", near_tower, far_tower, ConnectionType.PATH, foot_time=2))
        ge.validate()

        gm = GraphGM()
        entry = VertexGM("IN", 1, 1, MazeVertexRole.ENTRY)
        middle = VertexGM("M", 3, 1)
        exit_vertex = VertexGM("OUT", 17, 1, MazeVertexRole.EXIT)
        for vertex in (entry, middle, exit_vertex):
            gm.add_vertex(vertex)
        gm.add_edge(EdgeGM("C1", entry, middle, length=10, speed=1))
        gm.add_edge(EdgeGM("C2", middle, exit_vertex, length=20, speed=1))
        gm.validate()

        repository = ScenarioRepository()
        repository.save(
            Scenario(
                "Access tie",
                ge,
                gm,
                {"tower_limit": 1, "reference_time": 1},
                {},
            )
        )

        plan = TowerPlanningService(repository).get_plan()

        self.assertEqual([tower.vertex_id for tower in plan.selected_towers], ["Z-near"])
        self.assertAlmostEqual(plan.selected_towers[0].score, 5)


class TowerSelectionTests(unittest.TestCase):
    def test_selects_towers_greedily_and_recalculates_uncovered_corridors(self):
        ge = GraphGE()
        base = VertexGE("B", 1, 1, PositionType.BASE)
        near_tower = VertexGE(
            "T1", 2, 1, PositionType.TOWER_CANDIDATE, watch_radius=2
        )
        far_tower = VertexGE(
            "T2", 10, 1, PositionType.TOWER_CANDIDATE, watch_radius=2
        )
        for vertex in (base, near_tower, far_tower):
            ge.add_vertex(vertex)
        ge.add_edge(EdgeGE("E1", base, near_tower, ConnectionType.PATH, foot_time=1))
        ge.add_edge(EdgeGE("E2", near_tower, far_tower, ConnectionType.PATH, foot_time=8))
        ge.validate()

        gm = GraphGM()
        entry = VertexGM("IN", 1, 1, MazeVertexRole.ENTRY)
        middle = VertexGM("M", 3, 1)
        exit_vertex = VertexGM("OUT", 17, 1, MazeVertexRole.EXIT)
        for vertex in (entry, middle, exit_vertex):
            gm.add_vertex(vertex)
        gm.add_edge(EdgeGM("C1", entry, middle, length=10, speed=1))
        gm.add_edge(EdgeGM("C2", middle, exit_vertex, length=20, speed=1))
        gm.validate()

        scenario = Scenario(
            "Tower test",
            ge,
            gm,
            {"tower_limit": 2, "reference_time": 10},
            {},
        )
        repository = ScenarioRepository()
        repository.save(scenario)

        plan = TowerPlanningService(repository).get_plan()

        self.assertEqual(
            [tower.vertex_id for tower in plan.selected_towers],
            ["T2", "T1"],
        )
        self.assertEqual(
            [tower.newly_covered_corridor_ids for tower in plan.selected_towers],
            [("C2",), ("C1",)],
        )
        self.assertEqual(plan.covered_corridor_ids, ("C1", "C2"))
        self.assertEqual(plan.covered_total_length, 30)

    def test_does_not_select_candidates_that_add_no_coverage(self):
        ge = GraphGE()
        base = VertexGE("B", 1, 1, PositionType.BASE)
        tower = VertexGE(
            "T", 2, 1, PositionType.TOWER_CANDIDATE, watch_radius=0.5
        )
        ge.add_vertex(base)
        ge.add_vertex(tower)
        ge.add_edge(EdgeGE("E1", base, tower, ConnectionType.PATH, foot_time=1))
        ge.validate()

        gm = GraphGM()
        entry = VertexGM("IN", 1, 1, MazeVertexRole.ENTRY)
        exit_vertex = VertexGM("OUT", 5, 1, MazeVertexRole.EXIT)
        gm.add_vertex(entry)
        gm.add_vertex(exit_vertex)
        gm.add_edge(EdgeGM("C1", entry, exit_vertex, length=4, speed=1))
        gm.validate()

        repository = ScenarioRepository()
        repository.save(
            Scenario(
                "No coverage",
                ge,
                gm,
                {"tower_limit": 1, "reference_time": 10},
                {},
            )
        )

        plan = TowerPlanningService(repository).get_plan()

        self.assertEqual(plan.selected_towers, ())
        self.assertEqual(plan.covered_corridor_ids, ())
        self.assertEqual(plan.covered_total_length, 0)


if __name__ == "__main__":
    unittest.main()
