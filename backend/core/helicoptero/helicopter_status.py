from enum import Enum


class HelicopterStatus(Enum):
    """Whether a helicopter can take a new operation (point 9).

    Values:
        AVAILABLE: idle and with uses left.
        IN_FLIGHT: serving an operation (approach, distribution or return).
        EXHAUSTED: idle but without uses left.
    """

    AVAILABLE = "available"
    IN_FLIGHT = "in_flight"
    EXHAUSTED = "exhausted"
