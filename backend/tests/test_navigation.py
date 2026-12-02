import unittest

from backend.core.arista.GM.edgeGM import EdgeGM
from backend.core.convoy.convoy import Convoy
from backend.core.convoy.funciones.build_convoy_units import build_convoy_units
from backend.core.grafo.GM.graphGM import GraphGM
from backend.core.grafo.grafoCommon.funciones.run_dijkstra import run_dijkstra
from backend.core.navegacion.funciones.plan_next_move import plan_next_move
from backend.core.tropa.soldier_type import SoldierType
from backend.core.vertice.GM.maze_vertex_role import MazeVertexRole
from backend.core.vertice.GM.vertexGM import VertexGM
from backend.tests.combat_fixtures import make_tower, station
from backend.tests.maze_fixtures import diamond_maze


def new_convoy(maze: GraphGM) -> Convoy:
    """Create a small convoy at the maze entry."""
    return Convoy(build_convoy_units({"tank": 1}), maze.get_entry())


def run_to_exit(maze: GraphGM, towers, alpha: float) -> list:
    """Move a convoy decision by decision until it reaches the exit.

    Returns:
        list[str]: ids of the intersections visited.
    """
    convoy, now = new_convoy(maze), 0.0
    while convoy.get_current_vertex() is not maze.get_exit():
        decision = plan_next_move(convoy, maze.get_edges(), maze.get_exit(), towers, alpha, beta=0)
        convoy.start_corridor(decision.edge, now)
        now = convoy.get_arrival_time()
        convoy.update(now)
    return [vertex.get_id() for vertex in convoy.get_visited()]


class SharedDijkstraTests(unittest.TestCase):
    """The single Dijkstra serves both shortest_path and the navigation."""

    def test_full_run_reaches_every_vertex(self):
        maze = diamond_maze()
        best, _ = run_dijkstra(maze.get_exit(), lambda edge: edge.get_travel_time())
        self.assertEqual(best, {"OUT": 0, "UP": 10, "DOWN": 12, "IN": 20})

    def test_shortest_path_is_unchanged(self):
        route = diamond_maze().fastest_route()
        self.assertEqual(([v.get_id() for v in route.vertices], route.cost), (["IN", "UP", "OUT"], 20))


class ReactiveNavigationTests(unittest.TestCase):
    """w(e) decides the route; it is recomputed at every intersection."""

    def setUp(self):
        self.maze = diamond_maze()
        self.tower = make_tower(x=30, y=33)  # covers the upper route
        station(self.tower, "art", SoldierType.ARTILLERY)

    def test_without_danger_follows_the_fastest_route(self):
        self.assertEqual(run_to_exit(self.maze, [self.tower], alpha=0), ["IN", "UP", "OUT"])
        self.assertEqual(run_to_exit(self.maze, [], alpha=5), ["IN", "UP", "OUT"])

    def test_danger_makes_the_convoy_avoid_the_defended_route(self):
        decision = plan_next_move(new_convoy(self.maze), self.maze.get_edges(),
                                  self.maze.get_exit(), [self.tower], alpha=1, beta=0)
        self.assertEqual(decision.edge.get_id(), "c3")
        self.assertEqual(decision.route, ("IN", "DOWN", "OUT"))
        self.assertAlmostEqual(decision.route_cost, 24)
        self.assertEqual(run_to_exit(self.maze, [self.tower], alpha=1), ["IN", "DOWN", "OUT"])

    def test_only_decides_at_intersections(self):
        convoy = new_convoy(self.maze)
        convoy.start_corridor(self.maze.get_edges()[0], 0)
        with self.assertRaises(ValueError):
            plan_next_move(convoy, self.maze.get_edges(), self.maze.get_exit(), [], 0, 0)


class BacktrackingTests(unittest.TestCase):
    """Going straight back to the previous intersection is avoided if possible.

    Maze: IN --(short, 5 s)-- OUT, and a dead-end-ish branch IN -- X with one
    or two corridors; from X the exit is reached through IN (cheap) or through
    a long corridor X--OUT (100 s) when it exists.
    """

    def build(self, back_times: dict, long_corridor: bool) -> GraphGM:
        """Build the maze; ``back_times`` = {corridor_id: t} for the IN--X corridors."""
        graph = GraphGM()
        entry = VertexGM("IN", 0, 0, MazeVertexRole.ENTRY)
        branch = VertexGM("X", 0, 10)
        exit_vertex = VertexGM("OUT", 10, 0, MazeVertexRole.EXIT)
        for vertex in (entry, branch, exit_vertex):
            graph.add_vertex(vertex)
        graph.add_edge(EdgeGM("main", entry, exit_vertex, length=5, speed=1))
        for edge_id, travel_time in back_times.items():
            graph.add_edge(EdgeGM(edge_id, entry, branch, length=travel_time, speed=1))
        if long_corridor:
            graph.add_edge(EdgeGM("long", branch, exit_vertex, length=100, speed=1))
        return graph

    def convoy_at_branch(self, graph: GraphGM, first_corridor: str) -> Convoy:
        """Convoy that went IN -> X, so X is current and IN is previous."""
        convoy = new_convoy(graph)
        edge = next(e for e in graph.get_edges() if e.get_id() == first_corridor)
        convoy.start_corridor(edge, 0)
        convoy.update(convoy.get_arrival_time())
        return convoy

    def decide(self, graph: GraphGM, convoy: Convoy):
        """Navigation decision without defenses."""
        return plan_next_move(convoy, graph.get_edges(), graph.get_exit(), [], alpha=0, beta=0)

    def test_avoids_going_back_even_through_a_parallel_corridor(self):
        graph = self.build({"back-a": 1, "back-b": 1.5}, long_corridor=True)
        decision = self.decide(graph, self.convoy_at_branch(graph, "back-a"))
        # Going back costs 1 + 5 = 6 (or 6.5 by the parallel corridor),
        # the long corridor costs 100: still, going back is avoided.
        self.assertEqual(decision.edge.get_id(), "long")
        self.assertTrue(decision.backtrack_avoided)
        self.assertFalse(decision.forced_backtrack)

    def test_when_every_option_goes_back_the_first_one_is_taken(self):
        graph = self.build({"back-b": 1, "back-a": 1}, long_corridor=False)
        decision = self.decide(graph, self.convoy_at_branch(graph, "back-b"))
        # Two parallel corridors back to IN with the same cost: the first in
        # the navigation order (lower id) is taken.
        self.assertEqual(decision.edge.get_id(), "back-a")
        self.assertTrue(decision.forced_backtrack)
        self.assertEqual(decision.route, ("X", "IN", "OUT"))

    def test_ties_are_broken_by_corridor_id(self):
        graph = GraphGM()
        entry = VertexGM("IN", 0, 0, MazeVertexRole.ENTRY)
        exit_vertex = VertexGM("OUT", 10, 0, MazeVertexRole.EXIT)
        graph.add_vertex(entry)
        graph.add_vertex(exit_vertex)
        graph.add_edge(EdgeGM("z", entry, exit_vertex, length=5, speed=1))
        graph.add_edge(EdgeGM("a", entry, exit_vertex, length=10, speed=2))  # also 5 s
        decision = self.decide(graph, new_convoy(graph))
        self.assertEqual(decision.edge.get_id(), "a")


if __name__ == "__main__":
    unittest.main()
