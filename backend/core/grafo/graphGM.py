if __package__.startswith("backend."):
    from .graph import Graph
    from .path_result import PathResult
    from ..vertice.vertexGM import VertexGM
    from ..arista.edgeGM import EdgeGM
    from .funciones.graph_GM.find_entry import find_entry
    from .funciones.graph_GM.find_exit import find_exit
    from .funciones.graph_GM.fastest_route import fastest_route
else:
    from core.grafo.graph import Graph
    from core.grafo.path_result import PathResult
    from core.vertice.vertexGM import VertexGM
    from core.arista.edgeGM import EdgeGM
    from core.grafo.funciones.graph_GM.find_entry import find_entry
    from core.grafo.funciones.graph_GM.find_exit import find_exit
    from core.grafo.funciones.graph_GM.fastest_route import fastest_route


class GraphGM(Graph):
    """Maze graph GM: intersections joined by corridors.

    Only accepts VertexGM / EdgeGM elements and adds the global rules:
    a single entry, a single exit (different, since a vertex has only one
    role) and an initial path between them. Its logic lives in
    ``funciones/graph_GM``.
    """

    VERTEX_TYPE = VertexGM
    EDGE_TYPE = EdgeGM

    def get_entry(self) -> VertexGM:
        """Return the maze entry.

        Receives: nothing.
        Returns:
            VertexGM: the only vertex whose role is ENTRY.
        How it works:
            Delegates to ``funciones.graph_GM.find_entry``.
        Raises:
            GraphValidationError: if there is not exactly one entry.
        """
        return find_entry(self.get_vertices())

    def get_exit(self) -> VertexGM:
        """Return the maze exit.

        Receives: nothing.
        Returns:
            VertexGM: the only vertex whose role is EXIT.
        How it works:
            Delegates to ``funciones.graph_GM.find_exit``.
        Raises:
            GraphValidationError: if there is not exactly one exit.
        """
        return find_exit(self.get_vertices())

    def fastest_route(self) -> PathResult:
        """Return the minimum travel time route from entry to exit.

        Receives: nothing.
        Returns:
            PathResult: route whose cost is the sum of t(e) = l(e) / v(e).
        How it works:
            Delegates to ``funciones.graph_GM.fastest_route`` with the
            entry and the exit of the maze.
        Raises:
            GraphValidationError: if entry/exit are invalid or unreachable.
        """
        return fastest_route(self.get_entry(), self.get_exit())

    def validate(self) -> None:
        """Check the GM global rules.

        Receives: nothing.
        Returns:
            None.
        How it works:
            ``fastest_route`` already requires a single entry, a single exit
            and a path between them, so it covers every GM global rule.
        Raises:
            GraphValidationError: if a rule is broken.
        """
        self.fastest_route()
