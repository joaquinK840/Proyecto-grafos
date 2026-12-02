if __package__.startswith("backend."):
    from ....arista.edgeGM import EdgeGM
    from ....vertice.vertexGM import VertexGM
    from ...path_result import PathResult
    from ..graph_common.require_path import require_path
else:
    from core.arista.edgeGM import EdgeGM
    from core.vertice.vertexGM import VertexGM
    from core.grafo.path_result import PathResult
    from core.grafo.funciones.graph_common.require_path import require_path


def fastest_route(entry: VertexGM, exit_vertex: VertexGM) -> PathResult:
    """Return the minimum travel time route between two maze vertices.

    Receives:
        entry: start vertex (normally the GM entry).
        exit_vertex: target vertex (normally the GM exit).
    Returns:
        PathResult: route whose cost is the sum of t(e) = l(e) / v(e).
    How it works:
        Reuses ``require_path`` (Dijkstra) with ``EdgeGM.get_travel_time``
        as weight, so it fails when the exit is unreachable. When the danger
        estimation exists, the route with w(e) will be another function that
        passes a different weight to the same algorithm.
    Raises:
        GraphValidationError: if the exit cannot be reached.
    """
    return require_path(entry, exit_vertex, EdgeGM.get_travel_time)
