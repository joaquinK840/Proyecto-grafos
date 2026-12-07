if __package__.startswith("backend."):
    from ....arista.GM.edgeGM import EdgeGM
    from ....vertice.GM.vertexGM import VertexGM
    from ...grafoCommon.path_result import PathResult
    from ...grafoCommon.funciones.require_path import require_path
else:
    from core.arista.GM.edgeGM import EdgeGM
    from core.vertice.GM.vertexGM import VertexGM
    from core.grafo.grafoCommon.path_result import PathResult
    from core.grafo.grafoCommon.funciones.require_path import require_path


def fastest_route(entry: VertexGM, exit_vertex: VertexGM) -> PathResult:
    """Return the minimum travel time route between two maze vertices.

    Receives:
        entry: start vertex (normally the GM entry).
        exit_vertex: target vertex (normally the GM exit).
    Returns:
        PathResult: route whose cost is the sum of t(e) = l(e) / v(e).
    How it works:
        Reuses ``require_path`` (Dijkstra) with ``EdgeGM.get_travel_time``
        as weight, so it fails when the exit is unreachable. The convoy's
        danger-weighted choice w(e) lives in `core/navegacion`; this is
        the plain time route used to validate GM and to show the maze.
    Raises:
        GraphValidationError: if the exit cannot be reached.
    """
    return require_path(entry, exit_vertex, EdgeGM.get_travel_time)
