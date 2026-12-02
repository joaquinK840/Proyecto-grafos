if __package__.startswith("backend."):
    from ..simulation_errors import SoldierNotFoundError
    from ..simulation_status import SimulationStatus
else:
    from core.simulacion.simulation_errors import SoldierNotFoundError
    from core.simulacion.simulation_status import SimulationStatus


def remove_soldier(simulation, soldier_id: str):
    """Take a soldier out of its tower before the clock starts.

    Receives:
        simulation: Simulation in SETUP state.
        soldier_id: soldier to remove.
    Returns:
        Soldier: the removed soldier (no longer in any tower).
    How it works:
        Looks for the tower that holds it and calls ``Tower.leave``.
    Raises:
        SimulationStateError: if the clock already started.
        SoldierNotFoundError: if no tower holds that soldier.
    """
    simulation.require_status(SimulationStatus.SETUP)
    for tower in simulation.get_towers():
        if any(soldier.get_id() == soldier_id for soldier in tower.get_occupants()):
            return tower.leave(soldier_id)
    raise SoldierNotFoundError(f"soldier {soldier_id} is not in any tower")
