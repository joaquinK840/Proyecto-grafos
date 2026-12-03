if __package__.startswith("backend."):
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..scheduled_event import ScheduledEvent
    from .retry_stalled_trips import retry_stalled_trips
    from .send_crew_home import send_crew_home
else:
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.scheduled_event import ScheduledEvent
    from core.simulacion.funciones.retry_stalled_trips import retry_stalled_trips
    from core.simulacion.funciones.send_crew_home import send_crew_home


def handle_bridge_rebuilt(simulation, event: ScheduledEvent) -> None:
    """Process the end of the work on a bridge.

    Receives:
        simulation: running Simulation.
        event: the BRIDGE_REBUILT taken from the agenda; ``subject_id`` is
            the repair job and ``time`` the instant the work ends.
    Returns:
        None.
    How it works:
        1. The bridge recovers its maximum resistance and is available again
           ("recuperará su resistencia máxima y volverá a quedar
           habilitado", point 8).
        2. It is a connectivity change, so every stopped trip retries now
           ("los soldados detenidos ... deberán reintentar el
           desplazamiento", point 8).
        3. The crew walks back to the base.
    """
    job = simulation.find_job(event.subject_id)
    if job is None:
        return
    bridge = job.get_bridge()
    bridge.rebuild()
    simulation.record(LogEntry(event.time, LogKind.BRIDGE_REBUILT, {
        "bridge_id": bridge.get_id(),
        "job_id": job.get_id(),
        "resistance": bridge.get_current_resistance(),
        "engineer_ids": [engineer.get_id() for engineer in job.get_engineers()],
    }))
    retry_stalled_trips(simulation, event.time)
    send_crew_home(simulation, job, event.time)
