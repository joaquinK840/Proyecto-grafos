if __package__.startswith("backend."):
    from .finish_repair_job import finish_repair_job
else:
    from core.simulacion.funciones.finish_repair_job import finish_repair_job


def arrive_back_at_base(simulation, trip, vertex, time: float) -> None:
    """A crew is back at the base after rebuilding a bridge.

    Receives:
        simulation: Simulation.
        trip: completed REPAIR_RETURN Trip (carries the job id).
        vertex: the base (unused).
        time: arrival instant.
    Returns:
        None.
    How it works:
        Delegates to ``finish_repair_job``: the engineers become available
        and the next queued bridge is dispatched if possible.
    """
    job = simulation.get_repairs().get_jobs().find(trip.get_job_id())
    if job is not None:
        finish_repair_job(simulation, job, time)
