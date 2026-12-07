if __package__.startswith("backend."):
    from ...arista.GE.funciones.apply_crossing_wear import apply_crossing_wear
    from ...traslado.funciones.continue_trip import continue_trip
    from ...traslado.trip_purpose import TripPurpose
    from ...traslado.trip_step import TripStep
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..scheduled_event import ScheduledEvent
    from .arrive_back_at_base import arrive_back_at_base
    from .arrive_repair_site import arrive_repair_site
    from .arrive_transport import arrive_transport
    from .on_bridge_destroyed import on_bridge_destroyed
    from .schedule_trip_arrival import schedule_trip_arrival
else:
    from core.arista.GE.funciones.apply_crossing_wear import apply_crossing_wear
    from core.traslado.funciones.continue_trip import continue_trip
    from core.traslado.trip_purpose import TripPurpose
    from core.traslado.trip_step import TripStep
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.scheduled_event import ScheduledEvent
    from core.simulacion.funciones.arrive_back_at_base import arrive_back_at_base
    from core.simulacion.funciones.arrive_repair_site import arrive_repair_site
    from core.simulacion.funciones.arrive_transport import arrive_transport
    from core.simulacion.funciones.on_bridge_destroyed import on_bridge_destroyed
    from core.simulacion.funciones.schedule_trip_arrival import schedule_trip_arrival


# Trip purpose -> what happens at its destination. A new kind of trip is a
# new row.
_ARRIVAL_BY_PURPOSE = {
    TripPurpose.TRANSPORT: arrive_transport,
    TripPurpose.REPAIR_OUTBOUND: arrive_repair_site,
    TripPurpose.REPAIR_RETURN: arrive_back_at_base,
}


def handle_troop_arrival(simulation, event: ScheduledEvent) -> None:
    """Process a ground trip reaching the end of an edge.

    Receives:
        simulation: running Simulation.
        event: the TROOP_ARRIVAL taken from the agenda; ``subject_id`` is
            the trip id and ``time`` the exact arrival instant.
    Returns:
        None.
    How it works:
        1. Completes the edge (the trip stands at its next vertex).
        2. Bridge wear (point 8): a motorcycle that finished crossing a
           bridge takes one point of resistance (``apply_crossing_wear``);
           if it reached zero the bridge is destroyed, queued for repair
           and a crew is dispatched if possible.
        3. At the destination the trip is completed and forgotten, and what
           happens depends on its purpose: soldiers occupy their tower or
           position, a crew starts repairing, or a crew is back at the base.
        4. At an intermediate vertex: ``continue_trip`` keeps the route,
           recalculates it if an edge is no longer available, or stops the
           trip when no route exists (point 7). Reroutes and stops are
           recorded; a moving trip gets its next arrival scheduled.
    """
    trip = simulation.get_trips().find(event.subject_id)
    if trip is None:
        return
    time = event.time
    edge = trip.get_edge()
    vertex = trip.finish_leg()
    if apply_crossing_wear(edge, trip.get_mode()):
        on_bridge_destroyed(simulation, edge, trip, time)

    if trip.is_at_destination():
        trip.complete()
        simulation.get_trips().drop(trip.get_id())
        _ARRIVAL_BY_PURPOSE[trip.get_purpose()](simulation, trip, vertex, time)
        return

    step = continue_trip(trip, simulation.get_elevated(), time)
    if step is TripStep.STALLED:
        simulation.get_log().record(LogEntry(time, LogKind.TRANSPORT_STALLED, {
            "trip_id": trip.get_id(),
            "vertex": vertex.get_id(),
            "destination": trip.get_destination().get_id(),
        }))
        return
    if step is TripStep.REROUTED:
        simulation.get_log().record(LogEntry(time, LogKind.TRANSPORT_REROUTED, {
            "trip_id": trip.get_id(),
            "vertex": vertex.get_id(),
            "route": trip.get_route_ids(),
            "arrival_time": trip.get_estimated_arrival(),
        }))
    schedule_trip_arrival(simulation, trip)
