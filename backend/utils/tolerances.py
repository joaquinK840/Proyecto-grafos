"""Shared numeric tolerances.

The logical clock and the plane use floating point numbers, so values that
are equal on paper (an arrival exactly at the update time, a point exactly
at the range limit) can differ by a rounding error. Every comparison of that
kind uses these constants, defined in a single place.
"""

# Seconds: arrivals, cooldowns and corridor crossings on the logical clock.
TIME_TOLERANCE = 1e-9

# Plane units: a point exactly at a range / radius limit still counts.
DISTANCE_TOLERANCE = 1e-9
