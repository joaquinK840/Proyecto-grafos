if __package__.startswith("backend."):
    from ...tropa.soldier_status import SoldierStatus
else:
    from core.tropa.soldier_status import SoldierStatus


def depart_soldier(simulation, soldier):
    """Make a soldier leave where it stands to start a trip or a flight.

    Receives:
        simulation: Simulation that owns the towers.
        soldier: Soldier that leaves.
    Returns:
        Optional[str]: id of the tower it left, or None if it was not in a
        tower.
    How it works:
        A soldier inside a tower leaves through ``Tower.leave``, so the tower
        frees its place and the soldier stops attacking at once; anywhere
        else it simply departs. Shared by ground transports and flights.
    """
    if soldier.get_status() is not SoldierStatus.IN_TOWER:
        soldier.depart()
        return None
    tower_id = soldier.get_tower_id()
    simulation.find_tower(tower_id).leave(soldier.get_id())
    return tower_id
