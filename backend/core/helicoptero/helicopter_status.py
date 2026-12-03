from enum import Enum


class HelicopterStatus(Enum):
    AVAILABLE = "available"
    IN_FLIGHT = "in_flight"
    EXHAUSTED = "exhausted"
