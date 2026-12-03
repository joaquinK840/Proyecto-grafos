import copy


def clone_graph(graph):
    """Return an independent copy of a graph with all its vertices and edges.

    Receives:
        graph: Graph (GE or GM) to copy.
    Returns:
        Graph: same class, ids, coordinates, connections and edge state, but
        no object is shared with the original.
    How it works:
        ``copy.deepcopy`` with a shared memo, so the cycles vertex -> incident
        edge -> vertex are copied once and stay consistent (every copied edge
        points to the copied vertices). It is used so each confrontation has
        its own GE: wearing down or destroying a bridge during a game must
        not change the loaded scenario (the tower view, the spanning tree or
        the next game). Complexity O(V + E).
    """
    return copy.deepcopy(graph)
