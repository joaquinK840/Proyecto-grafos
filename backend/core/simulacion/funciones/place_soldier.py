if __package__.startswith("backend."):
    from ...torre.tower_errors import TowerCapacityError
    from ...tropa.soldier import Soldier
    from ...tropa.soldier_type import SoldierType
    from ..simulation_errors import TowerNotFoundError
    from ..simulation_status import SimulationStatus
else:
    from core.torre.tower_errors import TowerCapacityError
    from core.tropa.soldier import Soldier
    from core.tropa.soldier_type import SoldierType
    from core.simulacion.simulation_errors import TowerNotFoundError
    from core.simulacion.simulation_status import SimulationStatus


def place_soldier(simulation, tower_id: str, soldier_type: SoldierType):
    """Place a new soldier directly in a tower before the clock starts.

    Receives:
        simulation: Simulation in SETUP state.
        tower_id: id of a built tower.
        soldier_type: specialty of the new soldier.
    Returns:
        Soldier: the stationed soldier (arrived at t = 0).
    How it works:
        PROVISIONAL placement agreed for testing the attack (point 5) and
        the convoy (point 6): no budget is charged and the soldier does not
        travel from the base. When the transport of point 7 exists, soldiers
        will appear at the base and move to the towers instead.
        Everything is checked before creating the soldier, so a rejected
        placement does not consume a soldier id. The tower keeps its
        capacity rule (occupants + reservations <= 3).
    Raises:
        SimulationStateError: if the clock already started.
        TypeError: if the type is not a SoldierType.
        TowerNotFoundError: if the tower is not a built tower.
        TowerCapacityError: if the tower is full.
    """
    simulation.require_status(SimulationStatus.SETUP)
    if not isinstance(soldier_type, SoldierType):
        raise TypeError("soldier_type must be a SoldierType")
    tower = simulation.find_tower(tower_id)
    if tower is None:
        raise TowerNotFoundError(f"tower {tower_id} is not a built tower")
    if tower.free_capacity() <= 0:
        raise TowerCapacityError(f"tower {tower_id} is full")
    soldier = Soldier(simulation.next_soldier_id(soldier_type), soldier_type)
    tower.arrive(soldier, 0.0)
    return soldier
