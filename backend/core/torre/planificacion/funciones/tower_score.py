def tower_score(uncovered_length: float, tree_distance: float, reference_time: float) -> float:
    """Compute the score of a tower candidate.

    Receives:
        uncovered_length: C(p), total length of the still uncovered
            corridors the candidate watches.
        tree_distance: D_T(B, p), weight from the base to the candidate
            following the minimum spanning tree.
        reference_time: D0, positive reference time (configurable).
    Returns:
        float: S(p) = C(p) / (1 + D_T(B, p) / D0).
    How it works:
        Rewards candidates that cover a lot of new corridor length and
        penalizes the ones that are far from the base: the denominator is 1
        at the base and grows with the access cost. Since the denominator is
        always >= 1, S(p) > 0 exactly when C(p) > 0.
    """
    return uncovered_length / (1 + tree_distance / reference_time)
