"""Shared numeric tolerances.

The logical clock and the plane use floating point numbers, so values that
are equal on paper (an arrival exactly at the update time, a point exactly
at the range limit) can differ by a rounding error. Every comparison of that
kind uses these constants, defined in a single place.
"""
import math

# Seconds: arrivals, cooldowns and corridor crossings on the logical clock.
TIME_TOLERANCE = 1e-9

# Plane units: a point exactly at a range / radius limit still counts.
DISTANCE_TOLERANCE = 1e-9

# Scores and route costs compared for a tie.
_RELATIVE_TOLERANCE = 1e-9
_ABSOLUTE_TOLERANCE = 1e-12


def same_float(first: float, second: float) -> bool:
    """Tell whether two computed values are equal up to rounding errors.

    Receives:
        first: a computed value (a tower score, a route cost...).
        second: another computed value.
    Returns:
        bool: True when they only differ by floating point noise.
    How it works:
        ``math.isclose`` with one relative and one absolute tolerance shared
        by every tie-break of the project (tower selection and convoy
        navigation), so equal scores always resolve by the documented rule
        (distance, then id) instead of by noise.
    """
    return math.isclose(first, second, rel_tol=_RELATIVE_TOLERANCE, abs_tol=_ABSOLUTE_TOLERANCE)
