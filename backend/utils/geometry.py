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
