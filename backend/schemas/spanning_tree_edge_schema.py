from pydantic import BaseModel

if __package__.startswith("backend."):
    from ..core.grafo.MST.tree_edge import TreeEdge
else:
    from core.grafo.MST.tree_edge import TreeEdge


class SpanningTreeEdgeResponse(BaseModel):
    """API representation of one edge of a spanning tree.

    Attributes:
        edge_id: identifier of the graph edge.
        parent_id: endpoint closer to the root.
        child_id: endpoint that joined the tree through this edge.
        weight: weight of the edge in the tree (seconds for foot/moto).
    """

    edge_id: str
    parent_id: str
    child_id: str
    weight: float

    @classmethod
    def from_entity(cls, tree_edge: TreeEdge) -> "SpanningTreeEdgeResponse":
        """Build the response from a core tree edge.

        Receives:
            tree_edge: TreeEdge of the spanning tree.
        Returns:
            SpanningTreeEdgeResponse: serializable representation.
        """
        return cls(
            edge_id=tree_edge.edge.get_id(),
            parent_id=tree_edge.parent.get_id(),
            child_id=tree_edge.child.get_id(),
            weight=tree_edge.weight,
        )
