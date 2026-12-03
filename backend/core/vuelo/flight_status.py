from enum import Enum


class FlightStatus(Enum):
    APPROACHING = "approaching"
    IN_FLIGHT = "in_flight"
    RETURNING = "returning"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
