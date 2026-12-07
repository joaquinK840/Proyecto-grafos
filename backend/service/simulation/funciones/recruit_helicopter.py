if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
    from .collect_new_entries import collect_new_entries
else:
    from core.simulacion.simulation import Simulation
    from service.simulation.funciones.collect_new_entries import collect_new_entries


def recruit_helicopter(simulation: Simulation) -> tuple:
    """Buy a helicopter for the confrontation.

    Receives:
        simulation: confrontation in SETUP or RUNNING.
    Returns:
        tuple[Simulation, list[LogEntry]]: the simulation and the entries
        the purchase produced.
    How it works:
        Delegates to ``Simulation.recruit_helicopter`` through
        ``collect_new_entries``.
    """
    return collect_new_entries(simulation, simulation.recruit_helicopter)
