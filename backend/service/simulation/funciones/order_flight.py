if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
    from .collect_new_entries import collect_new_entries
else:
    from core.simulacion.simulation import Simulation
    from service.simulation.funciones.collect_new_entries import collect_new_entries


def order_flight(simulation: Simulation, helicopter_id: str, origin_id: str,
                 destination_id: str, soldier_ids: list) -> tuple:
    """Authorize a helicopter operation.

    Receives:
        simulation: confrontation in SETUP or RUNNING.
        helicopter_id: aircraft to use.
        origin_id: pickup position.
        destination_id: tower chosen for the soldiers.
        soldier_ids: soldiers to carry (1 to 4).
    Returns:
        tuple[Simulation, list[LogEntry]]: the simulation and the entries
        the authorization produced.
    How it works:
        Delegates to ``Simulation.order_flight`` (a rejected request changes
        nothing) through ``collect_new_entries``.
    """
    return collect_new_entries(simulation, lambda: simulation.order_flight(
        helicopter_id, origin_id, destination_id, soldier_ids))
