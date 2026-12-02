if __package__.startswith("backend."):
    from ....vertice.GM.vertexGM import VertexGM
    from ...grafoCommon.funciones.find_unique_vertex import find_unique_vertex
else:
    from core.vertice.GM.vertexGM import VertexGM
    from core.grafo.grafoCommon.funciones.find_unique_vertex import find_unique_vertex


def find_exit(vertices) -> VertexGM:
    """Return the maze exit.

    Receives:
        vertices: iterable with every GM vertex.
    Returns:
        VertexGM: the only vertex whose role is EXIT.
    How it works:
        Reuses ``find_unique_vertex`` with ``VertexGM.is_exit`` as the
        condition, so "exactly one exit" is enforced in a single place.
    Raises:
        GraphValidationError: if there is not exactly one exit.
    """
    return find_unique_vertex(vertices, VertexGM.is_exit, "exit")
