"""Test-only helpers to build simulations without going through transports.

They exist only for the tests of pure combat or clock behavior, where the
ground transport of point 7 would only add noise. The application has no
way to place a soldier directly in a tower.
"""
from backend.core.arista.GE.connection_type import ConnectionType
from backend.core.arista.GE.edgeGE import EdgeGE
from backend.core.grafo.GE.graphGE import GraphGE
from backend.core.vertice.GE.position_type import PositionType
from backend.core.vertice.GE.vertexGE import VertexGE


def make_elevated(towers=()) -> GraphGE:
    """Build a GE with a base B joined by a path to every tower position.

    Receives:
        towers: Tower list whose positions are added to the graph.
    Returns:
        GraphGE: base B (1, 1) plus the tower positions; each edge takes
        1 s on foot and by motorcycle.
    """
    graph = GraphGE()
    base = VertexGE("B", 1, 1, PositionType.BASE)
    graph.add_vertex(base)
    for tower in towers:
        vertex = tower.get_vertex()
        graph.add_vertex(vertex)
        graph.add_edge(EdgeGE(f"B-{vertex.get_id()}", base, vertex, ConnectionType.PATH,
                              foot_time=1, moto_time=1))
    return graph


def install(simulation, tower_id: str, soldier_type):
    """Buy a soldier and make it arrive at a tower at the current time.

    Receives:
        simulation: Simulation (pays the soldier from its budget).
        tower_id: built tower.
        soldier_type: specialty.
    Returns:
        Soldier: the stationed soldier.
    """
    soldier = simulation.recruit_soldier(soldier_type)
    simulation.find_tower(tower_id).arrive(soldier, simulation.get_time())
    return soldier
