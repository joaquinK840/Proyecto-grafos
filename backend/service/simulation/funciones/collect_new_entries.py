from typing import Callable


def collect_new_entries(simulation, action: Callable[[], object]) -> tuple:
    """Run an action on the confrontation and return what it logged.

    Receives:
        simulation: Simulation the action works on.
        action: function without arguments that performs the operation.
    Returns:
        tuple[Simulation, list[LogEntry]]: the simulation and the entries the
        action recorded (the API sends them in ``new_log`` so the interface
        appends them to its accumulated log).
    How it works:
        Remembers the size of the log, runs the action and reads the log
        from there with ``SimulationLog.since``. Every operation of the
        facade uses it, so this bookkeeping is written once.
    """
    start = len(simulation.get_log())
    action()
    return simulation, simulation.get_log().since(start)
