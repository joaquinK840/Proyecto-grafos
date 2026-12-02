from dataclasses import dataclass


@dataclass(frozen=True)
class TreeEdge:
    """Immutable edge of a rooted tree.

    Attributes:
        edge: graph edge used by the tree (the same object stored in the
            graph; the tree never copies or modifies it).
        parent: endpoint that was already in the tree (closer to the root).
        child: endpoint that joined the tree through this edge.
        weight: weight the edge had when the tree was built.
    """

    edge: object
    parent: object
    child: object
    weight: float
