from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.arista.GE.travel_mode import TravelMode
    from ..core.grafo.MST.spanning_tree import SpanningTree
    from .spanning_tree_edge_schema import SpanningTreeEdgeResponse
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.grafo.MST.spanning_tree import SpanningTree
    from schemas.spanning_tree_edge_schema import SpanningTreeEdgeResponse


class SpanningTreeResponse(BaseModel):
    """API representation of the GE minimum spanning tree T_E.

    Attributes:
        root_id: root of the tree (the base).
        mode: transport mode whose time was used as weight.
        total_weight: sum of the tree edge weights.
        vertex_ids: vertices of the tree, in the order they joined it.
        edges: tree edges with parent, child and weight.
        distances: {vertex_id: D_T(base, vertex)}, accumulated weight from
            the base following the tree.
        unreachable_vertex_ids: GE vertices outside the base's component
            (they cannot be selected as towers).
    """

    root_id: str
    mode: TravelMode
    total_weight: float
    vertex_ids: list[str]
    edges: list[SpanningTreeEdgeResponse]
    distances: dict[str, float]
    unreachable_vertex_ids: list[str]

    @classmethod
    def from_entity(cls, tree: SpanningTree, mode: TravelMode,
                    graph_vertices: list) -> "SpanningTreeResponse":
        """Build the response from a core spanning tree.

        Receives:
            tree: SpanningTree rooted at the base.
            mode: transport mode used as weight.
            graph_vertices: every GE vertex, to report the unreachable ones.
        Returns:
            SpanningTreeResponse: serializable representation.
        """
        vertices = tree.get_vertices()
        return cls(
            root_id=tree.get_root().get_id(),
            mode=mode,
            total_weight=tree.get_total_weight(),
            vertex_ids=[vertex.get_id() for vertex in vertices],
            edges=[SpanningTreeEdgeResponse.from_entity(edge) for edge in tree.get_tree_edges()],
            distances={vertex.get_id(): tree.get_distance(vertex.get_id()) for vertex in vertices},
            unreachable_vertex_ids=[
                vertex.get_id() for vertex in graph_vertices if not tree.contains(vertex.get_id())
            ],
        )
