if __package__.startswith("backend."):
    from ..log_kind import LogKind
    from .close_flight import close_flight
else:
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.close_flight import close_flight


def arrive_flight_base(simulation, flight, stop, time: float) -> None:
    """The helicopter is back at the base and the operation ends.

    Receives:
        simulation: Simulation.
        flight: Flight being served.
        stop: BASE FlightStop with the soldiers that found no place.
        time: landing instant.
    Returns:
        None.
    How it works:
        "Si no es posible ubicar a todos, regresarán a la base" and the
        return belongs to the same operation (point 9): the remaining
        soldiers get off, the flight is completed and ``close_flight`` ends
        it (one cost, one use).
    """
    returned = flight.unload(stop.soldier_ids)
    flight.finish()
    close_flight(simulation, flight, returned, time, LogKind.FLIGHT_COMPLETED, {})
