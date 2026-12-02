if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
else:
    from core.simulacion.simulation import Simulation


def remove_soldier(simulation: Simulation, soldier_id: str) -> Simulation:
    """Remove a soldier from its tower before starting.

    Receives:
        simulation: confrontation in SETUP.
        soldier_id: soldier to remove.
    Returns:
        Simulation: the same simulation, updated.
    How it works:
        Delegates to ``Simulation.remove_soldier``.
    """
    simulation.remove_soldier(soldier_id)
    return simulation
