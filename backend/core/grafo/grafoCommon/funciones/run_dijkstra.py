from typing import Callable

if __package__.startswith("backend."):
    from ....estructurasAux.heap.min_heap import MinHeap
    from .get_available_neighbors import get_available_neighbors
else:
    from core.estructurasAux.heap.min_heap import MinHeap
    from core.grafo.grafoCommon.funciones.get_available_neighbors import get_available_neighbors


def run_dijkstra(origin, weight: Callable, destination=None) -> tuple[dict, dict]:
    """Run Dijkstra from a vertex (the single implementation of the project).

    Receives:
        origin: start vertex (stored in the graph).
        weight: function edge -> non-negative cost, or None when the edge
            cannot be used with that weight (for example a GE edge that does
            not allow the chosen transport mode); such edges are skipped,
            the same convention as the minimum spanning tree. Passing the
            function keeps the algorithm reusable: t(e) = l/v in GM, the
            danger weight w(e) = t(e) + alpha * P(e), or foot/motorcycle
            times in GE.
        destination: optional target vertex. When given, the search stops as
            soon as it is settled (its cost is then final).
    Returns:
        tuple[dict, dict]:
          - best: {vertex_id: cost from the origin}. Every vertex is final
            when there is no destination; with a destination, only the
            settled ones are guaranteed final.
          - previous: {vertex_id: (edge, vertex)}, the edge and neighbor
            through which each vertex was reached; following it always
            leads back to the origin.
    How it works:
        Classic Dijkstra with the project MinHeap as priority queue and lazy
        deletion: every improvement pushes a new entry and outdated entries
        are skipped when popped. Only available edges are used (destroyed
        bridges or disabled corridors are skipped). Since the graphs are
        undirected, running it from a target gives the distance of every
        vertex TO that target. Complexity O((V + E) log V).
    Raises:
        ValueError: if the weight function returns a negative value.
    """
    best = {origin.get_id(): 0.0}
    previous = {}
    pending = MinHeap()
    pending.push(0.0, origin)

    while not pending.is_empty():
        current_cost, current = pending.pop()
        if current_cost > best[current.get_id()]:
            continue
        if destination is not None and current is destination:
            break
        for edge, neighbor in get_available_neighbors(current):
            edge_cost = weight(edge)
            if edge_cost is None:
                continue
            if edge_cost < 0:
                raise ValueError(f"edge {edge.get_id()} has a negative cost")
            next_cost = current_cost + edge_cost
            if next_cost < best.get(neighbor.get_id(), float("inf")):
                best[neighbor.get_id()] = next_cost
                previous[neighbor.get_id()] = (edge, current)
                pending.push(next_cost, neighbor)
    return best, previous
