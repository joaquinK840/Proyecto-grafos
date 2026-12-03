if __package__.startswith("backend."):
    from ...traslado.funciones.continue_trip import continue_trip
    from ...traslado.trip_status import TripStatus
    from ...traslado.trip_step import TripStep
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..simulation_status import SimulationStatus
    from .schedule_trip_arrival import schedule_trip_arrival
else:
    from core.traslado.funciones.continue_trip import continue_trip
    from core.traslado.trip_status import TripStatus
    from core.traslado.trip_step import TripStep
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.simulation_status import SimulationStatus
    from core.simulacion.funciones.schedule_trip_arrival import schedule_trip_arrival


def retry_stalled_trips(simulation, time: float) -> list:
    """Retry every transport stopped for lack of a route.

    Receives:
        simulation: Simulation in SETUP or RUNNING state.
        time: current time (departure of the resumed transports).
    Returns:
        list[Trip]: transports that found a route and moved again.
    How it works:
        Point 7: stopped soldiers "podrán reanudar el traslado cuando se
        restablezca la conectividad", and point 8 asks to retry when a
        connectivity change happens. For each STALLED trip, in order of
        creation, ``continue_trip`` checks its pending route or searches a
        new one from its vertex; if it is still stalled nothing changes,
        otherwise its arrival is scheduled and a TRANSPORT_RESUMED entry is
        recorded. Called today by ``Simulation.retry_stalled_trips``; the
        bridge reconstruction of point 8 will call it.
        Complexity O(s · (V + E) log V) for s stalled transports.
    Raises:
        SimulationStateError: if the confrontation already ended.
    """
    simulation.require_status(SimulationStatus.SETUP, SimulationStatus.RUNNING)
    resumed = []
    for trip in simulation.get_trips():
        if trip.get_status() is not TripStatus.STALLED:
            continue
        if continue_trip(trip, simulation.get_elevated(), time) is TripStep.STALLED:
            continue
        schedule_trip_arrival(simulation, trip)
        simulation.record(LogEntry(time, LogKind.TRANSPORT_RESUMED, {
            "trip_id": trip.get_id(),
            "vertex": trip.get_current_vertex().get_id(),
            "route": trip.get_route_ids(),
            "arrival_time": trip.get_estimated_arrival(),
        }))
        resumed.append(trip)
    return resumed
