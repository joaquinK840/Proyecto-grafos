if __package__.startswith("backend."):
    from ....utils.geometry import euclidean_distance
    from ....utils.tolerances import DISTANCE_TOLERANCE
else:
    from utils.geometry import euclidean_distance
    from utils.tolerances import DISTANCE_TOLERANCE


def is_in_range(origin: tuple, target: tuple, reach: float) -> bool:
    """Tell whether a point is within reach of another.

    Receives:
        origin: (x, y) of the tower.
        target: (x, y) of the point to hit (the convoy position).
        reach: effective range R_ef.
    Returns:
        bool: True if the horizontal distance is <= reach (the limit counts).
    How it works:
        Reuses ``utils.geometry.euclidean_distance`` on the shared plane.
    """
    return euclidean_distance(origin, target) <= reach + DISTANCE_TOLERANCE
