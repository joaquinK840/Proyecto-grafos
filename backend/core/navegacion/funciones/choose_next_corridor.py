from functools import cmp_to_key

if __package__.startswith("backend."):
    from ...grafo.grafoCommon.graph_errors import GraphValidationError
    from ...grafo.grafoCommon.funciones.follow_previous import follow_previous
    from ...grafo.grafoCommon.funciones.get_available_neighbors import get_available_neighbors
    from ...grafo.grafoCommon.funciones.run_dijkstra import run_dijkstra
    from ..navigation_decision import NavigationDecision
    from ....utils.tolerances import same_float
else:
    from core.grafo.grafoCommon.graph_errors import GraphValidationError
    from core.grafo.grafoCommon.funciones.follow_previous import follow_previous
    from core.grafo.grafoCommon.funciones.get_available_neighbors import get_available_neighbors
    from core.grafo.grafoCommon.funciones.run_dijkstra import run_dijkstra
    from core.navegacion.navigation_decision import NavigationDecision
    from utils.tolerances import same_float


def choose_next_corridor(current, previous, exit_vertex, weights: dict) -> NavigationDecision:
    """Decide the next corridor of the convoy at an intersection (point 6).

    Receives:
        current: VertexGM where the convoy is.
        previous: VertexGM visited immediately before (None at the start).
        exit_vertex: VertexGM of the maze exit.
        weights: {edge_id: w(e)} from ``build_danger_weights``.
    Returns:
        NavigationDecision: chosen corridor, planned route and whether going
        back was avoided or forced.
    How it works:
        1. Runs the shared Dijkstra ONCE from the exit with w(e). The maze
           is undirected, so it gives every vertex's best cost TO the exit
           and, through ``previous``, its next step towards it.
        2. Every available corridor e from ``current`` to n with a finite
           dist(n) is an option costing w(e) + dist(n) (best route whose
           first move is e).
        3. Options are ordered by cost (compared with ``utils.tolerances.same_float``) and
           then by corridor id, so equal routes are decided deterministically.
        4. Anti-backtracking: if the best option returns to ``previous``
           (through ANY corridor, parallel ones included), the best option
           leading to a different vertex is used. If every option returns
           to ``previous``, the first one of the order is taken.
        5. The route is ``current`` plus the walk from n to the exit.
        Complexity O((V + E) log V) for the Dijkstra plus O(d log d) to
        order the d corridors of ``current``.
    Raises:
        ValueError: if the convoy is already at the exit.
        GraphValidationError: if no corridor leads to the exit.
    """
    if current is exit_vertex:
        raise ValueError("the convoy is already at the exit")

    best, previous_links = run_dijkstra(exit_vertex, lambda edge: weights[edge.get_id()])
    options = [
        (weights[edge.get_id()] + best[neighbor.get_id()], edge, neighbor)
        for edge, neighbor in get_available_neighbors(current)
        if neighbor.get_id() in best
    ]
    if not options:
        raise GraphValidationError(f"no route from {current.get_id()} to the exit")
    options.sort(key=cmp_to_key(_compare_options))

    chosen = options[0]
    backtrack_avoided = forced_backtrack = False
    if previous is not None and chosen[2] is previous:
        alternatives = [option for option in options if option[2] is not previous]
        if alternatives:
            chosen, backtrack_avoided = alternatives[0], True
        else:
            forced_backtrack = True

    cost, edge, neighbor = chosen
    route, _ = follow_previous(previous_links, neighbor, exit_vertex)
    return NavigationDecision(
        from_vertex=current.get_id(),
        edge=edge,
        next_vertex=neighbor.get_id(),
        route=(current.get_id(), *(vertex.get_id() for vertex in route)),
        route_cost=cost,
        backtrack_avoided=backtrack_avoided,
        forced_backtrack=forced_backtrack,
    )


def _compare_options(first: tuple, second: tuple) -> int:
    """Order two options: lower cost first, then lower corridor id.

    Receives:
        first, second: (cost, edge, neighbor) tuples.
    Returns:
        int: negative if ``first`` goes before, positive if after.
    How it works:
        Costs that are equal up to rounding (``same_float``) are a tie,
        resolved by the lexicographic order of the corridor ids.
    """
    if not same_float(first[0], second[0]):
        return -1 if first[0] < second[0] else 1
    first_id, second_id = first[1].get_id(), second[1].get_id()
    return (first_id > second_id) - (first_id < second_id)
