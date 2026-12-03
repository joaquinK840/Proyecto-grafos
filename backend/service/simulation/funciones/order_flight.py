if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
else:
    from core.simulacion.simulation import Simulation


def order_flight(simulation: Simulation, helicopter_id: str, origin_id: str,
                 destination_id: str, soldier_ids: list) -> tuple:
    """Authorize one helicopter operation and return its new log entries."""
    first_new = len(simulation.get_log())
    simulation.order_flight(helicopter_id, origin_id, destination_id, soldier_ids)
    return simulation, simulation.get_log()[first_new:]
