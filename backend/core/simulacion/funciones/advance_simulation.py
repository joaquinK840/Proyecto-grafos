if __package__.startswith("backend."):
    from ..event_kind import EventKind
    from ..simulation_status import SimulationStatus
    from .handle_combat_tick import handle_combat_tick
    from .handle_convoy_arrival import handle_convoy_arrival
    from .handle_time_limit import handle_time_limit
    from .handle_troop_arrival import handle_troop_arrival
    from .handle_bridge_rebuilt import handle_bridge_rebuilt
    from .handle_flight_arrival import handle_flight_arrival
    from ....utils.number_validator import validate_positive
else:
    from core.simulacion.event_kind import EventKind
    from core.simulacion.simulation_status import SimulationStatus
    from core.simulacion.funciones.handle_combat_tick import handle_combat_tick
    from core.simulacion.funciones.handle_convoy_arrival import handle_convoy_arrival
    from core.simulacion.funciones.handle_time_limit import handle_time_limit
    from core.simulacion.funciones.handle_troop_arrival import handle_troop_arrival
    from core.simulacion.funciones.handle_bridge_rebuilt import handle_bridge_rebuilt
    from core.simulacion.funciones.handle_flight_arrival import handle_flight_arrival
    from utils.number_validator import validate_positive


# Event kind -> handler(simulation, event). A new process (flights...) is a
# new row.
_HANDLERS = {
    EventKind.COMBAT_TICK: handle_combat_tick,
    EventKind.BRIDGE_REBUILT: handle_bridge_rebuilt,
    EventKind.TROOP_ARRIVAL: handle_troop_arrival,
    EventKind.FLIGHT_ARRIVAL: handle_flight_arrival,
    EventKind.CONVOY_ARRIVAL: handle_convoy_arrival,
    EventKind.TIME_LIMIT: handle_time_limit,
}


def advance_simulation(simulation, seconds: float) -> list:
    """Advance the logical clock a number of seconds.

    Receives:
        simulation: running Simulation.
        seconds: logical seconds to advance (> 0). The interface decides how
            many logical seconds to ask for each drawing frame, so the
            simulation does not depend on the drawing frequency (point 11).
    Returns:
        list[LogEntry]: entries produced during this advance.
    How it works:
        Pops the events of the agenda in order (time, then priority) while
        they happen up to ``now + seconds`` and dispatches each one to its
        handler. It stops as soon as the confrontation ends; otherwise the
        clock is moved to the target time.
        Complexity O(k log n) for k processed events.
    Raises:
        SimulationStateError: if it is not running (not started or finished).
        TypeError / ValueError: if ``seconds`` is not positive.
    """
    simulation.require_status(SimulationStatus.RUNNING)
    step = validate_positive(seconds, "seconds")
    target = simulation.get_time() + step
    first_new = len(simulation.get_log())
    clock = simulation.get_clock()

    while simulation.get_status() is SimulationStatus.RUNNING and clock.has_due(target):
        event = clock.pop_next()
        _HANDLERS[event.kind](simulation, event)

    if simulation.get_status() is SimulationStatus.RUNNING:
        clock.advance_to(target)
    return simulation.get_log().since(first_new)
