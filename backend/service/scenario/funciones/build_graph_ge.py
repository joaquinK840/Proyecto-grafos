if __package__.startswith("backend."):
    from ....core.grafo.GE.graphGE import GraphGE
    from ....core.vertice.GE.vertexGE import VertexGE
    from ....core.arista.GE.edgeGE import EdgeGE
    from ....schemas.graph_ge_schema import GraphGEInput
    from .build_graph import build_graph
else:
    from core.grafo.GE.graphGE import GraphGE
    from core.vertice.GE.vertexGE import VertexGE
    from core.arista.GE.edgeGE import EdgeGE
    from schemas.graph_ge_schema import GraphGEInput
    from service.scenario.funciones.build_graph import build_graph


def build_graph_ge(data: GraphGEInput) -> GraphGE:
    """Build and validate the elevated graph GE from the JSON data.

    Receives:
        data: GE section of the scenario JSON (already shape-checked).
    Returns:
        GraphGE: graph with every vertex and edge, globally validated
        (exactly one base).
    How it works:
        Gives ``build_graph`` the two GE constructors: ``_vertex`` maps the
        JSON vertex to a VertexGE and ``_edge`` maps the JSON edge to an
        EdgeGE whose endpoints are the stored vertices.
    Raises:
        ScenarioValidationError: if any element or global rule is invalid.
    """
    return build_graph(GraphGE(), "GE", data, _vertex, _edge)


def _vertex(vertex) -> VertexGE:
    """Create a VertexGE from its JSON input (receives VertexGEInput, returns VertexGE)."""
    return VertexGE(vertex.id, vertex.x, vertex.y, vertex.position_type,
                    surveillance_radius=vertex.surveillance_radius, height=vertex.height)


def _edge(edge, graph: GraphGE) -> EdgeGE:
    """Create an EdgeGE from its JSON input.

    Receives:
        edge: EdgeGEInput.
        graph: GE that already holds the endpoints.
    Returns:
        EdgeGE: edge between the stored vertices ``v1`` and ``v2``.
    """
    return EdgeGE(edge.id, graph.get_vertex(edge.v1), graph.get_vertex(edge.v2),
                  edge.connection_type, foot_time=edge.foot_time, moto_time=edge.moto_time,
                  max_resistance=edge.max_resistance,
                  current_resistance=edge.current_resistance, enabled=edge.enabled)