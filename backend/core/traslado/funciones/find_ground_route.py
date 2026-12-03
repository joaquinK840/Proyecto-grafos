from typing import Optional

if __package__.startswith("backend."):
    from ...arista.GE.funciones.select_ge_weight import select_ge_weight
    from ...arista.GE.travel_mode import TravelMode
    from ...grafo.grafoCommon.path_result import PathResult
else:
    from core.arista.GE.funciones.select_ge_weight import select_ge_weight
    from core.arista.GE.travel_mode import TravelMode
    from core.grafo.grafoCommon.path_result import PathResult


def find_ground_route(elevated, origin_id: str, destination_id: str,
                      mode: TravelMode) -> Optional[PathResult]:
    """Find the fastest GE route for a ground transport mode.

    Receives:
        elevated: GraphGE where the soldiers move.
        origin_id: vertex where the route starts.
        destination_id: vertex where it ends.
        mode: TravelMode (FOOT or MOTO).
    Returns:
        Optional[PathResult]: vertices, edges and total time in seconds, or
        None if the destination cannot be reached right now.
    How it works:
        Reuses the single Dijkstra of the project (``Graph.shortest_path``)
        with the time of the mode as weight (``select_ge_weight``). Edges
        that do not allow that mode have no time (None) and are skipped,
        and unavailable edges (a destroyed or disabled bridge) never enter
        the search, so "connectivity changes affect later searches"
        (point 11) holds by construction. Complexity O((V + E) log V).
    """
    return elevated.shortest_path(origin_id, destination_id, select_ge_weight(mode))
