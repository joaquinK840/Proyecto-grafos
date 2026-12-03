from enum import Enum


class TripPurpose(Enum):
    """Why a group walks or rides over GE.

    Values:
        TRANSPORT: soldiers ordered by the player (point 7).
        REPAIR_OUTBOUND: a crew of engineers going to a destroyed bridge.
        REPAIR_RETURN: a crew going back to the base after a repair.

    All of them share the same movement rules (route by mode, recalculation
    at each vertex, stop without a route and retry), which is why they are
    the same ``Trip``; only what happens at the destination changes.
    """

    TRANSPORT = "transport"
    REPAIR_OUTBOUND = "repair_outbound"
    REPAIR_RETURN = "repair_return"
