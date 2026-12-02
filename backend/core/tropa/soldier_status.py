from enum import Enum


class SoldierStatus(Enum):
    """Where a soldier is (a unit cannot occupy two positions at once).

    Values:
        AT_BASE: just bought or returned; it does not attack.
        IN_TRANSIT: moving between positions; soldiers in transit do not
            attack (points 7 and 11).
        IN_TOWER: stationed in a tower; the only state that can attack.
    """

    AT_BASE = "at_base"
    IN_TRANSIT = "in_transit"
    IN_TOWER = "in_tower"
