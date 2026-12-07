if __package__.startswith("backend."):
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from .depart_soldier import depart_soldier
else:
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.depart_soldier import depart_soldier


def arrive_pickup(simulation, flight, stop, time: float) -> None:
    """The helicopter reaches the pickup and the passengers board.

    Receives:
        simulation: Simulation.
        flight: Flight being served.
        stop: PICKUP FlightStop.
        time: landing instant.
    Returns:
        None.
    How it works:
        Each passenger is released from its flight booking and leaves its
        place (``depart_soldier``: from a tower it stops attacking). If the
        pickup is a tower, the places reserved for this same flight become
        effective now that the group has left. Then everyone boards.
    """
    for soldier in flight.get_passengers():
        soldier.release_flight_reservation()
        depart_soldier(simulation, soldier)
    tower = simulation.find_tower(stop.vertex.get_id())
    if tower is not None:
        tower.activate_departure_reservations(flight.get_id())
    flight.board()
    simulation.get_log().record(LogEntry(time, LogKind.FLIGHT_PICKUP, {
        "flight_id": flight.get_id(),
        "origin": stop.vertex.get_id(),
        "soldier_ids": [soldier.get_id() for soldier in flight.get_onboard_soldiers()],
    }))
