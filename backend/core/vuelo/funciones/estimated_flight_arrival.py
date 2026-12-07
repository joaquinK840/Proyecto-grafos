if __package__.startswith("backend."):
    from .leg_duration import leg_duration
else:
    from core.vuelo.funciones.leg_duration import leg_duration


def estimated_flight_arrival(leg, pending_stops: list, speed: float):
    """Return when a helicopter operation ends if nothing changes.

    Receives:
        leg: Leg being flown, or None when the helicopter stands.
        pending_stops: FlightStop list still to visit after that leg.
        speed: constant speed of the aircraft.
    Returns:
        Optional[float]: arrival of the current leg plus the duration of
        every pending leg, or None when it is not flying.
    How it works:
        Walks the pending stops from the end of the current leg and adds
        ``leg_duration`` for each one. O(s) for s pending stops.
    """
    if leg is None:
        return None
    total = leg.arrival
    position = leg.target
    for stop in pending_stops:
        total += leg_duration(position, stop.vertex, speed)
        position = stop.vertex
    return total
