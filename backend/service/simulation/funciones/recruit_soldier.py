if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
    from ....core.tropa.soldier_type import SoldierType
    from .collect_new_entries import collect_new_entries
else:
    from core.simulacion.simulation import Simulation
    from core.tropa.soldier_type import SoldierType
    from service.simulation.funciones.collect_new_entries import collect_new_entries


def recruit_soldier(simulation: Simulation, soldier_type: SoldierType) -> tuple:
    """Buy a soldier for the confrontation.

    Receives:
        simulation: confrontation in SETUP or RUNNING.
        soldier_type: specialty to buy.
    Returns:
        tuple[Simulation, list[LogEntry]]: the simulation and the entries the
        purchase produced.
    How it works:
        Delegates to ``Simulation.recruit_soldier`` through
        ``collect_new_entries``.
    """
    return collect_new_entries(simulation, lambda: simulation.recruit_soldier(soldier_type))
