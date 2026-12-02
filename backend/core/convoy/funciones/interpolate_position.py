def interpolate_position(start: tuple, end: tuple, departure: float, duration: float,
                         now: float) -> tuple:
    """Position of the formation inside a corridor at a given time.

    Receives:
        start: (x, y) of the vertex it left.
        end: (x, y) of the vertex it is heading to.
        departure: time it entered the corridor.
        duration: t(e) = l(e) / v(e), time to cross the corridor.
        now: time to evaluate.
    Returns:
        tuple[float, float]: point on the segment start-end.
    How it works:
        The formation moves at constant speed, so the covered fraction is
        (now - departure) / duration, clamped to [0, 1], and the position is
        start + fraction * (end - start).
    """
    fraction = min(max((now - departure) / duration, 0.0), 1.0)
    return (
        start[0] + fraction * (end[0] - start[0]),
        start[1] + fraction * (end[1] - start[1]),
    )
