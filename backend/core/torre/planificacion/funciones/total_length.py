def total_length(corridors) -> float:
    """Add up the lengths of some maze corridors.

    Receives:
        corridors: iterable of EdgeGM.
    Returns:
        float: sum of their lengths (0 when there are none).

    Shared by the tower selection (C(p) of a candidate) and by TowerPlan
    (covered and total length), so the sum lives in one place.
    """
    return sum(corridor.get_length() for corridor in corridors)