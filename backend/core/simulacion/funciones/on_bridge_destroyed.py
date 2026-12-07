if __package__.startswith("backend."):
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from .dispatch_repairs import dispatch_repairs
else:
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.funciones.dispatch_repairs import dispatch_repairs


def on_bridge_destroyed(simulation, bridge, trip, time: float) -> None:
    """React to a bridge that has just collapsed.

    Receives:
        simulation: Simulation.
        bridge: EdgeGE whose resistance reached zero.
        trip: Trip whose motorcycle finished crossing it, or None when the
            bridge fell for another reason.
        time: instant of the collapse.
    Returns:
        None.
    How it works:
        Records why it fell, puts the bridge at the back of the repair
        queue ("por orden de llegada") and tries to dispatch a crew right
        away. From now on it is unavailable, so no new crossing starts and
        every search ignores it; trips already on it finish (point 8), and
        trips that planned to use it recalculate at their next vertex.
    """
    simulation.get_repairs().get_queue().enqueue(bridge)
    simulation.get_log().record(LogEntry(time, LogKind.BRIDGE_DESTROYED, {
        "bridge_id": bridge.get_id(),
        "trip_id": None if trip is None else trip.get_id(),
        "max_resistance": bridge.get_max_resistance(),
        "queue_position": len(simulation.get_repairs().queued_bridges()),
    }))
    dispatch_repairs(simulation, time)
