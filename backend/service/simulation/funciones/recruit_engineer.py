if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
    from .collect_new_entries import collect_new_entries
else:
    from core.simulacion.simulation import Simulation
    from service.simulation.funciones.collect_new_entries import collect_new_entries


def recruit_engineer(simulation: Simulation) -> tuple:
    """Buy an engineer for the confrontation.

    Receives:
        simulation: confrontation in SETUP or RUNNING.
    Returns:
        tuple[Simulation, list[LogEntry]]: the simulation and the entries
        produced (the purchase and, if a bridge was waiting, the dispatch).
    How it works:
        Delegates to ``Simulation.recruit_engineer`` through
        ``collect_new_entries``.
    """
    return collect_new_entries(simulation, simulation.recruit_engineer)
