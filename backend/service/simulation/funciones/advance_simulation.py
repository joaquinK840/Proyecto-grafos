if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
else:
    from core.simulacion.simulation import Simulation


def advance_simulation(simulation: Simulation, seconds: float) -> list:
    """Advance the logical clock of the confrontation.

    Receives:
        simulation: running confrontation.
        seconds: logical seconds to advance.
    Returns:
        list[LogEntry]: entries produced during the advance.
    How it works:
        Delegates to ``Simulation.advance``.
    """
    return simulation.advance(seconds)
