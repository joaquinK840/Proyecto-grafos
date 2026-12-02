from typing import Callable, Optional

if __package__.startswith("backend."):
    from ..path_result import PathResult
    from .follow_previous import follow_previous
    from .run_dijkstra import run_dijkstra
else:
    from core.grafo.grafoCommon.path_result import PathResult
    from core.grafo.grafoCommon.funciones.follow_previous import follow_previous
    from core.grafo.grafoCommon.funciones.run_dijkstra import run_dijkstra


def shortest_path(origin, destination, weight: Callable) -> Optional[PathResult]:
    """Find the minimum cost path between two vertices (Dijkstra).

    Receives:
        origin: start vertex (stored in the graph).
        destination: target vertex (stored in the graph).
        weight: function edge -> non-negative cost of crossing that edge.
    Returns:
        Optional[PathResult]: the path and its cost, or None if the
        destination cannot be reached through available edges.
    How it works:
        Runs the shared ``run_dijkstra`` with the destination as stop
        condition (its cost is final when the search stops) and rebuilds
        the path with ``follow_previous`` from the destination back to the
        origin, reversing it. Complexity O((V + E) log V).
    Raises:
        ValueError: if the weight function returns a negative value.
    """
    best, previous = run_dijkstra(origin, weight, destination)
    if destination.get_id() not in best:
        return None
    vertices, edges = follow_previous(previous, destination, origin)
    vertices.reverse()
    edges.reverse()
    return PathResult(vertices=vertices, edges=edges, cost=best[destination.get_id()])
