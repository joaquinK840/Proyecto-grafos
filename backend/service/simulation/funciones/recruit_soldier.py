if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
    from ....core.tropa.soldier_type import SoldierType
else:
    from core.simulacion.simulation import Simulation
    from core.tropa.soldier_type import SoldierType


def recruit_soldier(simulation: Simulation, soldier_type: SoldierType) -> tuple:
    """Buy a soldier for the confrontation.

    Receives:
        simulation: confrontation in SETUP or RUNNING.
        soldier_type: specialty to buy.
    Returns:
        tuple[Simulation, list[LogEntry]]: the same simulation, with the new
        soldier at the base, and the log entries the purchase produced (so
        the interface can append them like the entries of an advance).
    How it works:
        Delegates to ``Simulation.recruit_soldier`` (core rules: budget,
        state and appearance at the base).
    """
    first_new = len(simulation.get_log())
    simulation.recruit_soldier(soldier_type)
    return simulation, simulation.get_log()[first_new:]
