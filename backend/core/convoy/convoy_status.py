from enum import Enum


class ConvoyStatus(Enum):
    """Where the formation is.

    Values:
        AT_VERTEX: stopped at an intersection; the navigation decides the
            next corridor here (point 6, "en cada intersección").
        IN_CORRIDOR: travelling a corridor; it cannot change direction
            until it reaches the other end.
    """

    AT_VERTEX = "at_vertex"
    IN_CORRIDOR = "in_corridor"
