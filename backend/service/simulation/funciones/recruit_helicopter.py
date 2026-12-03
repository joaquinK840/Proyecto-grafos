if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
else:
    from core.simulacion.simulation import Simulation


def recruit_helicopter(simulation: Simulation) -> tuple:
    """Buy a helicopter and return the log entry produced by the purchase."""
    first_new = len(simulation.get_log())
    simulation.recruit_helicopter()
    return simulation, simulation.get_log()[first_new:]
