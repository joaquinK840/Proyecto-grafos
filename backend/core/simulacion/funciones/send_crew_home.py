if __package__.startswith("backend."):
    from ...arista.GE.travel_mode import TravelMode
    from ...grafo.grafoCommon.path_result import PathResult
    from ...traslado.funciones.find_ground_route import find_ground_route
    from ...traslado.trip import Trip
    from ...traslado.trip_purpose import TripPurpose
    from .finish_repair_job import finish_repair_job
    from .schedule_trip_arrival import schedule_trip_arrival
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.grafo.grafoCommon.path_result import PathResult
    from core.traslado.funciones.find_ground_route import find_ground_route
    from core.traslado.trip import Trip
    from core.traslado.trip_purpose import TripPurpose
    from core.simulacion.funciones.finish_repair_job import finish_repair_job
    from core.simulacion.funciones.schedule_trip_arrival import schedule_trip_arrival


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
        (FOOT trip REPAIR_RETURN) to be available for the next bridge:
          - site at the base: the crew is already home;
          - a walking route exists: the trip starts and its arrival is
            scheduled;
          - no route right now: the trip is created standing at the site
            and STALLED, so ``retry_stalled_trips`` resumes it when the
            connectivity changes, like any other stopped trip.
    """
    job.start_return()
    site = job.get_site()
    base = simulation.get_elevated().get_base()
    if site is base:
        finish_repair_job(simulation, job, time)
        return
    route = find_ground_route(simulation.get_elevated(), site.get_id(), base.get_id(), TravelMode.FOOT)
    standing = PathResult(vertices=[site], edges=[], cost=0.0)
    for engineer in job.get_engineers():
        engineer.depart()
    trip = Trip(simulation.next_trip_id(), TravelMode.FOOT, job.get_engineers(), site, base,
                route if route is not None else standing, TripPurpose.REPAIR_RETURN, job.get_id())
    simulation.register_trip(trip)
    job.set_trip(trip.get_id())
    if route is None:
        trip.stall()
        return
    trip.start_leg(time)
    schedule_trip_arrival(simulation, trip)
