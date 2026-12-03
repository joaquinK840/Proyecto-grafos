if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
else:
    from core.simulacion.simulation import Simulation


def recruit_engineer(simulation: Simulation) -> tuple:
    """Buy an engineer for the confrontation.

    Receives:
        simulation: confrontation in SETUP or RUNNING.
    Returns:
        tuple[Simulation, list[LogEntry]]: the same simulation, with the new
        engineer at the base, and the log entries the purchase produced
        (the purchase and, if a bridge was waiting, the crew dispatch).
    How it works:
        Delegates to ``Simulation.recruit_engineer`` (core rules: budget,
        state, appearance at the base and repair queue).
    """
    first_new = len(simulation.get_log())
    simulation.recruit_engineer()
    return simulation, simulation.get_log()[first_new:]
