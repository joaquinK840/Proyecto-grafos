if __package__.startswith("backend."):
    from ....core.simulacion.simulation import Simulation
    from ....core.arista.GE.travel_mode import TravelMode
    from .collect_new_entries import collect_new_entries
else:
    from core.simulacion.simulation import Simulation
    from core.arista.GE.travel_mode import TravelMode
    from service.simulation.funciones.collect_new_entries import collect_new_entries


def order_transport(simulation: Simulation, origin_id: str, destination_id: str,
                    mode: TravelMode, soldier_ids: list) -> tuple:
    """Send soldiers by ground between two GE positions.

    Receives:
        simulation: confrontation in SETUP or RUNNING.
        origin_id: position where the soldiers are.
        destination_id: position where they go.
        mode: FOOT or MOTO.
        soldier_ids: soldiers to move.
    Returns:
        tuple[Simulation, list[LogEntry]]: the simulation and the entries
        the order produced.
    How it works:
        Delegates to ``Simulation.order_transport`` (a rejected request
        changes nothing) through ``collect_new_entries``.
    """
    return collect_new_entries(simulation, lambda: simulation.order_transport(
        origin_id, destination_id, mode, soldier_ids))
