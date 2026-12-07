if __package__.startswith("backend."):
    from ....utils.geometry import euclidean_distance
else:
    from utils.geometry import euclidean_distance


def leg_duration(start, target, speed: float) -> float:
    """Return how long a helicopter takes between two GE positions.

    Receives:
        start: vertex where the leg starts.
        target: vertex where it ends.
        speed: constant speed of the aircraft (> 0, already validated).
    Returns:
        float: seconds = euclidean distance / speed (point 9: "la duración
        del vuelo depende de la distancia euclidiana entre origen y
        destino"). O(1).
    """
    return euclidean_distance(start.get_coordinates(), target.get_coordinates()) / speed
