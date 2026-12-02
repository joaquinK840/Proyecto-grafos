if __package__.startswith("backend."):
    from .....utils.geometry import euclidean_distance
else:
    from utils.geometry import euclidean_distance


def watched_corridors(candidate, corridors) -> list:
    """Return the GM corridors a tower candidate watches.

    Receives:
        candidate: GE tower candidate (VertexGE with a surveillance radius).
        corridors: iterable of GM corridors (EdgeGM).
    Returns:
        list: corridors whose midpoint is at a horizontal distance lower than
        or equal to the candidate's surveillance radius R_V, in their
        original order.
    How it works:
        Both graphs share the same plane, so for every corridor it computes
        the Euclidean distance between the candidate position and the
        corridor midpoint (``EdgeGM.get_midpoint``) and keeps it when
        d(p, m_e) <= R_V(p). The boundary counts as watched.
        Complexity O(M) for M corridors.
    """
    radius = candidate.get_surveillance_radius()
    position = candidate.get_coordinates()
    return [
        corridor
        for corridor in corridors
        if euclidean_distance(position, corridor.get_midpoint()) <= radius
    ]
