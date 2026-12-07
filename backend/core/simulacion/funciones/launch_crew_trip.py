if __package__.startswith("backend."):
    from ...arista.GE.travel_mode import TravelMode
    from ...traslado.trip import Trip
    from .launch_trip import launch_trip
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.traslado.trip import Trip
    from core.simulacion.funciones.launch_trip import launch_trip


def launch_crew_trip(simulation, job, origin, destination, route, purpose, time: float):
    """Make a repair crew walk (to its bridge or back to the base).

    Receives:
        simulation: Simulation.
        job: RepairJob of the crew.
        origin: VertexGE where the crew stands.
        destination: VertexGE where it goes.
        route: walking PathResult between them.
        purpose: TripPurpose (REPAIR_OUTBOUND or REPAIR_RETURN).
        time: departure instant.
    Returns:
        Trip: the crew trip, already on its way.
    How it works:
        Engineers only walk (team decision), so the trip is always FOOT. The
        crew leaves, ``launch_trip`` starts it like any other trip and the
        job remembers which trip is its walk.
    """
    for engineer in job.get_engineers():
        engineer.depart()
    trip = Trip(simulation.get_ids().next("trip"), TravelMode.FOOT, job.get_engineers(),
                origin, destination, route, purpose, job.get_id())
    launch_trip(simulation, trip, time)
    job.set_trip(trip.get_id())
    return trip
