"""Shared maze for the convoy, danger and navigation tests.

Diamond maze (coordinates in the shared plane):

             UP (30, 30)
     c1 t=10 /        \\ c2 t=10
   IN (10, 20)          OUT (50, 20)
     c3 t=12 \\        / c4 t=12
             DOWN (30, 10)

Without defenses the fastest route is IN-UP-OUT (20 s) and the alternative
IN-DOWN-OUT takes 24 s.
"""
from backend.core.arista.GM.edgeGM import EdgeGM
from backend.core.grafo.GM.graphGM import GraphGM
from backend.core.vertice.GM.maze_vertex_role import MazeVertexRole
from backend.core.vertice.GM.vertexGM import VertexGM


def diamond_maze() -> GraphGM:
    """Build the diamond maze described above.

    Receives: nothing.
    Returns:
        GraphGM: validated maze with entry IN and exit OUT.
    """
    graph = GraphGM()
    vertices = {
        "IN": VertexGM("IN", 10, 20, MazeVertexRole.ENTRY),
        "UP": VertexGM("UP", 30, 30),
        "DOWN": VertexGM("DOWN", 30, 10),
        "OUT": VertexGM("OUT", 50, 20, MazeVertexRole.EXIT),
    }
    for vertex in vertices.values():
        graph.add_vertex(vertex)
    for edge_id, v1, v2, length in (("c1", "IN", "UP", 10), ("c2", "UP", "OUT", 10),
                                    ("c3", "IN", "DOWN", 12), ("c4", "DOWN", "OUT", 12)):
        graph.add_edge(EdgeGM(edge_id, vertices[v1], vertices[v2], length=length, speed=1))
    graph.validate()
    return graph
