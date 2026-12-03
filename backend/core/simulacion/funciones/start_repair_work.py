if __package__.startswith("backend."):
    from ..event_kind import EventKind
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..scheduled_event import ScheduledEvent
else:
    from core.simulacion.event_kind import EventKind
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.scheduled_event import ScheduledEvent


def start_repair_work(simulation, job, time: float) -> None:
    """Put a crew to work on its bridge.

    Receives:
        simulation: Simulation that owns the clock and the settings.
        job: RepairJob whose crew is at the site.
        time: instant the work starts.
    Returns:
        None.
    How it works:
        "Tras el tiempo de reconstrucción configurable, el puente recuperará
        su resistencia máxima" (point 8): the crew works for
        ``rebuild_time`` seconds from its arrival, so a BRIDGE_REBUILT event
        (carrying the job id) is scheduled at time + rebuild_time. The
        engineers stay REPAIRING at the site meanwhile. O(log n).
    """
    rebuild_at = time + simulation.get_repair_settings().rebuild_time
    for engineer in job.get_engineers():
        engineer.start_repair(job.get_site().get_id())
    job.start_work(rebuild_at)
    simulation.get_clock().schedule(ScheduledEvent(rebuild_at, EventKind.BRIDGE_REBUILT, job.get_id()))
    simulation.record(LogEntry(time, LogKind.REPAIR_STARTED, {
        "job_id": job.get_id(),
        "bridge_id": job.get_bridge().get_id(),
        "site": job.get_site().get_id(),
        "engineer_ids": [engineer.get_id() for engineer in job.get_engineers()],
        "rebuild_at": rebuild_at,
    }))
