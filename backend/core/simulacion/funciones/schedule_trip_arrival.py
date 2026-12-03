if __package__.startswith("backend."):
    from ..event_kind import EventKind
    from ..scheduled_event import ScheduledEvent
else:
    from core.simulacion.event_kind import EventKind
    from core.simulacion.scheduled_event import ScheduledEvent


def schedule_trip_arrival(simulation, trip) -> None:
    """Put the end of the current edge of a transport in the agenda.

    Receives:
        simulation: Simulation that owns the clock.
        trip: Trip that just entered an edge.
    Returns:
        None.
    How it works:
        Schedules a TROOP_ARRIVAL at the exact arrival time of the edge
        (departure + time of the mode), carrying the trip id so the handler
        knows which transport arrived. Shared by the order, the arrival at
        an intermediate vertex and the retry of a stopped transport.
        O(log n) in the agenda.
    """
    simulation.get_clock().schedule(
        ScheduledEvent(trip.get_arrival_time(), EventKind.TROOP_ARRIVAL, trip.get_id())
    )
