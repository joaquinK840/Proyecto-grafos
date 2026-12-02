if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
else:
    from core.simulacion.simulation import Simulation


def start_simulation(simulation: Simulation) -> Simulation:
    """Start the logical clock of the confrontation.

    Receives:
        simulation: confrontation in SETUP.
    Returns:
        Simulation: the same simulation, now RUNNING.
    How it works:
        Delegates to ``Simulation.start``.
    """
    simulation.start()
    return simulation
