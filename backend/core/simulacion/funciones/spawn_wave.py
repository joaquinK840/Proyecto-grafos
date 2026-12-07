if __package__.startswith("backend."):
    from ...oleada.funciones.build_wave_convoy import build_wave_convoy
    from ..event_kind import EventKind
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..scheduled_event import ScheduledEvent
else:
    from core.oleada.funciones.build_wave_convoy import build_wave_convoy
    from core.simulacion.event_kind import EventKind
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.scheduled_event import ScheduledEvent


def schedule_wave_decision(simulation, time: float) -> None:
    """Schedule the first decision of the current wave at the maze entry.

    Receives:
        simulation: running Simulation.
        time: instant the wave starts moving.
    Returns:
        None.
    How it works:
        Schedules CONVOY_ARRIVAL with the wave number as ``subject_id``;
        ``handle_convoy_arrival`` ignores events of other waves, so the
        pending arrival of a wave destroyed inside a corridor never moves
        the next one.
    """
    wave = simulation.get_convoy().get_wave()
    simulation.get_clock().schedule(ScheduledEvent(time, EventKind.CONVOY_ARRIVAL, str(wave)))


def spawn_next_wave(simulation, time: float) -> None:
    """Replace a destroyed wave with the next one at the maze entry.

    Receives:
        simulation: running Simulation whose convoy was just destroyed.
        time: instant of the destruction (the new wave starts then).
    Returns:
        None.
    How it works:
        1. Records WAVE_DEFEATED for the old wave.
        2. ``build_wave_convoy`` creates wave n + 1 (``WaveRules``) at the
           entry, the last navigation decision is forgotten and
           WAVE_STARTED is recorded with its composition.
        3. ``schedule_wave_decision`` makes it decide at this same instant.
    """
    old = simulation.get_convoy()
    log = simulation.get_log()
    log.record(LogEntry(time, LogKind.WAVE_DEFEATED, {"wave": old.get_wave()}))
    convoy = build_wave_convoy(simulation.get_wave_rules(), old.get_wave() + 1,
                               simulation.get_maze().get_entry())
    simulation.set_convoy(convoy)
    simulation.set_last_decision(None)
    log.record(LogEntry(time, LogKind.WAVE_STARTED, {
        "wave": convoy.get_wave(),
        "units": [unit.get_id() for unit in convoy.get_units()],
        "entry": convoy.get_current_vertex().get_id(),
    }))
    schedule_wave_decision(simulation, time)