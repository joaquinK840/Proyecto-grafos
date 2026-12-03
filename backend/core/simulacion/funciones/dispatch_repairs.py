if __package__.startswith("backend."):
    from ...arista.GE.travel_mode import TravelMode
    from ...reparacion.funciones.missing_engineers import missing_engineers
    from ...reparacion.funciones.next_repairable import next_repairable
    from ...reparacion.repair_job import RepairJob
    from ...traslado.trip import Trip
    from ...traslado.trip_purpose import TripPurpose
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from .schedule_trip_arrival import schedule_trip_arrival
    from .start_repair_work import start_repair_work
else:
    from core.arista.GE.travel_mode import TravelMode
    from core.reparacion.funciones.missing_engineers import missing_engineers
    from core.reparacion.funciones.next_repairable import next_repairable
    from core.reparacion.repair_job import RepairJob
    from core.traslado.trip import Trip
    from core.traslado.trip_purpose import TripPurpose
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.schedule_trip_arrival import schedule_trip_arrival
    from core.simulacion.funciones.start_repair_work import start_repair_work


def dispatch_repairs(simulation, time: float) -> list:
    """Send crews of engineers to the queued bridges, in order of arrival.

    Receives:
        simulation: Simulation with the repair queue, the engineers and the
            settings (crew size N).
        time: current instant (departure of the crews).
    Returns:
        list[RepairJob]: the repairs dispatched now.
    How it works:
        Team decision for point 8: repairs are automatic and follow the
        order in which bridges fell (FIFO queue). While the queue has a
        bridge and at least N engineers wait at the base:
          1. ``next_repairable`` takes the first queued bridge that can be
             reached on foot (and the end where the crew works);
          2. the first N available engineers (by id) form the crew and a
             RepairJob is created;
          3. if the site is the base the work starts at once; otherwise the
             crew walks there together (FOOT trip REPAIR_OUTBOUND), reusing
             the routing, recalculation and stops of the ground transport.
        When bridges are still queued but fewer than N engineers wait, or
        none of the queued bridges can be reached, a REPAIR_WAITING entry
        tells how many engineers are missing. It is called when a bridge
        falls, when an engineer is bought and when a crew comes back, so
        it never floods the log. Complexity per dispatched crew
        O(E log E + q · (V + E) log V).
    """
    settings = simulation.get_repair_settings()
    pending = simulation.get_repair_queue()
    base = simulation.get_elevated().get_base()
    dispatched = []
    while not pending.is_empty():
        idle = sorted((e for e in simulation.get_engineers() if e.is_available()),
                      key=lambda engineer: engineer.get_id())
        if len(idle) < settings.crew_size:
            _record_waiting(simulation, time, len(idle), unreachable=False)
            break
        found = next_repairable(pending, simulation.get_elevated(), base.get_id())
        if found is None:
            _record_waiting(simulation, time, len(idle), unreachable=True)
            break
        bridge, site, route = found
        job = RepairJob(simulation.next_job_id(), bridge, site, idle[:settings.crew_size])
        simulation.register_job(job)
        dispatched.append(job)
        _launch(simulation, job, base, route, time)
    return dispatched


def _launch(simulation, job, base, route, time: float) -> None:
    """Start the walk of a crew (or its work when the bridge touches the base).

    Receives:
        simulation: Simulation.
        job: new RepairJob.
        base: VertexGE of the base.
        route: walking PathResult to the site, or None when the site is the base.
        time: departure instant.
    Returns:
        None.
    """
    crew_ids = [engineer.get_id() for engineer in job.get_engineers()]
    arrival = time
    if route is not None:
        for engineer in job.get_engineers():
            engineer.depart()
        trip = Trip(simulation.next_trip_id(), TravelMode.FOOT, job.get_engineers(), base,
                    job.get_site(), route, TripPurpose.REPAIR_OUTBOUND, job.get_id())
        trip.start_leg(time)
        simulation.register_trip(trip)
        schedule_trip_arrival(simulation, trip)
        job.set_trip(trip.get_id())
        arrival = trip.get_estimated_arrival()
    simulation.record(LogEntry(time, LogKind.REPAIR_DISPATCHED, {
        "job_id": job.get_id(),
        "bridge_id": job.get_bridge().get_id(),
        "site": job.get_site().get_id(),
        "engineer_ids": crew_ids,
        "route": [] if route is None else [vertex.get_id() for vertex in route.vertices],
        "arrival_time": arrival,
    }))
    if route is None:
        start_repair_work(simulation, job, time)


def _record_waiting(simulation, time: float, available: int, unreachable: bool) -> None:
    """Record that queued bridges cannot be repaired yet.

    Receives:
        simulation: Simulation.
        time: current instant.
        available: engineers waiting at the base.
        unreachable: True when engineers are enough but no queued bridge can
            be reached on foot right now.
    Returns:
        None.
    """
    needed = simulation.get_repair_settings().crew_size
    queued = [bridge.get_id() for bridge in simulation.get_queued_bridges()]
    simulation.record(LogEntry(time, LogKind.REPAIR_WAITING, {
        "queued": queued,
        "available": available,
        "needed": needed,
        "missing": 0 if unreachable else missing_engineers(len(queued), available, needed),
        "unreachable": unreachable,
    }))
