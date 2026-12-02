if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
    from ....core.tropa.soldier_type import SoldierType
else:
    from core.simulacion.simulation import Simulation
    from core.tropa.soldier_type import SoldierType


def place_soldier(simulation: Simulation, tower_id: str, soldier_type: SoldierType) -> Simulation:
    """Place a soldier in a tower of the confrontation (provisional, free).

    Receives:
        simulation: confrontation in SETUP.
        tower_id: built tower.
        soldier_type: specialty.
    Returns:
        Simulation: the same simulation, updated.
    How it works:
        Delegates to ``Simulation.place_soldier`` (core rules: only before
        starting, capacity 3).
    """
    simulation.place_soldier(tower_id, soldier_type)
    return simulation
