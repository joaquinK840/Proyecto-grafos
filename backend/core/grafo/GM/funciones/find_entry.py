if __package__.startswith("backend."):
    from ....vertice.GM.vertexGM import VertexGM
    from ...grafoCommon.funciones.find_unique_vertex import find_unique_vertex
else:
    from core.vertice.GM.vertexGM import VertexGM
    from core.grafo.grafoCommon.funciones.find_unique_vertex import find_unique_vertex


def find_entry(vertices) -> VertexGM:
    """Return the maze entry.

    Receives:
        vertices: iterable with every GM vertex.
    Returns:
        VertexGM: the only vertex whose role is ENTRY.
    How it works:
        Reuses ``find_unique_vertex`` with ``VertexGM.is_entry`` as the
        condition, so "exactly one entry" is enforced in a single place.
    Raises:
        GraphValidationError: if there is not exactly one entry.
    """
    return find_unique_vertex(vertices, VertexGM.is_entry, "entry")
