if __package__.startswith("backend."):
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from .land_soldiers import land_soldiers
else:
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.land_soldiers import land_soldiers


def arrive_flight_tower(simulation, flight, stop, time: float) -> None:
    """The helicopter unloads the soldiers planned for a tower.

    Receives:
        simulation: Simulation.
        flight: Flight being served.
        stop: TOWER FlightStop with the soldiers assigned to it.
        time: landing instant.
    Returns:
        None.
    How it works:
        "Al llegar a una torre, desembarcará tantos soldados como admita la
        capacidad libre, considerando las reservas" (point 9): the places
        were reserved when the flight was authorized, so the assigned
        soldiers land with ``land_soldiers`` and attack from the next combat
        update.
    """
    land_soldiers(simulation, flight.unload(stop.soldier_ids), stop.vertex, time)
    simulation.get_log().record(LogEntry(time, LogKind.FLIGHT_DISTRIBUTION, {
        "flight_id": flight.get_id(),
        "tower_id": stop.vertex.get_id(),
        "soldier_ids": list(stop.soldier_ids),
    }))
