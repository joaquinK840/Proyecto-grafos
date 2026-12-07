if __package__.startswith("backend."):
    from ..log_entry import LogEntry
else:
    from core.simulacion.log_entry import LogEntry


def close_flight(simulation, flight, returned: list, time: float, log_kind, details: dict) -> None:
    """End a helicopter operation (normally or because the game ended).

    Receives:
        simulation: Simulation.
        flight: Flight to close.
        returned: soldiers that end the operation at the base.
        time: closing instant.
        log_kind: FLIGHT_COMPLETED or FLIGHT_CANCELLED.
        details: extra log data (for example the cancellation reason).
    Returns:
        None.
    How it works:
        The single closing flow of point 9: the returned soldiers stand at
        the base, the aircraft is back at the base and free, the reserved
        cost is charged (one fixed cost per operation), the flight is
        forgotten and the end is recorded with the uses left.
    """
    base = simulation.get_base()
    for soldier in returned:
        soldier.stand_at(base.get_id(), True)
    helicopter = flight.get_helicopter()
    helicopter.finish_flight(base)
    simulation.get_budget().commit_reservation(helicopter.get_flight_cost())
    simulation.get_fleet().get_flights().drop(flight.get_id())
    simulation.get_log().record(LogEntry(time, log_kind, {
        "flight_id": flight.get_id(),
        "helicopter_id": helicopter.get_id(),
        "returned_soldier_ids": [soldier.get_id() for soldier in returned],
        "cost": helicopter.get_flight_cost(),
        "uses_remaining": helicopter.get_uses_remaining(),
        **details,
    }))
