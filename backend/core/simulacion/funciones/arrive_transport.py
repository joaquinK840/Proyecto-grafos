if __package__.startswith("backend."):
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from .land_soldiers import land_soldiers
else:
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.land_soldiers import land_soldiers


def arrive_transport(simulation, trip, vertex, time: float) -> None:
    """Finish a soldier transport at its destination (point 7).

    Receives:
        simulation: Simulation.
        trip: completed TRANSPORT Trip.
        vertex: VertexGE of the destination tower.
        time: arrival instant.
    Returns:
        None.
    How it works:
        ``land_soldiers`` puts them in the tower (they attack from the next
        combat update; a transport always ends at a built tower, checked by
        ``validate_transport_request``) and the arrival is recorded.
    """
    soldiers = trip.get_units()
    land_soldiers(simulation, soldiers, vertex, time)
    simulation.get_log().record(LogEntry(time, LogKind.TRANSPORT_COMPLETED, {
        "trip_id": trip.get_id(),
        "destination": vertex.get_id(),
        "soldier_ids": [soldier.get_id() for soldier in soldiers],
    }))
