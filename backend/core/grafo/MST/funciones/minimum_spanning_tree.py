from typing import Callable, Optional

if __package__.startswith("backend."):
    from ....estructurasAux.heap.min_heap import MinHeap
    from ..spanning_tree import SpanningTree
    from ..tree_edge import TreeEdge
    from ...grafoCommon.funciones.get_available_neighbors import get_available_neighbors
else:
    from core.estructurasAux.heap.min_heap import MinHeap
    from core.grafo.MST.spanning_tree import SpanningTree
    from core.grafo.MST.tree_edge import TreeEdge
    from core.grafo.grafoCommon.funciones.get_available_neighbors import get_available_neighbors


def minimum_spanning_tree(root, weight: Callable[[object], Optional[float]]) -> SpanningTree:
    """Build the minimum spanning tree of the component of ``root`` (Prim).

    Receives:
        root: start vertex; for GE it is the base. Only its connected
            component is explored, so positions outside it never join the
            tree (they cannot be selected as towers).
        weight: function edge -> number or None. It makes the algorithm
            reusable: the project statement uses the foot time
            (``EdgeGE.get_foot_time``), but any weight can be passed. When
            it returns None the edge is not usable with that weight (for
            example a motorcycle-only edge with the foot time) and is
            ignored.
    Returns:
        SpanningTree: rooted tree with, for every reached vertex, the edge
        and parent it joined through and its accumulated weight from the
        root (D_T). The graph is not modified.
    How it works (Prim with lazy deletion):
        1. The root joins the tree with distance 0 and its usable edges are
           pushed to the project MinHeap.
        2. The lightest pending edge is popped. If its far endpoint is
           already in the tree the entry is outdated and skipped; otherwise
           that vertex joins the tree, its distance is the parent's plus
           the edge weight, and its own usable edges are pushed.
        3. It stops when the heap is empty: every vertex of the component
           has joined.
        Only AVAILABLE edges are considered (``get_available_neighbors``),
        so destroyed bridges and disabled edges are excluded.
    Tie-break:
        The heap priority is the tuple (weight, edge_id). Edge ids are
        unique, so no two edges are ever equivalent: among equal weights
        the lexicographically smaller id wins. With a strict order between
        edges the minimum spanning tree is unique, so the result does not
        depend on the order the edges were loaded.
    Complexity:
        O(E log E) over the component (each edge is pushed at most twice,
        once from each endpoint).
    """
    vertices = [root]
    tree_edges = []
    distances = {root.get_id(): 0.0}
    pending = MinHeap()
    _push_candidates(pending, root, distances, weight)

    while not pending.is_empty():
        _, (edge, parent, child, edge_weight) = pending.pop()
        if child.get_id() in distances:
            continue
        distances[child.get_id()] = distances[parent.get_id()] + edge_weight
        vertices.append(child)
        tree_edges.append(TreeEdge(edge=edge, parent=parent, child=child, weight=edge_weight))
        _push_candidates(pending, child, distances, weight)

    return SpanningTree(root, vertices, tree_edges, distances)


def _push_candidates(pending: MinHeap, vertex, reached: dict, weight: Callable) -> None:
    """Push the usable edges that leave the tree from a vertex.

    Receives:
        pending: heap of candidate edges.
        vertex: vertex that has just joined the tree.
        reached: {vertex_id: distance} of the vertices already in the tree.
        weight: function edge -> number or None.
    Returns:
        None.
    How it works:
        For every available incident edge whose other endpoint is not in
        the tree yet and whose weight is not None, pushes the entry
        (edge, vertex, neighbor, weight) with priority (weight, edge_id).
    """
    for edge, neighbor in get_available_neighbors(vertex):
        if neighbor.get_id() in reached:
            continue
        edge_weight = weight(edge)
        if edge_weight is None:
            continue
        pending.push((edge_weight, edge.get_id()), (edge, vertex, neighbor, edge_weight))
