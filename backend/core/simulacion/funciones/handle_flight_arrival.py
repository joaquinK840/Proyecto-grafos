if __package__.startswith("backend."):
    from ...vuelo.flight_stop import FlightStopKind
    from ..scheduled_event import ScheduledEvent
    from .arrive_flight_base import arrive_flight_base
    from .arrive_flight_tower import arrive_flight_tower
    from .arrive_pickup import arrive_pickup
    from .schedule_flight_arrival import schedule_flight_arrival
else:
    from core.vuelo.flight_stop import FlightStopKind
    from core.simulacion.scheduled_event import ScheduledEvent
    from core.simulacion.funciones.arrive_flight_base import arrive_flight_base
    from core.simulacion.funciones.arrive_flight_tower import arrive_flight_tower
    from core.simulacion.funciones.arrive_pickup import arrive_pickup
    from core.simulacion.funciones.schedule_flight_arrival import schedule_flight_arrival


# Kind of stop -> what happens when the helicopter lands there. A new kind of
# stop is a new row.
_ARRIVAL_BY_STOP_KIND = {
    FlightStopKind.PICKUP: arrive_pickup,
    FlightStopKind.TOWER: arrive_flight_tower,
    FlightStopKind.BASE: arrive_flight_base,
}


def handle_flight_arrival(simulation, event: ScheduledEvent) -> None:
    """Process a helicopter landing at a stop of its itinerary.

    Receives:
        simulation: running Simulation.
        event: the FLIGHT_ARRIVAL taken from the agenda; ``subject_id`` is
            the flight id and ``time`` the exact landing instant.
    Returns:
        None.
    How it works:
        Completes the leg, runs what that kind of stop does (pickup, tower
        unloading or return to the base) and, unless the operation just
        ended at the base, takes off towards the next stop.
    """
    flight = simulation.get_fleet().get_flights().find(event.subject_id)
    if flight is None:
        return
    stop = flight.finish_leg()
    _ARRIVAL_BY_STOP_KIND[stop.kind](simulation, flight, stop, event.time)
    if stop.kind is not FlightStopKind.BASE:
        schedule_flight_arrival(simulation, flight, event.time)
