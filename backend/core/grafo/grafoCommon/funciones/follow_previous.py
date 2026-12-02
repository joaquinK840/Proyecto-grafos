def follow_previous(previous: dict, start, origin) -> tuple[list, list]:
    """Walk the ``previous`` links of a Dijkstra run from a vertex to its origin.

    Receives:
        previous: {vertex_id: (edge, vertex)} returned by ``run_dijkstra``.
        start: vertex where the walk begins (it must have been reached).
        origin: origin of the Dijkstra run, where the walk ends.
    Returns:
        tuple[list, list]: (vertices, edges) in order from ``start`` to
        ``origin``.
    How it works:
        Follows the links one step at a time. It is shared by
        ``shortest_path`` (which reverses the result to go origin ->
        destination) and the convoy navigation (which runs Dijkstra from
        the exit, so walking the links goes forward to the exit).
    """
    vertices = [start]
    edges = []
    current = start
    while current is not origin:
        edge, current = previous[current.get_id()]
        edges.append(edge)
        vertices.append(current)
    return vertices, edges
