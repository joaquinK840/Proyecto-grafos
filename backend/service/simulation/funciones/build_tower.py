if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
    from .collect_new_entries import collect_new_entries
else:
    from core.simulacion.simulation import Simulation
    from service.simulation.funciones.collect_new_entries import collect_new_entries


def build_tower(simulation: Simulation, vertex_id: str) -> tuple:
    """Build a tower where the player chose.

    Receives:
        simulation: confrontation in SETUP or RUNNING.
        vertex_id: GE tower candidate.
    Returns:
        tuple[Simulation, list[LogEntry]]: the simulation and the entries
        produced (the TOWER_BUILT purchase).
    How it works:
        Delegates to ``Simulation.build_tower`` through ``collect_new_entries``.
    """
    return collect_new_entries(simulation, lambda: simulation.build_tower(vertex_id))