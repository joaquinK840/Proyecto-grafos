from typing import Optional

if __package__.startswith("backend."):
    from ..grafoCommon.graph_errors import VertexNotFoundError
    from .tree_edge import TreeEdge
else:
    from core.grafo.grafoCommon.graph_errors import VertexNotFoundError
    from core.grafo.MST.tree_edge import TreeEdge


class SpanningTree:
    """Rooted spanning tree of the connected component of a vertex.

    It is a reference structure built on top of a graph: it keeps the
    vertices reached from the root, the edge (and parent) through which each
    one joined, and the accumulated weight from the root. It does NOT remove
    or modify any edge of the graph.

    Used by the tower planning (point 4): the root is the base B and
    ``get_distance(p)`` is D_T(B, p), the sum of weights from B to p
    following the tree.
    """

    def __init__(self, root, vertices: list, tree_edges: list, distances: dict):
        """Create the tree from the data computed by the MST algorithm.

        Receives:
            root: root vertex (for GE, the base).
            vertices: vertices of the tree in the order they joined it,
                starting with the root.
            tree_edges: TreeEdge list, one per non-root vertex, in the
                order they joined the tree.
            distances: {vertex_id: accumulated weight from the root}.
        Returns:
            None.
        How it works:
            Copies the lists, indexes the tree edges by child id (to walk
            parent links in O(1)) and sums the total weight.
        """
        self._root = root
        self._vertices = list(vertices)
        self._tree_edges = list(tree_edges)
        self._by_child = {tree_edge.child.get_id(): tree_edge for tree_edge in self._tree_edges}
        self._distances = dict(distances)
        self._total_weight = sum(tree_edge.weight for tree_edge in self._tree_edges)

    def get_root(self):
        """Return the root of the tree.

        Receives: nothing.
        Returns:
            VertexMain: the root vertex.
        """
        return self._root

    def get_vertices(self) -> list:
        """Return the vertices of the tree.

        Receives: nothing.
        Returns:
            list: vertices in the order they joined the tree (root first).
        """
        return list(self._vertices)

    def get_tree_edges(self) -> list:
        """Return the tree edges with their parent, child and weight.

        Receives: nothing.
        Returns:
            list[TreeEdge]: in the order they joined the tree.
        """
        return list(self._tree_edges)

    def get_edges(self) -> list:
        """Return the graph edges used by the tree.

        Receives: nothing.
        Returns:
            list: graph edges, in the order they joined the tree.
        """
        return [tree_edge.edge for tree_edge in self._tree_edges]

    def get_total_weight(self) -> float:
        """Return the sum of the weights of the tree edges.

        Receives: nothing.
        Returns:
            float: total weight (0 when the tree is only the root).
        """
        return self._total_weight

    def contains(self, vertex_id: str) -> bool:
        """Tell whether a vertex belongs to the tree.

        Receives:
            vertex_id: identifier to look for.
        Returns:
            bool: True if the vertex is reachable from the root (it is in
            the root's component); positions outside it cannot be selected.
        """
        return vertex_id in self._distances

    def get_distance(self, vertex_id: str) -> float:
        """Return the accumulated weight from the root following the tree.

        Receives:
            vertex_id: identifier of a vertex of the tree.
        Returns:
            float: D_T(root, vertex); 0 for the root.
        Raises:
            VertexNotFoundError: if the vertex is not in the tree.
        """
        self._require(vertex_id)
        return self._distances[vertex_id]

    def get_parent(self, vertex_id: str) -> Optional[TreeEdge]:
        """Return the tree edge that links a vertex with its parent.

        Receives:
            vertex_id: identifier of a vertex of the tree.
        Returns:
            Optional[TreeEdge]: the edge to its parent, or None for the root.
        Raises:
            VertexNotFoundError: if the vertex is not in the tree.
        """
        self._require(vertex_id)
        return self._by_child.get(vertex_id)

    def get_path(self, vertex_id: str) -> list:
        """Return the tree path from the root to a vertex.

        Receives:
            vertex_id: identifier of a vertex of the tree.
        Returns:
            list: vertices from the root to the requested vertex.
        How it works:
            Follows the parent links from the vertex up to the root (the
            root has no parent link, so for the root the loop does not run)
            and reverses the collected list. O(depth of the vertex).
        Raises:
            VertexNotFoundError: if the vertex is not in the tree.
        """
        self._require(vertex_id)
        path = []
        tree_edge = self._by_child.get(vertex_id)
        while tree_edge is not None:
            path.append(tree_edge.child)
            tree_edge = self._by_child.get(tree_edge.parent.get_id())
        path.append(self._root)
        path.reverse()
        return path

    def _require(self, vertex_id: str) -> None:
        """Fail if a vertex is not part of the tree.

        Receives:
            vertex_id: identifier to check.
        Returns:
            None.
        Raises:
            VertexNotFoundError: if the vertex is not in the tree.
        """
        if not self.contains(vertex_id):
            raise VertexNotFoundError(f"vertex {vertex_id} is not in the spanning tree")
