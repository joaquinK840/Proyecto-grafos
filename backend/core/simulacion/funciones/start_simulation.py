if __package__.startswith("backend."):
    from ..event_kind import EventKind
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..scheduled_event import ScheduledEvent
    from ..simulation_status import SimulationStatus
    from .spawn_wave import schedule_wave_decision
else:
    from core.simulacion.event_kind import EventKind
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.scheduled_event import ScheduledEvent
    from core.simulacion.simulation_status import SimulationStatus
    from core.simulacion.funciones.spawn_wave import schedule_wave_decision


def start_simulation(simulation) -> None:
    """Start the logical clock of a confrontation.

    Receives:
        simulation: Simulation in SETUP state.
    Returns:
        None.
    How it works:
        Switches to RUNNING, records the start and schedules the first
        events of each process:
          - CONVOY_ARRIVAL at t = 0: wave 1 (already at the entry since
            the setup) takes its first decision ("en cada intersección");
          - the first COMBAT_TICK one combat interval later (soldiers placed
            at t = 0 attack from the next update, point 5);
          - TIME_LIMIT at the time limit (victory by resistance).
    Raises:
        SimulationStateError: if it was already started.
    """
    simulation.require_status(SimulationStatus.SETUP)
    simulation.set_status(SimulationStatus.RUNNING)
    convoy = simulation.get_convoy()
    simulation.get_log().record(LogEntry(0.0, LogKind.SIMULATION_STARTED, {
        "towers": [tower.get_id() for tower in simulation.get_towers()],
        "soldiers": [soldier.get_id() for soldier in simulation.get_soldiers()],
        "wave": convoy.get_wave(),
        "units": [unit.get_id() for unit in convoy.get_units()],
        "entry": convoy.get_current_vertex().get_id(),
    }))
    clock = simulation.get_clock()
    schedule_wave_decision(simulation, 0.0)
    clock.schedule(ScheduledEvent(simulation.get_combat_schedule().next_time(), EventKind.COMBAT_TICK))
    clock.schedule(ScheduledEvent(simulation.get_time_limit(), EventKind.TIME_LIMIT))
