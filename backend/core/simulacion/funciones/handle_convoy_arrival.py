if __package__.startswith("backend."):
    from ...navegacion.funciones.plan_next_move import plan_next_move
    from ..event_kind import EventKind
    from ..log_entry import LogEntry
    from ..log_kind import LogKind
    from ..scheduled_event import ScheduledEvent
    from ..simulation_status import SimulationStatus
    from .finish_simulation import finish_simulation
else:
    from core.navegacion.funciones.plan_next_move import plan_next_move
    from core.simulacion.event_kind import EventKind
    from core.simulacion.log_entry import LogEntry
    from core.simulacion.log_kind import LogKind
    from core.simulacion.scheduled_event import ScheduledEvent
    from core.simulacion.simulation_status import SimulationStatus
    from core.simulacion.funciones.finish_simulation import finish_simulation


def handle_convoy_arrival(simulation, event: ScheduledEvent) -> None:
    """Process the convoy reaching an intersection.

    Receives:
        simulation: running Simulation.
        event: the CONVOY_ARRIVAL taken from the agenda; its time is the
            exact arrival instant (or 0 for the first decision at the entry).
    Returns:
        None.
    How it works:
        0. An event of another wave (left pending when that wave was
           destroyed inside a corridor) is ignored.
        1. ``convoy.update`` completes the corridor (the vertex it left
           becomes the previous one).
        2. If it is at the exit with living machines, the confrontation ends
           in defeat. This event runs after the combat update of the same
           instant, so a machine destroyed at that instant does not count.
        3. Otherwise the convoy decides with the current defenses
           (``plan_next_move``: danger weights + anti-backtracking), enters
           the first corridor of the route and its next arrival is
           scheduled at the exact arrival time (not rounded to a tick).
    """
    time = event.time
    convoy = simulation.get_convoy()
    if event.subject_id != str(convoy.get_wave()):
        return
    maze = simulation.get_maze()
    if convoy.update(time):
        simulation.get_log().record(LogEntry(time, LogKind.CONVOY_ARRIVAL, {
            "vertex": convoy.get_current_vertex().get_id(),
            "previous": convoy.get_previous_vertex().get_id(),
        }))

    if convoy.get_current_vertex() is maze.get_exit():
        finish_simulation(simulation, SimulationStatus.DEFEAT, time, {
            "reason": "a living machine reached the exit",
            "alive_units": [unit.get_id() for unit in convoy.get_alive_units()],
        })
        return

    decision = plan_next_move(
        convoy, maze.get_edges(), maze.get_exit(), simulation.get_towers(),
        simulation.get_alpha(), simulation.get_beta(),
    )
    convoy.start_corridor(decision.edge, time)
    simulation.set_last_decision(decision)
    simulation.get_log().record(LogEntry(time, LogKind.CONVOY_DECISION, {
        "from_vertex": decision.from_vertex,
        "corridor_id": decision.edge.get_id(),
        "next_vertex": decision.next_vertex,
        "route": list(decision.route),
        "route_cost": decision.route_cost,
        "backtrack_avoided": decision.backtrack_avoided,
        "forced_backtrack": decision.forced_backtrack,
        "arrival_time": convoy.get_arrival_time(),
    }))
    simulation.get_clock().schedule(
        ScheduledEvent(convoy.get_arrival_time(), EventKind.CONVOY_ARRIVAL, str(convoy.get_wave()))
    )
