if __package__.startswith("backend."):
    from ...tropa.soldier_status import SoldierStatus
    from ..tower_errors import TowerCapacityError
    from ....utils.number_validator import validate_non_negative
else:
    from core.tropa.soldier_status import SoldierStatus
    from core.torre.tower_errors import TowerCapacityError
    from utils.number_validator import validate_non_negative


def admit_soldier(tower_id: str, occupants: list, reservations: list,
                  free_places: int, soldier, time: float) -> None:
    """Station a soldier that arrives at a tower.

    Receives:
        tower_id: identifier of the tower.
        occupants: soldiers currently in the tower (modified in place).
        reservations: soldier ids with a confirmed place (modified in place).
        free_places: ``Tower.free_capacity()`` before the arrival (the single
            source of the capacity rule, conditional reservations included).
        soldier: arriving Soldier.
        time: arrival time on the logical clock.
    Returns:
        None.
    How it works:
        1. Validates everything BEFORE changing anything, so a failed
           arrival never leaves the tower or the soldier half updated:
           valid time, soldier not already in a tower, and a place for it.
        2. A soldier with a reservation uses its reserved place (the
           reservation becomes an occupation); otherwise it needs a free
           place, counting present occupants AND confirmed reservations
           (points 7 and 9).
        3. Adds it to the occupants and stations the soldier, so tower and
           soldier always agree.
    Raises:
        ValueError: invalid time or soldier already in a tower.
        TowerCapacityError: no free place and no reservation.
    """
    validate_non_negative(time, "time")
    if soldier.get_status() is SoldierStatus.IN_TOWER:
        raise ValueError(f"soldier {soldier.get_id()} is already in a tower")

    reserved = soldier.get_id() in reservations
    if not reserved and free_places <= 0:
        raise TowerCapacityError(f"tower {tower_id} is full")

    if reserved:
        reservations.remove(soldier.get_id())
    occupants.append(soldier)
    soldier.station_at(tower_id, time)
