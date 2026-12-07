if __package__.startswith("backend."):
    from ....core.grafo.GM.graphGM import GraphGM
    from ....core.vertice.GM.vertexGM import VertexGM
    from ....core.arista.GM.edgeGM import EdgeGM
    from ....schemas.graph_gm_schema import GraphGMInput
    from .build_graph import build_graph
else:
    from core.grafo.GM.graphGM import GraphGM
    from core.vertice.GM.vertexGM import VertexGM
    from core.arista.GM.edgeGM import EdgeGM
    from schemas.graph_gm_schema import GraphGMInput
    from service.scenario.funciones.build_graph import build_graph


def build_graph_gm(data: GraphGMInput) -> GraphGM:
    """Build and validate the maze graph GM from the JSON data.

    Receives:
        data: GM section of the scenario JSON (already shape-checked).
    Returns:
        GraphGM: graph with every vertex and corridor, globally validated
        (single entry, single exit and a path between them).
    How it works:
        Gives ``build_graph`` the two GM constructors (``_vertex`` and
        ``_edge``); the corridor endpoints are the stored vertices.
    Raises:
        ScenarioValidationError: if any element or global rule is invalid.
    """
    return build_graph(GraphGM(), "GM", data, _vertex, _edge)


def _vertex(vertex) -> VertexGM:
    """Create a VertexGM from its JSON input (receives VertexGMInput, returns VertexGM)."""
    return VertexGM(vertex.id, vertex.x, vertex.y, vertex.role)


def _edge(edge, graph: GraphGM) -> EdgeGM:
    """Create an EdgeGM (corridor) from its JSON input.

    Receives:
        edge: EdgeGMInput.
        graph: GM that already holds the endpoints.
    Returns:
        EdgeGM: corridor between the stored vertices ``v1`` and ``v2``.
    """
    return EdgeGM(edge.id, graph.get_vertex(edge.v1), graph.get_vertex(edge.v2),
                  edge.length, edge.speed)