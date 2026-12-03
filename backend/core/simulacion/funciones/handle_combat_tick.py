if __package__.startswith("backend."):
    from ...combate.funciones.resolve_combat_tick import resolve_combat_tick
    from ..event_kind import EventKind
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..scheduled_event import ScheduledEvent
    from ..simulation_status import SimulationStatus
    from .finish_simulation import finish_simulation
else:
    from core.combate.funciones.resolve_combat_tick import resolve_combat_tick
    from core.simulacion.event_kind import EventKind
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.scheduled_event import ScheduledEvent
    from core.simulacion.simulation_status import SimulationStatus
    from core.simulacion.funciones.finish_simulation import finish_simulation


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
           reward) and adds the rewards earned.
        3. If no machine is left alive, the confrontation ends with victory
           by elimination; otherwise the next update is scheduled.
    """
    time = event.time
    convoy = simulation.get_convoy()
    units = convoy.get_units()
    rewards = {unit.get_id(): unit.get_stats().reward for unit in units}
    report = resolve_combat_tick(
        simulation.get_towers(), units, convoy.position(time), time, simulation.get_beta(),
    )

    for event in report.get_events():
        simulation.record(LogEntry(time, LogKind.ATTACK, {
            "tower_id": event.tower_id,
            "soldier_id": event.soldier_id,
            "soldier_type": event.soldier_type.value,
            "target_ids": list(event.target_ids),
            "damage": event.damage,
            "killed_ids": list(event.killed_ids),
        }))
        for unit_id in event.killed_ids:
            simulation.record(LogEntry(time, LogKind.UNIT_DESTROYED, {
                "unit_id": unit_id,
                "reward": rewards[unit_id],
                "tower_id": event.tower_id,
                "soldier_id": event.soldier_id,
            }))
    simulation.add_rewards(report.get_total_reward())

    if convoy.is_destroyed():
        finish_simulation(simulation, SimulationStatus.VICTORY_ELIMINATION, time, {
            "reason": "every machine was destroyed",
        })
        return
    simulation.get_clock().schedule(
        ScheduledEvent(simulation.next_combat_time(), EventKind.COMBAT_TICK)
    )
