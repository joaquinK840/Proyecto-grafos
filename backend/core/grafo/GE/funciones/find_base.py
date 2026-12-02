if __package__.startswith("backend."):
    from ....vertice.GE.vertexGE import VertexGE
    from ...grafoCommon.funciones.find_unique_vertex import find_unique_vertex
else:
    from core.vertice.GE.vertexGE import VertexGE
    from core.grafo.grafoCommon.funciones.find_unique_vertex import find_unique_vertex


def find_base(vertices) -> VertexGE:
    """Return the base position of GE.

    Receives:
        vertices: iterable with every GE vertex.
    Returns:
        VertexGE: the only vertex whose position type is BASE (the
        "base = true" vertex; it is the root of the minimum spanning tree).
    How it works:
        Reuses ``find_unique_vertex`` with ``VertexGE.is_base`` as the
        condition, so "exactly one base per scenario" is enforced in a
        single place.
    Raises:
        GraphValidationError: if there is not exactly one base.
    """
    return find_unique_vertex(vertices, VertexGE.is_base, "base")
