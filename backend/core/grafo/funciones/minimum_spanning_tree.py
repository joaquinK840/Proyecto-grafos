if __package__.startswith("backend."):
    from ..spanning_tree_result import SpanningTreeResult
    from ...heap.min_heap import MinHeap
else:
    from core.grafo.spanning_tree_result import SpanningTreeResult
    from core.heap.min_heap import MinHeap


def minimum_spanning_tree_from_base(graph) -> SpanningTreeResult:
    """Build Prim's minimum spanning tree for the base's foot-accessible GE."""
    base = graph.get_base()
    visited = {base.get_id()}
    access_times = {base.get_id(): 0.0}
    tree_edge_ids = []
    candidates = MinHeap()

    def add_candidates(vertex):
        for edge in sorted(vertex.get_edges(), key=lambda item: item.get_id()):
            if not edge.is_available() or not edge.allows_foot():
                continue
            neighbor = edge.get_opposite(vertex)
            if neighbor.get_id() not in visited:
                candidates.push(
                    (edge.get_foot_time(), edge.get_id()),
                    (edge, vertex.get_id()),
                )

    add_candidates(base)
    while not candidates.is_empty():
        _, (edge, parent_id) = candidates.pop()
        child = edge.get_opposite(graph.get_vertex(parent_id))
        child_id = child.get_id()
        if child_id in visited:
            continue

        visited.add(child_id)
        access_times[child_id] = (
            access_times[parent_id] + edge.get_foot_time()
        )
        tree_edge_ids.append(edge.get_id())
        add_candidates(child)

    vertex_ids = (base.get_id(),) + tuple(sorted(visited - {base.get_id()}))
    return SpanningTreeResult(
        vertex_ids=vertex_ids,
        edge_ids=tuple(tree_edge_ids),
        access_times=tuple(sorted(access_times.items())),
    )
