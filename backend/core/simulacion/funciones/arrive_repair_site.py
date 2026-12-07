if __package__.startswith("backend."):
    from .start_repair_work import start_repair_work
else:
    from core.simulacion.funciones.start_repair_work import start_repair_work


def arrive_repair_site(simulation, trip, vertex, time: float) -> None:
    """A crew reaches the destroyed bridge it was sent to.

    Receives:
        simulation: Simulation.
        trip: completed REPAIR_OUTBOUND Trip (carries the job id).
        vertex: end of the bridge (unused, the job knows its site).
        time: arrival instant, when the work starts.
    Returns:
        None.
    How it works:
        Delegates to ``start_repair_work``: the reconstruction time counts
        from the crew arrival.
    """
    job = simulation.get_repairs().get_jobs().find(trip.get_job_id())
    if job is not None:
        start_repair_work(simulation, job, time)
