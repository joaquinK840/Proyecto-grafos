from enum import Enum


class SoldierStatus(Enum):
    """Where a soldier is (a unit cannot occupy two positions at once).

    Values:
        AT_BASE: just bought (point 7: bought soldiers appear at the base) or
            back at the base; it does not attack.
        AT_POSITION: standing at a GE position that is not a built tower
            (a transit point, a heliport...); it does not attack.
        IN_TRANSIT: part of a ground transport, moving along an edge or
            stopped at a vertex because no route exists; soldiers in transit
            do not attack (points 7 and 11).
        IN_TOWER: stationed in a tower; the only state that can attack.
    """

    AT_BASE = "at_base"
    AT_POSITION = "at_position"
    IN_TRANSIT = "in_transit"
    IN_TOWER = "in_tower"
