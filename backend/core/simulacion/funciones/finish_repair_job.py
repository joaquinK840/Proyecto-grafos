if __package__.startswith("backend."):
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from .dispatch_repairs import dispatch_repairs
else:
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.dispatch_repairs import dispatch_repairs


def finish_repair_job(simulation, job, time: float) -> None:
    """Close a repair whose crew is back at the base.

    Receives:
        simulation: Simulation.
        job: RepairJob in RETURNING stage.
        time: instant the crew reaches the base.
    Returns:
        None.
    How it works:
        The engineers become available at the base, the job is forgotten
        and the queue is checked again: the same crew can take the next
        destroyed bridge at once (the delay is only the way back).
    """
    base_id = simulation.get_elevated().get_base().get_id()
    for engineer in job.get_engineers():
        engineer.back_at_base(base_id)
    simulation.drop_job(job.get_id())
    simulation.record(LogEntry(time, LogKind.ENGINEERS_RETURNED, {
        "job_id": job.get_id(),
        "bridge_id": job.get_bridge().get_id(),
        "engineer_ids": [engineer.get_id() for engineer in job.get_engineers()],
    }))
    dispatch_repairs(simulation, time)
