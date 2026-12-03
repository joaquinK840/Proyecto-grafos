from enum import Enum


class EngineerStatus(Enum):
    """Where an engineer is (one place at a time, point 11).

    Values:
        AT_BASE: available at the base for the next repair.
        IN_TRANSIT: walking to a broken bridge or back to the base (also
            while stopped at a vertex without a route).
        REPAIRING: working at an end of a bridge.
    """

    AT_BASE = "at_base"
    IN_TRANSIT = "in_transit"
    REPAIRING = "repairing"
