if __package__.startswith("backend."):
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..simulation_status import SimulationStatus
else:
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.simulation_status import SimulationStatus


def finish_simulation(simulation, status: SimulationStatus, time: float, details: dict) -> None:
    """End the confrontation with a result.

    Receives:
        simulation: running Simulation.
        status: final state (victory by elimination, defeat or victory by
            resistance).
        time: instant of the end.
        details: data that explains the result (for the log).
    Returns:
        None.
    How it works:
        Sets the final state, records a FINISHED entry and empties the
        agenda, so no further update happens ("al terminar se detendrán las
        actualizaciones", point 11).
    """
    simulation.set_status(status)
    simulation.record(LogEntry(time, LogKind.FINISHED, {"result": status.value, **details}))
    simulation.get_clock().clear()
