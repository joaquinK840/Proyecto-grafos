if __package__.startswith("backend."):
    from ...arista.GE.travel_mode import TravelMode
    from ...grafo.grafoCommon.path_result import PathResult
    from ...traslado.funciones.find_ground_route import find_ground_route
    from ...traslado.trip import Trip
    from ...traslado.trip_purpose import TripPurpose
    from .finish_repair_job import finish_repair_job
    from .launch_crew_trip import launch_crew_trip
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.grafo.grafoCommon.path_result import PathResult
    from core.traslado.funciones.find_ground_route import find_ground_route
    from core.traslado.trip import Trip
    from core.traslado.trip_purpose import TripPurpose
    from core.simulacion.funciones.finish_repair_job import finish_repair_job
    from core.simulacion.funciones.launch_crew_trip import launch_crew_trip


def send_crew_home(simulation, job, time: float) -> None:
    """Send a crew back to the base once its bridge is rebuilt.

    Receives:
        simulation: Simulation.
        job: RepairJob that just finished its work.
        time: instant the bridge was rebuilt.
    Returns:
        None.
    How it works:
        The engineers "salen desde la base" and only walk, so they walk back
        to be available for the next bridge:
          - site at the base: the crew is already home;
          - a walking route exists: ``launch_crew_trip`` starts the return;
          - no route right now: a trip is created standing at the site and
            STALLED, so ``retry_stalled_trips`` resumes it when the
            connectivity changes, like any other stopped trip.
    """
    job.start_return()
    site, base = job.get_site(), simulation.get_base()
    if site is base:
        finish_repair_job(simulation, job, time)
        return
    route = find_ground_route(simulation.get_elevated(), site.get_id(), base.get_id(),
                              TravelMode.FOOT)
    if route is not None:
        launch_crew_trip(simulation, job, site, base, route, TripPurpose.REPAIR_RETURN, time)
        return
    for engineer in job.get_engineers():
        engineer.depart()
    trip = Trip(simulation.get_ids().next("trip"), TravelMode.FOOT, job.get_engineers(), site,
                base, PathResult(vertices=[site], edges=[], cost=0.0),
                TripPurpose.REPAIR_RETURN, job.get_id())
    trip.stall()
    simulation.get_trips().add(trip)
    job.set_trip(trip.get_id())
