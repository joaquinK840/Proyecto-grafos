if __package__.startswith("backend."):
    from ...combate.funciones.resolve_combat_tick import resolve_combat_tick
    from ..event_kind import EventKind
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..scheduled_event import ScheduledEvent
    from .spawn_wave import spawn_next_wave
else:
    from core.combate.funciones.resolve_combat_tick import resolve_combat_tick
    from core.simulacion.event_kind import EventKind
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.scheduled_event import ScheduledEvent
    from core.simulacion.funciones.spawn_wave import spawn_next_wave


def handle_combat_tick(simulation, event: ScheduledEvent) -> None:
    """Process one combat update of the logical clock.

    Receives:
        simulation: running Simulation.
        event: the COMBAT_TICK taken from the agenda (its time is the
            instant of the update).
    Returns:
        None.
    How it works:
        1. Resolves the attacks with ``resolve_combat_tick`` against the
           shared position of the convoy at this instant.
        2. Records every attack and every destroyed machine (with its
           reward) and adds the rewards to the budget (``Budget.earn``).
        3. If no machine of the wave is left alive, the next wave starts at
           the entry at this same instant (``spawn_next_wave``). The game
           goes on either way, so the next update is always scheduled.
    """
    time = event.time
    convoy = simulation.get_convoy()
    units = convoy.get_units()
    rewards = {unit.get_id(): unit.get_stats().reward for unit in units}
    report = resolve_combat_tick(
        simulation.get_towers(), units, convoy.position(time), time, simulation.get_beta(),
    )

    for attack in report.get_events():
        simulation.get_log().record(LogEntry(time, LogKind.ATTACK, {
            "tower_id": attack.tower_id,
            "soldier_id": attack.soldier_id,
            "soldier_type": attack.soldier_type.value,
            "target_ids": list(attack.target_ids),
            "damage": attack.damage,
            "killed_ids": list(attack.killed_ids),
        }))
        for unit_id in attack.killed_ids:
            simulation.get_log().record(LogEntry(time, LogKind.UNIT_DESTROYED, {
                "unit_id": unit_id,
                "reward": rewards[unit_id],
                "tower_id": attack.tower_id,
                "soldier_id": attack.soldier_id,
            }))
    simulation.get_budget().earn(report.get_total_reward())

    if convoy.is_destroyed():
        spawn_next_wave(simulation, time)
    simulation.get_clock().schedule(
        ScheduledEvent(simulation.get_combat_schedule().next_time(), EventKind.COMBAT_TICK)
    )
