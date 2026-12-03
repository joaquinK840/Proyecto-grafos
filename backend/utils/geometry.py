"""Reusable plane geometry helpers.

Both graphs share the same 2D coordinate system, so distances between
positions of GE and points of GM (tower coverage, helicopter flights...)
are computed here, in a single place.
"""
import math


def euclidean_distance(first: tuple, second: tuple) -> float:
    """Return the straight-line (horizontal) distance between two points.

    Receives:
        first: (x, y) of the first point.
        second: (x, y) of the second point.
    Returns:
        float: sqrt((x2 - x1)^2 + (y2 - y1)^2).
    How it works:
        Uses ``math.hypot`` on the coordinate differences, which avoids
        overflow/underflow in the intermediate squares.
    """
    return math.hypot(second[0] - first[0], second[1] - first[1])


def point_along_segment(start: tuple, end: tuple, departure: float, duration: float,
                        now: float) -> tuple:
    """Return where a mover is on a straight segment at a given time.

    Receives:
        start: (x, y) of the point it left.
        end: (x, y) of the point it is heading to.
        departure: time it left ``start``.
        duration: time it needs to reach ``end`` (> 0).
        now: time to evaluate.
    Returns:
        tuple[float, float]: point on the segment start-end.
    How it works:
        Movement at constant speed, so the covered fraction is
        (now - departure) / duration, clamped to [0, 1], and the position is
        start + fraction * (end - start). Shared by the convoy in a GM
        corridor and by the soldiers on a GE edge.
    """
    fraction = min(max((now - departure) / duration, 0.0), 1.0)
    return (
        start[0] + fraction * (end[0] - start[0]),
        start[1] + fraction * (end[1] - start[1]),
    )
