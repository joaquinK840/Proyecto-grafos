if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
else:
    from core.simulacion.simulation import Simulation


def advance_simulation(simulation: Simulation, seconds: float) -> tuple:
    """Advance the logical clock of the confrontation.

    Receives:
        simulation: running confrontation.
        seconds: logical seconds to advance.
    Returns:
        tuple[Simulation, list[LogEntry]]: the simulation and the entries
        produced during the advance.
    How it works:
        ``Simulation.advance`` already returns its own entries, so they are
        paired with the simulation, like every other operation of the facade.
    """
    return simulation, simulation.advance(seconds)
