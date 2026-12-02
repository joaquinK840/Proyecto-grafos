from enum import Enum


class TargetingMode(Enum):
    """How a soldier chooses its targets among the living enemies in range.

    Values:
        WEAKEST: one target, the living enemy with the lowest current
            resistance; ties are broken by identifier (infantry, sniper).
        ALL: every living enemy in range (artillery).

    It is part of the soldier stats, so adding a new specialty with an
    existing behavior only needs a new catalog row, never an ``if`` on the
    soldier type.
    """

    WEAKEST = "weakest"
    ALL = "all"
