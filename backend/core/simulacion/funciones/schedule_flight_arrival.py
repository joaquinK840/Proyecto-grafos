if __package__.startswith("backend."):
    from ..event_kind import EventKind
    from ..scheduled_event import ScheduledEvent
else:
    from core.simulacion.event_kind import EventKind
    from core.simulacion.scheduled_event import ScheduledEvent


def schedule_flight_arrival(simulation, flight, time: float) -> None:
    """Take off towards the next stop of a flight and put its landing in the agenda.

    Receives:
        simulation: Simulation that owns the clock.
        flight: Flight standing at a stop (or at the base before starting).
        time: departure instant.
    Returns:
        None.
    How it works:
        ``Flight.next_leg`` starts the straight leg to the next stop; a
        FLIGHT_ARRIVAL carrying the flight id is scheduled at its exact
        arrival. Shared by the authorization and every intermediate stop, as
        ``schedule_trip_arrival`` is for ground trips. O(log n).
    """
    flight.next_leg(time)
    simulation.get_clock().schedule(
        ScheduledEvent(flight.get_arrival_time(), EventKind.FLIGHT_ARRIVAL, flight.get_id())
    )
