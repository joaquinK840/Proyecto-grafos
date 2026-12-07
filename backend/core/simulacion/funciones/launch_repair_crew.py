if __package__.startswith("backend."):
    from ...traslado.trip_purpose import TripPurpose
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from .launch_crew_trip import launch_crew_trip
    from .start_repair_work import start_repair_work
else:
    from core.traslado.trip_purpose import TripPurpose
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.launch_crew_trip import launch_crew_trip
    from core.simulacion.funciones.start_repair_work import start_repair_work


def launch_repair_crew(simulation, job, route, time: float) -> None:
    """Send a new crew from the base to its destroyed bridge.

    Receives:
        simulation: Simulation.
        job: new RepairJob.
        route: walking PathResult to the site, or None when the site is the
            base itself.
        time: departure instant.
    Returns:
        None.
    How it works:
        With a route, the crew walks there (``launch_crew_trip``); when the
        bridge touches the base, the work starts at once. Either way the
        dispatch is recorded with the crew, the route and the arrival.
    """
    arrival = time
    if route is not None:
        trip = launch_crew_trip(simulation, job, simulation.get_base(), job.get_site(), route,
                                TripPurpose.REPAIR_OUTBOUND, time)
        arrival = trip.get_estimated_arrival()
    simulation.get_log().record(LogEntry(time, LogKind.REPAIR_DISPATCHED, {
        "job_id": job.get_id(),
        "bridge_id": job.get_bridge().get_id(),
        "site": job.get_site().get_id(),
        "engineer_ids": job.get_engineer_ids(),
        "route": [] if route is None else [vertex.get_id() for vertex in route.vertices],
        "arrival_time": arrival,
    }))
    if route is None:
        start_repair_work(simulation, job, time)
