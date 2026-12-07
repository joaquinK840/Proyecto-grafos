from enum import Enum


class FlightStatus(Enum):
    """Stage of a helicopter operation (point 9).

    Values:
        APPROACHING: flying empty towards the pickup position.
        IN_FLIGHT: carrying soldiers to the planned towers.
        RETURNING: flying back to the base (with the soldiers that found no
            place, if any).
        COMPLETED: back at the base, operation closed.
        CANCELLED: closed early because the confrontation ended.
    """

    APPROACHING = "approaching"
    IN_FLIGHT = "in_flight"
    RETURNING = "returning"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
