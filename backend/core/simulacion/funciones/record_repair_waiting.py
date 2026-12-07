if __package__.startswith("backend."):
    from ...reparacion.funciones.missing_engineers import missing_engineers
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
else:
    from core.reparacion.funciones.missing_engineers import missing_engineers
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind


def record_repair_waiting(simulation, time: float, available: int, unreachable: bool) -> None:
    """Record that queued bridges cannot be repaired yet.

    Receives:
        simulation: Simulation.
        time: current instant.
        available: engineers waiting at the base.
        unreachable: True when engineers are enough but no queued bridge can
            be reached on foot right now.
    Returns:
        None.
    How it works:
        The entry carries the queue, how many engineers there are and how
        many are missing (``missing_engineers``), so the interface can tell
        the player what to buy.
    """
    repairs = simulation.get_repairs()
    needed = repairs.get_settings().crew_size
    queued = [bridge.get_id() for bridge in repairs.queued_bridges()]
    simulation.get_log().record(LogEntry(time, LogKind.REPAIR_WAITING, {
        "queued": queued,
        "available": available,
        "needed": needed,
        "missing": 0 if unreachable else missing_engineers(len(queued), available, needed),
        "unreachable": unreachable,
    }))
