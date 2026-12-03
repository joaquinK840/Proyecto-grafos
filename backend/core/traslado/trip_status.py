from enum import Enum


class TripStatus(Enum):
    """State of a ground transport operation (point 7).

    Values:
        MOVING: crossing an edge of its route.
        STALLED: stopped at a vertex because no route to the destination
            exists right now; it resumes when connectivity is restored.
        COMPLETED: reached its destination.
    """

    MOVING = "moving"
    STALLED = "stalled"
    COMPLETED = "completed"
