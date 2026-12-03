if __package__.startswith("backend."):
    from ....core.arista.GE.travel_mode import TravelMode
    from ....core.grafo.GE.graphGE import GraphGE
    from ....core.grafo.MST.spanning_tree import SpanningTree
    from ....core.arista.GE.funciones.select_ge_weight import select_ge_weight
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.grafo.GE.graphGE import GraphGE
    from core.grafo.MST.spanning_tree import SpanningTree
    from core.arista.GE.funciones.select_ge_weight import select_ge_weight


def build_spanning_tree(graph: GraphGE, mode: TravelMode) -> SpanningTree:
    """Build the minimum spanning tree of GE for a transport mode.

    Receives:
        graph: elevated graph of the loaded scenario.
        mode: transport mode whose time is used as weight (the project
            statement uses FOOT).
    Returns:
        SpanningTree: tree rooted at the base.
    How it works:
        Translates the mode into a weight function and asks the graph for
        its minimum spanning tree (Prim in the core).
    """
    return graph.minimum_spanning_tree(select_ge_weight(mode))
