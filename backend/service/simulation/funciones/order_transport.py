if __package__.startswith("backend."):
    from ....core.arista.GE.travel_mode import TravelMode
    from ....core.simulacion.simulation import Simulation
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.simulacion.simulation import Simulation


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
        tuple[Simulation, list[LogEntry]]: the same simulation, with the new
        transport, and the log entries the order produced.
    How it works:
        Delegates to ``Simulation.order_transport`` (core checks of point 7;
        a rejected request changes nothing).
    """
    first_new = len(simulation.get_log())
    simulation.order_transport(origin_id, destination_id, mode, soldier_ids)
    return simulation, simulation.get_log()[first_new:]
