if __package__.startswith("backend."):
    from ..scheduled_event import ScheduledEvent
    from ..simulation_status import SimulationStatus
    from .finish_simulation import finish_simulation
else:
    from core.simulacion.scheduled_event import ScheduledEvent
    from core.simulacion.simulation_status import SimulationStatus
    from core.simulacion.funciones.finish_simulation import finish_simulation


def handle_time_limit(simulation, event: ScheduledEvent) -> None:
    """Process the time limit of the confrontation.

    Receives:
        simulation: running Simulation.
        event: the TIME_LIMIT taken from the agenda (its time is the limit).
    Returns:
        None.
    How it works:
        Reaching the limit without a living machine at the exit is a
        victory by resistance. This event has the lowest priority, so an
        attack or an arrival at the exit in the same instant is resolved
        first (point 11).
    """
    finish_simulation(simulation, SimulationStatus.VICTORY_RESISTANCE, event.time, {
        "reason": "the time limit was reached",
        "alive_units": [unit.get_id() for unit in simulation.get_convoy().get_alive_units()],
    })
