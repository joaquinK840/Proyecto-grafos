from enum import Enum


class RepairStatus(Enum):
    """Stage of a bridge repair.

    Values:
        TRAVELLING: the crew walks from the base to the bridge.
        REPAIRING: the crew works; the bridge is rebuilt at ``rebuild_at``.
        RETURNING: the bridge is rebuilt and the crew walks back to the base.
    """

    TRAVELLING = "travelling"
    REPAIRING = "repairing"
    RETURNING = "returning"
